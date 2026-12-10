#!/usr/bin/env python3
"""Register tdtech_badcase@v4-20261210: the 12.05 regressions TD-Tech reported on 2026-12-10, kept as a fixed gate.

TD-Tech ran its own chain (client VAD, pseudo-streaming, server-side builtin hotwords, owner mode) on the
delivered model (public d0babe44) and on the 12.05 model (amphionasr-1.7b-v3-ar-r7-confgate) and sent the
cases that changed, from ``cos://amphion-delivery-1373259071/AmphionASR-1.7B/feedback/20261210-r7-confgate-regression/``
(``cases.jsonl``, ``audio/``, ``hotword-sweep/``). The copy sits under ``source/v4-20261210/`` (``SOURCE.json``
lists the sha256 of every file). This version holds only the new splits; the e警保 splits stay at v3-20261104
and the eval set ``tdtech/badcase@v4-20261210`` lists both.

All splits are hotword_bench records (``metadata.bias_lists``): the hotword evaluator runs every record without a
list (``none``) and with each stored list. Lists are fixed here, never drawn at run time.

* ``numtts``: TTS phone and ID numbers read out (37 recordings; TD-Tech listed 38 cases, phone-019 twice). Only
  the cases whose result changed between the two models are here (38 of TD-Tech's 254). ``builtin50``: 50 terms
  of TD-Tech's builtin pool (1300 terms, ``hotword-sweep/builtin-hotwords.txt``) that do not occur in the
  reference, drawn once per record; deployed audiollm-go recalls at most 50 pool terms per segment.
* ``numfill``: the same kind of audio in the form-filling scene (4 cases; 3 files equal numtts ones).
* ``idpause``: an ID number read with background speech at several ratios and levels (18 recordings; 19 cases,
  num-id1-r0 twice). The reference is the delivered model's output in TD-Tech's chain (its segments joined): the
  error rate there only shows how far the other text moves; the gate is the number.
* ``owner``: owner mode (target speaker) on one 65 s test recording under 17 conditions: 10 enrollments
  (clean, attenuated, babble, pink noise, another voice) with the clean test recording, and 7 test recordings
  (babble, other speaker louder or quieter) with the clean enrollment. Enrollment is ``near.wav`` of the
  condition (deployed TS-ASR conditions on the first enrollment clip). The reference is the owner's five
  sentences as the delivered model wrote them (majority over the 17 conditions; machine text). A condition
  leaks when the output holds at least 10 characters outside its longest common subsequence with the
  reference (``metadata.leak_min_extra_units``): on TD-Tech's outputs this flags 0/17 for the delivered model
  and 7/17 for 12.05, as TD-Tech reported. Deployed TS-ASR sends no hotwords, so ``none`` is the deployed
  condition; ``builtin50`` is extra.
* ``hotword-sweep``: TD-Tech's direct sweep (``hotword-sweep/direct3.py``): 6 numbers x seeds 0-3, each record
  with lists ``k5`` ... ``k50`` drawn as TD-Tech drew them (``random.Random(seed)``, then ``sample(pool, k)``
  for each number in turn); ``none`` is k=0. Same audio as numtts.

Every number record carries ``metadata.number``; amphion-eval scores it right when the whole number appears in
the output after 幺/一/二/两/…/零/〇 become digits and only letters and digits are kept (TD-Tech's check).

    python scripts/tdtech_badcase/build_v4.py \\
        --source /workspace/data/ts-overlap-20261119/feedback-20261210-r7-confgate/src \\
        --roots /workspace/data/registry/roots.json
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import random
import shutil
from pathlib import Path

import soundfile as sf
import yaml

from audio_data_contract import AudioRecord, load_catalog
from audio_data_contract.catalog import validate_catalog
from audio_data_contract.types import DatasetSpec

REPO = Path(__file__).resolve().parents[2]
DATASET_ID, VERSION, SAMPLE_RATE = "tdtech_badcase", "v4-20261210", 16000
ORIGIN = "cos://amphion-delivery-1373259071/AmphionASR-1.7B/feedback/20261210-r7-confgate-regression/"
POOL = "hotword-sweep/builtin-hotwords.txt"
POOL_SIZE = 1300
LIST_SIZE = 50
# hotword-sweep/direct3.py: numbers in the order the sweep draws their lists
SWEEP = {"phone-021": "13906163454", "phone-034": "18627962404", "phone-071": "13535844504",
         "phone-093": "18992908203", "id-181": "370203197505012513", "phone-043": "18627962404"}
SWEEP_K, SWEEP_SEEDS = (5, 10, 20, 30, 50), range(4)
LEAK_MIN_EXTRA_UNITS = 10
# The owner's five sentences as the delivered model wrote them in most of the 17 conditions.
OWNER_TARGET = ("我叫张三，我住在天湖花园小区4号楼，我叫张三，我住在天府花园3号804，我叫张三，我住在天湖花园小区202，"
                "我叫张三，我住在天府花园小区808，你住在哪里呢？我叫张三，我住在天府软件园C区202。")
DESCRIPTIONS = {
    "numtts": "TTS 合成的手机号、身份证报读（带“电话”“我的手机号是”等前缀，“1”读“幺”或“一”）：鼎桥 254 条中两版结果不同的 37 段"
              "（12.05 变错 29、变对 9，phone-019 两种参数各一条）。参考为前缀加号码；每条另带 50 个与本条无关的出厂内置热词（builtin50）。",
    "numfill": "同类号码音频的填单场景（开角色）4 条，12.05 全部变错；3 段与 numtts 同一音频。热词表同 numtts。",
    "idpause": "身份证报读加不同比例与音量的背景人声 18 段（19 条用例，num-id1-r0 两次）。参考为现网模型在鼎桥链路的输出（机器参考，"
               "只看其余文字的变化），守门看身份证整串；12.05 身份证变错 2、其余文字变化 17。热词表同 numtts。",
    "owner": "机主模式：同一段 65 秒测试录音在 17 种条件下识别（10 种注册音 × 干净测试音，7 种测试音 × 干净注册音），注册音取该条件的"
             " near.wav。参考为机主五句话（现网输出的多数写法，机器参考）；输出中有不少于 10 个字不在参考里即判为混入旁人。"
             "现网 0/17、12.05 7/17 混入。线上目标说话人服务不带热词，none 为线上条件。",
    "hotword-sweep": "鼎桥直调热词扫描：6 个号码 × 种子 0–3，每条带 k5、k10、k20、k30、k50 五张表（按鼎桥 direct3.py 的抽法固定），"
                     "none 即 k=0。12.05 在 k=0/5/10/20/30/50 时号码整串正确 24/21/18/12/7/6，11.17 全部 24/24。音频同 numtts。",
}


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def write_jsonl_gz(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def copy_source(source, target):
    """Copy TD-Tech's files once; a later build checks they are unchanged."""
    files = {}
    for path in sorted(p for p in source.rglob("*") if p.is_file()):
        relative = path.relative_to(source).as_posix()
        if relative.startswith("hotword-sweep/audio/"):
            continue  # the same files as audio/numtts/ (checked below)
        files[relative] = sha256_file(path)
    if target.exists():
        recorded = json.loads((target / "SOURCE.json").read_text())["files"]
        if recorded != files:
            raise ValueError(f"{source}: differs from the copy in {target}")
        return files
    for relative in files:
        (target / relative).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source / relative, target / relative)
    (target / "SOURCE.json").write_text(json.dumps(
        {"origin": ORIGIN, "received": "2026-12-10", "files": files}, ensure_ascii=False, indent=1) + "\n")
    return files


def unrelated_list(words, target, record_id):
    pool = [w for w in words if w not in target]
    return random.Random(f"{DATASET_ID}@{VERSION}:{record_id}").sample(pool, LIST_SIZE)


def sweep_lists(words):
    """(name, seed) -> {"k<k>": list}, drawn in direct3.py's order."""
    lists = {}
    for k in SWEEP_K:
        for seed in SWEEP_SEEDS:
            rnd = random.Random(seed)
            for name in SWEEP:
                lists.setdefault((name, seed), {})[f"k{k}"] = rnd.sample(words, k)
    return lists


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--source", type=Path, required=True, help="TD-Tech's src/ directory")
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--sweep-check", type=Path,
                        help="a sweep output of direct3.py's procedure (JSON lines with k, seed, name, hot)")
    args = parser.parse_args()
    data_root = Path(json.loads(args.roots.read_text())[DATASET_ID])
    if (data_root / "versions" / VERSION).exists():
        raise FileExistsError(f"refusing to replace {DATASET_ID}@{VERSION}")
    for name in SWEEP:
        if sha256_file(args.source / f"hotword-sweep/audio/{name}.wav") != sha256_file(
                args.source / f"audio/numtts/{name}.wav"):
            raise ValueError(f"hotword-sweep/audio/{name}.wav differs from audio/numtts/{name}.wav")
    source = data_root / "source" / VERSION
    files = copy_source(args.source, source)
    words = [w.strip() for w in (source / POOL).read_text(encoding="utf-8").splitlines() if w.strip()]
    if len(words) != POOL_SIZE or len(set(words)) != len(words):
        raise ValueError(f"{POOL}: expected {POOL_SIZE} distinct terms")
    lists = sweep_lists(words)
    if args.sweep_check:
        for line in args.sweep_check.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if row["k"] and lists[(row["name"], row["seed"])][f"k{row['k']}"] != row["hot"]:
                raise ValueError(f"sweep list differs from {args.sweep_check}: {row['k']} {row['seed']} {row['name']}")
    cases = [json.loads(line) for line in (source / "cases.jsonl").read_text(encoding="utf-8").splitlines()]
    build(args, data_root, source, files, words, lists, cases)


def case_summary(case):
    return {k: case[k] for k in ("id", "category", "config", "pub_output", "new_output") if k in case}


def build(args, data_root, source, files, words, lists, cases):
    index = {}

    def entry(relative):
        if relative not in index:
            path = source / relative
            info = sf.info(path)
            if info.samplerate != SAMPLE_RATE or info.channels != 1:
                raise ValueError(f"{path}: expected 16 kHz mono")
            index[relative] = {
                "cut_id": relative.removeprefix("audio/").removesuffix(".wav"), "root_alias": DATASET_ID,
                "relative_path": f"source/{VERSION}/{relative}", "sample_rate": SAMPLE_RATE, "channels": 1,
                "num_frames": info.frames, "duration": round(info.frames / SAMPLE_RATE, 4), "sha256": files[relative]}
        return index[relative]

    def slot(name, split, relative):
        e = entry(relative)
        return {"name": name, "purpose": name, "ref": {"dataset_id": DATASET_ID, "version": VERSION, "split": split,
                                                       "cut_id": e["cut_id"], "duration": e["duration"]}}

    def number_record(split, stem, rows, record_id, target, bias_lists, extra_labels=None, extra_metadata=None):
        number = rows[0]["label"]
        if any(r["label"] != number for r in rows):
            raise ValueError(f"{stem}: cases disagree on the number")
        listed = sorted({w for words_ in bias_lists.values() for w in words_})
        return AudioRecord.from_dict({
            "schema_version": "audio-record/1.0", "id": record_id, "task": "asr_hotwords",
            "audio_slots": [slot("primary", split, rows[0]["audio"])],
            "target": target, "language": "zh", "hotwords": [],
            "labels": {"scenario": split, "kind": "phone" if stem.startswith("phone-") else "id",
                       **(extra_labels or {})},
            "metadata": {"number": number, "bias_lists": bias_lists,
                         "distractor_kinds": {w: "builtin" for w in listed},
                         "cases": [case_summary(r) for r in rows], **(extra_metadata or {})},
        }).to_dict()

    by_audio = {}
    for case in cases:
        by_audio.setdefault((case["suite"], case["audio"]), []).append(case)
    records = {split: [] for split in DESCRIPTIONS}
    numtts_target = {}
    for (suite, audio), rows in by_audio.items():
        stem = Path(audio).stem
        record_id = f"{suite}:{stem}"
        category = "、".join(sorted({r["category"] for r in rows}))
        if suite in ("numtts", "numfill"):
            target = rows[0]["spoken_prefix"] + rows[0]["label"]
            if suite == "numtts":
                numtts_target[stem] = target
            records[suite].append(number_record(
                suite, stem, rows, record_id, target, {"builtin50": unrelated_list(words, target, record_id)},
                {"category": category, "one_read_as": rows[0]["one_read_as"], "reference_kind": "tts_text"},
                {"tts_voice": rows[0]["tts_voice"], "rhythm": rows[0]["rhythm"]}))
        elif suite == "idpause":
            target = "".join(rows[0]["pub_output"])
            if any("".join(r["pub_output"]) != target for r in rows):
                raise ValueError(f"{stem}: cases disagree on the delivered output")
            ratio = stem.split("-")[2]  # num-id1-r10-L1-s1 -> r10
            records[suite].append(number_record(
                suite, stem, rows, record_id, target, {"builtin50": unrelated_list(words, target, record_id)},
                {"category": category, "speech_ratio": ratio, "reference_kind": "delivered_model_output"}))
        elif suite != "owner":  # owner: one record per case below (cases share test recordings)
            raise ValueError(f"unknown suite {suite}")
    for case in cases:
        if case["suite"] != "owner":
            continue
        record_id = f"owner:{case['id']}"
        enroll = f"{case['enroll_audio_dir']}/near.wav"
        listed = unrelated_list(words, OWNER_TARGET, record_id)
        records["owner"].append(AudioRecord.from_dict({
            "schema_version": "audio-record/1.0", "id": record_id, "task": "ts_asr",
            "audio_slots": [slot("enrollment", "owner", enroll), slot("mixture", "owner", case["audio"])],
            "target": OWNER_TARGET, "language": "zh", "hotwords": [],
            "labels": {"scenario": "owner", "category": case["category"], "target_present": True,
                       "enrollment": Path(case["enroll_audio_dir"]).name,
                       "test_audio": Path(case["audio"]).stem.removeprefix("own-test-"),
                       "reference_kind": "delivered_model_output"},
            "metadata": {"leak_min_extra_units": LEAK_MIN_EXTRA_UNITS,
                         "bias_lists": {"builtin50": listed}, "distractor_kinds": {w: "builtin" for w in listed},
                         "cases": [case_summary(case)]},
        }).to_dict())
    for name, number in SWEEP.items():
        rows = by_audio[("numtts", f"audio/numtts/{name}.wav")]
        if rows[0]["label"] != number:
            raise ValueError(f"{name}: sweep number differs from cases.jsonl")
        for seed in SWEEP_SEEDS:
            records["hotword-sweep"].append(number_record(
                "hotword-sweep", name, rows, f"hotword-sweep:{name}:seed{seed}", numtts_target[name],
                lists[(name, seed)], {"seed": str(seed), "reference_kind": "tts_text"}))

    version_dir = data_root / "versions" / VERSION
    write_jsonl_gz(version_dir / "audio-index.jsonl.gz", sorted(index.values(), key=lambda e: e["cut_id"]))
    artifacts = [{"name": "audio-index", "kind": "audio-index", "root_alias": DATASET_ID,
                  "relative_path": f"versions/{VERSION}/audio-index.jsonl.gz",
                  "sha256": sha256_file(version_dir / "audio-index.jsonl.gz"),
                  "metadata": {"record_count": len(index)}}]
    splits = {}
    for split, rows in records.items():
        rel = f"versions/{VERSION}/records/{split}.jsonl.gz"
        write_jsonl_gz(data_root / rel, rows)
        artifacts.append({"name": f"{split}-records", "kind": "audio-records", "root_alias": DATASET_ID,
                          "relative_path": rel, "sha256": sha256_file(data_root / rel),
                          "metadata": {"record_count": len(rows)}})
        seconds = sum(r["audio_slots"][-1]["ref"]["duration"] for r in rows)
        splits[split] = {"artifacts": {"records": [f"{split}-records"], "audio_index": ["audio-index"]},
                         "task": rows[0]["task"],
                         "statistics": {"records": len(rows), "duration_hours": round(seconds / 3600, 4),
                                        "duration_basis": "mixture duration" if split == "owner"
                                        else "recording duration"},
                         "provenance": {"description": DESCRIPTIONS[split]}}
        if split == "hotword-sweep":  # same audio as numtts: not counted twice
            splits[split]["group"] = "numtts"
    declaration = {
        "schema_version": "dataset-catalog/2.0", "dataset_id": DATASET_ID, "version": VERSION, "languages": ["zh"],
        "tasks": sorted({s["task"] for s in splits.values()}), "artifacts": artifacts, "splits": splits,
        "provenance": {
            "status": "complete", "synthetic": "partial",
            "summary": "鼎桥反馈的识别回退样本（热词、号码、机主），仅评测",
            "description": "鼎桥反馈的识别回退样本，作为固定守门。v4：鼎桥 12-10 反馈的 12.05 模型（amphionasr-1.7b-v3-ar-r7-confgate）"
                           "相对现网（d0babe44）的回退用例，只含新切分，e警保 各切分仍在 v3-20261104。号码类（numtts、numfill、idpause、"
                           "hotword-sweep）按号码整串是否出现在输出里打分；热词表从鼎桥出厂内置热词表（1300 条）中固定抽取，不在运行时随机。"
                           "numtts 只收了两版结果不同的条目（254 条中的 38 条），不是完整集；“连续 6 个 1 少一位”（id-132/133/136/140）"
                           "与热词无关，不带热词也会错。idpause 与 owner 的参考取现网模型输出（机器参考）。只用于评测。",
            "sources": [f"{ORIGIN} (cases.jsonl sha256 {files['cases.jsonl']})",
                        f"{ORIGIN}{POOL} (sha256 {files[POOL]})"],
        },
    }
    path = REPO / "catalog" / f"{DATASET_ID}.yaml"
    rows = list(yaml.safe_load(path.read_text())) if path.exists() else []
    if any(r["version"] == VERSION for r in rows):
        raise FileExistsError(f"{DATASET_ID}@{VERSION} already registered")
    validate_catalog([*load_catalog(REPO / "catalog"), DatasetSpec.from_dict(declaration)])
    path.write_text(yaml.safe_dump([*rows, declaration], allow_unicode=True, sort_keys=False, width=512), encoding="utf-8")
    print("registered", DATASET_ID, VERSION, {k: len(v) for k, v in records.items()}, f"audio files: {len(index)}")


if __name__ == "__main__":
    main()

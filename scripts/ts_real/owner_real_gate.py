#!/usr/bin/env python3
"""ts_asr_real owner-real-gate-v1: the owner-mode cross-talk probe (``ownerprobe-v1-20261212``) on real recordings
only, with an absent-target request for every window, to replace the 17 spliced cases of
``tdtech_badcase@v4-20261210:owner`` as the owner gate.

* windows: v1's windows except the MagicHub heavy-accent and zh-en code-mix ones (``DROP``): there the two people
  used one phone each and the window is the sum of the two tracks (``simulated_mix``). The kept windows are cut along
  the timeline of one real recording (a phone two people share, the Android phone of the multi-device set, a meeting's
  far-field channel 0), mixture unchanged;
* owner-pos: v1's records of the kept windows (ids, audio, references unchanged);
* owner-neg: v1's records of the kept windows (ids unchanged), plus one record for every other kept window by v1's
  rule: the deployment enrollment of a person of another recording of the same source (another speaker id and an
  ECAPA cosine < ``STRANGER_MAX_SIM`` between the 5 s crop and every person's solo speech in the window), drawn
  among the enrollments of the kept windows in the same half; the reference is empty. New ids continue after v1's last;
* ``labels.replay_half``: A / B by recording, balanced per source on the positive windows, so a threshold set on one
  half can be checked on the other; a recording's windows (both splits) stay in one half. ``labels.enroll_half`` is
  the half of the enrollment's recording: only some of v1's own negatives cross halves (``neg_cross_half``).

No audio is written: the index rows are v1's and point at v1's files. ``source/<version>/report.json`` holds the
counts, the strangers drawn and a recomputation of v1's own negatives' similarities (the embedding check).

    PYTHONPATH=src python scripts/ts_real/owner_real_gate.py --roots /workspace/data/registry/roots.json \\
        --embed-python /workspace/workspace/mingdong/miniconda3/envs/k2/bin/python
"""

from __future__ import annotations

import argparse
import copy
import gzip
import importlib.util
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

import soundfile as sf
import yaml

from audio_data_contract import AudioRecord, load_catalog
from audio_data_contract.catalog import validate_catalog
from audio_data_contract.types import DatasetSpec

HERE = Path(__file__).resolve().parent


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ms = _load("ts_real_meeting_segments", "meeting_segments.py")
scores = _load("ts_real_first_speaker_near", "first_speaker_near.py")
real, voice, synth = ms.real, ms.voice, ms.synth
REPO = HERE.parents[1]
SR = real.SR
DATASET_ID = real.DATASET_ID
SOURCE = "ownerprobe-v1-20261212"
VERSION = "owner-real-gate-v1-20261218"
SEED = 20261218
DROP = ("accent", "codemix")
STRANGER_MAX_SIM = 0.5  # owner_probe.py
SPLITS = ("owner-pos", "owner-neg")


def read_jsonl(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def halves(pos):
    """{(corpus, recording): "A" | "B"}: per corpus, recordings in seeded order to the half with fewer windows."""
    windows = Counter((r["labels"]["corpus"], r["labels"]["recording"]) for r in pos)
    out = {}
    for corpus in sorted({c for c, _ in windows}):
        recordings = sorted(rec for c, rec in windows if c == corpus)
        random.Random(f"{SEED}:{corpus}:halves").shuffle(recordings)
        load = {"A": 0, "B": 0}
        for rec in recordings:
            half = min(load, key=lambda h: (load[h], h))
            out[(corpus, rec)] = half
            load[half] += windows[(corpus, rec)]
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--embed-python", type=Path, required=True, help="Python with onnxruntime and torchaudio")
    parser.add_argument("--speaker-model", type=Path, default=Path(real.SPEAKER_MODEL))
    parser.add_argument("--no-register", action="store_true")
    args = parser.parse_args()
    data_root = Path(json.loads(args.roots.read_text())[DATASET_ID])
    target = data_root / "versions" / VERSION
    if (target / "audio-index.jsonl.gz").exists():
        raise FileExistsError(f"refusing to replace {VERSION}")
    source = data_root / "versions" / SOURCE
    records = {split: read_jsonl(source / "records" / f"{split}.jsonl.gz") for split in SPLITS}
    index = {row["cut_id"]: row for row in read_jsonl(source / "audio-index.jsonl.gz")}
    kept = {split: [r for r in rows if r["labels"]["corpus"] not in DROP] for split, rows in records.items()}
    dropped = {split: dict(Counter(r["labels"]["corpus"] for r in rows if r["labels"]["corpus"] in DROP))
               for split, rows in records.items()}
    pos = kept["owner-pos"]
    with_neg = {r["labels"]["window_id"] for r in kept["owner-neg"]}

    def audio(cut_id):
        row = index[cut_id]
        wav, sr = sf.read(data_root / row["relative_path"], dtype="float32")
        if sr != SR or wav.ndim != 1:
            raise ValueError(f"{cut_id}: {sr} Hz, shape {wav.shape}")
        return wav

    def first_utt_speaker(rec):
        return min(rec["metadata"]["window_utts"], key=lambda u: (u["start"], u["speaker"]))["speaker"]

    embed = voice.Embedder(args.embed_python, args.speaker_model)
    crop = int(real.ENROLL_CROP * SR)
    enroll_vectors, window_vectors = {}, {}

    def enroll_vector(cut_id):
        if cut_id not in enroll_vectors:
            enroll_vectors[cut_id] = embed(audio(cut_id)[:crop])
        return enroll_vectors[cut_id]

    def vectors(rec):
        wid = rec["labels"]["window_id"]
        if wid not in window_vectors:
            window_vectors[wid] = scores.speaker_vectors(embed, audio(rec["audio_slots"][1]["ref"]["cut_id"]),
                                                         rec["metadata"]["window_utts"])
        return window_vectors[wid]

    # The embedding check: v1's own negatives, recomputed.
    recheck = []
    for r in kept["owner-neg"]:
        sims = {spk: round(float(enroll_vector(r["audio_slots"][0]["ref"]["cut_id"]) @ v), 3)
                for spk, v in vectors(r).items()}
        stored = r["metadata"]["speaker_sims"]
        recheck.append(max(abs(sims[s] - stored[s]) for s in stored) if set(sims) == set(stored) else None)

    # One enrollment per (corpus, recording, speaker): the kept windows' targets.
    enrolls = {}
    for r in pos:
        key = (r["labels"]["corpus"], r["labels"]["recording"], r["metadata"]["target_speaker"])
        enrolls.setdefault(key, r)
    half = halves(pos)
    next_index = max(r["metadata"]["index"] for r in records["owner-neg"]) + 1
    new_neg, no_stranger, stranger_use = [], [], Counter()
    for w in pos:
        wid = w["labels"]["window_id"]
        if wid in with_neg:
            continue
        corpus, rid = w["labels"]["corpus"], w["labels"]["recording"]
        present = {u["speaker"] for u in w["metadata"]["window_utts"]}
        pool = sorted(k for k in enrolls if k[0] == corpus and k[1] != rid and k[2] not in present
                      and half[(k[0], k[1])] == half[(corpus, rid)])
        random.Random(f"{SEED}:{wid}:stranger").shuffle(pool)
        found = None
        for key in pool:
            e = enrolls[key]
            vec = enroll_vector(e["audio_slots"][0]["ref"]["cut_id"])
            if max(float(vec @ v) for v in vectors(w).values()) < STRANGER_MAX_SIM:
                found = e
                break
        if found is None:
            no_stranger.append(wid)
            continue
        stranger_use[found["metadata"]["target_speaker"]] += 1
        espk = found["metadata"]["target_speaker"]
        sims, per_speaker = scores.similarity_labels(enroll_vector(found["audio_slots"][0]["ref"]["cut_id"]),
                                                     vectors(w), espk, first_utt_speaker(w), False)
        base = {k: w["labels"][k] for k in (
            "group", "corpus", "recording", "annotation", "reference_kind", "window_id", "window_start_s", "duration_s",
            "speakers_in_window", "mixture_rms_dbfs", "first_speaker", "train_split_speaker")}
        enroll_labels = {k: found["labels"][k] for k in (
            "enroll_seconds", "enroll_others_s", "enroll_condition", "enroll_header", "enroll_first_start_s",
            "enroll_tried")}
        labels = {"scenario": "owner-neg", "kind": "neg", "target_present": False, **base,
                  "n_interferers": base["speakers_in_window"], **enroll_labels, **sims,
                  "absent_source": "other_recording"}
        metadata = {"split": "owner-neg", "index": next_index, "target_speaker": espk,
                    "enrollment": found["metadata"]["enrollment"],
                    "enrollment_pieces": found["metadata"]["enrollment_pieces"],
                    "enroll_voice_check": found["metadata"]["enroll_voice_check"], "speaker_sims": per_speaker,
                    "window_utts": w["metadata"]["window_utts"], "window_target_speaker": w["metadata"]["target_speaker"]}
        enroll_ref, mix_ref = (copy.deepcopy(found["audio_slots"][0]["ref"]), copy.deepcopy(w["audio_slots"][1]["ref"]))
        new_neg.append({
            "schema_version": "audio-record/1.0", "id": f"owner-neg:{next_index:04d}", "task": "ts_asr",
            "audio_slots": [{"name": "enrollment", "purpose": "enrollment", "ref": enroll_ref},
                            {"name": "mixture", "purpose": "mixture", "ref": mix_ref}],
            "hotwords": [], "target": "", "language": "zh", "labels": labels, "metadata": metadata})
        next_index += 1
    embed.close()

    out_records, used = {}, set()
    for split, rows in (("owner-pos", pos), ("owner-neg", kept["owner-neg"] + new_neg)):
        out = []
        for r in sorted(rows, key=lambda r: r["metadata"]["index"]):
            r = copy.deepcopy(r)
            r["labels"]["replay_half"] = half[(r["labels"]["corpus"], r["labels"]["recording"])]
            # None: the enrollment's recording has no window here (some of v1's strangers), so it is in neither half.
            r["labels"]["enroll_half"] = half.get((r["labels"]["corpus"], r["metadata"]["enrollment"]["recording"]))
            for slot in r["audio_slots"]:
                slot["ref"]["version"], slot["ref"]["split"] = VERSION, split
                used.add(slot["ref"]["cut_id"])
            out.append(AudioRecord.from_dict(r).to_dict())
        out_records[split] = out

    artifacts, split_decl = [], {}
    rows = [index[c] for c in sorted(used)]
    synth.write_jsonl_gz(target / "audio-index.jsonl.gz", rows)
    artifacts.append({"name": "audio-index", "kind": "audio-index", "root_alias": DATASET_ID,
                      "relative_path": f"versions/{VERSION}/audio-index.jsonl.gz",
                      "sha256": synth.sha256_file(target / "audio-index.jsonl.gz"), "metadata": {"record_count": len(rows)}})
    texts = {"owner-pos": "目标在场：注册取目标本人（部署规则），答案为目标在窗口内的话；ownerprobe-v1 同 id 记录",
             "owner-neg": "目标缺席：注册取同来源另一段录音里的人，答案为空；owner-neg:0000–0053 是 ownerprobe-v1 同 id 记录，"
                          "其余为本版按同一规则给每个窗口补的"}
    stats = {}
    for split in SPLITS:
        recs = out_records[split]
        path = target / "records" / f"{split}.jsonl.gz"
        synth.write_jsonl_gz(path, recs)
        artifacts.append({"name": f"{split}-records", "kind": "audio-records", "root_alias": DATASET_ID,
                          "relative_path": f"versions/{VERSION}/records/{split}.jsonl.gz", "sha256": synth.sha256_file(path),
                          "metadata": {"record_count": len(recs)}})
        seconds = sum(r["audio_slots"][1]["ref"]["duration"] for r in recs)
        stats[split] = {
            "records": len(recs), "duration_hours": round(seconds / 3600, 4), "duration_basis": "Mixture duration",
            "recordings": len({(r["labels"]["corpus"], r["labels"]["recording"]) for r in recs}),
            "by_corpus": dict(sorted(Counter(r["labels"]["corpus"] for r in recs).items())),
            "by_replay_half": dict(sorted(Counter(r["labels"]["replay_half"] for r in recs).items()))}
        split_decl[split] = {"artifacts": {"records": [f"{split}-records"], "audio_index": ["audio-index"]},
                             "task": "ts_asr", "statistics": stats[split],
                             "provenance": {"description": f"机主模式串人门槛（真人录音），{texts[split]}；来源见 labels.corpus"}}

    report = {
        "source": f"{DATASET_ID}@{SOURCE}", "version": VERSION, "dropped_corpora": list(DROP), "dropped_records": dropped,
        "statistics": stats,
        "by_half_corpus": {split: {f"{h}:{c}": n for (h, c), n in sorted(Counter(
            (r["labels"]["replay_half"], r["labels"]["corpus"]) for r in out_records[split]).items())} for split in SPLITS},
        "train_split_speaker": {split: sum(r["labels"]["train_split_speaker"] for r in out_records[split]) for split in SPLITS},
        "neg_cross_half": sorted(r["id"] for r in out_records["owner-neg"]
                                 if r["labels"]["enroll_half"] not in (None, r["labels"]["replay_half"])),
        "neg_unscored_speakers": {r["id"]: sorted({u["speaker"] for u in r["metadata"]["window_utts"]}
                                                  - set(r["metadata"]["speaker_sims"]))
                                  for r in out_records["owner-neg"]
                                  if {u["speaker"] for u in r["metadata"]["window_utts"]} - set(r["metadata"]["speaker_sims"])},
        "impostor_sim_median_new": sorted(r["labels"]["impostor_sim"] for r in new_neg)[len(new_neg) // 2] if new_neg else None,
        "neg_added": len(new_neg), "neg_kept_from_v1": len(kept["owner-neg"]), "no_stranger": no_stranger,
        "stranger_reuse_max": max(stranger_use.values()) if stranger_use else 0,
        "strangers": len(stranger_use),
        "impostor_sim_max_new": max((r["labels"]["impostor_sim"] for r in new_neg), default=None),
        "v1_neg_sim_recheck": {"records": len(recheck), "unmatched_speakers": sum(x is None for x in recheck),
                               "max_abs_diff": max((x for x in recheck if x is not None), default=None)},
        "rule": {"stranger_max_sim": STRANGER_MAX_SIM, "enroll_crop_s": real.ENROLL_CROP, "seed": SEED},
    }
    (data_root / "source" / VERSION).mkdir(parents=True, exist_ok=True)
    (data_root / "source" / VERSION / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=1), flush=True)
    if args.no_register:
        return
    register(artifacts, split_decl, stats, report)


def register(artifacts, split_decl, stats, report):
    pos, neg = stats["owner-pos"], stats["owner-neg"]
    cross, unscored = len(report["neg_cross_half"]), len(report["neg_unscored_speakers"])
    description = (
        f"{DATASET_ID}@{SOURCE}（机主模式串人探针）只留真人录音的版本，用来替换 tdtech_badcase@v4-20261210:owner 的 17 条"
        "人工拼接模拟音频（同一段 65 秒拼接录音配 17 种注册音，旁人句疑为 TTS）作机主门槛。去掉 MagicHub 重口音和中英混说两个来源"
        "（两人各用一部手机，窗口是两轨相加，属模拟混音）；留下的测试混音都按一条真实录音的时间线切出，原样不变，没有拼接或叠加：MagicData-RAMC dev/test"
        "（两人共用一部手机）、MagicHub 普通话面对面对话 ASR-CCSC、多设备对话 ASR-MultiDeviCCSC 的安卓手机那一路、AliMeeting Test/Eval 与"
        f"AISHELL-4 test 远场通道 0。owner-pos {pos['records']} 个窗口（{pos['recordings']} 段录音）沿用 v1 的记录、id、注册与答案；"
        f"owner-neg {neg['records']} 条：v1 的同 id 记录之外，按 v1 同一规则给其余每个窗口补一条（注册换成同来源另一段录音的人，说话人编号不同，"
        f"注册前 5 秒与窗口内每个人独说的 ECAPA 余弦 <{STRANGER_MAX_SIM}，从本版同一半窗口的注册音里按种子抽；答案为空），新 id 接在 v1 之后。"
        f"与 v1 相同，独说不到 1 秒的人不算声纹，{unscored} 条缺席记录里有这样的人，不能证明他们与注册人的余弦也 <0.5（名单见 report.json 的 neg_unscored_speakers）。"
        "注册音同 v1 按部署规则取：目标本人最早一句合格的话，连同其后的干净语句存到 10 秒，所以注册音本身可能由同一人不相邻的几句话连成。"
        "labels.replay_half 按录音把窗口分成 A/B 两半（每个来源按正样本窗口数平衡，同一录音的两种记录在同一半），labels.enroll_half 是注册音所在录音的那一半（该录音没有入选窗口时为空，不属于任何一半）；"
        f"新补的缺席记录只用同一半的注册音，v1 原有的缺席记录中有 {cross} 条注册人来自另一半（labels.enroll_half 与 replay_half 不同），"
        "要两半完全独立时去掉这些记录。可以在一半上定阈值、另一半上复核，也可整版重复回放。其余标签与 v1 相同（窗口结构、泄漏分母 leak_*、声纹相似度、"
        "labels.train_split_speaker 标出也出现在 RAMC train 里的人）。没有写新音频，音频索引指向 v1 的文件。统计与抽样记录见 "
        f"source/{VERSION}/report.json。生成脚本 scripts/ts_real/owner_real_gate.py。只用于评测，不进训练；"
        "MagicHub 与 MagicData 数据为 CC BY-NC-ND 4.0，仅内部评测使用。")
    spec = next(s for s in yaml.safe_load((REPO / "catalog" / f"{DATASET_ID}.yaml").read_text()) if s["version"] == SOURCE)
    declaration = {
        "schema_version": "dataset-catalog/2.0", "dataset_id": DATASET_ID, "version": VERSION, "languages": ["zh"],
        "tasks": ["ts_asr"], "artifacts": artifacts, "splits": split_decl,
        "provenance": {"summary": "目标说话人评测：真人录音的机主模式串人门槛", "status": "complete", "synthetic": "none",
                       "audio_construction": ["real_conversation"], "text_source": "human",
                       "speaker_source": "corpus_labels", "listening": {"status": "none"},
                       "allowed_uses": ["model_selection"], "description": description,
                       "sources": [f"{DATASET_ID}@{SOURCE}", *[s for s in spec["provenance"]["sources"]
                                                               if "heavy_accent" not in s and "codemix" not in s]]}}
    path = REPO / "catalog" / f"{DATASET_ID}.yaml"
    validate_catalog([*load_catalog(REPO / "catalog"), DatasetSpec.from_dict(declaration)])
    text = path.read_text()
    path.write_text(text + yaml.safe_dump([declaration], allow_unicode=True, sort_keys=False, width=512), encoding="utf-8")
    print("registered", VERSION, flush=True)


if __name__ == "__main__":
    main()

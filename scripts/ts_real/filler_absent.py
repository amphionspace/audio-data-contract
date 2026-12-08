#!/usr/bin/env python3
"""Someone else only says a filler word (嗯、啊、呃、哦 ...), the enrolled person says nothing (ts_asr_real filler-v1).

TS mode must stay empty when the enrolled person does not speak; ``ts_asr_benchmark`` v15 had no split for a
non-target's bare filler word (about 15 such requests were scattered over the whole-meeting groups). This version
cuts every annotated utterance of AliMeeting (test and dev), AISHELL-4 test and MagicData-RAMC test whose transcript
is only filler characters (``FILLER``) and that nobody else talks near:

* window: the utterance plus ``PAD`` s on each side, widened to ``MIN_WINDOW`` s; no other annotated speech
  (anyone, including the speaker's own other utterances) within the window +- ``CLEAR`` s. The audio is the corpus
  channel the other ``ts_asr_real`` sets use (far-field channel 0 for the meetings), as recorded;
* enrollment: another person of the same recording who does not talk within the window +- ``ABSENT_MARGIN`` s,
  enrolled as in ``meeting_segments.py`` (earliest allowed utterance, voice check, up to 10 s stored, the client
  sends 5 s), its pieces not touching the window. Of those people, the one whose 5 s enrollment crop is closest
  (ECAPA) to the filler speaker's profile in the meeting (``labels.impostor_sim``);
* recordings with a speaker of the corpus' train split are left out (``build.train_speakers``).

The reference is empty. Only for evaluation.

``--own`` writes ``filler-own-v1`` instead: the same windows (the ones filler-v1 kept), enrolled with the filler
speaker, enrolled the same way, its pieces not touching the window; the reference is the filler word (the
annotation without punctuation). ``labels.pair_id`` is the same in both versions, so each window gives a pair.

    python scripts/ts_real/filler_absent.py --roots /workspace/data/registry/roots.json \\
        --embed-python /workspace/workspace/mingdong/miniconda3/envs/k2/bin/python [--own]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import shutil
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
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
real, voice, synth = ms.real, ms.voice, ms.synth
REPO = HERE.parents[1]
SR = real.SR
DATASET_ID = real.DATASET_ID
VERSION = "filler-v1-20261207"
OWN_VERSION = "filler-own-v1-20261208"
FILLER = re.compile(r"^[嗯啊呃哦噢唉哎诶欸额呀哈呵嘿喔恩嗷哼咦呣嘛]+$")
PAD = 0.2
MIN_WINDOW = 0.8
CLEAR = 0.2
ABSENT_MARGIN = ms.ABSENT_MARGIN
CORPORA = {"alimeeting": ["test", "dev"], "aishell4": ["test"], "ramc": ["test"]}
LABELS = {"alimeeting": "AliMeeting", "aishell4": "AISHELL-4", "ramc": "MagicData-RAMC"}


def candidates(entry):
    """[(lo, hi, speaker, text)] of the recording's isolated filler-only utterances."""
    out = []
    for u in entry["sups"]:
        s, e, spk, text = u
        if not FILLER.match(re.sub(r"[^\w]", "", text) or "x"):
            continue
        pad = max(PAD, (MIN_WINDOW - (e - s)) / 2)
        lo, hi = s - pad, e + pad
        if lo < 0 or hi > entry["duration"]:
            continue
        if any(o != u for o in real.overlapping(entry, lo - CLEAR, hi + CLEAR)):
            continue
        out.append((round(lo, 3), round(hi, 3), spk, text))
    return out


def enrollment(cache, spk, checker, recordings, rid, profiles, name, partial):
    """The speaker's enrollment in the recording (as in ``meeting_segments.py``), written once; None without one."""
    if spk not in cache:
        picked = ms.enroll(checker, recordings, rid, spk)
        if picked is None:
            cache[spk] = None
        else:
            pieces, audio, verdict, tried = picked
            vector = checker.embed(audio[: int(real.ENROLL_CROP * SR)])
            sims = {o: round(float(vector @ p), 3) for o, p in profiles.items() if p is not None}
            cut_id = f"filler-{name}-{rid}-{spk}-enroll"
            cache[spk] = {"entry": ms._write(partial, "enroll", cut_id, audio), "pieces": pieces, "verdict": verdict,
                          "tried": tried, "sims": sims, "others_s": real.pieces_others(recordings[rid], spk, pieces)[0]}
    return cache[spk]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, default=Path("/workspace/data/registry/catalog"))
    parser.add_argument("--embed-python", type=Path, required=True, help="Python with onnxruntime and torchaudio")
    parser.add_argument("--speaker-model", type=Path, default=Path(real.SPEAKER_MODEL))
    parser.add_argument("--no-register", action="store_true")
    parser.add_argument("--own", action="store_true", help="write filler-own-v1: the filler speaker enrolled")
    args = parser.parse_args()
    version = OWN_VERSION if args.own else VERSION
    roots = json.loads(args.roots.read_text())
    catalog = load_catalog(args.catalog)
    data_root = Path(roots[DATASET_ID])
    final = data_root / "source" / version
    if (data_root / "versions" / version).exists() or final.exists():
        raise FileExistsError(f"refusing to replace registered version {version}")
    partial = data_root / "source" / (version + ".partial")
    if partial.exists():
        shutil.rmtree(partial)
    checker = voice.VoiceCheck(voice.Embedder(args.embed_python, args.speaker_model), real.check_cut, real.ENROLL_CROP,
                               real.ENROLL_STORE, real.check_view)
    results, index_rows = [], {}
    report = {"rule": {"filler": FILLER.pattern, "pad_s": PAD, "min_window_s": MIN_WINDOW, "clear_s": CLEAR,
                       "absent_margin_s": ABSENT_MARGIN, "speaker_model": str(args.speaker_model)},
              "corpora": {}, "dropped": Counter()}
    for name, splits in CORPORA.items():
        corpus = real.RECIPE["corpora"][name]
        trained = real.train_speakers(corpus, catalog, roots)
        recordings, held_out = {}, []
        for split in splits:
            for rid, entry in real.load_corpus(corpus, catalog, roots, split=split).items():
                if {u[2] for u in entry["sups"]} & trained:
                    held_out.append(rid)
                    continue
                entry["split"] = split
                recordings[rid] = entry
        texts = Counter()
        for rid, entry in sorted(recordings.items()):
            cands = candidates(entry)
            if not cands:
                continue
            speakers = sorted({u[2] for u in entry["sups"]})
            enrollments, own_enrollments, profiles = {}, {}, {}
            for spk in speakers:
                profiles[spk], _ = checker.profile(recordings, rid, spk, ())

            for number, (lo, hi, owner, text) in enumerate(cands):
                options = []
                for spk in speakers:
                    if spk == owner or ms.talk(entry, spk, lo - ABSENT_MARGIN, hi + ABSENT_MARGIN) > 0:
                        continue
                    # --own only needs to know the window has such a person (as filler-v1); keep the audio out
                    en = enrollment(enrollments, spk, checker, recordings, rid, profiles, name,
                                    partial / "impostors" if args.own else partial)
                    if en is None or any(s < hi and e > lo for s, e in en["pieces"]):
                        continue
                    options.append((en["sims"].get(owner, -1.0), spk))
                if not options:
                    report["dropped"][f"{name}:no_enrollment"] += 1
                    continue
                sim, target = max(options)
                en = enrollments[target]
                if args.own:
                    target = owner
                    en = enrollment(own_enrollments, owner, checker, recordings, rid, profiles, name, partial)
                    if en is None or any(s < hi and e > lo for s, e in en["pieces"]):
                        report["dropped"][f"{name}:no_own_enrollment"] += 1
                        continue
                mix = real.cut(recordings, rid, lo, hi)
                if abs(len(mix) / SR - (hi - lo)) > 0.05:
                    raise ValueError(f"{rid}: the audio is shorter than its annotation at {lo:.2f}")
                mix_entry = ms._write(partial, "mix", f"filler-{name}-{rid}-{number:04d}-mix", mix)
                index_rows[mix_entry["cut_id"]] = mix_entry
                index_rows[en["entry"]["cut_id"]] = en["entry"]
                clean = re.sub(r"[^\w]", "", text)
                texts[clean] += 1
                split = f"filler-{name}-{'pos' if args.own else 'neg'}"
                labels = {
                    "scenario": split, "group": "filler", "kind": "pos" if args.own else "neg",
                    "target_present": args.own, "corpus": name, "pair_id": f"filler-{name}-{rid}-{number:04d}",
                    "recording": rid, "source_split": entry["split"], "duration_s": round(hi - lo, 3),
                    "window_start_s": lo, "filler_text": clean,
                    "segment_speaker": owner, "speakers_in_window": 1, "n_interferers": 0 if args.own else 1,
                    "annotation": "human",
                    "mixture_rms_dbfs": round(float(20 * np.log10(np.sqrt(np.mean(mix ** 2)) + 1e-9)), 2),
                    "enroll_seconds": round(en["entry"]["duration"], 3), "enroll_others_s": en["others_s"],
                    "enroll_condition": "clean", "enroll_own_sim": en["sims"].get(target),
                    **({} if args.own else {"impostor_speaker": owner, "impostor_sim": sim,
                                            "absent_source": "same_recording"}),
                }
                metadata = {
                    "split": split, "target_speaker": f"{name}:{target}",
                    "enrollment": {"recording": rid, "start": round(en["pieces"][0][0], 3), "end": round(en["pieces"][0][1], 3)},
                    "enrollment_pieces": [[round(s, 3), round(e, 3)] for s, e in en["pieces"]],
                    "enroll_voice_check": en["verdict"], "enroll_attempts": en["tried"],
                    "enroll_sims": {f"{name}:{s}": v for s, v in en["sims"].items()},
                    "window_utts": [{"speaker": f"{name}:{s_}", "start": round(max(s, lo) - lo, 3),
                                     "duration": round(min(e, hi) - max(s, lo), 3), "text": t}
                                    for s, e, s_, t in real.overlapping(entry, lo, hi)],
                }
                results.append({"split": split, "labels": labels, "metadata": metadata, "target": clean if args.own else "",
                                "entries": [mix_entry, en["entry"]]})
            print(name, rid, len(cands), flush=True)
        report["corpora"][name] = {"recordings": len(recordings), "held_out": held_out, "texts": dict(texts.most_common()),
                                   "records": sum(r["labels"]["corpus"] == name for r in results)}
    checker.embed.close()
    report["dropped"] = dict(report["dropped"])
    partial.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(partial / "impostors", ignore_errors=True)
    (partial / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "held_out"} for k, v in report["corpora"].items()},
                     ensure_ascii=False, indent=1), report["dropped"], flush=True)
    partial.rename(final)
    register(results, index_rows, data_root, args, version)


def register(results, index_rows, data_root, args, version):
    def rel(*parts):
        return "/".join(("versions", version, *parts))

    by_split = defaultdict(list)
    for r in results:
        by_split[r["split"]].append(r)
    artifacts, split_decl = [], {}
    for name in sorted(by_split):
        records = []
        for number, r in enumerate(sorted(by_split[name], key=lambda r: (r["labels"]["recording"], r["labels"]["window_start_s"]))):
            mix, enrollment = r["entries"]

            def ref(e, split_name=name):
                return {"dataset_id": DATASET_ID, "version": version, "split": split_name, "cut_id": e["cut_id"],
                        "duration": e["duration"]}

            r["metadata"]["index"] = number
            records.append(AudioRecord.from_dict({
                "schema_version": "audio-record/1.0", "id": f"{name}:{number:05d}", "task": "ts_asr",
                "audio_slots": [{"name": "enrollment", "purpose": "enrollment", "ref": ref(enrollment)},
                                {"name": "mixture", "purpose": "mixture", "ref": ref(mix)}],
                "target": r["target"], "language": "zh", "labels": r["labels"], "metadata": r["metadata"],
            }).to_dict())
        path = rel("records", f"{name}.jsonl.gz")
        synth.write_jsonl_gz(data_root / path, records)
        artifacts.append({"name": f"{name}-records", "kind": "audio-records", "root_alias": DATASET_ID, "relative_path": path,
                          "sha256": synth.sha256_file(data_root / path), "metadata": {"record_count": len(records)}})
        seconds = sum(r["audio_slots"][1]["ref"]["duration"] for r in records)
        corpus = name.split("-")[1]
        split_decl[name] = {"artifacts": {"records": [f"{name}-records"], "audio_index": ["audio-index"]}, "task": "ts_asr",
                            "statistics": {"records": len(records), "duration_hours": round(seconds / 3600, 4),
                                           "duration_basis": "Mixture duration"},
                            "provenance": {"description": (
                                f"{LABELS[corpus]}：注册人自己只说了一个语气词（窗口里没有别的标注语音），期望输出这个语气词"
                                if args.own else f"{LABELS[corpus]}：另一个人只说了一个语气词（窗口里没有别的标注语音），"
                                                 "注册人没说话，期望输出为空")}}
    if args.no_register:
        return
    rows = [{**e, "root_alias": DATASET_ID, "sample_rate": SR, "channels": 1,
             "relative_path": f"source/{version}/{e['relative_path']}"} for e in index_rows.values()]
    synth.write_jsonl_gz(data_root / rel("audio-index.jsonl.gz"), sorted(rows, key=lambda e: e["cut_id"]))
    artifacts.insert(0, {"name": "audio-index", "kind": "audio-index", "root_alias": DATASET_ID,
                         "relative_path": rel("audio-index.jsonl.gz"),
                         "sha256": synth.sha256_file(data_root / rel("audio-index.jsonl.gz")),
                         "metadata": {"record_count": len(rows)}})
    declaration = {"schema_version": "dataset-catalog/2.0", "dataset_id": DATASET_ID, "version": version, "languages": ["zh"],
                   "tasks": ["ts_asr"], "artifacts": artifacts, "splits": split_decl}
    sources = [f"{real.RECIPE['corpora'][c]['dataset']}@{real.RECIPE['corpora'][c]['version']}:{s}"
               for c, splits in CORPORA.items() for s in splits]
    declaration["provenance"] = {
        "summary": "目标说话人评测：别人只说一个语气词、注册人没说话", "status": "complete", "synthetic": "none",
        "description": (
            "目标模式下注册人没说话时应输出为空；ts-asr-benchmark v15 没有“别人只说语气词”的划分。取 AliMeeting test 与 dev、"
            "AISHELL-4 test、MagicData-RAMC test 人工标注里整句只有语气词（嗯、啊、呃、哦、哎等）的语句，"
            f"前后各留 {PAD:g} 秒（不足 {MIN_WINDOW:g} 秒时补足），窗口前后 {CLEAR:g} 秒内没有任何其他标注语音；"
            "音频为其他 ts_asr_real 集所用的通道（会议为远场通道 0），不做混合。注册：同一录音里另一个在窗口前后 "
            f"{ABSENT_MARGIN:g} 秒内没说话的人，注册规则同 meeting-v1（最早可作注册的语句、过声纹核对、存 10 秒、客户端取前 5 秒），"
            "注册片段不碰窗口；候选人里取 5 秒注册与说语气词的人会上声纹（ECAPA）最像的一个（labels.impostor_sim）。"
            "录音里有说话人出现在对应语料 train 划分的整场排除。期望输出为空。只用于评测，不进训练。"
            "生成脚本 scripts/ts_real/filler_absent.py。"),
        "sources": sources,
    }
    if args.own:
        declaration["provenance"].update(
            summary="目标说话人评测：注册人自己只说一个语气词",
            description=(
                "filler-v1-20261207 的同一批窗口（labels.pair_id 相同，可与之成对比较），注册换成说语气词的人本人："
                "注册规则同 meeting-v1（最早可作注册的语句、过声纹核对、存 10 秒、客户端取前 5 秒），注册片段不碰窗口，"
                "没有这样的注册的窗口不收。参考文本是人工标注的语气词（去掉标点）：目标模式下注册人说了语气词也应转写出来，"
                "主要看漏输出率（miss rate）；打分会删掉“呃、啊”，所以这两个字的错误率不计。只用于评测，不进训练。"
                "生成脚本 scripts/ts_real/filler_absent.py --own。"))
    path = REPO / "catalog" / f"{DATASET_ID}.yaml"
    existing = list(yaml.safe_load(path.read_text()))
    validate_catalog([*load_catalog(REPO / "catalog"), DatasetSpec.from_dict(declaration)])
    path.write_text(yaml.safe_dump([*existing, declaration], allow_unicode=True, sort_keys=False, width=512), encoding="utf-8")
    print("registered", version, len(results), "records", flush=True)


if __name__ == "__main__":
    main()

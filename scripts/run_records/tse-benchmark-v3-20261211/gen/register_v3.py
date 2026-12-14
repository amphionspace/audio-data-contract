#!/usr/bin/env python3
"""Register the TSE benchmark v3 sets (release/syn-zh, syn-en, real-zh + real-en) as tse_benchmark versions.

Writes, under the tse_benchmark data root: source/<version>/audio/<split>/<cut_id>.wav (copies),
versions/<version>/audio-index.jsonl.gz and versions/<version>/records/<split>.jsonl.gz (audio-record/1.0, task tse),
and the dataset-catalog/2.0 declaration to --decl-out (same layout as scripts/ts_benchmark/build.py register()).
Splits: synthetic <class>-<condition> (16), real <lang>-real_turns-<condition> (4).

    python register_v3.py --version v3-20261211 --sets syn-zh --decl-out decl-v3.yaml
    python register_v3.py --version en-v3-20261211 --sets syn-en --decl-out decl-en-v3.yaml
    python register_v3.py --version real-v3-20261211 --sets real-zh real-en --decl-out decl-real-v3.yaml
    python register_v3.py --version v3.1-20261214 --sets syn-zh-r2 --reuse-version v3-20261211 --decl-out decl-v3.1.yaml
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import shutil
from collections import defaultdict
from pathlib import Path

import soundfile as sf
import yaml

V = Path(__file__).resolve().parents[1]
ROOT = Path("/workspace/data/datasets/tse_benchmark")
ALIAS = "tse_benchmark"
SR = 16000
SYN_LABELS = ["class", "condition", "overlap_ratio", "target_share", "target_speech", "max_talkers", "turns",
              "speaker_changes", "n_speakers", "mixture_seconds", "sir_db", "mixture_degraded", "enroll_degraded",
              "snr_db", "noise", "enroll_seconds", "enroll_snr_db", "enroll_noise", "peak_scale", "reference_type"]
REAL_LABELS = ["class", "condition", "source", "split", "overlap_ratio", "target_share", "turns", "speaker_changes",
               "n_speakers", "mixture_seconds", "enroll_degraded", "enroll_seconds", "enroll_snr_db", "enroll_noise",
               "enroll_channel", "reference_type", "known_overlap"]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def write_jsonl_gz(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def place(src, version, split, cut_id, reuse=None):
    """Copy one audio file into the version's source tree; with `reuse` (cut_id -> audio-index entry of an earlier
    version), a byte-identical file is referenced at its existing path instead of being copied again."""
    old = (reuse or {}).get(cut_id)
    if old is not None and sha256_file(src) == old["sha256"]:
        return dict(old)
    rel = f"source/{version}/audio/{split}/{cut_id}.wav"
    dst = ROOT / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists():
        shutil.copyfile(src, dst)
    info = sf.info(dst)
    assert info.samplerate == SR and info.channels == 1, dst
    return {"cut_id": cut_id, "relative_path": rel, "root_alias": ALIAS, "sample_rate": SR, "channels": 1,
            "num_frames": info.frames, "duration": round(info.frames / SR, 4), "sha256": sha256_file(dst)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True)
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--decl-out", required=True)
    ap.add_argument("--reuse-version", help="earlier version whose byte-identical audio files are referenced, not copied")
    args = ap.parse_args()
    version = args.version
    reuse = None
    if args.reuse_version:
        with gzip.open(ROOT / "versions" / args.reuse_version / "audio-index.jsonl.gz", "rt") as f:
            reuse = {e["cut_id"]: e for e in map(json.loads, f)}
    by_split, index_rows, languages = defaultdict(list), [], set()
    for s in args.sets:
        root = V / "release" / s
        for line in open(root / "manifest.jsonl"):
            r = json.loads(line)
            real = r["class"] == "real_turns"
            split = f"{r['lang']}-real_turns-{r['condition']}" if real else f"{r['class']}-{r['condition']}"
            by_split[split].append((root, r))
            languages.add(r["lang"])
    records_by_split = {}
    for split, items in sorted(by_split.items()):
        items.sort(key=lambda x: x[1]["id"])
        records = []
        for i, (root, r) in enumerate(items):
            real = r["class"] == "real_turns"
            slots = [("enrollment", "enrollment", r["enrollment"]), ("mixture", "mixture", r["mixture"])]
            if r.get("reference"):
                slots.append(("target_direct", "reference", r["reference"]))
            refs = []
            for name, purpose, rel in slots:
                e = place(root / rel, version, split, f"{split}-{i:04d}-{name}", reuse)
                index_rows.append(e)
                refs.append({"name": name, "purpose": purpose,
                             "ref": {"dataset_id": ALIAS, "version": version, "split": split, "cut_id": e["cut_id"],
                                     "duration": e["duration"]}})
            labels = {k: r.get(k) for k in (REAL_LABELS if real else SYN_LABELS)}
            labels["target_present"] = True
            if not real:
                labels.update({"rt60_s": (r["room"] or {}).get("rt60"),
                               "rt60_measured_s": (r["room"] or {}).get("rt60_measured"),
                               "room_size_m": (r["room"] or {}).get("dims"),
                               "target_distance_m": ((r["room"] or {}).get("distances") or [None])[0],
                               "enroll_rt60_s": (r["enroll_room"] or {}).get("rt60")})
            else:
                labels.update({"enroll_rt60_s": (r["enroll_room"] or {}).get("rt60")})
            meta_keys = (["window_id", "rec", "window_in_source", "target", "speakers", "target_activity",
                          "text_source", "enroll_id", "enroll_text", "enroll_processing", "enroll_scores",
                          "diar_recheck", "enroll_room"] if real else
                         ["base_id", "target", "speakers", "levels_lufs", "utterances", "target_activity",
                          "text_source", "enroll_id", "enroll_corpus", "enroll_text", "room", "enroll_room", "check"])
            meta = {"source_id": r["id"], **{k: r.get(k) for k in meta_keys}}
            records.append({"schema_version": "audio-record/1.0", "id": f"{split}:{i:04d}", "task": "tse",
                            "audio_slots": refs, "target": r["text"], "language": r["lang"], "hotwords": [],
                            "labels": labels, "metadata": meta})
        records_by_split[split] = records
        write_jsonl_gz(ROOT / "versions" / version / "records" / f"{split}.jsonl.gz", records)
    if len({e["cut_id"] for e in index_rows}) != len(index_rows):
        raise ValueError("duplicate cut ids")
    write_jsonl_gz(ROOT / "versions" / version / "audio-index.jsonl.gz", sorted(index_rows, key=lambda e: e["cut_id"]))

    def relative(*parts):
        return "/".join(("versions", version, *parts))

    artifacts = [{"name": "audio-index", "kind": "audio-index", "root_alias": ALIAS,
                  "relative_path": relative("audio-index.jsonl.gz"),
                  "sha256": sha256_file(ROOT / relative("audio-index.jsonl.gz")),
                  "metadata": {"record_count": len(index_rows)}}]
    splits = {}
    for name, recs in records_by_split.items():
        path = relative("records", f"{name}.jsonl.gz")
        artifacts.append({"name": f"{name}-records", "kind": "audio-records", "root_alias": ALIAS,
                          "relative_path": path, "sha256": sha256_file(ROOT / path),
                          "metadata": {"record_count": len(recs)}})
        seconds = sum(r["audio_slots"][1]["ref"]["duration"] for r in recs)
        real = name.split("-")[1:2] == ["real_turns"]
        splits[name] = {"artifacts": {"records": [f"{name}-records"], "audio_index": ["audio-index"]}, "task": "tse",
                        "statistics": {"records": len(recs), "duration_hours": round(seconds / 3600, 4),
                                       "duration_basis": "Mixture duration"},
                        "provenance": {"description": (
                            "真实轮次对话窗口，无参考目标（方案 A）" if real else
                            "合成：" + name.split("-")[0] + "，条件 " + name.split("-", 1)[1] + "，带直达声对齐的干声参考")}}
    real_set = all(s.startswith("real") for s in args.sets)
    desc = ("TSE 评测集 v3 真实部分：会议远场（AliMeeting、AMI、CHiME-6、DiPCo、NOTSOFAR）与 Emilia2-dialog 的轮次对话窗口，"
            "注册段为同场单人段（近讲优先、SE、筛选、漏音检查），原始与注册劣化两种条件，无参考目标。按 AF-630 李煦定稿方案构建。"
            "只用于评测，不进训练。" if real_set else
            "TSE 评测集 v3 合成部分：大 / 中 / 小重叠与轮次交替 4 类 × 干净、注册劣化、混合劣化、双劣化 4 种条件（配对），"
            "每人独立 LUFS、gpuRIR 几何混响、MUSAN/DNS5/babble 噪声，参考为直达声对齐的干声；源语句经 DNSMOS/NISQA/SIM/CER 筛选。"
            "按 AF-630 李煦定稿方案构建。只用于评测，不进训练。")
    decl = {"schema_version": "dataset-catalog/2.0", "dataset_id": ALIAS, "version": version,
            "languages": sorted(languages), "tasks": ["tse"], "artifacts": artifacts, "splits": splits,
            "provenance": {"status": "complete", "synthetic": "none" if real_set else "full", "description": desc}}
    Path(args.decl_out).write_text(yaml.safe_dump([decl], allow_unicode=True, sort_keys=False))
    print(json.dumps({"version": version, "splits": len(splits), "records": sum(map(len, records_by_split.values())),
                      "audio": len(index_rows)}))


if __name__ == "__main__":
    main()

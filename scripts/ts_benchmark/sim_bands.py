#!/usr/bin/env python3
"""Target-present real-meeting samples split by how much the enrollment sounds like the target (ts_asr_nearfar).

Request of open-audio-llm-18 (2026-12-07, ts-asr-benchmark v16): a model that says "not there" when the enrollment
does not sound much like the person (seen with TTS-cloned enrollments at ECAPA cosine 0.48-0.64). The samples are the
target-present records of ``--source`` (default the paired set firstother-pair-v1-20261207, both pair roles), banded by
``labels.target_sim`` (ECAPA cosine of the first 5 s of the enrollment with the target's solo speech in the far-field
mixture; samples without it are left out). Each band keeps ``--per-band`` samples, picked by the sha256 of the record
id. Records are copied as is except ``id`` ("<split>:<nnnn>"), the slot refs (new version and split) and
``metadata.source_record`` (the source id); the audio index is the source's (same audio files).

    PYTHONPATH=src python scripts/ts_benchmark/sim_bands.py --roots /workspace/data/registry/roots.json
"""

import argparse
import gzip
import hashlib
import json
import shutil
from pathlib import Path

import yaml

from audio_data_contract import load_catalog
from audio_data_contract.catalog import validate_catalog
from audio_data_contract.types import DatasetSpec

REPO = Path(__file__).resolve().parents[2]
DATASET = "ts_asr_nearfar"
BANDS = {"sim-lt045-pos": (None, 0.45), "sim-045-065-pos": (0.45, 0.65), "sim-ge065-pos": (0.65, None)}
TITLES = {"sim-lt045-pos": "注册与本人声纹余弦 <0.45", "sim-045-065-pos": "注册与本人声纹余弦 0.45–0.65",
          "sim-ge065-pos": "注册与本人声纹余弦 ≥0.65"}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def count_lines(path):
    with gzip.open(path, "rt") as stream:
        return sum(1 for _ in stream)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--source", default="firstother-pair-v1-20261207")
    parser.add_argument("--version", default="firstother-simband-v1-20261207")
    parser.add_argument("--per-band", type=int, default=600)
    args = parser.parse_args()
    root = Path(json.loads(args.roots.read_text())[DATASET])
    source, out = root / "versions" / args.source, root / "versions" / args.version
    if out.exists():
        raise FileExistsError(out)
    rows = []
    for path in sorted((source / "records").glob("*.jsonl.gz")):
        with gzip.open(path, "rt") as stream:
            for line in stream:
                r = json.loads(line)
                if r["labels"]["target_present"] and r["labels"].get("target_sim") is not None:
                    rows.append(r)
    (out / "records").mkdir(parents=True)
    shutil.copy(source / "audio-index.jsonl.gz", out / "audio-index.jsonl.gz")
    artifacts = [{"name": "audio-index", "kind": "audio-index", "root_alias": DATASET,
                  "relative_path": f"versions/{args.version}/audio-index.jsonl.gz",
                  "sha256": sha256(out / "audio-index.jsonl.gz"),
                  "metadata": {"record_count": count_lines(out / "audio-index.jsonl.gz")}}]
    splits = {}
    for split, (lo, hi) in BANDS.items():
        band = [r for r in rows if (lo is None or r["labels"]["target_sim"] >= lo)
                and (hi is None or r["labels"]["target_sim"] < hi)]
        band.sort(key=lambda r: hashlib.sha256(r["id"].encode()).hexdigest())
        band = sorted(band[: args.per_band], key=lambda r: r["id"])
        path = out / "records" / f"{split}.jsonl.gz"
        with gzip.open(path, "wt") as f:
            for i, r in enumerate(band):
                r = dict(r, id=f"{split}:{i:04d}", metadata=dict(r["metadata"], source_record=r["id"]))
                r["audio_slots"] = [dict(s, ref=dict(s["ref"], version=args.version, split=split)) for s in r["audio_slots"]]
                f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
        cells = sorted({r["labels"]["scenario"].removesuffix("-pos") for r in band})
        artifacts.append({"name": f"{split}-records", "kind": "audio-records", "root_alias": DATASET,
                          "relative_path": f"versions/{args.version}/records/{split}.jsonl.gz", "sha256": sha256(path),
                          "metadata": {"record_count": len(band)}})
        splits[split] = {
            "artifacts": {"records": [f"{split}-records"], "audio_index": ["audio-index"]}, "task": "ts_asr",
            "statistics": {"records": len(band), "duration_hours": round(sum(r["labels"]["duration_s"] for r in band) / 3600, 4),
                           "duration_basis": "Mixture duration"},
            "provenance": {"description": f"{TITLES[split]}（labels.target_sim）：{args.source} 的目标在场样本（两种 pair_role）"
                                          f"中按记录编号哈希取 {len(band)} 条（该档共 {len([1 for r in rows if (lo is None or r['labels']['target_sim'] >= lo) and (hi is None or r['labels']['target_sim'] < hi)])} 条）；"
                                          f"来自 {len(cells)} 个窗口 × 注册组合"}}
        print(split, len(band), flush=True)
    declaration = {
        "schema_version": "dataset-catalog/2.0", "dataset_id": DATASET, "version": args.version, "languages": ["zh"],
        "tasks": ["ts_asr"], "artifacts": artifacts, "splits": splits,
        "provenance": {
            "summary": "目标说话人评测：按注册与本人声纹相似度分档（目标在场）",
            "status": "complete", "synthetic": "partial",
            "description": f"交付线 open-audio-llm-18 2026-12-07 要求（ts-asr-benchmark v16）：注册音和本人不太像时模型是否判成“不在”"
                           f"（TTS 克隆注册的余弦在 0.48–0.64）。取 {args.source} 的目标在场样本，按 labels.target_sim（ECAPA 注册前 5 秒"
                           f"与该人在远场混合里独自说话部分的余弦，同 firstother-v3）分三档，每档按记录编号哈希取 {args.per_band} 条；"
                           f"没有 target_sim 的样本不用。记录原样复制，只改 id、音频引用的版本与划分，metadata.source_record 为原编号；"
                           f"音频与 {args.source} 相同。脚本 scripts/ts_benchmark/sim_bands.py。",
            "sources": [f"{DATASET}@{args.source}"]},
    }
    path = REPO / "catalog" / f"{DATASET}.yaml"
    catalog_rows = list(yaml.safe_load(path.read_text()))
    validate_catalog([*load_catalog(REPO / "catalog"), DatasetSpec.from_dict(declaration)])
    path.write_text(yaml.safe_dump([*catalog_rows, declaration], allow_unicode=True, sort_keys=False, width=512),
                    encoding="utf-8")
    print("registered", args.version)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""ts_asr_nearfar firstother-pair-v2 / firstother-simband-v2 / firstother-v4: the earlier sets without repeated samples.

firstother-v3 drew some meeting windows twice under different window ids (212 of 1,518 distinct windows; each id had
its own target there). firstother-pair makes a sample for every speaker of a window, so a twice-drawn window gave
every one of its speakers twice: within a split, the same mixture audio with the same target and reference (in the
crowded AliMeeting splits about one record in five). firstother-simband copies pair records into similarity bands
and inherited the repeats, also across the control and crowded strata.

firstother-v3 itself repeats in its absent (-neg) splits: the absent enrolled person of a twice-drawn window was
sometimes drawn twice too, so the same mixture with the same absent person appears twice (41 records in the crowded
splits; the present splits have a different target each time). firstother-v4 drops those.

Within each split a record is dropped when an earlier record (in record order) has a byte-identical mixture and the
same target speaker. Kept records keep their IDs and audio (the index points at the source version's files), so
results compare record by record; ``source/<first new version>/dropped.jsonl`` lists each dropped record and the one
it repeats.

    python scripts/ts_real/firstother_dedup.py --roots /workspace/data/registry/roots.json [--versions V ...]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from collections import Counter
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("meeting_quarantine", HERE / "meeting_quarantine.py")
quarantine = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(quarantine)
REPO = quarantine.REPO
DATASET_ID = "ts_asr_nearfar"
PAIR_NOTE = ("firstother-v3 有的会议窗口被用不同窗口编号取了两次，pair 给窗口里每个说话人各出一条，于是同一划分里出现"
             "混合音频逐字节相同、目标和参考也相同的两条（simband 从 pair 复制，跨 control / crowded 也有）")
V3_NOTE = ("有的会议窗口被用不同窗口编号取了两次；在场划分里两次的目标不同，缺席划分里有时两次抽到同一个缺席注册人，"
           "于是出现混合音频逐字节相同、注册人相同的两条")
VERSIONS = {  # new version: (source version, why it repeats)
    "firstother-pair-v2-20261210": ("firstother-pair-v1-20261207", PAIR_NOTE),
    "firstother-simband-v2-20261210": ("firstother-simband-v1-20261207", PAIR_NOTE),
    "firstother-v4-20261210": ("firstother-v3-20261105", V3_NOTE),
}


def repeats(records, sha):
    """{split: [(dropped record, the record it repeats)]}; records in their order, first occurrence kept."""
    out = {}
    for split, rows in records.items():
        seen, out[split] = {}, []
        for r in rows:
            key = (sha[r["audio_slots"][1]["ref"]["cut_id"]], r["metadata"]["target_speaker"])
            if key in seen:
                out[split].append((r, seen[key]))
            else:
                seen[key] = r
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--versions", nargs="+", choices=sorted(VERSIONS),
                        default=["firstother-pair-v2-20261210", "firstother-simband-v2-20261210"])
    parser.add_argument("--no-register", action="store_true")
    args = parser.parse_args()
    data_root = Path(json.loads(args.roots.read_text())[DATASET_ID])
    quarantine.DATASET_ID = DATASET_ID
    out = data_root / "source" / args.versions[0]
    out.mkdir(parents=True, exist_ok=True)
    report, declarations, listing = {"versions": {}}, [], []
    for version in args.versions:
        source, note = VERSIONS[version]
        if (data_root / "versions" / version).exists():
            raise FileExistsError(f"refusing to replace registered version {version}")
        spec = next(s for s in yaml.safe_load((REPO / "catalog" / f"{DATASET_ID}.yaml").read_text())
                    if s["version"] == source)
        splits = tuple(sorted(spec["splits"]))
        records = {split: quarantine.read_jsonl(data_root / "versions" / source / "records" / f"{split}.jsonl.gz")
                   for split in splits}
        sha = {r["cut_id"]: r["sha256"]
               for r in quarantine.read_jsonl(data_root / "versions" / source / "audio-index.jsonl.gz")}
        dropped = repeats(records, sha)
        for split, pairs in dropped.items():
            ids = {r["id"] for r, _ in pairs}
            records[split] = [r for r in records[split] if r["id"] not in ids]
            listing += [{"version": source, "split": split, "id": r["id"], "repeats": first["id"],
                         "mixture": r["audio_slots"][1]["ref"]["cut_id"]} for r, first in pairs]
        quarantine.SPLITS = splits
        artifacts, split_decl, _ = quarantine.derive(data_root, source, version, records, set(),
                                                     "；去掉了与本划分前面记录重复的样本（同一混合音频、同一目标）")
        report["versions"][version] = {
            "dropped": {s: len(p) for s, p in dropped.items() if p},
            "records": {s: split_decl[s]["statistics"]["records"] for s in splits}}
        n = sum(len(p) for p in dropped.values())
        declarations.append((source, {
            "schema_version": "dataset-catalog/2.0", "dataset_id": DATASET_ID, "version": version, "languages": ["zh"],
            "tasks": ["ts_asr"], "artifacts": artifacts, "splits": split_decl, "provenance": {
                "summary": spec["provenance"]["summary"], "status": "complete", "synthetic": "none",
                "description": (
                    f"{DATASET_ID}@{source} 去掉划分内重复的 {n} 条样本：{note}。每个划分按记录顺序保留第一条，其余记录、ID 与音频不变"
                    f"（音频索引指向 {source} 的文件）。去掉的记录与它重复的记录见 source/{args.versions[0]}/dropped.jsonl，"
                    "统计见 report.json。只用于评测，不进训练。生成脚本 scripts/ts_real/firstother_dedup.py。"),
                "sources": [f"{DATASET_ID}@{source}"]}}))
    with open(out / "dropped.jsonl", "w", encoding="utf-8") as stream:
        stream.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in listing)
    report["dropped_total"] = dict(Counter(x["version"] for x in listing))
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=1), flush=True)
    if args.no_register:
        return
    for source, declaration in declarations:
        quarantine.register(source, declaration["version"], declaration)
        print("registered", declaration["version"], flush=True)


if __name__ == "__main__":
    main()

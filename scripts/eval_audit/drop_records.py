#!/usr/bin/env python3
"""Derive an evaluation version without listed records (plain-ASR sets: hotword_bench, asr_babble_bench).

Used after the ru / ja / ko / id / th benchmark audit (2026-12-11): records whose recording does not hold its
reference (no speech, the reader stopped early or said something else) or that repeat another record's audio are
dropped. Kept records keep their IDs, text and audio: the new version's audio index holds the source's index rows,
so it points at the source's files, and results compare record by record. Each split's statistics are recomputed
(hotword_bench: records with hotwords, gold words, list conditions, gold words with a confusable in k50, training
text overlap). The source is marked superseded_by the new version; other catalog rows stay byte for byte.

    python scripts/eval_audit/drop_records.py --roots /workspace/data/registry/roots.json \
        --dataset hotword_bench --source ja-v1-20261203 --version ja-v2-20261211 \
        --drop dropped.tsv --note "日语 CV 有的录音没念参考句……" [--no-register]
DROP.tsv: tab-separated with a header holding at least split, id, reason; an unknown split or id is an error. The
list is written to versions/<new>/dropped.jsonl ({split, id, reason} per record).
"""
from __future__ import annotations

import argparse
import copy
import csv
import gzip
import importlib.util
import json
from collections import Counter
from pathlib import Path

import yaml

from audio_data_contract import load_catalog
from audio_data_contract.catalog import validate_catalog
from audio_data_contract.types import DatasetSpec

REPO = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("ts_benchmark_build", REPO / "scripts" / "ts_benchmark" / "build.py")
synth = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(synth)


def read_jsonl(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def artifact_path(roots, artifact):
    return Path(roots[artifact["root_alias"]]) / artifact["relative_path"]


def hotword_statistics(rows, mined):
    """The hotword_bench split statistics build_es.quality_check reports, for the kept rows."""
    gold_words = with_confusable = 0
    conditions = Counter()
    for r in rows:
        lists = r["metadata"]["bias_lists"]
        conditions.update(k for k in lists)
        kinds = r["metadata"].get("distractor_kinds", {})
        in_list = {w for w in lists.get("k50", []) if kinds.get(w) == "confusable"}
        for word in r["hotwords"]:
            gold_words += 1
            with_confusable += any(c["confusable"] in in_list for c in mined.get(word, []))
    return {"records_with_hotwords": sum(1 for r in rows if r["hotwords"]), "gold_words": gold_words,
            "conditions": dict(sorted(conditions.items())),
            "gold_with_confusable": round(with_confusable / max(gold_words, 1), 3),
            "train_text_overlap": sum(1 for r in rows if r["labels"].get("train_text_overlap", "none") != "none")}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--drop", type=Path, required=True)
    parser.add_argument("--note", required=True, help="why the records are dropped (Chinese, for the catalog)")
    parser.add_argument("--no-register", action="store_true")
    args = parser.parse_args()
    roots = json.loads(args.roots.read_text())
    catalog_path = REPO / "catalog" / f"{args.dataset}.yaml"
    source = next(s for s in yaml.safe_load(catalog_path.read_text()) if s["version"] == args.source)
    arts = {a["name"]: a for a in source["artifacts"]}
    index_art = arts[source["splits"][next(iter(source["splits"]))]["artifacts"]["audio_index"][0]]
    marker = f"versions/{args.source}/"
    if marker not in index_art["relative_path"]:
        raise ValueError(f"audio index not under {marker}: {index_art['relative_path']}")
    new_dir = artifact_path(roots, index_art).parent
    new_dir = new_dir.parent / args.version
    if new_dir.exists():
        raise FileExistsError(f"refusing to replace {new_dir}")

    drop = {}
    rows = list(csv.DictReader(args.drop.open(encoding="utf-8"), delimiter="\t"))
    for row in rows:
        drop.setdefault(row["split"], {})[row["id"]] = row["reason"]
    if set(drop) - set(source["splits"]):
        raise KeyError(f"splits not in {args.source}: {sorted(set(drop) - set(source['splits']))}")
    index = {r["cut_id"]: r for r in read_jsonl(artifact_path(roots, index_art))}
    mined = {}
    if "confusables" in arts:
        mined = {r["term"]: r["candidates"] for r in read_jsonl(artifact_path(roots, arts["confusables"]))}

    declaration = copy.deepcopy(source)
    declaration["version"] = args.version
    declaration.pop("superseded_by", None)
    declaration["provenance"].pop("superseded_by", None)
    new_arts, used, dropped_total = [], set(), Counter()
    new_rel = index_art["relative_path"].replace(marker, f"versions/{args.version}/").rsplit("/", 1)[0]

    def rel(path):
        return f"{new_rel}/{path}"

    for split, spec in declaration["splits"].items():
        (records_name,) = spec["artifacts"]["records"]
        records = read_jsonl(artifact_path(roots, arts[records_name]))
        ids = {r["id"] for r in records}
        unknown = set(drop.get(split, {})) - ids
        if unknown:
            raise KeyError(f"{split}: ids not in {args.source}: {sorted(unknown)[:5]}")
        kept = [r for r in records if r["id"] not in drop.get(split, {})]
        for r in kept:
            for slot in r["audio_slots"]:
                slot["ref"]["version"] = args.version
                used.add(slot["ref"]["cut_id"])
        path = new_dir / "records" / f"{split}.jsonl.gz"
        synth.write_jsonl_gz(path, kept)
        new_arts.append({**arts[records_name], "relative_path": rel(f"records/{split}.jsonl.gz"),
                         "sha256": synth.sha256_file(path), "metadata": {"record_count": len(kept)}})
        n = len(records) - len(kept)
        dropped_total[split] = n
        stats = spec["statistics"]
        stats["records"] = len(kept)
        stats["duration_hours"] = round(sum(r["audio_slots"][0]["ref"]["duration"] for r in kept) / 3600, 4)
        if args.dataset == "hotword_bench":
            stats.update(hotword_statistics(kept, mined))
        if n:
            why = Counter(drop[split].values())
            spec["provenance"]["description"] += (f"；{args.version} 去掉 {n} 条（"
                                                  + "、".join(f"{k} {v}" for k, v in sorted(why.items())) + "）")
    index_path = new_dir / "audio-index.jsonl.gz"
    synth.write_jsonl_gz(index_path, [index[c] for c in sorted(used)])
    new_arts.insert(0, {**index_art, "relative_path": rel("audio-index.jsonl.gz"),
                        "sha256": synth.sha256_file(index_path), "metadata": {"record_count": len(used)}})
    listing = new_dir / "dropped.jsonl"
    with listing.open("w", encoding="utf-8") as stream:
        stream.writelines(json.dumps({"split": s, "id": i, "reason": r}, ensure_ascii=False) + "\n"
                          for s, d in sorted(drop.items()) for i, r in sorted(d.items()))
    new_arts.append({"name": "dropped", "kind": "jsonl-metadata", "root_alias": index_art["root_alias"],
                     "relative_path": rel("dropped.jsonl"), "sha256": synth.sha256_file(listing),
                     "metadata": {"record_count": sum(dropped_total.values())}})
    replaced = {index_art["name"]} | {s["artifacts"]["records"][0] for s in declaration["splits"].values()}
    declaration["artifacts"] = new_arts[:1] + [a for a in source["artifacts"] if a["name"] not in replaced] + new_arts[1:]
    total = sum(dropped_total.values())
    declaration["provenance"]["description"] = (
        f"{args.dataset}@{args.source} 去掉 {total} 条有问题的记录：{args.note}。其余记录、ID、文本与音频不变"
        f"（音频索引指向 {args.source} 的文件），可与 {args.source} 逐条对照；去掉的记录与原因见 dropped.jsonl。"
        f"各划分统计按保留的记录重算。生成脚本 scripts/eval_audit/drop_records.py。原说明：" + source["provenance"]["description"])
    declaration["provenance"]["sources"] = [f"{args.dataset}@{args.source}"]
    print(json.dumps({"version": args.version, "dropped": {k: v for k, v in dropped_total.items() if v},
                      "records": {s: d["statistics"]["records"] for s, d in declaration["splits"].items()}},
                     ensure_ascii=False))
    if args.no_register:
        return
    text = catalog_path.read_text()
    head, tail = text.split(f"  version: {args.source}\n", 1)
    tail = tail.replace("\n  provenance:\n", f"\n  provenance:\n    superseded_by: {args.dataset}@{args.version}\n", 1)
    new_text = head + f"  version: {args.source}\n" + tail + yaml.safe_dump(
        [declaration], allow_unicode=True, sort_keys=False, width=512)
    specs = [s for s in load_catalog(REPO / "catalog") if not (s.dataset_id == args.dataset and s.version == args.source)]
    validate_catalog([*specs, *(DatasetSpec.from_dict(d) for d in yaml.safe_load(new_text)
                                if d["version"] in (args.source, args.version))])
    catalog_path.write_text(new_text, encoding="utf-8")
    print("registered", f"{args.dataset}@{args.version}")


if __name__ == "__main__":
    main()

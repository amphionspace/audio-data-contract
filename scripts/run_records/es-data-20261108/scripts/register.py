#!/usr/bin/env python3
"""Formal catalog entries of common_voice_es / mls_es @ es-train-v1-20261108 from finalize.json, written over the two
placeholders in audio-data-contract catalog/es_train_v1.yaml (the ts_scene_pool placeholder is kept as it is).

    python register.py CATALOG_YAML
"""

import hashlib
import json
import os
import sys

import yaml

R = "/workspace/workspace/mingdong/data/amphiondata/es-data-20261108"
D = "/workspace/data"
V = "es-train-v1-20261108"


def artifact(name, kind, relative_path, **metadata):
    path = f"{D}/{relative_path}"
    with open(path, "rb") as stream:
        sha = hashlib.sha256(stream.read()).hexdigest()
    out = {"name": name, "kind": kind, "root_alias": "aidc_data", "relative_path": relative_path,
           "expected_bytes": os.path.getsize(path), "sha256": sha}
    if metadata:
        out["metadata"] = metadata
    return out


def entry(dataset, recordings, report, extra_artifacts, description, recipe):
    counts = report["counts"]
    sup = artifact("train_supervisions", "lhotse-supervisions", f"datasets/{dataset}/versions/{V}/{os.path.basename(report['file'])}",
                   record_count=report["records"], pass_count=report["records"],
                   rows_with_hotwords=counts["rows with hotwords"], punctuated=True)
    assert sup["sha256"] == report["sha256"], dataset
    arts = [artifact("train_recordings", "lhotse-recordings", f"datasets/{dataset}/versions/legacy/manifests/{recordings}",
                     shared_with=f"{dataset}@legacy"),
            sup, *extra_artifacts,
            {"name": "preparation_state", "kind": "dataset-state", "root_alias": "aidc_data",
             "relative_path": f"datasets/{dataset}/versions/{V}/state.json"}]
    roles = {"recordings": ["train_recordings"], "supervisions": ["train_supervisions"],
             "preparation_state": ["preparation_state"]}
    for a in extra_artifacts:
        roles[a["name"].removeprefix("train_")] = [a["name"]]
    dropped = {k.removeprefix("dropped: "): v for k, v in counts.items() if k.startswith("dropped: ")}
    return {
        "schema_version": "dataset-catalog/2.0", "dataset_id": dataset, "version": V, "languages": ["es"],
        "tasks": ["asr"], "aliases": [], "derived_from": f"{dataset}@legacy", "artifacts": arts,
        "splits": {"train": {"artifacts": roles, "statistics": {
            "records": report["records"], "duration_hours": report["hours"],
            "duration_basis": "sum of supervision durations of the kept rows",
            "source_records": counts["source rows"], "dropped_records": dropped,
            "rows_with_hotwords": counts["rows with hotwords"]}}},
        "recipe_parameters": recipe,
        "provenance": {"preparation_status": "prepared", "owner": "mingdong", "description": description,
                       "source": f"{dataset}@legacy", "run_dir": R,
                       "scripts": [f"{R}/scripts/clean.sh", f"{R}/scripts/punc_hotwords.sh", f"{R}/scripts/finalize.py"]},
    }


def main():
    catalog = sys.argv[1]
    report = json.load(open(f"{R}/finalize.json"))
    cv, mls = report["common_voice_es"], report["mls_es"]
    common = {"filter_rules": "consensus-v7", "rewrite_rules": "wenetspeech-faithful-v5 (no row rewritten)",
              "engines": ["Qwen3-ASR-1.7B", "whisper-large-v3"], "clean_pass_only": True,
              "hotwords": "Qwen3.8-27B, amphiondata extract_hotword prompt, 12 rows per request, no review; kept only when "
                          "the word occurs in the text as a whole word (case-insensitive); custom.hotwords"}
    entries = [
        entry("common_voice_es", "cv-es_recordings_train.jsonl.gz", cv, [],
              f"Common Voice 西班牙语 train 的训练版本：Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（默认规则 consensus-v7），"
              f"保留 {cv['records']:,} 句 / {cv['hours']} h（源 {cv['counts']['source rows']:,} 句）；文本用原文的词和标点（书面句子），"
              f"只规整了 {cv['counts']['cv text tidied']:,} 句的标点前后空格、首字母大写和缺失的句末句号；custom.hotwords 是 Qwen3.8-27B 标的热词。只含清洗通过的行，录音清单沿用 legacy。也是西语 TS 场景池的句子来源。"
              f"试跑、被拒样本和误杀率见 run_dir README。",
              {**common, "text": "original Common Voice sentence; spacing around marks, first letter and final mark tidied (finalize.py tidy_cv)"}),
        entry("mls_es", "mls-spanish_recordings_train.jsonl.gz", mls,
              [artifact("train_punc_all", "lhotse-supervisions",
                        f"datasets/mls_es/versions/{V}/mls-spanish_supervisions_train_punc_written.jsonl.gz",
                        record_count=220701, note="es-v1 punctuated text of every legacy train row, before cleaning")],
              f"MLS 西班牙语 train（有声书）的训练版本：双引擎清洗（consensus-v7），另丢弃两个引擎彼此一致却都与原标注不符的行"
              f"（label_mismatch_consensus）和含 Google Books 页脚的行（label_footer），保留 {mls['records']:,} 句 / {mls['hours']} h"
              f"（源 {mls['counts']['source rows']:,} 句）。原标注全小写无标点，文本换成 Qwen3.8-27B 按 es-v1 规范加的书面化标点和大小写"
              f"（只插标点、改大小写、补重音；改了词的退回原标注加句号，约 15%）；custom.hotwords 是热词。只含清洗通过的行，录音清单沿用 legacy。"
              f"规则、抽样核对和误杀率见 run_dir README。",
              {**common, "extra_filters": "label_mismatch_consensus: both engines >= 20 WER from the label and <= 10 WER "
                                          "from each other (lowercase, no accents or marks); label_footer: Google Books footer",
               "text": "written-punctuation es-v1 (amphiondata written_punctuation_es, Qwen3.8-27B teacher)"}),
    ]
    with open(catalog) as stream:
        head = stream.readline()
        old = yaml.safe_load(stream)
    rest = [e for e in old if e["dataset_id"] == "ts_scene_pool"]
    with open(catalog, "w") as stream:
        stream.write("# 西班牙语训练数据：CV es / MLS es 正式版本（清洗 + 书面化标点 + 热词）；TS 场景池仍是占位。\n")
        dumper = type("NoAlias", (yaml.SafeDumper,), {"ignore_aliases": lambda self, data: True})
        yaml.dump(entries + rest, stream, Dumper=dumper, allow_unicode=True, sort_keys=False, width=120)


if __name__ == "__main__":
    main()

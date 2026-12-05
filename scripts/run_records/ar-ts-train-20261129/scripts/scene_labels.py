#!/usr/bin/env python3
"""Per-utterance hotword labels of the Arabic scene pools' sources for add_scene_hotwords.py: {id: "<dataset>:<id>", hotwords}.

The labels are the custom.hotwords of common_voice_ar@ar-train-v1-20261128 and emilia2@ar-train-v1-20261128 (Qwen3.8-27B,
the setting of the Portuguese scene_labels_cv.jsonl); rows without a hotword get an empty list. Only the Emilia2 rows the
scene pools can name (the kept utterances of ar_voice_identities.py) are written.

    python scene_labels.py IDENTITIES_JSON OUT.jsonl
"""
import gzip
import json
import sys

D = "/workspace/data/datasets"
SOURCES = {"common_voice_ar": f"{D}/common_voice_ar/versions/ar-train-v1-20261128/cv-ar_supervisions_train.jsonl.gz",
           "emilia2": f"{D}/emilia2/versions/ar-train-v1-20261128/emilia2-ar_supervisions_train.jsonl.gz"}
identities = json.load(open(sys.argv[1]))
kept = {i for ids in identities["utterances"].values() for i in ids}
with open(sys.argv[2], "w", encoding="utf-8") as out:
    for dataset, path in SOURCES.items():
        with gzip.open(path, "rt", encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line)
                if dataset == "emilia2" and row["id"] not in kept:
                    continue
                out.write(json.dumps({"id": f"{dataset}:{row['id']}", "hotwords": (row.get("custom") or {}).get("hotwords") or []},
                                     ensure_ascii=False) + "\n")

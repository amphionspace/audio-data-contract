"""Load every record of the zh (v18) and en (v1) TS-ASR benchmarks into one table.

Usage: python inventory.py OUT_DIR
Writes records.jsonl.gz (one row per eval entry x record) and splits.tsv (one row per eval entry).
"""
import collections
import gzip
import json
import sys
from pathlib import Path

import csv
import yaml

ROOT = Path("/workspace/data/datasets")
RUN = Path(__file__).resolve().parent.parent
SETS = {"zh": RUN / "inventory/ts-asr-benchmark-v18.yaml", "en": RUN / "inventory/ts-asr-benchmark-en-v1.yaml"}
LABEL_KEYS = ["kind", "group", "scenario", "corpus", "target_present", "n_interferers", "speakers_in_window",
              "reverb", "rir_target", "rir_interferer", "rir_shared", "rir_pool", "enroll_rir_pool", "noise",
              "snr_db", "noise_floor_kind", "noise_floor_dbfs", "mix_effect", "mix_gain_db", "enroll_condition",
              "mix_domain", "enroll_domain", "bucket", "duration_s", "target_overlap_ratio", "annotation",
              "recording", "source_scene", "window_id", "absent_source", "hard"]

_sha = {}


def sha_index(ds, ver):
    key = (ds, ver)
    if key not in _sha:
        idx = {}
        with gzip.open(ROOT / ds / "versions" / ver / "audio-index.jsonl.gz", "rt") as f:
            for line in f:
                r = json.loads(line)
                idx[r["cut_id"]] = r["sha256"]
        _sha[key] = idx
    return _sha[key]


def main(out):
    out = Path(out)
    rows, splits = [], []
    for lang_set, path in SETS.items():
        y = yaml.safe_load(open(path))
        member = collections.defaultdict(list)
        for g in y.get("groups", []):
            for lab in g["labels"]:
                member[lab].append(f"{g.get('section', '')}/{g['name']}")
        for e in y["evaluation"]:
            ds, ver, split, label = e["dataset_id"], e["version"], e["split"], e["label"]
            f = ROOT / ds / "versions" / ver / "records" / f"{split}.jsonl.gz"
            n = 0
            with gzip.open(f, "rt") as fh:
                for line in fh:
                    r = json.loads(line)
                    slots = {s["name"]: s["ref"] for s in r.get("audio_slots", [])}
                    mix = slots.get("mixture")
                    enr = slots.get("enrollment")
                    lab = r.get("labels", {})
                    md = r.get("metadata", {})
                    row = {"set": lang_set, "label": label, "dataset": ds, "version": ver, "split": split,
                           "id": r["id"], "language": r.get("language"), "target": r.get("target", ""),
                           "mix_sha": sha_index(mix["dataset_id"], mix["version"]).get(mix["cut_id"]) if mix else None,
                           "enroll_sha": sha_index(enr["dataset_id"], enr["version"]).get(enr["cut_id"]) if enr else None,
                           "mix_dur": mix["duration"] if mix else None,
                           "target_speaker": md.get("target_speaker"),
                           "n_window_speakers": len({u.get("speaker") for u in md.get("window_utts", [])}) or None,
                           "interferer_speakers": ",".join(i.get("speaker", "") for i in md.get("interferers", [])) or None}
                    for k in LABEL_KEYS:
                        v = lab.get(k)
                        row["l_" + k] = None if v is None else str(v)
                    rows.append(row)
                    n += 1
            splits.append({"set": lang_set, "label": label, "dataset": ds, "version": ver, "split": split, "n": n,
                           "display": e.get("display", ""), "groups": " | ".join(member.get(label, [])),
                           "description": e.get("description", "")})
            print(lang_set, label, n, file=sys.stderr)
    with gzip.open(out / "records.jsonl.gz", "wt") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    with open(out / "splits.tsv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(splits[0]), delimiter="\t")
        w.writeheader()
        w.writerows(splits)
    print(len(rows), "records", len(splits), "entries")


if __name__ == "__main__":
    main(sys.argv[1])

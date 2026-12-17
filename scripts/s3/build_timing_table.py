#!/usr/bin/env python3
"""Timing table v1: human reply gaps and within-turn pauses per language, as 101-point quantile tables.

- reply_gap: turn_take gaps (the other talker starts after the user's segment ends; negative = overlap);
- pause: pause_hold gaps (the user stops and resumes with no reply in between).

Chinese comes from SmoothConv expert labels (train split of build_decision_points.py); English from automatic
decision points (build_auto_decision_points.py) of Seamless Interaction train sessions only, with the held-out test
sessions removed: otoSpeech was recorded apart and its cross-talker gaps carry about 0.8 s of transmission delay.
Sampling is inverse-CDF on the table: value = interp(u * 100, range(101), table), u ~ U(0, 1).

    python -I build_timing_table.py --zh-events events_train.jsonl.gz --en-events auto_en_v1.jsonl.gz \
        --exclude-sessions train-excluded-sessions.txt --output timing-v1.json
"""

import argparse
import gzip
import json
from pathlib import Path

import numpy as np

KINDS = {"turn_take": "reply_gap", "pause_hold": "pause"}


def collect(path, keep):
    out = {v: [] for v in KINDS.values()}
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            if not keep(row):
                continue
            for e in row["events"]:
                if e["type"] in KINDS:
                    out[KINDS[e["type"]]].append(e["gap"])
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--zh-events", type=Path, required=True)
    parser.add_argument("--en-events", type=Path, required=True)
    parser.add_argument("--exclude-sessions", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    excluded = set(args.exclude_sessions.read_text().split())
    sources = {
        "zh": (collect(args.zh_events, lambda r: True), "smoothconv expert labels, train split"),
        "en": (collect(args.en_events, lambda r: r["dataset_id"] == "seamless_interaction"
                       and r["session"] not in excluded),
               "seamless_interaction train, automatic decision points, held-out test sessions removed"),
    }
    table = {"schema": "duplex-timing-table/v1", "quantiles": "0..100", "unit": "s", "languages": {}}
    for lang, (values, source) in sources.items():
        entry = {"source": source}
        for name, v in values.items():
            v = np.asarray(v)
            entry[name] = {"n": int(len(v)), "median": round(float(np.median(v)), 3),
                           "table": [round(float(x), 3) for x in np.percentile(v, np.arange(101))]}
        table["languages"][lang] = entry
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(table, indent=1) + "\n")
    for lang, entry in table["languages"].items():
        print(lang, {k: (entry[k]["n"], entry[k]["median"]) for k in KINDS.values()})


def sample(table, lang, name, rng, low=None, high=None):
    """One draw from the table (English for languages without their own table), clipped to [low, high]."""
    t = table["languages"].get(lang, table["languages"]["en"])[name]["table"]
    value = float(np.interp(rng.random() * 100, np.arange(101), t))
    return float(np.clip(value, low if low is not None else -np.inf, high if high is not None else np.inf))


if __name__ == "__main__":
    main()

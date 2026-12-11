#!/usr/bin/env python3
"""Pick the utterances of each source manifest that go to screening (scheme section 6).

A source needs only a few hundred clean utterances (150 base samples per class, sources balanced), so large corpora
are capped: per speaker all enrollment candidates (>= 5.5 s, up to 4) plus random others, at most --cap per source.
Also writes a 100-utterance calibration subset per source (section 6: trial run on 100 per source first).

    python select_screen.py --manifests ../sources/manifests --out ../screen
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import random
from collections import defaultdict
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifests", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cap", type=int, default=3000)
    ap.add_argument("--calib", type=int, default=100)
    ap.add_argument("--seed", default="20261211")
    args = ap.parse_args()
    out = Path(args.out)
    (out / "inputs").mkdir(parents=True, exist_ok=True)
    (out / "calib").mkdir(parents=True, exist_ok=True)
    summary = {}
    for path in sorted(Path(args.manifests).glob("*.jsonl.gz")):
        name = path.name[:-len(".jsonl.gz")]
        rng = random.Random(f"{args.seed}:{name}")
        rows = [json.loads(line) for line in gzip.open(path, "rt", encoding="utf-8") if line.strip()]
        by = defaultdict(list)
        for r in rows:
            by[r["speaker"]].append(r)
        per = max(8, math.ceil(args.cap / len(by)))
        picked = []
        for speaker in sorted(by):
            us = by[speaker][:]
            rng.shuffle(us)
            long_ = [u for u in us if u["duration"] >= 5.5][:4]
            rest = [u for u in us if u not in long_]
            picked += long_ + rest[:max(0, per - len(long_))]
        if len(picked) > args.cap:
            keep_long = [u for u in picked if u["duration"] >= 5.5]
            others = [u for u in picked if u["duration"] < 5.5]
            rng.shuffle(others)
            picked = keep_long + others[:max(0, args.cap - len(keep_long))]
        items = [{"id": u["id"], "path": u["path"], "lang": u["lang"], "text": u["text"], "start": u.get("start"),
                  "end": u.get("end"), "speaker": u["speaker"], "corpus": u["corpus"], "tier": u["tier"]}
                 for u in picked]
        with open(out / "inputs" / f"{name}.jsonl", "w", encoding="utf-8") as f:
            for it in items:
                f.write(json.dumps(it, ensure_ascii=False) + "\n")
        calib = rng.sample(items, min(args.calib, len(items)))
        with open(out / "calib" / f"{name}.jsonl", "w", encoding="utf-8") as f:
            for it in calib:
                f.write(json.dumps(it, ensure_ascii=False) + "\n")
        summary[name] = {"manifest": len(rows), "speakers": len(by), "picked": len(items),
                         "picked_ge_5_5s": sum(1 for u in picked if u["duration"] >= 5.5), "tier": rows[0]["tier"]}
    (out / "select-summary.json").write_text(json.dumps(summary, indent=1))
    for k, v in summary.items():
        print(k, v)


if __name__ == "__main__":
    main()

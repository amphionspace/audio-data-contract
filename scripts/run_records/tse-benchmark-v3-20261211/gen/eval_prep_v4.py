#!/usr/bin/env python3
"""Baseline re-run for v4 on the changed items only.

Unchanged in v4: synthetic clean condition (byte-identical to v3.1), real original condition (same files). For those
the system outputs are symlinked from the v3.1 / v3 output dirs and their per-item scores are copied into the v4 run
dirs (evaluate_tse.py skips ids already in per_item.jsonl). Writes eval/sys/lists/<set>-v4.tsv for the inference
scripts. Refuses to reuse a score if the item's audio differs from the one it was scored on.

    python eval_prep_v4.py
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

V = Path(__file__).resolve().parents[1]
SYSTEMS = ("ltr560", "wesep")
SETS = {  # v4 set -> (previous set dir, previous eval name, unchanged condition)
    "syn-zh": ("syn-zh-r2", "syn-zh-r2", "clean"),
    "syn-en": ("syn-en-r2", "syn-en-r2", "clean"),
    "real-zh": ("real-zh", "real-zh", "original"),
    "real-en": ("real-en", "real-en", "original"),
}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    for name, (old_dir, old_eval, keep) in SETS.items():
        new_dir = V / "release" / f"{name}-v4"
        rows = [json.loads(x) for x in open(new_dir / "manifest.jsonl")]
        old_rows = {r["id"]: r for r in map(json.loads, open(V / "release" / old_dir / "manifest.jsonl"))}
        kept = set()
        for r in rows:
            if r["condition"] != keep:
                continue
            o = old_rows[r["id"]]
            for k in ("mixture", "enrollment", "reference"):
                if r.get(k):
                    assert sha(new_dir / r[k]) == sha(V / "release" / old_dir / o[k]), (r["id"], k)
            kept.add(r["id"])
        with open(V / "eval/sys/lists" / f"{name}-v4.tsv", "w") as f:
            for r in rows:
                f.write(f"{r['id']}\t{new_dir / r['mixture']}\t{new_dir / r['enrollment']}\n")
        for s in SYSTEMS:
            d = V / "eval/sys" / s / f"{name}-v4"
            d.mkdir(parents=True, exist_ok=True)
            for i in kept:
                dst = d / f"{i}.wav"
                if not dst.is_symlink():
                    dst.symlink_to(os.path.realpath(V / "eval/sys" / s / old_eval / f"{i}.wav"))
        for s in ("mixture",) + SYSTEMS:
            run = V / "eval/runs" / f"{name}-v4-{s}"
            run.mkdir(parents=True, exist_ok=True)
            per = run / "per_item.jsonl"
            assert not per.exists(), per
            old = [x for x in open(V / "eval/runs" / f"{old_eval}-{s}" / "per_item.jsonl") if json.loads(x)["id"] in kept]
            assert len(old) == len(kept), (name, s, len(old), len(kept))
            per.write_text("".join(old))
        print(json.dumps({"set": name, "rows": len(rows), "reused": len(kept), "to_run": len(rows) - len(kept)}))


if __name__ == "__main__":
    main()

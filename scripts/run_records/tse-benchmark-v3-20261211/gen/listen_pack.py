#!/usr/bin/env python3
"""Listening pack for the scheme's QC requirement (section 9: 20 samples per cell listened by a person).

Per cell 20 records; the 4 condition cells of a synthetic class get disjoint base samples (80 per class), the 2 real
cells disjoint windows. Writes listen/<lang>/index.html (players: mixture, enrollment, reference) with links to the
audio in place, and listen/<lang>/records.csv for the listener's marks.

    python listen_pack.py --sets syn-zh real-zh --lang zh
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import os
import random
from collections import defaultdict
from pathlib import Path

V = Path(__file__).resolve().parents[1]
PER_CELL = 20
QUESTIONS = ["target_clear (Y/N)", "enroll_same_speaker (Y/N)", "reference_clean (Y/N/NA)", "artifact (Y/N)", "note"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--lang", required=True)
    ap.add_argument("--seed", default="20261211")
    args = ap.parse_args()
    out = V / "listen" / args.lang
    out.mkdir(parents=True, exist_ok=True)
    picked = []
    for s in args.sets:
        root = V / "release" / s
        recs = [json.loads(line) for line in open(root / "manifest.jsonl")]
        rng = random.Random(f"{args.seed}:{s}")
        by_group = defaultdict(lambda: defaultdict(list))  # group (class) -> condition -> records
        for r in recs:
            by_group[r["class"]][r["condition"]].append(r)
        for cls, conds in sorted(by_group.items()):
            key = "base_id" if "base_id" in next(iter(conds.values()))[0] else "window_id"
            bases = sorted({r[key] for rs in conds.values() for r in rs})
            rng.shuffle(bases)
            for ci, (cond, rs) in enumerate(sorted(conds.items())):
                mine = set(bases[ci * PER_CELL:(ci + 1) * PER_CELL])
                chosen = [r for r in rs if r[key] in mine]
                for r in chosen:
                    picked.append((s, root, r))
    rows = []
    parts = [f"<html><head><meta charset='utf-8'><title>TSE v3 listening {args.lang}</title></head><body>",
             f"<h2>TSE benchmark v3 人工抽听（{args.lang}，每格 {PER_CELL} 条）</h2>",
             "<p>每条听：目标（注册段那个人）在混合音里是否清楚可辨；注册段是否同一个人；参考是否干净（真实场景无参考）；有无异常（爆音、截断、静音）。结果填 records.csv。</p>"]
    for s, root, r in picked:
        cell = f"{r['lang']}/{r['class']}/{r['condition']}"
        rel = lambda p: os.path.relpath(root / p, out) if p else None
        rows.append({"id": r["id"], "set": s, "cell": cell, "text": r["text"], **{q: "" for q in QUESTIONS}})
        players = "".join(f"<td>{name}<br><audio controls preload='none' src='{html.escape(rel(p))}'></audio></td>"
                          for name, p in (("mixture", r["mixture"]), ("enrollment", r["enrollment"]),
                                          ("reference", r.get("reference"))) if p)
        info = f"overlap {r.get('overlap_ratio')} · SNR {r.get('snr_db')} · enroll SNR {r.get('enroll_snr_db')}"
        parts.append(f"<hr><b>{html.escape(r['id'])}</b> <i>{cell}</i><br>{html.escape(r['text'])}<br><small>{info}</small>"
                     f"<table><tr>{players}</tr></table>")
    parts.append("</body></html>")
    (out / "index.html").write_text("\n".join(parts), encoding="utf-8")
    with open(out / "records.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    cells = defaultdict(int)
    for row in rows:
        cells[row["cell"]] += 1
    print(len(rows), "records;", dict(cells))


if __name__ == "__main__":
    main()

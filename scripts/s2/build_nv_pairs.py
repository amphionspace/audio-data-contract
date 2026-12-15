#!/usr/bin/env python3
"""Laughter / cough / sigh positives of SmoothConv, each paired with a same-talker negative, for S2 (gate G5).

Input is smoothconv@s2-labels-20261216 (human labels). A positive is a segment whose labels.events holds laugh, cough
or sigh. Its negative is a segment of the same session and the same talker (same channel, same recording conditions)
with no vocal event at all, the one closest in duration; each negative is used once, and positives are matched
longest first so the scarce long negatives go to the positives that need them. Positives without a negative are
dropped and counted in report.json. Splits follow the input (train / holdout by session).

labels.nv holds the three flags; labels.nv_in_speech is true when the segment also has a transcript (laughing while
talking), false for a bare vocal event. labels.pair_id ties a positive to its negative; labels.role says which.

    python -I build_nv_pairs.py --labels-dir <smoothconv>/versions/s2-labels-20261216 \
        --version s2-nv-pairs-20261216 --output-dir <smoothconv>/versions/s2-nv-pairs-20261216
"""

import argparse
import collections
import gzip
import io
import json
import shutil
from pathlib import Path

NV = ("laugh", "cough", "sigh")


def read(path):
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh]


def write_jsonl_gz(path, rows):
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0) as gz:
        for row in rows:
            gz.write((json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n").encode())
    path.write_bytes(buf.getvalue())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--labels-dir", type=Path, required=True)
    ap.add_argument("--version", required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    args = ap.parse_args()

    out = args.output_dir
    out.mkdir(parents=True, exist_ok=True)
    report = {"version": args.version, "splits": {}}
    for split in ("train", "holdout"):
        recs = read(args.labels_dir / f"records_{split}.jsonl.gz")
        dur = lambda r: r["audio_slots"][0]["ref"]["duration"]
        pos = [r for r in recs if set(r["labels"]["events"]) & set(NV)]
        neg = collections.defaultdict(list)
        for r in recs:
            if not r["labels"]["events"]:
                neg[r["labels"]["speaker"]].append(r)
        used, pairs, unmatched = set(), [], collections.Counter()
        for p in sorted(pos, key=lambda r: (-dur(r), r["id"])):
            pool = [n for n in neg[p["labels"]["speaker"]] if n["id"] not in used]
            if not pool:
                unmatched[",".join(sorted(set(p["labels"]["events"]) & set(NV)))] += 1
                continue
            n = min(pool, key=lambda r: (abs(dur(r) - dur(p)), r["id"]))
            used.add(n["id"])
            pairs.append((p, n))
        rows = []
        for i, (p, n) in enumerate(sorted(pairs, key=lambda pn: pn[0]["id"])):
            pair_id = f"smoothconv-nv:{split}:{i:05d}"
            for role, r in (("positive", p), ("negative", n)):
                flags = {k: k in r["labels"]["events"] for k in NV}
                slots = [dict(s, ref=dict(s["ref"], version=args.version, split=split)) for s in r["audio_slots"]]
                rows.append(dict(r, audio_slots=slots,
                                 labels=dict(r["labels"], nv=flags, role=role, pair_id=pair_id,
                                             nv_in_speech=bool(r["metadata"]["transcript"]) if role == "positive" else None)))
        write_jsonl_gz(out / f"records_{split}.jsonl.gz", rows)
        positives = [p for p, _ in pairs]
        report["splits"][split] = {
            "pairs": len(pairs), "records": len(rows),
            "hours": round(sum(dur(r) for r in rows) / 3600, 3),
            "positives_by_event": {k: sum(k in p["labels"]["events"] for p in positives) for k in NV},
            "positives_in_speech": sum(bool(p["metadata"]["transcript"]) for p in positives),
            "unmatched_positives": dict(unmatched),
            "mean_duration_gap_s": round(sum(abs(dur(p) - dur(n)) for p, n in pairs) / max(1, len(pairs)), 3),
        }
    shutil.copyfile(args.labels_dir / "audio_index.jsonl.gz", out / "audio_index.jsonl.gz")
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

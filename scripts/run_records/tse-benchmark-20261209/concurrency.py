"""Per record: speech activity of each talker from record metadata, max simultaneous talkers, overlap seconds.

Synthetic records list target_utts / interferers[].utts with start+duration; real records list window_utts with
speaker+start+duration. Background babble / far-field crowd noise is a noise kind, not a talker, so it is not counted.
Usage: python concurrency.py OUT_JSONL_GZ   (reads inventory/records.jsonl.gz for the record list)
"""
import gzip
import json
import sys
from pathlib import Path

ROOT = Path("/workspace/data/datasets")
RUN = Path(__file__).resolve().parent.parent


def talkers(r):
    md = r.get("metadata", {})
    segs = []
    if "window_utts" in md:
        for u in md["window_utts"]:
            segs.append((u["speaker"], u["start"], u["start"] + u["duration"]))
    else:
        tgt = md.get("target_speaker") or "target"
        for u in md.get("target_utts", []) or []:
            segs.append((tgt, u["start"], u["start"] + u["duration"]))
        for i, it in enumerate(md.get("interferers", []) or []):
            for u in it.get("utts", []):
                segs.append((it.get("speaker") or f"int{i}", u["start"], u["start"] + u["duration"]))
    return segs


def stats(segs, target, total):
    ev = sorted({t for _, a, b in segs for t in (a, b)} | {0.0})
    maxc, ov, ov3, tgt_s = 0, 0.0, 0.0, 0.0
    for a, b in zip(ev, ev[1:]):
        mid = (a + b) / 2
        if total and mid > total:
            break
        active = {s for s, x, y in segs if x <= mid < y}
        n = len(active)
        maxc = max(maxc, n)
        if n >= 2:
            ov += b - a
        if n >= 3:
            ov3 += b - a
        if target in active:
            tgt_s += b - a
    return maxc, round(ov, 3), round(ov3, 3), round(tgt_s, 3)


def main(out):
    want = {}
    with gzip.open(RUN / "inventory/records.jsonl.gz", "rt") as f:
        for line in f:
            r = json.loads(line)
            want.setdefault((r["dataset"], r["version"], r["split"]), set()).add(r["id"])
    with gzip.open(out, "wt") as fo:
        for (ds, ver, split), ids in sorted(want.items()):
            with gzip.open(ROOT / ds / "versions" / ver / "records" / f"{split}.jsonl.gz", "rt") as f:
                for line in f:
                    r = json.loads(line)
                    if r["id"] not in ids:
                        continue
                    md = r.get("metadata", {})
                    segs = talkers(r)
                    tgt = md.get("target_speaker") or "target"
                    total = r.get("labels", {}).get("duration_s")
                    maxc, ov, ov3, tgt_s = stats(segs, tgt, total)
                    has_segs = bool(segs) or "window_utts" in md or "target_utts" in md or "interferers" in md
                    fo.write(json.dumps({"dataset": ds, "version": ver, "split": split, "id": r["id"],
                                         "has_segments": has_segs, "n_talkers": len({s for s, _, _ in segs}),
                                         "max_concurrent": maxc, "overlap_s": ov, "overlap3_s": ov3,
                                         "target_s": tgt_s, "target_in_segs": any(s == tgt for s, _, _ in segs)}) + "\n")
            print(ds, ver, split, file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1])

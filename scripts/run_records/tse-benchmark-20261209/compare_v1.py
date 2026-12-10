"""Which audio of a tse_benchmark build is byte-identical to another version: sha256 per cut (split-index-suffix).

    python compare_v1.py ROOT_A VERSION_A ROOT_B VERSION_B
Counts same / different per suffix (mix, enroll, target_reverb, target_direct) over the cuts both versions hold,
and checks the two versions have the same records (ids, target text, labels apart from enroll_seconds).
"""
import gzip
import json
import sys
from collections import Counter
from pathlib import Path


def index(root, version):
    rows = gzip.open(Path(root) / "versions" / version / "audio-index.jsonl.gz", "rt")
    return {json.loads(line)["cut_id"]: json.loads(line)["sha256"] for line in rows}


def records(root, version):
    out = {}
    for f in (Path(root) / "versions" / version / "records").glob("*.jsonl.gz"):
        for line in gzip.open(f, "rt"):
            r = json.loads(line)
            labels = {k: v for k, v in r["labels"].items() if k != "enroll_seconds"}
            out[r["id"]] = (r["target"], json.dumps(labels, sort_keys=True))
    return out


def main(root_a, version_a, root_b, version_b):
    a, b = index(root_a, version_a), index(root_b, version_b)
    counts = Counter()
    for cut in sorted(a.keys() & b.keys()):
        counts[(cut.rsplit("-", 1)[1], "same" if a[cut] == b[cut] else "diff")] += 1
    print(f"{version_a} vs {version_b}: {len(a.keys() & b.keys())} shared cuts, only-in-A {len(a.keys() - b.keys())}")
    for key in sorted(counts):
        print(" ", *key, counts[key])
    ra, rb = records(root_a, version_a), records(root_b, version_b)
    shared = ra.keys() & rb.keys()
    print("  records shared", len(shared), "only-in-A", len(ra.keys() - rb.keys()),
          "differ (target/labels)", sum(ra[i] != rb[i] for i in shared))


if __name__ == "__main__":
    main(*sys.argv[1:5])

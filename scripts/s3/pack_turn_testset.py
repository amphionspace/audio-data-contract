#!/usr/bin/env python3
"""Pack turn-taking test case directories (built by build_turn_testset.py) into one manifest.jsonl.

Each case keeps its fields; "wav" becomes an absolute path and gains "wav_sha256". The manifest's own SHA-256 is
written next to it as manifest.jsonl.sha256 (sha256sum format) and printed.

    python -I pack_turn_testset.py --cases <dir>/zh [<dir>/en ...] --output <briefs>/turn-taking-v1/manifest.jsonl
"""

import argparse
import collections
import hashlib
import json
from pathlib import Path


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cases", type=Path, nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows, counts = [], collections.Counter()
    for case_dir in args.cases:
        for line in (case_dir / "cases.jsonl").read_text(encoding="utf-8").splitlines():
            case = json.loads(line)
            wav = (case_dir / case["wav"]).resolve()
            case["wav"] = str(wav)
            case["wav_sha256"] = sha256(wav)
            rows.append(case)
            counts[f"{case['language']}/{case['kind']}"] += 1
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate case ids")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    digest = sha256(args.output)
    args.output.with_name(args.output.name + ".sha256").write_text(f"{digest}  {args.output.name}\n")
    print(json.dumps({"cases": len(rows), "by_kind": dict(sorted(counts.items())), "sha256": digest}, indent=1))


if __name__ == "__main__":
    main()

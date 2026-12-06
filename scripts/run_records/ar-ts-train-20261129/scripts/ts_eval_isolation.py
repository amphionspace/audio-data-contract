#!/usr/bin/env python3
"""Arabic TS training records whose target text is a test sentence, under the same rule as the Arabic training versions
(ar-train-20261128/scripts/eval_isolation.py: open-audio-llm PR #175 norm, references of >= 5 words, the same test sets).

A record matches when its target, or the text of one of its target utterances (metadata.scene.targets), equals a
reference: a scene joins several sentences of the target, and one of them can be a test sentence. Records are
AudioRecords, so the loader matches them by record ID; the list holds those IDs.

    python ts_eval_isolation.py OUT_JSON DATASET@VERSION ...
writes OUT_JSON and, per version with a match, <version dir>/exclude-records-eval-isolation.txt
"""

import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, "/workspace/workspace/mingdong/data/amphiondata/ar-train-20261128/scripts")
from eval_isolation import MIN_WORDS, norm, test_sets  # noqa: E402

D = Path("/workspace/data/datasets")


def texts(record):
    scene = (record.get("metadata") or {}).get("scene") or {}
    return [record.get("target") or ""] + [t.get("text") or "" for t in scene.get("targets") or []]


def main():
    out = Path(sys.argv[1])
    refs = {norm(t) for texts_ in test_sets().values() for t in texts_ if len(t.split()) >= MIN_WORDS} - {""}
    report = {"rule": f"open-audio-llm PR #175 norm, references of >= {MIN_WORDS} words; target or one target utterance",
              "references": len(refs), "versions": {}}
    for spec in sys.argv[2:]:
        dataset, version = spec.split("@")
        vdir = D / dataset / "versions" / version
        if not (vdir / "records_ar.jsonl.gz").exists():
            vdir = D / dataset / "source" / version
        hits, rows = [], 0
        with gzip.open(vdir / "records_ar.jsonl.gz", "rt", encoding="utf-8") as stream:
            for line in stream:
                if not line.strip():
                    continue
                r = json.loads(line)
                rows += 1
                if any(norm(t) in refs for t in texts(r) if t):
                    hits.append(r["id"])
        report["versions"][spec] = {"records": rows, "excluded": len(hits)}
        if hits:
            path = vdir / "exclude-records-eval-isolation.txt"
            path.write_text("".join(f"{i}\n" for i in sorted(hits)))
            report["versions"][spec]["list"] = str(path)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

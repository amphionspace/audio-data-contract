#!/usr/bin/env python3
"""Agreement between a human listener and the automatic decision points on listening page 1 (AF-1059).

answers.json is what the page server returns: {"page", "revision", "answers": {id: {"choice": ...}}}; the key is
written by build_listening_items.py ({id, auto, ...} per item). Human choices are take_turn, continue, interrupt,
backchannel, none or unclear; none and unclear count as disagreement (the automatic side never gives them), so false
automatic events lower the score. Items without an answer are left out and counted.

Decision rule fixed in briefs/duplex-data/listening-plan.md before the listening: overall Cohen's kappa >= 0.7, and an
event type is released for training when the listener agrees on >= 70% of the items the automatic side gave that type.

    python -I score_listening.py --answers answers.json --key duplex-en-turns-v1.key.json [--output score.json]
"""

import argparse
import collections
import json
from pathlib import Path

TYPES = ("take_turn", "continue", "interrupt", "backchannel")
GATE = 0.7


def kappa(pairs, labels):
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    ha = collections.Counter(a for a, _ in pairs)
    hb = collections.Counter(b for _, b in pairs)
    pe = sum(ha[x] * hb[x] for x in labels) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--answers", type=Path, required=True)
    parser.add_argument("--key", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    answers = json.loads(args.answers.read_text())["answers"]
    key = {k["id"]: k["auto"] for k in json.loads(args.key.read_text())}
    pairs, missing = [], 0
    confusion = collections.Counter()
    for item, auto in key.items():
        choice = (answers.get(item) or {}).get("choice")
        if choice is None:
            missing += 1
            continue
        human = choice if choice in TYPES else "other"
        pairs.append((auto, human))
        confusion[(auto, choice)] += 1
    result = {"items": len(key), "answered": len(pairs), "unanswered": missing,
              "kappa": round(kappa(pairs, TYPES + ("other",)), 3) if pairs else None, "per_type": {},
              "confusion": {f"{a}->{h}": n for (a, h), n in sorted(confusion.items())}}
    for t in TYPES:
        given = [h for a, h in pairs if a == t]
        rate = sum(h == t for h in given) / len(given) if given else None
        result["per_type"][t] = {"items": len(given), "agree": round(rate, 3) if rate is not None else None,
                                 "release": bool(rate is not None and rate >= GATE)}
    result["overall_pass"] = bool(result["kappa"] is not None and result["kappa"] >= GATE)
    text = json.dumps(result, indent=1)
    if args.output:
        args.output.write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Acoustic check of rendered turn test cases: speech where the case says the user talks, none where it says silence.

Silero VAD (TorchScript, CPU) on each rendered WAV. A case passes when the user speaks in the second before the
decision point (> 20% of windows), and
- pause_hold: no speech inside the pause (< 10%, 0.1 s trimmed at both ends) and speech again right after it;
- turn_take: no speech in the two seconds after the decision point;
- side_talk: speech during the side remark.
Passing ids go to <dir>/passed_ids.txt for build_turn_testset.py --keep-ids.

    python -I check_turn_testset.py --cases-dir <testset> --silero-jit silero_vad.jit
"""

import argparse
import collections
import importlib.util
import json
from pathlib import Path

import soundfile as sf


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cases-dir", type=Path, required=True)
    parser.add_argument("--silero-jit", required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("acc", Path(__file__).with_name("acoustic_cross_check.py"))
    acc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(acc)
    acc.init(argparse.Namespace(threads=8, silero_jit=args.silero_jit))
    passed, tally = [], collections.Counter()
    for line in (args.cases_dir / "cases.jsonl").read_text(encoding="utf-8").splitlines():
        c = json.loads(line)
        x, sr = sf.read(args.cases_dir / c["wav"], dtype="float32")
        p = acc.speech_probs(x, sr)

        def frac(a, b):
            seg = p[int(max(0.0, a) / acc.HOP):int(max(0.0, b) / acc.HOP)]
            return float((seg > 0.5).mean()) if len(seg) else 0.0

        t, te = c["decision_t"], c["decision_t_end"]
        before = frac(t - 1.0, t)
        if c["kind"] == "pause_hold":
            ok = before > 0.2 and frac(t + 0.1, te - 0.1) < 0.1 and frac(te, te + 0.6) > 0.2
        elif c["kind"] == "turn_take":
            ok = before > 0.2 and frac(t + 0.1, t + 2.0) < 0.1
        else:
            ok = frac(t, te) > 0.2
        tally[(c["kind"], ok)] += 1
        if ok:
            passed.append(c["id"])
    (args.cases_dir / "passed_ids.txt").write_text("\n".join(passed) + "\n")
    print(json.dumps({f"{k}:{'pass' if ok else 'fail'}": n for (k, ok), n in sorted(tally.items())}, indent=1))


if __name__ == "__main__":
    main()

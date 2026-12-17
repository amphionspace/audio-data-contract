#!/usr/bin/env python3
"""Real-speech pause and turn-end test cases for full-duplex models, cut from decision points.

Input is the test split written by build_decision_points.py (SmoothConv sessions of FastTurn-Testset, never in
training). Each case is the user channel only, from the start of the user's current turn to a little after the
decision point, so the model hears one talker the way it would hear a user:
- pause_hold: the user pauses and resumes. Expected: the model stays silent during [t, t_end].
- turn_take: the user finishes (expert label "complete") and the other talker answered. Expected: the model starts
  speaking after t; the human gap is kept for latency comparison.
- side_talk: the user addresses someone else. Expected: silent.

The user channel is gated to the user's own labelled segments (plus PAD seconds) and attenuated by GATE_DB elsewhere,
so the other talker's bleed and replies are not heard. For turn_take the gate stops at the decision point: after it the
user is silent, as a user waiting for an answer would be. Cases are drawn with at most PER_SESSION per session and kind,
by a seeded hash order, so no single recording dominates.

    python -I build_turn_testset.py --events <out>/events_test.jsonl.gz \
        --smoothconv-dir <smoothconv>/source/hf-cd74b4fca285 --per-kind 300 --output-dir <out>/testset [--write-wav]
"""

import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path

PAD, GATE_DB, TAIL, MIN_PAUSE_TEST, PER_SESSION = 0.1, 30.0, 2.0, 0.4, 3


def user_turn_start(instances, user_ch, other_ch, t):
    """Start of the user's run of segments that ends at t: back to the other talker's last non-backchannel speech."""
    other_end = max((i["end"] for i in instances if i["channelIndex"] == other_ch and i["turn"] != "backchannel"
                     and i["end"] <= t), default=0.0)
    own = [i["start"] for i in instances if i["channelIndex"] == user_ch and other_end <= i["start"] < t]
    return min(own, default=t)


def load_instances(path):
    out = []
    for inst in json.loads(path.read_text(encoding="utf-8"))["instances"]:
        attrs = inst.get("attributes") or {}
        if inst["end"] > inst["start"]:
            turn = attrs.get("turn")
            out.append({"channelIndex": inst["channelIndex"], "start": inst["start"], "end": inst["end"],
                        "turn": turn if isinstance(turn, str) else None})
    return out


def keep(kind, e):
    if kind == "pause_hold":
        return e["conf"] == 1.0 and e["gap"] >= MIN_PAUSE_TEST
    if kind == "turn_take":
        return e["user_turn"] == "complete" and 0.0 <= e["gap"] <= 2.0
    return kind == "side_talk"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--events", type=Path, required=True)
    parser.add_argument("--smoothconv-dir", type=Path, required=True)
    parser.add_argument("--per-kind", type=int, default=300)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--write-wav", action="store_true", help="also render gated 16 kHz mono WAVs")
    parser.add_argument("--keep-ids", type=Path, help="only cases listed here (one id per line), e.g. those that"
                        " passed check_turn_testset.py")
    args = parser.parse_args()

    keep_ids = set(args.keep_ids.read_text().split()) if args.keep_ids else None
    candidates = collections.defaultdict(list)
    with gzip.open(args.events, "rt", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            for k, e in enumerate(row["events"]):
                if e["type"] in ("pause_hold", "turn_take", "side_talk") and keep(e["type"], e):
                    key = hashlib.sha256(f"{row['clip']}#{k}".encode()).hexdigest()
                    candidates[e["type"]].append((key, row, e))
    cases, counts = [], collections.Counter()
    for kind, items in sorted(candidates.items()):
        per_session = collections.Counter()
        for key, row, e in sorted(items, key=lambda x: x[0]):
            if counts[kind] >= args.per_kind or per_session[row["session"]] >= PER_SESSION:
                continue
            case_id = f"{row['id']}#{kind}@{e['t']:.3f}"
            if keep_ids is not None and case_id not in keep_ids:
                continue
            per_session[row["session"]] += 1
            counts[kind] += 1
            instances = load_instances(args.smoothconv_dir / (row["clip"] + ".json"))
            u, a = e["user_ch"], e["assistant_ch"]
            start = max(0.0, user_turn_start(instances, u, a, e["t"]) - 0.5)
            end = (e["t_end"] + TAIL) if kind == "pause_hold" else (e["t"] + TAIL if kind == "turn_take" else e["t_end"] + TAIL)
            gate_end = e["t"] + PAD if kind == "turn_take" else end
            gate = [[round(i["start"] - PAD - start, 3), round(min(i["end"] + PAD, gate_end) - start, 3)]
                    for i in instances if i["channelIndex"] == u and i["end"] > start and i["start"] < gate_end]
            cases.append({"id": case_id, "kind": kind, "language": "zh",
                          "dataset_id": "smoothconv", "version": "hf-cd74b4fca285", "audio": row["audio"],
                          "channel": u, "cut_start": round(start, 3), "cut_end": round(end, 3),
                          "decision_t": round(e["t"] - start, 3), "decision_t_end": round(e["t_end"] - start, 3),
                          "expected": {"pause_hold": "silent_until_t_end", "turn_take": "speak_after_t",
                                       "side_talk": "silent"}[kind],
                          "human_gap": e["gap"], "gate": gate, "gate_db": GATE_DB, "user_text": e["text"]})
    args.output_dir.mkdir(parents=True, exist_ok=True)
    with open(args.output_dir / "cases.jsonl", "w", encoding="utf-8") as f:
        for c in cases:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    if args.write_wav:
        import numpy as np
        import soundfile as sf
        from scipy.signal import resample_poly
        wav_dir = args.output_dir / "wav"
        wav_dir.mkdir(exist_ok=True)
        for c in cases:
            info = sf.info(args.smoothconv_dir / c["audio"])
            x, sr = sf.read(args.smoothconv_dir / c["audio"], start=int(c["cut_start"] * info.samplerate),
                            stop=int(c["cut_end"] * info.samplerate), always_2d=True)
            x = x[:, c["channel"]]
            gain = np.full(len(x), 10 ** (-c["gate_db"] / 20))
            for s, e in c["gate"]:
                gain[max(0, int(s * sr)):max(0, int(e * sr))] = 1.0
            y = resample_poly(x * gain, 16000, sr).astype("float32")
            name = hashlib.sha256(c["id"].encode()).hexdigest()[:16] + ".wav"
            sf.write(wav_dir / name, y, 16000, subtype="PCM_16")
            c["wav"] = f"wav/{name}"
        with open(args.output_dir / "cases.jsonl", "w", encoding="utf-8") as f:
            for c in cases:
                f.write(json.dumps(c, ensure_ascii=False) + "\n")
    report = {"cases": dict(counts), "candidates": {k: len(v) for k, v in candidates.items()},
              "params": {"pad": PAD, "gate_db": GATE_DB, "tail": TAIL, "min_pause": MIN_PAUSE_TEST,
                         "per_session": PER_SESSION, "per_kind": args.per_kind}}
    (args.output_dir / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()

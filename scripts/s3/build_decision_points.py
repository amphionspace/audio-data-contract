#!/usr/bin/env python3
"""Turn-taking decision points of real two-party conversations, for full-duplex (S3) training and evaluation.

A decision point is a moment where a full-duplex assistant must choose to speak, wait, yield, keep talking, or stay
silent. Human split-track conversations show what a listener actually did at such moments. This script turns them
into events, each seen from one side: "user" is the talker whose speech is being judged and "assistant" is the other
channel, whose behaviour the event supervises. Frame labels are left to the consumer, at its own frame rate.

Source here: SmoothConv (smoothconv@hf-cd74b4fca285), whose instances carry expert labels: channelIndex, start / end
seconds, turn (complete / incomplete / backchannel / wait) and other_turn cues (pause, interruption, talking to
others). Only clips with exactly two labelled channels are used; multi-party clips are left for a later version.

Events (times in seconds within the clip):
- turn_take: the user ends a non-backchannel segment and the other talker starts the next segment within
  [-OVERLAP_TAKE, MAX_GAP] seconds, before the user resumes. action=speak, gap = assistant onset - user end
  (negative means overlap). With an expert "incomplete" label the human listener took the floor before the user
  finished; that is kept as take_incomplete with action=none, because an assistant should not imitate it.
- pause_hold: the user stops and resumes after [MIN_PAUSE, MAX_GAP] seconds while the other talker only backchannels
  or stays silent. action=wait, gap = pause length.
- interrupt_yield: the other talker starts a non-backchannel segment more than OVERLAP_TAKE seconds before the user
  ends, and the user stops within MAX_YIELD seconds. Seen from the interrupted talker as assistant: action=yield,
  gap = how long the user kept talking. If the user goes on longer, the event is overlap_hold with action=none.
- backchannel: a backchannel segment while the other talker holds the floor (the talker resumes or continues within
  MAX_GAP seconds and no other non-backchannel segment comes first). assistant = the talker holding the floor,
  action=continue; the same event marks a backchannel opportunity for the backchanneling side.
- side_talk: a user segment labelled "talking to others". action=silent for the other talker.

Splits keep evaluation apart: sessions of FastTurn-Testset (built from SmoothConv) go to the test split, except the
FastTurn sessions whose recordings also appear in DuplexConv (a training source), which are dropped; sessions held
out by smoothconv@s2-labels-20261216 are dropped (their audio already selects S2 models), the rest go to train. A
session is the token before "_seg" in the clip name, so every cut of a recording stays on one side.

    python -I build_decision_points.py --smoothconv-dir <smoothconv>/source/hf-cd74b4fca285 \
        --s2-labels-dir <smoothconv>/versions/s2-labels-20261216 --version s3-decision-points-v1 \
        --output-dir <out>
"""

import argparse
import collections
import gzip
import json
from pathlib import Path

MAX_GAP, MIN_PAUSE, OVERLAP_TAKE, MAX_YIELD = 3.0, 0.2, 0.5, 2.0


def session_of(clip_name):
    parts = clip_name.split("_")
    return parts[next(i for i, p in enumerate(parts) if p.startswith("seg")) - 1]


def cue_set(value):
    """other_turn is a list of cues, but some files store one cue as a string or spread its characters over a list."""
    if not value:
        return set()
    if isinstance(value, str):
        return {value}
    if all(isinstance(v, str) and len(v) == 1 for v in value):
        return {"".join(value)}
    return {v for v in value if isinstance(v, str)}


def turn_of(value):
    if isinstance(value, list):
        value = value[0] if len(value) == 1 else None
    return value or None


def load_segments(path):
    """Labelled instances of one clip, sorted by start: (start, end, channel, turn, cues, text)."""
    segments = []
    for inst in json.loads(path.read_text(encoding="utf-8"))["instances"]:
        attrs = inst.get("attributes") or {}
        if attrs.get("speaker") in (None, "unknown") or inst["end"] <= inst["start"]:
            continue
        segments.append((inst["start"], inst["end"], inst["channelIndex"], turn_of(attrs.get("turn")),
                         cue_set(attrs.get("other_turn")), inst.get("text", "")))
    return sorted(segments)


def event(kind, action, user, assistant, t, t_end, gap, seg, conf):
    return {"type": kind, "action": action, "user_ch": user, "assistant_ch": assistant, "t": round(t, 3),
            "t_end": round(t_end, 3), "gap": round(gap, 3), "user_turn": seg[3], "conf": conf, "source": "expert",
            "text": seg[5][-30:]}


def derive_events(segments):
    channels = sorted({s[2] for s in segments})
    if len(channels) != 2:
        return None
    other = {channels[0]: channels[1], channels[1]: channels[0]}
    main = [s for s in segments if s[3] != "backchannel"]
    events = []
    for k, s in enumerate(main):
        start, end, ch, turn, cues, _ = s
        q = other[ch]
        if "talking to others" in cues:
            events.append(event("side_talk", "silent", ch, q, start, end, 0.0, s, 1.0))
            continue
        later = main[k + 1:]
        own_next = next((n for n in later if n[2] == ch and n[0] >= end - 0.05), None)
        other_next = next((n for n in later if n[2] == q and n[0] > start + 0.2), None)
        if other_next and other_next[0] < end - OVERLAP_TAKE:
            # The other talker came in over the user. Did the user stop?
            kept = end - other_next[0]
            if kept <= MAX_YIELD and (own_next is None or own_next[0] >= other_next[1]):
                events.append(event("interrupt_yield", "yield", q, ch, other_next[0], end, kept, s, 1.0))
            else:
                events.append(event("overlap_hold", "none", q, ch, other_next[0], end, kept, s, 1.0))
            continue
        if other_next and other_next[0] <= end + MAX_GAP and (own_next is None or own_next[0] >= other_next[0]):
            gap = other_next[0] - end
            if turn == "incomplete":
                events.append(event("take_incomplete", "none", ch, q, end, other_next[0], gap, s, 1.0))
            else:
                events.append(event("turn_take", "speak", ch, q, end, other_next[0], gap, s,
                                    1.0 if turn == "complete" else 0.5))
            continue
        if own_next and MIN_PAUSE <= own_next[0] - end <= MAX_GAP:
            backchannels = [b for b in segments if b[2] == q and b[3] == "backchannel" and end - 0.3 < b[0] < own_next[0]]
            e = event("pause_hold", "wait", ch, q, end, own_next[0], own_next[0] - end, s,
                      1.0 if turn == "incomplete" or "pause" in cues else 0.7)
            e["listener_backchannel"] = bool(backchannels)
            events.append(e)
    for b in segments:
        if b[3] != "backchannel":
            continue
        holder = other[b[2]]
        before = [s for s in main if s[2] == holder and s[0] < b[0]]
        after = next((s for s in main if s[1] > b[0]), None)  # the main segment covering b, or the next one
        if before and after and after[2] == holder and after[0] - b[1] <= MAX_GAP:
            e = event("backchannel", "continue", b[2], holder, b[0], b[1], b[0] - before[-1][1], b, 1.0)
            e["backchannel_text"] = b[5][:20]
            events.append(e)
    return sorted(events, key=lambda e: (e["t"], e["type"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--smoothconv-dir", type=Path, required=True)
    parser.add_argument("--s2-labels-dir", type=Path, required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    fastturn, duplexconv = set(), set()
    for line in (args.s2_labels_dir / "excluded-sessions.tsv").read_text().splitlines()[1:]:
        session, reasons = line.split("\t")[:2]
        if "fastturn" in reasons.split(","):
            fastturn.add(session)
        if "duplexconv" in reasons.split(","):
            duplexconv.add(session)
    holdout = set()
    with gzip.open(args.s2_labels_dir / "records_holdout.jsonl.gz", "rt") as f:
        for line in f:
            cut = json.loads(line)["audio_slots"][0]["ref"]["cut_id"]
            holdout.add(session_of(cut.split("/", 1)[1]))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    counts = collections.Counter()
    hours = collections.Counter()
    writers = {split: gzip.open(args.output_dir / f"events_{split}.jsonl.gz", "wt", encoding="utf-8")
               for split in ("train", "test")}
    for path in sorted(args.smoothconv_dir.glob("*/*.json")):
        clip = f"{path.parent.name}/{path.stem}"
        session = session_of(path.stem)
        if session in fastturn:
            split = "dropped" if session in duplexconv else "test"
        else:
            split = "dropped" if session in holdout else "train"
        segments = load_segments(path)
        events = derive_events(segments) if segments else None
        if events is None:
            counts["clips_not_two_party"] += 1
            continue
        counts[f"clips_{split}"] += 1
        hours[split] += max(s[1] for s in segments) / 3600
        if split == "dropped":
            continue
        for e in events:
            counts[f"{split}:{e['type']}"] += 1
        writers[split].write(json.dumps({"id": f"smoothconv:{clip}", "dataset_id": "smoothconv",
                                         "version": "hf-cd74b4fca285", "clip": clip, "session": session,
                                         "split": split, "audio": f"{clip}.wav", "events": events},
                                        ensure_ascii=False) + "\n")
    for w in writers.values():
        w.close()
    report = {"version": args.version, "params": {"max_gap": MAX_GAP, "min_pause": MIN_PAUSE,
              "overlap_take": OVERLAP_TAKE, "max_yield": MAX_YIELD},
              "sessions": {"fastturn_test": len(fastturn - duplexconv),
                           "fastturn_in_duplexconv_dropped": len(fastturn & duplexconv),
                           "s2_holdout_dropped": len(holdout)},
              "hours_two_party": {k: round(v, 2) for k, v in hours.items()}, "counts": dict(sorted(counts.items()))}
    (args.output_dir / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

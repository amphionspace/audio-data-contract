#!/usr/bin/env python3
"""Items for the human agreement page on automatic English decision points (page 1 of the AF-1059 listening plan).

The listener hears a 9 s two-channel clip, left = A (the talker holding the floor before the marked moment), right =
B (the other talker), with the mark at 5 s, and picks what happened there: take_turn, continue, interrupt,
backchannel, none (none of these) or unclear. Items are drawn PER_TYPE per automatic event type in a seeded hash
order, at most one per session and type, then shuffled. The page JSON carries no labels; the key (automatic type,
source session, times) is written to a separate file that stays on the development machine.

Which talker is A:
- turn_take / pause_hold: the user whose speech ends at the mark;
- interrupt_yield: the interrupted talker (event assistant); the mark is the interrupter's onset;
- backchannel: the talker holding the floor (event assistant); the mark is the backchannel onset.

Examples (one per answer) come from Chinese SmoothConv events where expert and acoustic readings agree.

    python -I build_listening_items.py --auto-events auto_events.jsonl.gz [...] --examples decision_pass.jsonl.gz \
        --roots roots.json --per-type 25 --output-dir <page-dir>
"""

import argparse
import collections
import gzip
import hashlib
import io
import json
import random
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

PRE, POST, SR, PER_SESSION = 5.0, 4.0, 16000, 1
ANSWER = {"turn_take": "take_turn", "pause_hold": "continue", "interrupt_yield": "interrupt",
          "backchannel": "backchannel"}
EXAMPLE_TYPE = {"接话": "take_turn", "停顿后继续": "continue", "让话": "interrupt", "附和": "backchannel"}


def sides(e):
    if e["type"] in ("turn_take", "pause_hold"):
        return e["user_ch"], e["assistant_ch"]
    return e["assistant_ch"], e["user_ch"]


def read_tracks(pair, roots, start, stop):
    root = Path(roots[pair["dataset"]])
    if "files" in pair:
        out = []
        for p in pair["files"]:
            info = sf.info(root / p)
            x, sr = sf.read(root / p, start=int(start * info.samplerate), stop=int(stop * info.samplerate),
                            dtype="float32", always_2d=True)
            out.append(x[:, 0])
        return out, sr
    with (root / pair["tar"]).open("rb") as archive:
        archive.seek(pair["offset"])
        audio, sr = sf.read(io.BytesIO(archive.read(pair["size"])), dtype="float32", always_2d=True)
    a, b = int(start * sr), int(stop * sr)
    return [audio[a:b, c] for c in pair["channels"]], sr


def render(left, right, sr, path):
    def norm(x):
        x = resample_poly(x, SR, sr)
        rms = np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2)) if np.any(np.abs(x) > 1e-4) else 0.0
        return x * (0.05 / rms) if rms > 0 else x
    left, right = norm(left), norm(right)
    n = min(len(left), len(right))
    y = np.clip(np.stack([left[:n], right[:n]], 1), -1, 1)
    sf.write(path, y, SR, subtype="PCM_16")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--auto-events", type=Path, nargs="+", required=True)
    parser.add_argument("--examples", type=Path, required=True)
    parser.add_argument("--roots", default="/workspace/data/registry/roots.json")
    parser.add_argument("--per-type", type=int, default=25)
    parser.add_argument("--dataset", action="append", help="only these datasets (repeatable)")
    parser.add_argument("--exclude-sessions", type=Path, help="sessions to leave out, one per line (e.g. the"
                        " held-out test sessions, train-excluded-sessions.txt)")
    parser.add_argument("--page", default="duplex-en-turns-v1")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    roots = json.loads(Path(args.roots).read_text())
    excluded = set(args.exclude_sessions.read_text().split()) if args.exclude_sessions else set()
    pools = collections.defaultdict(list)
    for path in args.auto_events:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for line in f:
                row = json.loads(line)
                if row["session"] in excluded or (args.dataset and row["dataset_id"] not in args.dataset):
                    continue
                for k, e in enumerate(row["events"]):
                    if e["type"] in ANSWER and PRE <= e["t"] <= row["duration_s"] - POST:
                        key = hashlib.sha256(f"page1\0{row['id']}\0{k}".encode()).hexdigest()
                        pools[e["type"]].append((key, row, e))
    chosen = []
    for kind, items in sorted(pools.items()):
        seen = collections.Counter()
        for key, row, e in sorted(items, key=lambda x: x[0]):
            if sum(1 for c in chosen if c[2]["type"] == kind) >= args.per_type:
                break
            if seen[row["id"]] >= PER_SESSION:
                continue
            seen[row["id"]] += 1
            chosen.append((key, row, e))
    random.Random(20261217).shuffle(chosen)
    audio_dir = args.output_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    items, key_rows = [], []
    for n, (_, row, e) in enumerate(chosen, 1):
        a, b = sides(e)
        tracks, sr = read_tracks(row["pair"], roots, e["t"] - PRE, e["t"] + POST)
        name = f"q{n:03d}.wav"
        render(tracks[a], tracks[b], sr, audio_dir / name)
        item_id = f"en-{n:04d}"
        items.append({"id": item_id, "audio": f"audio/{name}", "mark": PRE})
        key_rows.append({"id": item_id, "auto": ANSWER[e["type"]], "session": row["id"], "t": e["t"],
                         "t_end": e["t_end"], "left_track": a, "right_track": b})
    examples = []
    with gzip.open(args.examples, "rt", encoding="utf-8") as f:
        wanted = dict(EXAMPLE_TYPE)
        for line in f:
            row = json.loads(line)
            for e in row["events"]:
                choice = wanted.get(e["event_type"])
                if not choice or e["confidence"] < 1.0:
                    continue
                t = e["start_s"]
                path = row["audio"][0]["path"]
                info = sf.info(path)
                if not PRE <= t <= info.frames / info.samplerate - POST:
                    continue
                x, sr = sf.read(path, start=int((t - PRE) * info.samplerate), stop=int((t + POST) * info.samplerate),
                                dtype="float32", always_2d=True)
                ast = int(row["assistant_speaker"][2:])
                other = [a["channel"] for a in row["audio"] if a["channel"] != ast][0]
                left, right = (other, ast) if e["event_type"] in ("接话", "停顿后继续") else (ast, other)
                name = f"x-{choice}.wav"
                render(x[:, left], x[:, right], sr, audio_dir / name)
                examples.append({"choice": choice, "audio": f"audio/{name}", "mark": PRE})
                del wanted[e["event_type"]]
            if not wanted:
                break
    (args.output_dir / "items.json").write_text(json.dumps({"page": args.page, "items": items,
                                                            "examples": examples}, ensure_ascii=False, indent=1))
    (args.output_dir.parent / f"{args.page}.key.json").write_text(json.dumps(key_rows, indent=1))
    print(json.dumps({"items": len(items), "per_type": collections.Counter(k["auto"] for k in key_rows),
                      "examples": [x["choice"] for x in examples]}, indent=1))


if __name__ == "__main__":
    main()

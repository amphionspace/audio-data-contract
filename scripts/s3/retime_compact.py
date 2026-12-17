#!/usr/bin/env python3
"""Group B of the AF-1059 pilot: the group A sessions of EmiliaDuplex-Compact with human timing.

Two things change, nothing else (design: briefs/duplex-data/b-retiming-v1.md):
1. reply gap: for a turn where the user spoke and the assistant answers after the user ended, the gap from the
   user's end to the assistant's start is resampled from the human table of that language (timing-v1.json,
   build_timing_table.py), clipped to [REPLY_MIN, REPLY_MAX]; frames are inserted or deleted just before the
   reply decision frame;
2. within-turn pauses: silent runs of at least PAUSE_MIN inside a user turn are stretched (never shortened) to a
   human pause drawn from the table, at most PAUSE_MAX; frames are inserted in the middle of the run.

Frames are inserted as copies of the frame before the insertion point (a listening frame: pad token, same labels),
with the same span of user audio copied from that silence, and deleted only when they hold nothing but a listening
frame and silent user audio. Every frame index and sample position after the edit moves with it: timeline slots,
the per-slot and per-frame label arrays, turns, overlays, events and the clock lengths. The text token sequence is
unchanged. User audio is stored as FLAC (MP3 re-encoding would change the sample count). Rows keep their columns;
a "retime_plan" column records each edit as [kind, frame, delta_frames].

    python -I retime_compact.py --manifest af928-a-emiliaduplex-300h-v1.manifest.json --timing timing-v1.json \
        --output-dir <out> [--limit 50] [--workers 16]
"""

import argparse
import collections
import copy
import hashlib
import importlib.util
import io
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import soundfile as sf

SR, HOP = 16000, 1280
FRAME_S = HOP / SR
REPLY_MIN, REPLY_MAX = 0.24, 2.0
PAUSE_MIN, PAUSE_MAX = 0.2, 3.0
SILENCE_DB = 25.0  # below the turn's median speech level

spec = importlib.util.spec_from_file_location("timing", Path(__file__).with_name("build_timing_table.py"))
timing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(timing)


def shift_value(value, start, end, delta, scale):
    """Positions before frame `start` stay, those in the deleted frames [start, end) collapse onto `start`,
    the rest move by `delta` frames."""
    if value is None or value < start * scale:
        return value
    if value < end * scale:
        return start * scale
    return value + delta * scale


def shift_dict(d, start, end, delta):
    for key, value in d.items():
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            continue
        if key.endswith("_sample"):
            d[key] = shift_value(value, start, end, delta, HOP)
        elif key.endswith("_frame") or key == "frame":
            d[key] = shift_value(value, start, end, delta, 1)


class Session:
    def __init__(self, row):
        self.row = row
        self.audio, rate = sf.read(io.BytesIO(row["user_audio"]["bytes"]), dtype="float32")
        if rate != SR or self.audio.ndim != 1:
            raise ValueError("expected mono 16 kHz")
        tl = row["training_timeline"]
        self.slot_arrays = [k for k in ("boundary", "user", "bc") if isinstance(tl.get(k), list)]
        self.frame_arrays = [k for k in ("listen_addressed", "listen_other") if isinstance(tl.get(k), list)]
        frames = [s["token_id"] for s in row["timeline_slots"] if s["kind"] == "frame"]
        self.pad = collections.Counter(frames).most_common(1)[0][0]

    def frame_slot(self, f):
        for i, s in enumerate(self.row["timeline_slots"]):
            if s["kind"] == "frame" and s["frame"] == f:
                return i
        raise KeyError(f)

    def user_busy(self, f):
        """User audio of frame f overlaps a user turn or an overlay (e.g. a user backchannel)."""
        lo, hi = f * HOP, (f + 1) * HOP
        spans = [(t["user_start_sample"], t["user_end_sample"]) for t in self.row["turns"]]
        spans += [(o["start_sample"], o["end_sample"]) for o in self.row.get("overlays") or []]
        return any(a < hi and b > lo for a, b in spans if a is not None and b is not None)

    def plain(self, f):
        """Frame f holds only a listening frame slot with no labels set."""
        slots, tl = self.row["timeline_slots"], self.row["training_timeline"]
        owned = [i for i, s in enumerate(slots) if s["frame"] == f]
        if len(owned) != 1 or slots[owned[0]]["kind"] != "frame" or slots[owned[0]]["token_id"] != self.pad:
            return False
        return not any(tl[k][owned[0]] for k in ("boundary", "bc") if k in self.slot_arrays)

    def insert(self, f, k):
        """k copies of frame f - 1 before frame f; audio block f - 1 copied likewise."""
        row, tl = self.row, self.row["training_timeline"]
        slots = row["timeline_slots"]
        t = self.frame_slot(f - 1)
        at = next(i for i, s in enumerate(slots) if s["frame"] >= f)
        for s in slots:
            if s["frame"] >= f:
                s["frame"] += k
        new = [dict(slots[t], frame=f + j) for j in range(k)]
        slots[at:at] = new
        for key in self.slot_arrays:
            tl[key][at:at] = [tl[key][t]] * k
        for key in self.frame_arrays:
            tl[key][f:f] = [tl[key][f - 1]] * k
        row["yield_labels"][f:f] = [row["yield_labels"][f - 1]] * k
        if f * HOP <= len(self.audio):  # past the end of the stored audio the trainer pads with silence
            block = self.audio[(f - 1) * HOP:f * HOP]
            self.audio = np.concatenate([self.audio[:f * HOP], np.tile(block, k), self.audio[f * HOP:]])
        self.shift(f, f, k)

    def delete(self, f, k):
        row, tl = self.row, self.row["training_timeline"]
        slots = row["timeline_slots"]
        drop = [i for i, s in enumerate(slots) if f <= s["frame"] < f + k]
        for i in reversed(drop):
            del slots[i]
            for key in self.slot_arrays:
                del tl[key][i]
        for s in slots:
            if s["frame"] >= f + k:
                s["frame"] -= k
        for key in self.frame_arrays:
            del tl[key][f:f + k]
        del row["yield_labels"][f:f + k]
        self.audio = np.concatenate([self.audio[:f * HOP], self.audio[(f + k) * HOP:]])
        self.shift(f, f + k, -k)

    def shift(self, start, end, delta):
        row, tl = self.row, self.row["training_timeline"]
        for key in ("content_last_frame", "turn_start_frame"):
            if isinstance(tl.get(key), list):
                tl[key] = [shift_value(v, start, end, delta, 1) for v in tl[key]]
        for group in ("turns", "overlays", "events", "background_attribution"):
            for d in row.get(group) or []:
                if isinstance(d, dict):
                    shift_dict(d, start, end, delta)
        row["training_clock_frames"] += delta
        row["duration_samples"] += delta * HOP

    def finish(self):
        buf = io.BytesIO()
        sf.write(buf, self.audio, SR, format="FLAC", subtype="PCM_16")
        name = (self.row["user_audio"].get("path") or self.row["session_id"]).rsplit(".", 1)[0] + ".flac"
        self.row["user_audio"] = {"bytes": buf.getvalue(), "path": name}
        self.row["user_num_samples"] = len(self.audio)
        return self.row


def plan(sess, table, rng):
    """Edits on the original clock: [kind, frame, delta]; applied from the end backwards."""
    row, lang = sess.row, sess.row["language"]
    edits = []
    for turn in row["turns"]:
        u0, u1 = turn["user_start_sample"], turn["user_end_sample"]
        if u1 - u0 < SR // 10:
            continue
        seg = sess.audio[u0:u1]
        nfr = len(seg) // HOP
        if nfr >= 6:
            db = 10 * np.log10((seg[:nfr * HOP].reshape(nfr, HOP).astype(np.float64) ** 2).mean(1) + 1e-12)
            quiet = db < np.median(db) - SILENCE_DB
            run = 0
            for j in range(1, nfr):  # internal runs only: the run must end before the turn does
                if quiet[j]:
                    run += 1
                    continue
                if run * FRAME_S >= PAUSE_MIN and j - run > 0:
                    target = timing.sample(table, lang, "pause", rng, PAUSE_MIN, PAUSE_MAX)
                    delta = int(round((target - run * FRAME_S) / FRAME_S))
                    mid = (u0 // HOP) + j - run // 2
                    if delta > 0 and sess.plain(mid - 1):
                        edits.append(["pause", mid, delta])
                run = 0
        d, a0 = turn["reply_decision_frame"], turn["assistant_start_sample"]
        if d is None or a0 is None or a0 < u1 or d * HOP < u1:
            continue
        target = timing.sample(table, lang, "reply_gap", rng, REPLY_MIN, REPLY_MAX)
        delta = int(round((target - (a0 - u1) / SR) / FRAME_S))
        if delta > 0 and sess.plain(d - 1):
            edits.append(["reply", d, delta])
        elif delta < 0:
            first = -(-u1 // HOP) + 1  # keep the frame the user ends in and one after it
            free = 0
            while free < -delta and d - free - 1 >= first and sess.plain(d - free - 1) \
                    and not sess.user_busy(d - free - 1):
                free += 1
            if free:
                edits.append(["reply", d - free, -free])
    return sorted(edits, key=lambda e: -e[1])


def retime(row, table, seed):
    rng = np.random.default_rng(int(hashlib.sha256(f"{seed}\0{row['session_id']}".encode()).hexdigest()[:16], 16))
    sess = Session(row)
    edits = plan(sess, table, rng)
    for kind, frame, delta in edits:
        if delta > 0:
            sess.insert(frame, delta)
        else:
            sess.delete(frame, -delta)
    out = sess.finish()
    out["retime_plan"] = json.dumps(edits)
    return out


_table = None


def init(path):
    global _table
    _table = json.loads(Path(path).read_text())


def work(job):
    import pyarrow as pa
    import pyarrow.parquet as pq
    parquet, picks, out_path, seed = job
    pf = pq.ParquetFile(parquet)
    done, counts = [], collections.Counter()
    for group, in_group in picks:
        rows = pf.read_row_group(group).to_pylist()
        for r in in_group:
            row = retime(copy.deepcopy(rows[r]), _table, seed)
            for kind, _, delta in json.loads(row["retime_plan"]):
                counts[f"{kind}_{'insert' if delta > 0 else 'delete'}_frames"] += abs(delta)
                counts[f"{kind}_edits"] += 1
            counts["frames_after"] += row["training_clock_frames"]
            counts["frames_before"] += rows[r]["training_clock_frames"]
            done.append(row)
    schema = pf.schema_arrow.append(pa.field("retime_plan", pa.string()))
    pq.write_table(pa.Table.from_pylist(done, schema=schema), out_path, compression="zstd")
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--timing", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--seed", default="af1059-b-v1")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    samples = json.loads(args.manifest.read_text())["samples"][:args.limit]
    files = collections.defaultdict(lambda: collections.defaultdict(list))
    for s in samples:
        files[(s["source_parquet"], s["partition"])][s["row_group"]].append(s["row_in_group"])
    jobs = []
    for n, ((parquet, part), groups) in enumerate(sorted(files.items())):
        (args.output_dir / part).mkdir(parents=True, exist_ok=True)
        picks = [(g, sorted(rows)) for g, rows in sorted(groups.items())]
        jobs.append((parquet, picks, str(args.output_dir / part / f"b-{n:05d}.parquet"), args.seed))
    total = collections.Counter()
    with Pool(args.workers, initializer=init, initargs=(args.timing,)) as pool:
        for counts in pool.imap_unordered(work, jobs):
            total.update(counts)
    report = {"sessions": len(samples), "shards": len(jobs), "seed": args.seed,
              "hours_before": round(total["frames_before"] * FRAME_S / 3600, 2),
              "hours_after": round(total["frames_after"] * FRAME_S / 3600, 2),
              "edits": {k: v for k, v in sorted(total.items()) if not k.startswith("frames_")},
              "params": {"reply": [REPLY_MIN, REPLY_MAX], "pause": [PAUSE_MIN, PAUSE_MAX], "silence_db": SILENCE_DB}}
    (args.output_dir / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()

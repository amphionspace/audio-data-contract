#!/usr/bin/env python3
"""Check group B shards from retime_compact.py against their group A source rows, using the trainer's own code.

For every row: the trainer's slot sequence builds and has one frame slot per clock frame; the log-mel features have
MEL_PER_FRAME rows per frame; per-slot and per-frame label arrays have the right lengths; the user audio decodes to
user_num_samples mono 16 kHz samples; the text tokens (all non-frame slots, and frame slots other than the listening
pad) are the same sequence as in the source row. Also prints the reply gap and pause distributions before and after.
Run with the training environment; --oal-src points at open-audio-llm's src directory.

    python -I check_retime.py --shards '<out>/*/*.parquet' --manifest <A manifest> \
        --oal-src ~/repo/oal-live-next/src [--limit 200]
"""

import argparse
import collections
import glob
import io
import json
import sys
from pathlib import Path

import numpy as np


def text_tokens(row):
    slots = row["timeline_slots"]
    frames = [s["token_id"] for s in slots if s["kind"] == "frame"]
    pad = collections.Counter(frames).most_common(1)[0][0]
    return [s["token_id"] for s in slots if s["kind"] != "frame" or s["token_id"] != pad]


def gaps(row):
    reply = [(t["assistant_start_sample"] - t["user_end_sample"]) / 16000 for t in row["turns"]
             if t["user_end_sample"] - t["user_start_sample"] >= 1600 and t["assistant_start_sample"] is not None
             and t["reply_decision_frame"] is not None and t["assistant_start_sample"] >= t["user_end_sample"]]
    return reply


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--shards", required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--oal-src", required=True)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    sys.path.insert(0, args.oal_src)
    import pyarrow.parquet as pq
    import soundfile as sf
    import torch
    from open_audio_llm.duplex.features import MEL_PER_FRAME, log_mel, mel_filters
    from open_audio_llm.duplex.sequence import build_slot_sequence, speaking_frames

    where = {s["session_id"]: s for s in json.loads(args.manifest.read_text())["samples"]}
    filters = mel_filters()
    problems, checked = collections.Counter(), 0
    before, after = [], []
    for path in sorted(glob.glob(args.shards)):
        for row in pq.read_table(path).to_pylist():
            if args.limit and checked >= args.limit:
                break
            checked += 1
            s = where[row["session_id"]]
            src = pq.ParquetFile(s["source_parquet"]).read_row_group(s["row_group"]).slice(
                s["row_in_group"], 1).to_pylist()[0]
            frames, slots, tl = row["training_clock_frames"], row["timeline_slots"], row["training_timeline"]
            seq = build_slot_sequence([x["kind"] for x in slots], [x["token_id"] for x in slots],
                                      [bool(x["text_supervised"]) for x in slots], [x["yield_label"] for x in slots],
                                      pad_id=0, turn_start_id=1, turn_end_id=2,
                                      speaking=speaking_frames(row["turns"], frames, row["model_frame_samples"]))
            if seq.frame_slots.shape[0] != frames:
                problems["frame_slots"] += 1
            if [x["frame"] for x in slots if x["kind"] == "frame"] != list(range(frames)):
                problems["frame_numbering"] += 1
            for key in ("boundary", "user", "bc"):
                if len(tl[key]) != len(slots):
                    problems[f"len_{key}"] += 1
            for key in ("listen_addressed", "listen_other"):
                if len(tl[key]) != frames:
                    problems[f"len_{key}"] += 1
            if len(row["yield_labels"]) != frames:
                problems["len_yield_labels"] += 1
            if text_tokens(row) != text_tokens(src):
                problems["text_tokens"] += 1
            audio, rate = sf.read(io.BytesIO(row["user_audio"]["bytes"]), dtype="float32")
            if audio.ndim != 1 or rate != 16000 or len(audio) != row["user_num_samples"]:
                problems["audio"] += 1
            total = frames * row["model_frame_samples"]
            wave = torch.nn.functional.pad(torch.from_numpy(audio), (row["model_frame_samples"], 0))[:total]
            wave = torch.nn.functional.pad(wave, (0, total - wave.shape[0]))
            if log_mel(wave, filters, causal=True).shape[0] != frames * MEL_PER_FRAME:
                problems["mel_frames"] += 1
            before += gaps(src)
            after += gaps(row)
    def q(v):
        v = np.asarray(v)
        return f"n={len(v)} p10 {np.percentile(v, 10):.2f} p25 {np.percentile(v, 25):.2f} " \
               f"med {np.median(v):.2f} p75 {np.percentile(v, 75):.2f} p90 {np.percentile(v, 90):.2f}"
    print(json.dumps({"rows_checked": checked, "problems": dict(problems)}))
    print("reply gap before:", q(before))
    print("reply gap after: ", q(after))


if __name__ == "__main__":
    main()

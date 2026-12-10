#!/usr/bin/env python3
"""Copy an exported utterance pool (export_tts_pool.py layout) with its short utterances cut to their speech.

A recipe's short pool (``short_utterance_seconds``) is chosen by clip duration. VCTK clips carry about 0.9 s of
silence before the speech and 0.3 s after it, so the VCTK mic1 pool had almost no clip of at most 1.6 s, and the
English nearshort set drew its short sentences from 14 speakers and about 30 sentences (zh: 80 speakers, 211).

This writes OUT/utterances.jsonl.gz with every row of SOURCE. A row whose speech (silero VAD on the clip brought to
-25 dBFS RMS, at most +30 dB; first onset to last offset) plus MARGIN on both sides lasts SHORT_MIN..SHORT_MAX
seconds becomes a trimmed copy under OUT/audio/<speaker>/<id>.flac (``duration`` = trimmed length,
``trim`` = [start, end] seconds in the source clip); every other row points at SOURCE's file. Each utterance stays
once under its id, so a sentence is never both a trimmed target and an untrimmed enrollment. OUT/report.json
counts the trimmed rows.

    python scripts/ts_benchmark/trim_short_pool.py SOURCE_DIR OUT_DIR [--short 0.5 1.6] [--margin 0.15]
(silero-vad, torch, soundfile, numpy)
"""
import argparse
import gzip
import json
import math
import os
from collections import Counter
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 16000


def speech_span(w, vad):
    import torch
    from silero_vad import get_speech_timestamps

    level = 10 * math.log10(max(float(np.mean(w.astype(np.float64) ** 2)), 1e-12))
    x = np.clip(w * 10 ** (min(30.0, -25.0 - level) / 20), -1.0, 1.0).astype(np.float32)
    ts = get_speech_timestamps(torch.from_numpy(x), vad, sampling_rate=SR)
    return (ts[0]["start"] / SR, ts[-1]["end"] / SR) if ts else None


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--short", type=float, nargs=2, default=(0.5, 1.6))
    parser.add_argument("--margin", type=float, default=0.15)
    args = parser.parse_args()
    if (args.out / "utterances.jsonl.gz").exists():
        raise FileExistsError(f"refusing to replace {args.out}")
    import torch
    from silero_vad import load_silero_vad

    torch.set_num_threads(1)
    vad = load_silero_vad()
    lo, hi = args.short
    with gzip.open(args.source / "utterances.jsonl.gz", "rt", encoding="utf-8") as stream:
        rows = [json.loads(line) for line in stream]
    out_rows, stats, speakers = [], Counter(), Counter()
    for row in rows:
        src = args.source / row["path"]
        if row["duration"] <= hi + 2.5:  # longer clips hold more than SHORT_MAX of speech even after VCTK's padding
            w, sr = sf.read(src, dtype="float32", always_2d=False)
            assert sr == SR and w.ndim == 1, (src, sr, w.shape)
            span = speech_span(w, vad)
            if span:
                start = max(0.0, span[0] - args.margin)
                end = min(len(w) / SR, span[1] + args.margin)
                if lo <= end - start <= hi:
                    path = Path("audio") / row["speaker"] / f"{row['id']}.flac"
                    (args.out / path).parent.mkdir(parents=True, exist_ok=True)
                    sf.write(args.out / path, w[round(start * SR):round(end * SR)], SR, subtype="PCM_16")
                    out_rows.append({**row, "path": str(path), "duration": round(end - start, 4),
                                     "trim": [round(start, 3), round(end, 3)]})
                    stats["trimmed"] += 1
                    speakers[row["speaker"]] += 1
                    continue
            else:
                stats["no_speech"] += 1
        out_rows.append({**row, "path": os.path.relpath(src, args.out)})
        stats["kept"] += 1
    with gzip.open(args.out / "utterances.jsonl.gz", "wt", encoding="utf-8") as stream:
        stream.writelines(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in out_rows)
    report = {"source": str(args.source), "short": [lo, hi], "margin": args.margin, "rows": len(out_rows), **stats,
              "speakers_with_trimmed": len(speakers), "speakers_with_2_or_more": sum(n >= 2 for n in speakers.values()),
              "distinct_trimmed_texts": len({r["text"] for r in out_rows if "trim" in r})}
    (args.out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()

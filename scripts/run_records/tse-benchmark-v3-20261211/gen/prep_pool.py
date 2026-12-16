#!/usr/bin/env python3
"""Per-utterance features of the screened source pool for the TSE v3 synthetic generator.

For every manifest row kept by screening: silero VAD speech intervals, integrated loudness (LUFS), the enrollment
trim (leading / trailing silence longer than 0.5 s cut to 0.5 s, scheme section 2.6) and whether the trimmed
utterance is long enough to serve as an enrollment (>= 5 s, section 3).

    python prep_pool.py --manifest m1.jsonl.gz m2.jsonl.gz [--keep keep.jsonl] [--speaker-map map.json] \
        --out pool-zh.jsonl.gz --workers 64
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 16000
SILERO = "/workspace/workspace/mingdong/data/amphiondata/ts-short1-fix-20261209/pylib"
TRIM_KEEP = 0.5
ENROLL_MIN = 5.0
G = {}


def rows(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def read_segment(path, start=None, end=None):
    info = sf.info(path)
    a = int(round((start or 0.0) * info.samplerate))
    b = int(round(end * info.samplerate)) if end is not None else -1
    w, sr = sf.read(path, start=a, stop=None if b < 0 else b, dtype="float32", always_2d=False)
    if w.ndim > 1:
        w = w.mean(axis=1)
    if sr != SR:
        from scipy.signal import resample_poly

        g = math.gcd(sr, SR)
        w = resample_poly(w, SR // g, sr // g).astype(np.float32)
    return w


def init():
    sys.path.insert(0, SILERO)
    import torch
    import pyloudnorm
    from silero_vad import get_speech_timestamps, load_silero_vad

    torch.set_num_threads(1)
    G["vad"] = load_silero_vad()
    G["ts"] = get_speech_timestamps
    G["meter"] = pyloudnorm.Meter(SR)
    G["torch"] = torch


def features(row):
    try:
        w = read_segment(row["path"], row.get("start"), row.get("end"))
    except Exception as exc:  # unreadable audio is reported, not fatal
        return {**row, "error": f"read: {exc}"}
    dur = len(w) / SR
    if dur < 0.5:
        return {**row, "error": "too short"}
    ts = G["ts"](G["torch"].from_numpy(w), G["vad"], sampling_rate=SR, min_silence_duration_ms=100,
                 speech_pad_ms=30, return_seconds=False)
    vad = [[round(t["start"] / SR, 3), round(t["end"] / SR, 3)] for t in ts]
    if not vad:
        return {**row, "error": "no speech"}
    trim = [round(max(0.0, vad[0][0] - TRIM_KEEP), 3), round(min(dur, vad[-1][1] + TRIM_KEEP), 3)]
    peak = float(np.abs(w).max())
    try:
        lufs = float(G["meter"].integrated_loudness(w.astype(np.float64)))
    except ValueError:
        lufs = float("-inf")
    if not np.isfinite(lufs):
        return {**row, "error": "loudness"}
    return {**row, "seconds": round(dur, 3), "vad": vad, "speech": round(sum(e - s for s, e in vad), 3),
            "trim": trim, "enroll_ok": trim[1] - trim[0] >= ENROLL_MIN, "lufs": round(lufs, 2),
            "peak": round(peak, 4)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", nargs="+", required=True)
    ap.add_argument("--keep", nargs="*", default=[], help="jsonl with id and keep (bool); rows not listed are dropped")
    ap.add_argument("--speaker-map", help="json {speaker: merged identity}")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=32)
    args = ap.parse_args()
    items = [r for m in args.manifest for r in rows(m)]
    if args.keep:
        keep = {r["id"] for k in args.keep for r in rows(k) if r.get("keep")}
        items = [r for r in items if r["id"] in keep]
    if args.speaker_map:
        merged = json.load(open(args.speaker_map))
        for r in items:
            r["source_speaker"] = r["speaker"]
            r["speaker"] = merged.get(r["speaker"], r["speaker"])
    out, errors = [], 0
    with ProcessPoolExecutor(args.workers, initializer=init) as pool:
        for r in pool.map(features, items, chunksize=16):
            if "error" in r:
                errors += 1
            out.append(r)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(args.out, "wt", encoding="utf-8") as stream:
        for r in out:
            stream.write(json.dumps(r, ensure_ascii=False) + "\n")
    ok = [r for r in out if "error" not in r]
    print(json.dumps({"rows": len(out), "errors": errors, "enroll_ok": sum(r["enroll_ok"] for r in ok),
                      "speakers": len({r["speaker"] for r in ok})}))


if __name__ == "__main__":
    main()

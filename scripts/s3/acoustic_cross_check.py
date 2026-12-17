#!/usr/bin/env python3
"""Check expert decision points against an independent acoustic reading of the same two-channel audio.

The acoustic side never sees transcripts or expert labels. Per channel it runs Silero VAD (a TorchScript file, CPU) and
keeps a 32 ms window as that talker's speech only if the channel is louder than the other talker's measured leak into
it: leak is the median level difference while only the other talker speaks (Silero > 0.8 there, < 0.2 here). Windows
become segments (gaps under FILL seconds bridged, pieces under MIN_ON dropped), short segments next to the other
talker's speech count as backchannels, and build_decision_points.derive_events turns them into events.

An expert event agrees when an acoustic event of the same type, for the same user/assistant sides (any side for a
backchannel), lies within MATCH seconds. Each expert event gets an "acoustic" field: the matched type and offset, or
null. The report gives Cohen's kappa over events found by both sides and per-type agreement and miss rates.

    python -I acoustic_cross_check.py --events <out>/events_train.jsonl.gz \
        --smoothconv-dir <smoothconv>/source/hf-cd74b4fca285 --silero-jit silero_vad.jit \
        --output <out>/events_train.checked.jsonl.gz [--workers 16] [--cache-dir <dir>]
"""

import argparse
import collections
import gzip
import importlib.util
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

THR, MARGIN, FILL, MIN_ON, BC_MAX, MATCH = 0.5, 6.0, 0.3, 0.1, 0.6, 0.4
WIN, SR = 512, 16000
HOP = WIN / SR
TYPES = ("turn_take", "pause_hold", "interrupt_yield", "backchannel")

_builder = None
_model = None
_args = None


def builder():
    global _builder
    if _builder is None:
        spec = importlib.util.spec_from_file_location("bdp", Path(__file__).with_name("build_decision_points.py"))
        _builder = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_builder)
    return _builder


def speech_probs(x, sr, chunk_s=60):
    import torch
    from scipy.signal import resample_poly
    if sr != SR:
        x = resample_poly(x, SR, sr)
    n = len(x) // WIN
    per = int(chunk_s * SR / WIN)
    k = -(-n // per)
    pad = np.zeros(k * per * WIN, np.float32)
    pad[:n * WIN] = x[:n * WIN]
    batch = torch.from_numpy(pad.reshape(k, per, WIN))
    _model.reset_states()
    with torch.no_grad():
        out = torch.stack([_model(batch[:, i, :], SR) for i in range(per)], 1)
    return out.reshape(-1).numpy()[:n]


def energy_db(x, sr):
    h = int(sr * HOP)
    n = len(x) // h
    return 10 * np.log10((x[:n * h].reshape(n, h).astype(np.float64) ** 2).mean(1) + 1e-12)


def features(row, chs):
    cache = Path(_args.cache_dir) / (row["clip"].replace("/", "__") + ".npz") if _args.cache_dir else None
    if cache and cache.exists():
        d = np.load(cache)
        return {c: d[f"p{c}"] for c in chs}, {c: d[f"e{c}"] for c in chs}
    import soundfile as sf
    audio, sr = sf.read(Path(_args.smoothconv_dir) / row["audio"], always_2d=True, dtype="float32")
    p = {c: speech_probs(audio[:, c], sr) for c in chs}
    e = {c: energy_db(audio[:, c], sr) for c in chs}
    if cache:
        np.savez(cache, **{f"p{c}": p[c] for c in chs}, **{f"e{c}": e[c] for c in chs})
    return p, e


def segments(mask):
    idx = np.flatnonzero(np.diff(np.r_[0, mask.astype(int), 0]))
    out = []
    for a, b in zip(idx[::2] * HOP, idx[1::2] * HOP):
        if out and a - out[-1][1] < FILL:
            out[-1][1] = b
        else:
            out.append([a, b])
    return [s for s in out if s[1] - s[0] >= MIN_ON]


def acoustic_events(p, e, chs):
    return builder().derive_events(acoustic_segments(p, e, chs)) or []


def acoustic_segments(p, e, chs):
    """Own-speech segments per channel as derive_events tuples (start, end, ch, turn, cues, text)."""
    a, b = chs
    n = min(len(p[a]), len(p[b]), len(e[a]), len(e[b]))
    pa, pb, ea, eb = p[a][:n], p[b][:n], e[a][:n], e[b][:n]
    only_a = (pa > 0.8) & (pb < 0.2) & (ea > eb)
    only_b = (pb > 0.8) & (pa < 0.2) & (eb > ea)
    leak_ab = float(np.median(eb[only_a] - ea[only_a])) if only_a.sum() > 50 else -20.0
    leak_ba = float(np.median(ea[only_b] - eb[only_b])) if only_b.sum() > 50 else -20.0
    masks = {a: (pa > THR) & (ea > eb + leak_ba + MARGIN), b: (pb > THR) & (eb > ea + leak_ab + MARGIN)}
    segs = sorted((s, t, c) for c in chs for s, t in segments(masks[c]))
    labelled = []
    for s, t, c in segs:
        near_other = any(o[2] != c and o[0] < t + 1.0 and o[1] > s - 1.0 for o in segs)
        labelled.append((s, t, c, "backchannel" if t - s < BC_MAX and near_other else None, set(), ""))
    return labelled


def check(line):
    row = json.loads(line)
    chs = sorted({x["user_ch"] for x in row["events"]} | {x["assistant_ch"] for x in row["events"]})
    if len(chs) != 2:
        return row
    p, e = features(row, chs)
    auto = acoustic_events(p, e, chs)
    used = set()
    for x in row["events"]:
        x["acoustic"] = None
        if x["type"] not in TYPES:
            continue
        best = None
        for k, y in enumerate(auto):
            same_side = (y["user_ch"], y["assistant_ch"]) == (x["user_ch"], x["assistant_ch"])
            if k in used or not (same_side or x["type"] == "backchannel"):
                continue
            d = abs(y["t"] - x["t"])
            if d < MATCH and (best is None or d < best[0]):
                best = (d, k)
        if best:
            used.add(best[1])
            x["acoustic"] = {"type": auto[best[1]]["type"], "dt": round(auto[best[1]]["t"] - x["t"], 3)}
    return row


def init(args):
    global _model, _args
    import torch
    torch.set_num_threads(args.threads)
    _model = torch.jit.load(args.silero_jit, map_location="cpu").eval()
    _args = args


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--events", type=Path, required=True)
    parser.add_argument("--smoothconv-dir", type=Path, required=True)
    parser.add_argument("--silero-jit", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--cache-dir")
    args = parser.parse_args()
    if args.cache_dir:
        Path(args.cache_dir).mkdir(parents=True, exist_ok=True)
    with gzip.open(args.events, "rt", encoding="utf-8") as f:
        lines = f.readlines()
    conf = collections.Counter()
    with Pool(args.workers, initializer=init, initargs=(args,)) as pool, \
            gzip.open(args.output, "wt", encoding="utf-8") as out:
        for row in pool.imap(check, lines, chunksize=4):
            for x in row["events"]:
                if x["type"] in TYPES:
                    conf[(x["type"], (x.get("acoustic") or {}).get("type", "missing"))] += 1
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    both = {(t, y): v for (t, y), v in conf.items() if y in TYPES}
    total = sum(both.values())
    po = sum(both.get((t, t), 0) for t in TYPES) / total
    pe = sum(sum(both.get((t, y), 0) for y in TYPES) * sum(both.get((x, t), 0) for x in TYPES)
             for t in TYPES) / total ** 2
    report = {"matched_events": total, "kappa": round((po - pe) / (1 - pe), 4), "per_type": {}}
    for t in TYPES:
        n = sum(v for (x, _), v in conf.items() if x == t)
        report["per_type"][t] = {"expert": n, "agree": round(conf[(t, t)] / n, 4),
                                 "missing": round(conf[(t, "missing")] / n, 4)}
    report["params"] = {"thr": THR, "margin_db": MARGIN, "fill": FILL, "min_on": MIN_ON, "bc_max": BC_MAX,
                        "match": MATCH}
    args.output.with_suffix("").with_suffix(".report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()

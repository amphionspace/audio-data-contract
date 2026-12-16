#!/usr/bin/env python3
"""Room impulse responses with gpuRIR (omni mic).

simulate(room_dims, rt60, src_positions, mic_pos, fs=16000) -> (rirs, delays)
  rirs   : list of 1-D float32 arrays (one per source), common length
  delays : list of int, direct-path delay in samples per source = round(dist / c * fs)
beta from Sabine estimation (uniform wall absorption), Tdiff = att2t(12 dB), Tmax = att2t(40 dB), nb_img = t2n(Tdiff),
as in the gpuRIR examples.

Self-check:  python rir.py --check [--n 200] [--seed 0]
  random rooms L 3-10 x W 3-8 x H 2.5-4 m, RT60 0.2-0.9 s, src-mic 0.5-3 m; reports measured Schroeder (T20 extrapolated
  to 60 dB) RT60 vs target and |argmax of the RIR early part - dist/c*fs|.
"""
import argparse
import json

import numpy as np

C = 343.0


def simulate(room_dims, rt60, src_positions, mic_pos, fs=16000):
    import gpuRIR
    gpuRIR.activateMixedPrecision(False)
    room = np.asarray(room_dims, dtype=np.float64)
    src = np.atleast_2d(np.asarray(src_positions, dtype=np.float64))
    mic = np.atleast_2d(np.asarray(mic_pos, dtype=np.float64))
    beta = gpuRIR.beta_SabineEstimation(room, rt60)
    Tdiff = gpuRIR.att2t_SabineEstimator(12, rt60)
    Tmax = gpuRIR.att2t_SabineEstimator(40, rt60)
    nb_img = gpuRIR.t2n(Tdiff, room)
    rir = gpuRIR.simulateRIR(room, beta, src, mic, nb_img, Tmax, fs, Tdiff=Tdiff, mic_pattern="omni")  # (n_src, 1, T)
    delays = [int(round(np.linalg.norm(s - mic[0]) / C * fs)) for s in src]
    return [rir[i, 0].astype(np.float32) for i in range(len(src))], delays


def schroeder_rt60(h, fs, lo=-5.0, hi=-25.0):
    """RT60 from the Schroeder integral, T20 fit (-5..-25 dB) extrapolated to 60 dB."""
    e = np.cumsum((h.astype(np.float64) ** 2)[::-1])[::-1]
    d = 10 * np.log10(e / e[0] + 1e-30)
    i0, i1 = np.argmax(d <= lo), np.argmax(d <= hi)
    if i1 <= i0 + 5:
        return float("nan")
    slope = np.polyfit(np.arange(i0, i1) / fs, d[i0:i1], 1)[0]
    return -60.0 / slope


def check(n, seed):
    rng = np.random.default_rng(seed)
    fs = 16000
    rows = []
    for _ in range(n):
        room = np.array([rng.uniform(3, 10), rng.uniform(3, 8), rng.uniform(2.5, 4)])
        rt = rng.uniform(0.2, 0.9)
        mic = rng.uniform([0.5, 0.5, 1.0], room - [0.5, 0.5, 1.0])
        mic[2] = rng.uniform(1.0, min(1.8, room[2] - 0.5))
        for _ in range(100):
            d = rng.uniform(0.5, 3.0)
            az = rng.uniform(0, 2 * np.pi)
            src = mic + np.array([d * np.cos(az), d * np.sin(az), rng.uniform(-0.3, 0.3)])
            if np.all(src > 0.3) and np.all(src < room - 0.3):
                break
        else:
            continue
        r, dl = simulate(room, rt, src, mic, fs)
        h = r[0]
        dist = np.linalg.norm(src - mic)
        early = int(0.05 * fs)
        rows.append({"rt_target": rt, "rt_meas": schroeder_rt60(h, fs), "dist": dist,
                     "peak_err": int(np.argmax(np.abs(h[:early]))) - dl[0], "delay": dl[0]})
    t = np.array([x["rt_target"] for x in rows])
    m = np.array([x["rt_meas"] for x in rows])
    ok = ~np.isnan(m)
    rel = (m[ok] - t[ok]) / t[ok]
    pe = np.array([x["peak_err"] for x in rows])
    print(json.dumps({
        "n": len(rows), "rt60_valid": int(ok.sum()),
        "rt60_rel_err_mean": float(rel.mean()), "rt60_rel_err_median": float(np.median(rel)),
        "rt60_rel_err_p5_p95": [float(np.percentile(rel, 5)), float(np.percentile(rel, 95))],
        "rt60_abs_err_median_s": float(np.median(np.abs(m[ok] - t[ok]))),
        "rt60_corr": float(np.corrcoef(t[ok], m[ok])[0, 1]),
        "peak_minus_delay_samples_median": float(np.median(pe)),
        "peak_minus_delay_abs_max": int(np.abs(pe).max()),
        "peak_within_2_samples_frac": float((np.abs(pe) <= 2).mean()),
    }, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    if a.check:
        check(a.n, a.seed)

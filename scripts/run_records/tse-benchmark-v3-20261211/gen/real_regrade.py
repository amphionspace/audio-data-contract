#!/usr/bin/env python3
"""TSE benchmark v4, real part (AF-630, 李煦 12-14): the v3 windows with a lighter degraded enrollment.

Only the enroll_degraded condition changes. Its room keeps the v3 size and RT60; the v3 manifest does not keep the
microphone and source positions, so both are drawn anew (rng seeded per window), the source at build.DISTANCE_V4
from the microphone. The noise keeps its type with newly drawn clips, at the v3 SNR + build.SNR_SHIFT_V4. The input
is the released original-condition enrollment, and the record keeps the full room, the noise clips and the room
response (rir/<window_id>.npz), so this condition reproduces exactly from the released files. Mixtures and original
enrollments are symlinked from the v3 set.

    python real_regrade.py --base-dir ../release/real-zh --out ../release/real-zh-v4 --noise noise-pool.json
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402

SR = build.SR


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--noise", required=True)
    ap.add_argument("--seed", default="20261215")
    ap.add_argument("--backend", default="gpurir", choices=["gpurir", "pra"])
    args = ap.parse_args()
    base, out = Path(args.base_dir).resolve(), Path(args.out)
    recs = list(build.rows(base / "manifest.jsonl"))
    noise = json.loads(Path(args.noise).read_text())["pool"]
    original = {r["window_id"]: r for r in recs if r["condition"] == "original"}
    new = []
    for r in recs:
        if r["condition"] == "original":
            for k in ("mixture", "enrollment"):
                dst = out / r[k]
                if not dst.is_symlink():
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.symlink_to(base / r[k])
            new.append(r)
            continue
        assert r["condition"] == "enroll_degraded", r["id"]
        orig = original[r["window_id"]]
        rng = random.Random(f"{args.seed}:{r['window_id']}")
        dims = r["enroll_room"]["dims"]
        mic = [round(rng.uniform(0.5, dims[0] - 0.5), 3), round(rng.uniform(0.5, dims[1] - 0.5), 3),
               round(rng.uniform(0.8, 1.5), 3)]
        room = build.regrade_room(rng, {"dims": dims, "rt60": r["enroll_room"]["rt60"], "mic": mic}, 1)
        enroll = build.read_segment(base / orig["enrollment"])
        nspec = build.sample_noise(rng, noise, [r["enroll_noise"]], len(enroll) / SR)
        nspec["snr_db"] = round(r["enroll_snr_db"] + build.SNR_SHIFT_V4, 2)
        rir = out / "rir" / f"{r['window_id']}.npz"
        if not rir.exists():
            f, d, meta = build.room_rirs(room, args.backend)
            rir.parent.mkdir(parents=True, exist_ok=True)
            np.savez(rir, meta=json.dumps(meta), full=f[0], direct=d[0])
        z = np.load(rir)
        meta = json.loads(str(z["meta"]))
        deg, _ = build.add_noise(build.conv(enroll, z["full"], len(enroll)), nspec)
        deg = build.fade_out(deg.astype(np.float32))
        deg *= min(1.0, build.PEAK / max(float(np.abs(deg).max()), 1e-9))
        build.write_wav(out / r["enrollment"], deg)
        new.append({**r, "enroll_seconds": round(len(deg) / SR, 3), "enroll_snr_db": nspec["snr_db"],
                    "enroll_room": {**room, **{k: meta[0][k] for k in ("rt60_measured", "rt60_input") if k in meta[0]}},
                    "enroll_noise_parts": nspec["parts"], "enroll_input": orig["enrollment"]})
    build.write_jsonl(out / "manifest.jsonl", new)
    (out / "regrade-args.json").write_text(json.dumps({**vars(args), "base_dir": str(base), "generator": "v4",
                                                       "distance_m": build.DISTANCE_V4,
                                                       "snr_shift_db": build.SNR_SHIFT_V4}, indent=1))
    deg = [r for r in new if r["condition"] == "enroll_degraded"]
    print(json.dumps({"records": len(new), "regraded": len(deg),
                      "distance_max": max(r["enroll_room"]["distances"][0] for r in deg),
                      "snr": [min(r["enroll_snr_db"] for r in deg), max(r["enroll_snr_db"] for r in deg)]}))


if __name__ == "__main__":
    main()

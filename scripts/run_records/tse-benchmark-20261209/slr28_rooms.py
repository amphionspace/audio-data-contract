"""Room table and per-RIR source distance for the SLR28 simulated RIRs.

Per room: size from room_info, absorption, measured RT60 (median Schroeder T20 x3 over its RIRs).
Per RIR: direct-path delay (first sample within 6 dB of the peak) -> source-receiver distance at 343 m/s.
Usage: python slr28_rooms.py OUT_DIR
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf

S = Path("/workspace/data/datasets/sim_rir_slr28/source/noise+rir-be5431a4/datasets/impulse_responses/SLR28/"
         "RIRS_NOISES/simulated_rirs")
C = 343.0


def t60(h, sr):
    h = h[np.argmax(np.abs(h)):]
    e = np.cumsum((h ** 2)[::-1])[::-1]
    edc = 10 * np.log10(e / e[0] + 1e-20)
    below5, below25 = np.where(edc <= -5)[0], np.where(edc <= -25)[0]
    return float("nan") if not len(below5) or not len(below25) else 3 * (below25[0] - below5[0]) / sr


def room(args):
    kind, name, info = args
    rirs = []
    for p in sorted((S / kind / name.split("-", 1)[1]).glob("*.wav")):
        h, sr = sf.read(p, dtype="float32")
        a = np.abs(h)
        first = int(np.argmax(a >= a.max() * 0.5))
        rirs.append({"path": str(p), "distance_m": round(first / sr * C, 3), "rt60": round(t60(h, sr), 3)})
    L, W, H, rx, ry, rz, alpha = info
    return {"room": name, "set": kind, "length": L, "width": W, "height": H, "area": round(L * W, 2),
            "volume": round(L * W * H, 2), "absorption": alpha, "receiver": [rx, ry, rz],
            "rt60": round(float(np.nanmedian([r["rt60"] for r in rirs])), 3), "n_rirs": len(rirs), "rirs": rirs}


def main(out):
    jobs = []
    for kind in ("smallroom", "mediumroom", "largeroom"):
        for line in open(S / kind / "room_info"):
            f = line.split()
            if f:
                jobs.append((kind, f[0], [float(x) for x in f[1:8]]))
    with ProcessPoolExecutor(16) as ex:
        rooms = list(ex.map(room, jobs))
    with open(Path(out) / "slr28-rooms.json", "w") as f:
        json.dump(rooms, f)
    for kind in ("smallroom", "mediumroom", "largeroom"):
        rs = [r for r in rooms if r["set"] == kind]
        a = np.array([r["area"] for r in rs]); t = np.array([r["rt60"] for r in rs])
        d = np.array([x["distance_m"] for r in rs for x in r["rirs"]])
        print(kind, len(rs), "area p10/50/90 %.0f/%.0f/%.0f" % tuple(np.percentile(a, [10, 50, 90])),
              "rt60 p10/50/90 %.2f/%.2f/%.2f" % tuple(np.percentile(t, [10, 50, 90])),
              "dist p10/50/90 %.2f/%.2f/%.2f" % tuple(np.percentile(d, [10, 50, 90])))


if __name__ == "__main__":
    main(sys.argv[1])

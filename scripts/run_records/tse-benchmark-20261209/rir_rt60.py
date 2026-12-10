"""RT60 (Schroeder T20 x3) and source room type of each RIR in the ts_benchmark noise/RIR cache.
Usage: python rir_rt60.py CACHE_DIR OUT_TSV"""
import json, sys
from pathlib import Path
import numpy as np, soundfile as sf

def t60(h, sr):
    h = h[np.argmax(np.abs(h)):]
    e = np.cumsum((h ** 2)[::-1])[::-1]
    edc = 10 * np.log10(e / e[0] + 1e-20)
    try:
        i5 = np.where(edc <= -5)[0][0]; i25 = np.where(edc <= -25)[0][0]
    except IndexError:
        return float("nan")
    return 3 * (i25 - i5) / sr

cache = Path(sys.argv[1])
rows = []
for m in json.load(open(cache / "manifest.json")):
    if not m["path"].startswith("rir/"):
        continue
    w, sr = sf.read(cache / m["path"], dtype="float32")
    if w.ndim > 1:
        w = w[:, 0]
    src = m["source"].split("RIRS_NOISES/")[-1]
    rows.append((m["id"], m["pool"], round(t60(w, sr), 3), src))
with open(sys.argv[2], "w") as f:
    f.write("id\tpool\trt60\tsource\n")
    for r in rows:
        f.write("\t".join(map(str, r)) + "\n")
import collections
by = collections.defaultdict(list)
for _, p, t, _ in rows:
    by[p].append(t)
for p, v in sorted(by.items()):
    v = np.array([x for x in v if x == x])
    print(p, len(v), "rt60 p10/p50/p90 = %.2f/%.2f/%.2f" % tuple(np.percentile(v, [10, 50, 90])))

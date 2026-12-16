"""sha256 of every synthetic-part input file referenced by the release plans: of the file bytes, and of the float32
samples exactly as gen/build.py read_segment() hands them to the renderer (so users can check their regenerated /
downloaded inputs before rendering). Output: repro/input_hashes.json {category: [{path,start,end,sha256_file,sha256_f32,n}]}"""
import json, hashlib, math, sys, numpy as np, soundfile as sf
from multiprocessing import Pool
from scipy.signal import resample_poly
V = "/workspace/workspace/mingdong/data/amphiondata/tse-benchmark-v3-20261211"
SR = 16000
def rs(path, start, end):
    info = sf.info(path)
    a = int(round((start or 0.0) * info.samplerate)); b = None if end is None else int(round(end * info.samplerate))
    w, sr = sf.read(path, start=a, stop=b, dtype="float32", always_2d=False)
    if w.ndim > 1: w = w.mean(axis=1)
    if sr != SR:
        g = math.gcd(sr, SR); w = resample_poly(w, SR // g, sr // g).astype(np.float32)
    return w
def one(a):
    cat, p, s, e = a
    try:
        w = rs(p, s, e); return cat, dict(path=p, start=s, end=e, sha256_file=hashlib.sha256(open(p, "rb").read()).hexdigest(), sha256_f32=hashlib.sha256(w.tobytes()).hexdigest(), n=len(w))
    except Exception as ex: return cat, dict(path=p, start=s, end=e, error=repr(ex))
if __name__ == "__main__":
    u = json.load(open(V + "/repro/used_inputs.json"))
    jobs = [(c, p, s, e) for c, v in u.items() for p, s, e in v]
    out = {}
    with Pool(12) as pool:
        for c, r in pool.imap_unordered(one, jobs, chunksize=8): out.setdefault(c, []).append(r)
    json.dump(out, open(V + "/repro/input_hashes.json", "w"))
    print({c: (len(v), sum("error" in r for r in v)) for c, v in out.items()})

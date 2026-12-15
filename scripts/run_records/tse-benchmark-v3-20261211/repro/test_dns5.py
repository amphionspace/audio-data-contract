"""Regenerate DNS5 noise clips from the raw DNS-Challenge-5 tar.bz2 (same code as prepare_training_noise.py:noise_job)
and compare sample-wise with the stored dns5_noise_train FLAC. Args: archive-name pool n_members"""
import sys, io, tarfile, hashlib, math, os, numpy as np, soundfile as sf, scipy
from scipy.signal import resample_poly
SR = 16000
arch, pool, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
ROOT = "/workspace/data/datasets/dns5_noise_train/source/v1-20261016/audio/"
def to16(w, sr):
    if w.ndim > 1: w = w.mean(axis=1)
    if sr != SR:
        g = math.gcd(sr, SR); w = resample_poly(w, SR // g, sr // g)
    return w.astype(np.float32)
res = []
with tarfile.open("/workspace/data/DATA-TTS/dns5/" + arch, "r|bz2") as tar:
    for m in tar:
        if not m.isfile() or not m.name.endswith(".wav"): continue
        cid = f"{pool}-{hashlib.sha256(f'{arch}/{m.name}'.encode()).hexdigest()[:12]}"
        p = f"{ROOT}{pool}/{cid}.flac"
        raw, sr = sf.read(io.BytesIO(tar.extractfile(m).read()), dtype="float32")
        info = (sr, raw.shape)
        if not os.path.exists(p): res.append((m.name, cid, "NO-STORED-FILE (excluded or silent)", info)); 
        else:
            w = to16(raw, sr)[: 30 * SR]
            rms = float(np.sqrt(np.mean(w.astype(np.float64) ** 2)))
            y = np.clip(w * (10 ** (-30.0 / 20) / rms), -1, 1)
            b = io.BytesIO(); sf.write(b, y, SR, format="FLAC", subtype="PCM_16"); b.seek(0)
            q = sf.read(b, dtype="float32")[0]; s = sf.read(p, dtype="float32")[0]
            res.append((m.name, cid, bool(len(q) == len(s) and np.array_equal(q, s)), info))
        if sum(1 for r in res if r[2] is True or r[2] is False) >= n or len(res) > 400: break
print("scipy", scipy.__version__)
print('scanned',len(res),'members'); [print(r) for r in res if r[2] is True or r[2] is False]; print('not-stored (benchmark-excluded):',sum(1 for r in res if isinstance(r[2],str)))

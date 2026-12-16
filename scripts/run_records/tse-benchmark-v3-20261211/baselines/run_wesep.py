#!/usr/bin/env python3
"""WeSep (2024 BSRNN+ECAPA, VoxCeleb1) runner. tsv (id<TAB>mixture<TAB>enrollment) -> <out-dir>/<id>.wav
(16 kHz mono PCM_16, trimmed/zero-padded to the mixture length, peak-normalised to 0.9 like the wesep CLI unless --no-norm).
Resumable, --shard i/n (rows i, i+n, ...). Writes timing.<i>of<n>.json.
  CUDA_VISIBLE_DEVICES=5 python run_wesep.py --tsv list.tsv --out-dir out --shard 0/1
"""
import argparse, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [f"{HERE}/src/wesep_2024", f"{HERE}/src/wespeaker"]
import types
for _m in ("umap", "hdbscan"):  # imported by wespeaker.cli (diarization), unused for TSE inference
    sys.modules[_m] = types.ModuleType(_m)
import numpy as np, soundfile as sf, torch, torchaudio
from wesep.cli.extractor import Extractor
SR = 16000

def load16(p):
    w, sr = sf.read(p, dtype="float32")
    if w.ndim > 1: w = w.mean(1)
    w = torch.from_numpy(w)[None]
    if sr != SR: w = torchaudio.functional.resample(w, sr, SR)
    return w

ap = argparse.ArgumentParser()
ap.add_argument("--tsv", required=True); ap.add_argument("--out-dir", required=True)
ap.add_argument("--shard", default="0/1"); ap.add_argument("--device", default="cuda:0")
ap.add_argument("--model-dir", default=f"{HERE}/checkpoints/english")
ap.add_argument("--no-norm", action="store_true")
a = ap.parse_args()
i, n = map(int, a.shard.split("/"))
rows = [l.rstrip("\n").split("\t")[:3] for l in open(a.tsv) if l.strip()][i::n]
os.makedirs(a.out_dir, exist_ok=True)
mp = f"{a.out_dir}/timing.{i}of{n}.json"
timing = json.load(open(mp)) if os.path.exists(mp) else {}
todo = [r for r in rows if not os.path.exists(f"{a.out_dir}/{r[0]}.wav")]
print(f"shard {i}of{n}: {len(rows)} rows, {len(todo)} todo", flush=True)
if todo:
    ex = Extractor(a.model_dir); ex.set_device(a.device); ex.set_output_norm(not a.no_norm)
    def run(mp_, ep):
        mix, enr = load16(mp_), load16(ep)
        torch.cuda.synchronize(); t0 = time.time()
        out = ex.extract_speech_from_pcm(mix, SR, enr, SR)[0].numpy()
        torch.cuda.synchronize(); t = time.time() - t0
        N = mix.shape[1]
        out = out[:N] if len(out) >= N else np.pad(out, (0, N - len(out)))
        return out, N / SR, t
    run(todo[0][1], todo[0][2])  # warmup
    torch.cuda.reset_peak_memory_stats()
    for k, (uid, mp_, ep) in enumerate(todo):
        out, dur, t = run(mp_, ep)
        sf.write(f"{a.out_dir}/{uid}.wav.tmp", out, SR, subtype="PCM_16", format="WAV")
        os.replace(f"{a.out_dir}/{uid}.wav.tmp", f"{a.out_dir}/{uid}.wav")
        timing[uid] = {"duration": dur, "compute": t, "rtf": t / dur}
        if (k + 1) % 50 == 0 or k + 1 == len(todo):
            json.dump(timing, open(mp, "w")); print(f"{k+1}/{len(todo)}", flush=True)
    T = list(timing.values())
    print(f"peak GPU mem (torch allocated) {torch.cuda.max_memory_allocated()/2**30:.2f} GiB, reserved {torch.cuda.max_memory_reserved()/2**30:.2f} GiB")
    print(f"RTF {sum(t['compute'] for t in T)/sum(t['duration'] for t in T):.4f} over {len(T)}")

#!/usr/bin/env python3
"""LTR-STSE runner. tsv (id<TAB>mixture<TAB>enrollment) -> <out-dir>/<id>.wav (16 kHz mono, PCM_16, mixture length).
Resumable (skips existing wavs), sharded (--shard i/n takes rows i, i+n, ...). Per-shard text/timing json.
  CUDA_VISIBLE_DEVICES=5 python run_ltr.py --tsv list.tsv --out-dir out/offline --chunk-size offline --shard 0/1
"""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np, soundfile as sf, torch, torchaudio
from ltr_tse.model import CHUNK_PRESETS, SR, StreamingTSE, prepare_enrollment

def load16(p):
    w, sr = sf.read(p, dtype="float32")
    if w.ndim > 1: w = w.mean(1)
    if sr != SR: w = torchaudio.functional.resample(torch.from_numpy(w), sr, SR).numpy()
    return w

ap = argparse.ArgumentParser()
ap.add_argument("--tsv", required=True); ap.add_argument("--out-dir", required=True)
ap.add_argument("--chunk-size", default="offline", help="offline | 80|160|400|560|800|2000")
ap.add_argument("--shard", default="0/1"); ap.add_argument("--device", default="cuda:0")
ap.add_argument("--precision", default="fp32", choices=["fp32", "bf16"])
ap.add_argument("--ckpt", default=f"{HERE}/checkpoints")
ap.add_argument("--asr", default=f"{HERE}/models/Qwen3-ASR-0.6B")
ap.add_argument("--tts", default=f"{HERE}/models/Qwen3-TTS-12Hz-0.6B-Base")
a = ap.parse_args()
i, n = map(int, a.shard.split("/"))
C, L = (0, 0) if a.chunk_size == "offline" else CHUNK_PRESETS[int(a.chunk_size)]
rows = [l.rstrip("\n").split("\t")[:3] for l in open(a.tsv) if l.strip()][i::n]
os.makedirs(a.out_dir, exist_ok=True)
tag = f"{i}of{n}"; tp, mp = f"{a.out_dir}/text.{tag}.json", f"{a.out_dir}/timing.{tag}.json"
texts = json.load(open(tp)) if os.path.exists(tp) else {}
timing = json.load(open(mp)) if os.path.exists(mp) else {}
todo = [r for r in rows if not os.path.exists(f"{a.out_dir}/{r[0]}.wav")]
print(f"shard {tag}: {len(rows)} rows, {len(todo)} todo, chunk={a.chunk_size}", flush=True)
if todo:
    model = StreamingTSE(a.ckpt, a.asr, a.tts, a.precision, a.device)
    model.warmup(load16(todo[0][1]), prepare_enrollment(load16(todo[0][2])), C, L)
    torch.cuda.reset_peak_memory_stats()
    for k, (uid, mp_, ep) in enumerate(todo):
        mix = load16(mp_)
        wav, text, t = model.extract(mix, prepare_enrollment(load16(ep)), C, L)
        assert len(wav) == len(mix), (uid, len(wav), len(mix))
        sf.write(f"{a.out_dir}/{uid}.wav.tmp", wav, SR, subtype="PCM_16", format="WAV")
        os.replace(f"{a.out_dir}/{uid}.wav.tmp", f"{a.out_dir}/{uid}.wav")
        texts[uid], timing[uid] = text, t
        if (k + 1) % 20 == 0 or k + 1 == len(todo):
            json.dump(texts, open(tp, "w"), ensure_ascii=False); json.dump(timing, open(mp, "w"))
            print(f"{k+1}/{len(todo)}", flush=True)
    print(f"peak GPU mem (torch allocated) {torch.cuda.max_memory_allocated()/2**30:.2f} GiB, reserved {torch.cuda.max_memory_reserved()/2**30:.2f} GiB")
    T = list(timing.values())
    print(f"RTF {sum(t['compute'] for t in T)/sum(t['duration'] for t in T):.3f}, mean first-packet {np.mean([t['first_packet'] for t in T]):.3f}s over {len(T)}")

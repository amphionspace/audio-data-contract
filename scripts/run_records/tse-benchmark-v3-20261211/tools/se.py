#!/usr/bin/env python3
"""DeepFilterNet3 speech enhancement.

in jsonl rows: {id, path, start?, end?} (seconds within path); out dir gets <id>.wav (16 kHz mono, float32 wav);
out jsonl rows: the input row plus `se_path` (and `dur`). Resumable: ids already in the out jsonl are skipped.
Audio is resampled to 48 kHz for DeepFilterNet3 (its native rate) and the result back to 16 kHz.
"""
import argparse
import json
import os
import sys
import time
import types
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def _shim_torchaudio():
    """deepfilternet imports torchaudio.backend.common.AudioMetaData, removed in torchaudio >= 2.1."""
    import torchaudio
    try:
        import torchaudio.backend.common  # noqa
    except Exception:
        m = types.ModuleType("torchaudio.backend.common")
        m.AudioMetaData = getattr(torchaudio, "AudioMetaData", type("AudioMetaData", (), {}))
        b = types.ModuleType("torchaudio.backend")
        b.common = m
        sys.modules["torchaudio.backend"] = b
        sys.modules["torchaudio.backend.common"] = m
        torchaudio.backend = b


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--out", required=True, help="output jsonl")
    ap.add_argument("--io-threads", type=int, default=8)
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    rows = [json.loads(l) for l in open(args.inp) if l.strip()]
    done = {json.loads(l)["id"] for l in open(args.out)} if os.path.exists(args.out) else set()
    todo = [r for r in rows if r["id"] not in done]
    print(f"{len(rows)} rows, {len(todo)} to do", flush=True)

    import torch
    torch.set_num_threads(2)  # default (all cores) is ~30x slower on a busy host
    _shim_torchaudio()
    import torchaudio.functional as AF
    from df.enhance import enhance, init_df
    from screen import load
    model, df_state, _ = init_df()  # DeepFilterNet3 (default), loaded on GPU when CUDA is visible
    sr = df_state.sr()
    dev = next(model.parameters()).device
    print("DF device", dev, "sr", sr, flush=True)

    def read(r):
        return load(r["path"], r.get("start"), r.get("end"))

    t0 = time.time()
    fout = open(args.out, "a")
    with ThreadPoolExecutor(args.io_threads) as tp, torch.no_grad():
        for n, (r, w) in enumerate(zip(todo, tp.map(read, todo))):
            try:
                x = AF.resample(torch.from_numpy(w)[None], 16000, sr)
                y = enhance(model, df_state, x, pad=True)
                y = AF.resample(y.float().cpu(), sr, 16000)[0].numpy()
                p = os.path.abspath(os.path.join(args.out_dir, f"{r['id']}.wav"))
                sf.write(p, y, 16000, subtype="FLOAT")
                fout.write(json.dumps({**r, "se_path": p, "dur": len(y) / 16000}, ensure_ascii=False) + "\n")
            except Exception as ex:
                fout.write(json.dumps({**r, "error": f"{type(ex).__name__}: {ex}"}, ensure_ascii=False) + "\n")
            if (n + 1) % 100 == 0:
                fout.flush()
                print(f"{n + 1}/{len(todo)} {(n + 1) / (time.time() - t0):.1f} utt/s", flush=True)
    fout.close()
    print(f"done {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()

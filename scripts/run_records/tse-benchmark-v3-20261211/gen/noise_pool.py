#!/usr/bin/env python3
"""Noise pool of the TSE v3 synthetic part (scheme section 3): MUSAN noise, MUSAN music without vocals, DNS5 noise
(AudioSet + Freesound), babble (noise_open/babble_synth test, per language).

This MUSAN copy has no ANNOTATIONS files, so vocals are found with the AudioSet AST tagger on 10 s windows: a music
window is kept only if every voice class (singing, speech, choir, rap, ...) stays below --voice-threshold.

    CUDA_VISIBLE_DEVICES=0 python noise_pool.py --out noise-pool.json
"""

from __future__ import annotations

import argparse
import gzip
import json
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 16000
MUSAN = "/workspace/data/datasets/musan/versions/legacy-20260804"
DNS5 = "/workspace/data/datasets/dns5_noise_train/source/v1-20261016/recordings"
BABBLE = Path("/workspace/data/datasets/noise_open/babble_synth")
AST = "/workspace/data/models/ast-audioset-10-10-0.4593"
VOICE = ["Speech", "Male speech, man speaking", "Female speech, woman speaking", "Child speech, kid speaking",
         "Conversation", "Narration, monologue", "Babbling", "Singing", "Choir", "Yodeling", "Chant", "Mantra",
         "Male singing", "Female singing", "Child singing", "Synthetic singing", "Rapping", "Humming",
         "Vocal music", "A capella", "Beatboxing", "Whispering", "Shout", "Yell", "Speech synthesizer"]
WINDOW = 10.0


def recordings(path):
    with gzip.open(path, "rt") as stream:
        for line in stream:
            r = json.loads(line)
            yield r["sources"][0]["source"], float(r["duration"])


def music_windows(threshold, batch=32):
    import torch
    from transformers import ASTFeatureExtractor, ASTForAudioClassification

    fe = ASTFeatureExtractor.from_pretrained(AST)
    model = ASTForAudioClassification.from_pretrained(AST).cuda().eval().half()
    voice = [i for i, name in model.config.id2label.items() if name in VOICE]
    assert len(voice) >= 20, [model.config.id2label[i] for i in voice]
    files = list(recordings(f"{MUSAN}/music_recordings/musan_recordings_music.jsonl.gz"))
    jobs = [(p, s) for p, d in files for s in np.arange(0.0, d - WINDOW + 1e-6, WINDOW)]
    kept, scores = [], []
    for i in range(0, len(jobs), batch):
        chunk = jobs[i:i + batch]
        wavs = [sf.read(p, start=int(s * SR), stop=int((s + WINDOW) * SR), dtype="float32")[0] for p, s in chunk]
        x = fe(wavs, sampling_rate=SR, return_tensors="pt")["input_values"].cuda().half()
        with torch.no_grad():
            prob = torch.sigmoid(model(x).logits.float())[:, voice].max(1).values.cpu().numpy()
        for (p, s), v in zip(chunk, prob):
            scores.append(float(v))
            if v < threshold:
                kept.append({"path": p, "start": float(s), "end": float(s + WINDOW), "voice": round(float(v), 4)})
    return kept, {"windows": len(jobs), "kept": len(kept), "files": len(files),
                  "files_with_kept": len({k["path"] for k in kept}),
                  "voice_quantiles": np.quantile(scores, [0.1, 0.5, 0.9]).round(3).tolist()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--voice-threshold", type=float, default=0.1)
    args = ap.parse_args()
    pool, stats = {}, {}
    pool["musan_noise"] = [{"path": p, "start": 0.0, "end": d}
                           for p, d in recordings(f"{MUSAN}/noise_recordings/musan_recordings_noise.jsonl.gz")]
    pool["musan_music"], stats["musan_music"] = music_windows(args.voice_threshold)
    pool["dns5"] = [{"path": p, "start": 0.0, "end": d} for name in ("audioset", "freesound")
                    for p, d in recordings(f"{DNS5}/dns5_{name}_recordings.jsonl.gz")]
    for lang in ("zh", "en"):
        pool[f"babble_{lang}"] = [{"path": str(p), "start": 0.0, "end": float(sf.info(p).duration)}
                                  for p in sorted((BABBLE / lang / "test").glob("*.flac"))]
    stats.update({k: len(v) for k, v in pool.items() if k != "musan_music"})
    stats["voice_threshold"] = args.voice_threshold
    Path(args.out).write_text(json.dumps({"stats": stats, "pool": pool}, ensure_ascii=False))
    print(json.dumps(stats))


if __name__ == "__main__":
    main()

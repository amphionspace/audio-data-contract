# TSE benchmark v3 baselines (AF-630, T6): LTR-STSE and WeSep
Set up 2026-12-11. Both run on one GPU (use `CUDA_VISIBLE_DEVICES=<n>`); input tsv = `id<TAB>mixture.wav<TAB>enrollment.wav`; output `<out-dir>/<id>.wav` (16 kHz mono PCM_16, exactly mixture length), resumable (existing wavs skipped, atomic writes), `--shard i/n` takes rows i, i+n, ... Run one process per GPU with the same out-dir (per-shard `timing.<i>of<n>.json`; LTR also `text.<i>of<n>.json`). "Original mixture" baseline needs no code.

## LTR-STSE  (`ltr/`)
- Env: `source ltr/.venv/bin/activate` (py3.11, torch 2.10.0+cu128, transformers 4.57.6, qwen-tts 0.1.1 --no-deps; driver 580 / CUDA 13.0 OK). Rebuild: `scripts/ltr_env.sh`.
- Run (offline / 560 ms):
  `cd ltr; HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=5 .venv/bin/python run_ltr.py --tsv L.tsv --out-dir OUT --chunk-size offline --shard 0/1`
  `--chunk-size 560` (also 80/160/400/800/2000). Default fp32 (paper setting). Enrollment: model uses first 5 s (library `prepare_enrollment`).
- Checkpoints (local, passed as --ckpt/--asr/--tts defaults): `ltr/checkpoints` = HF `eelx/LTR-STSE` (model.safetensors 3.1 GB, via hf-mirror.com); `ltr/models/Qwen3-ASR-0.6B` = `Qwen/Qwen3-ASR-0.6B`, `ltr/models/Qwen3-TTS-12Hz-0.6B-Base` = `Qwen/Qwen3-TTS-12Hz-0.6B-Base` (both via ModelScope, same repo names; `scripts/ltr_dl.py`, `scripts/ltr_dl_ms.py`).
- License: code MIT; LTR-STSE weights **CC-BY-NC-4.0** (HF card); Qwen3-ASR / Qwen3-TTS Apache-2.0. Non-commercial weights: fine for internal benchmark, check before any redistribution of outputs/weights.
- Repo copy is `tools/ltr-repo` unmodified; `run_ltr.py` is the only added file.

## WeSep  (`wesep/`)
- Pretrained checkpoints: the master branch (v0.1, 2026-11) has NO released pretrained models ("coming soon"). The only released TSE checkpoint is on the `wesep_2024` branch: `bsrnn_ecapa_vox1.tar.gz` (BSRNN + ECAPA-TDNN512 speaker encoder, English, trained on VoxCeleb1 online mixing, 16 kHz, 262 MB, sha256 a129b824...). Source: https://www.modelscope.cn/datasets/wenet/wesep_pretrained_models (`resolve/master/bsrnn_ecapa_vox1.tar.gz`; the CLI's hard-coded URL). Only candidate, hence "best" by default; HF only has an unrelated spatial model (Kevin1Yu/WeSep_spatial). Local: `wesep/checkpoints/english/{config.yaml,avg_model.pt}`.
- Code: `wesep/src/wesep_2024` (github wenet-e2e/wesep @ 4c899c4, branch wesep_2024) + `wesep/src/wespeaker` (wenet-e2e/wespeaker @ 5807190, pinned by that branch; used via PYTHONPATH, only the ECAPA definition is needed). Fresh git clones, not modified.
- Env: `source wesep/.venv/bin/activate` (py3.10, torch 2.10.0+cu128 instead of the pinned 1.12; deps in `scripts/wesep_env.sh`). `run_wesep.py` stubs `umap`/`hdbscan` (unused import in wespeaker diarization).
- Run: `cd wesep; CUDA_VISIBLE_DEVICES=5 .venv/bin/python run_wesep.py --tsv L.tsv --out-dir OUT --shard 0/1` (full enrollment is used; output peak-normalised to 0.9 as in the wesep CLI; `--no-norm` to disable). Whole utterance in one forward pass (no chunking).
- License: code Apache-2.0 (both repos); checkpoint: ModelScope dataset card says Apache-2.0 (no separate model card).

## Sanity test (10 target-present samples, v2 + en-v2; `test10/`, regenerate: `scripts/run_test10.sh`)
GPU 5 was shared with other jobs (~37-41 GB already used, other load), so RTF is indicative. RTF = compute / audio duration, model forward only (excl. file IO), after warmup. Memory = torch peak allocated (reserved), excluding CUDA context (~0.5 GB).

| system | RTF | peak GPU mem |
|---|---|---|
| LTR offline | 0.34 | 8.8 GiB (10.1 reserved) |
| LTR 560 ms | 0.39 (first-packet latency 0.82 s) | 8.3 GiB (8.7) |
| WeSep BSRNN | 0.13 | 1.2 GiB (2.0) |
Rough cost: LTR ~0.4 s compute per audio second per GPU (+ ~1-2 min model load; python startup was slow on this loaded host).

All outputs: 16 kHz, mono, length == mixture, no clipping, sane level (WeSep peak 0.9; LTR rms -25 to -49 dBFS, see sanity_sisdr.txt).
SI-SDR vs target_direct (dB, sanity only; LTR is generative so not sample-aligned, scheme says not to use SI-SDR): mean mixture -4.78, LTR offline -32.46, LTR 560 -21.02, WeSep -3.83. Per-sample table: `test10/sanity_sisdr.txt`.

## Findings / cautions
- **Superseded by the full v3 run (`../eval/RESULTS.md`): LTR does not fail on zh** (zh synthetic macro CER 0.51 vs WeSep 0.56 vs mixture 0.93; zh real CER 0.61 vs WeSep 0.81). The 10-sample note below is kept for the record.
- LTR-STSE is English-trained (Libri2Mix): on the 4 zh samples the recognised text is empty, romanised pinyin or English hallucination (offline mode loops "I think I think ..."). Expect it to fail on zh sets; report that as a result, not a bug. On English samples the 560 ms text partially matches the target (e.g. "and we'll take him on board count" vs "you will take me on board count will you not"), offline mode drifts on some babble samples.
- LTR offline output is near-silent (peak 0.01-0.07) on 2 samples (low-SNR/babble), 560 ms gives audible output; check output energy in the real eval.
- WeSep (VoxCeleb1-trained BSRNN) barely improves over the mixture on this hard set (mean -3.8 vs -4.8 dB; +15.7 dB on the easy zh near-noise case, worse on large-crowd). It is an English, small-data model and also trained without reverb/noise (reverb_prob 0, noise_prob 0 in config).
- Network: the 7890 proxy gave ~0.5 MB/s (shared); torch/PyPI came from Aliyun mirrors direct, HF weights via hf-mirror.com (rate-limited for the Qwen repos, so those came from ModelScope).
- Logs: `../logs/{ltr_env,wesep_env,ltr_dl,ltr_dl_ms,test10}.log`.

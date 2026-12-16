#!/bin/bash
# WeSep (wesep_2024 branch) env. Modern torch (2.10/cu128) instead of the pinned 1.12: the code only needs plain torch/torchaudio; wespeaker installed --no-deps (only its model definitions are used).
set -e
unset https_proxy HTTPS_PROXY http_proxy HTTP_PROXY ALL_PROXY all_proxy
export UV_HTTP_TIMEOUT=1200 UV_DEFAULT_INDEX=https://mirrors.aliyun.com/pypi/simple
cd /workspace/workspace/mingdong/data/amphiondata/tse-benchmark-v3-20261211/baselines/wesep
uv venv --python 3.10 .venv
. .venv/bin/activate
uv pip install torch==2.10.0 torchaudio==2.10.0 -f https://mirrors.aliyun.com/pytorch-wheels/cu128
uv pip install numpy scipy soundfile pyyaml tqdm librosa fire kaldiio silero-vad auraloss torchmetrics fast_bss_eval thop h5py einops
echo ENV_DONE
uv pip install --python .venv/bin/python onnxruntime  # needed by wespeaker.cli import chain

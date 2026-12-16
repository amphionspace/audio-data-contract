#!/bin/bash
# Direct (no proxy) via Aliyun mirrors: the 7890 proxy was ~0.5 MB/s shared; mirrors give ~15 MB/s.
set -e
unset https_proxy HTTPS_PROXY http_proxy HTTP_PROXY ALL_PROXY all_proxy
export UV_HTTP_TIMEOUT=1200 UV_DEFAULT_INDEX=https://mirrors.aliyun.com/pypi/simple
cd /workspace/workspace/mingdong/data/amphiondata/tse-benchmark-v3-20261211/baselines/ltr
. .venv/bin/activate
uv pip install torch==2.10.0 torchaudio==2.10.0 -f https://mirrors.aliyun.com/pytorch-wheels/cu128
uv pip install -r requirements.txt
uv pip install qwen-tts==0.1.1 --no-deps
uv pip install "huggingface-hub[cli]"
python -c "import torch;print(torch.__version__, torch.version.cuda)"
echo ENV_DONE

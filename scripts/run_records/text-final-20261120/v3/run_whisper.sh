#!/usr/bin/env bash
# fleurs_zh train 全量 whisper-large-v3（language zh）转写，复核括注读没读。本机 GPU 0（与他人任务共用，只占约 12 GB），用完即停。
set -u
R=/workspace/workspace/mingdong/data/amphiondata/text-final-20261120/v3
ENVS=/workspace/workspace/mingdong/miniconda3/envs
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONUNBUFFERED=1 no_proxy='*'
CUDA_VISIBLE_DEVICES=0 setsid $ENVS/vllm-serving/bin/vllm serve /workspace/model/whisper-large-v3 --served-model-name whisper-large-v3 \
  --host 127.0.0.1 --port 18642 --gpu-memory-utilization 0.15 --max-model-len 448 > $R/whisper/serve.log 2>&1 < /dev/null &
S=$!
trap 'kill -- -$S 2>/dev/null' EXIT
for i in $(seq 1 120); do curl -s -m 3 http://127.0.0.1:18642/v1/models > /dev/null && break; sleep 10; done
curl -s -m 3 http://127.0.0.1:18642/v1/models > /dev/null || { echo "serve FAILED"; exit 1; }
$ENVS/oal-train/bin/python -I $R/whisper_fleurs_zh.py 18642 $R/whisper/fleurs_zh_train.whisper.jsonl

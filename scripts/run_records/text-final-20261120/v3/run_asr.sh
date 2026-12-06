#!/usr/bin/env bash
# fleurs_zh train 全量 Qwen3-ASR-1.7B 转写（语种自动），判断拉丁文括注读没读。本机 GPU 0（与他人任务共用，只占约 12 GB），用完即停。
set -u
R=/workspace/workspace/mingdong/data/amphiondata/text-final-20261120/v3
ENVS=/workspace/workspace/mingdong/miniconda3/envs
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONUNBUFFERED=1 no_proxy='*'
CUDA_VISIBLE_DEVICES=0 setsid $ENVS/vllm-serving/bin/vllm serve /workspace/model/Qwen3-ASR-1.7B --served-model-name Qwen3-ASR-1.7B \
  --host 127.0.0.1 --port 18641 --gpu-memory-utilization 0.15 --max-model-len 8192 > $R/asr/serve.log 2>&1 < /dev/null &
ASR=$!
trap 'kill -- -$ASR 2>/dev/null' EXIT
for i in $(seq 1 120); do curl -s -m 3 http://127.0.0.1:18641/v1/models > /dev/null && break; sleep 10; done
curl -s -m 3 http://127.0.0.1:18641/v1/models > /dev/null || { echo "serve FAILED"; exit 1; }
$ENVS/oal-train/bin/python -I $R/asr_fleurs_zh.py 18641 $R/asr/fleurs_zh_train.asr.jsonl

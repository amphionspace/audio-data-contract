#!/usr/bin/env bash
# AISHELL-3 train 书面化标点（amphiondata docs/written-punctuation.md 的 scope.json 流程）：本机 GPU 0（与他人任务共用，
# 只占约 12 GB / 16 GB），先起 Qwen3-ASR-1.7B 补听音提示，停掉后起学生 punc-student-v1 处理队列，最后 check_outputs。
# 导出（export.py / verify_export.py）在登记占位后另做。
set -u
R=/workspace/workspace/mingdong/data/amphiondata/text-final-20261120/v2/aishell3-punc
F=$R/full
A=/workspace/workspace/mingdong/repo/amphiondata
ENVS=/workspace/workspace/mingdong/miniconda3/envs
P=$ENVS/oal-train/bin/python
STUDENT=/workspace/workspace/mingdong/data/amphiondata/zh-punc-distill-20261029/student-v1/merged
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONUNBUFFERED=1 no_proxy='*'
wait_port() { for i in $(seq 1 120); do curl -s -m 3 http://127.0.0.1:$1/v1/models > /dev/null && { echo "port $1 ready $(date -u +%T)"; return 0; }; sleep 10; done; echo "port $1 FAILED"; return 1; }
cd $A
PYTHONPATH=src $P scripts/punctuation/prepare_inputs.py $F/scope.json aishell3 || exit 1
CUDA_VISIBLE_DEVICES=0 setsid $ENVS/vllm-serving/bin/vllm serve /workspace/model/Qwen3-ASR-1.7B --served-model-name Qwen3-ASR-1.7B \
  --host 127.0.0.1 --port 18621 --gpu-memory-utilization 0.15 --max-model-len 8192 > $R/serve-asr.log 2>&1 < /dev/null &
ASR=$!
trap 'kill -- -$ASR 2>/dev/null; [ -n "${STU:-}" ] && kill -- -$STU 2>/dev/null' EXIT
wait_port 18621 || exit 1
PYTHONPATH=src $P scripts/punctuation/hints_full.py $F/scope.json aishell3 18621 --workers 32 > $R/hints.log 2>&1 || exit 1
echo "hints done $(date -u +%T): $(tail -1 $R/hints.log)"
kill -- -$ASR; sleep 30
PYTHONPATH=src $P scripts/punctuation/merge_hints.py $F aishell3 && PYTHONPATH=src $P scripts/punctuation/enqueue.py $F aishell3 || exit 1
CUDA_VISIBLE_DEVICES=0 setsid $ENVS/vllm-serving/bin/vllm serve $STUDENT --served-model-name punc-student-v1 \
  --host 127.0.0.1 --port 18631 --max-model-len 2048 --gpu-memory-utilization 0.2 --max-num-seqs 128 > $R/serve-student.log 2>&1 < /dev/null &
STU=$!
wait_port 18631 || exit 1
PYTHON=$P bash scripts/punctuation/queue_worker.sh $F 18631 > $R/student.log 2>&1
echo "student done $(date -u +%T)"
PYTHONPATH=src $P scripts/punctuation/check_outputs.py $F aishell3 2>&1 | tee $R/check.log

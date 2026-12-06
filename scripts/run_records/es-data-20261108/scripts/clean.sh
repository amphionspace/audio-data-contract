#!/usr/bin/env bash
# 西语双引擎清洗（Qwen3-ASR-1.7B + whisper-large-v3，http 后端）。在 ACP 节点 dev runner 上执行。
# 用法：clean.sh <名字> <supervisions> <recordings> [<名字> <supervisions> <recordings> ...]
# 默认 Qwen3-ASR 用 GPU 0-3、whisper 用 GPU 4-7（各 DP4），可用 QWEN_GPUS / WHISPER_GPUS 覆盖；输出到 $R/clean/<名字>/。结束时停服务。
set -u
umask 000
R=/workspace/workspace/mingdong/data/amphiondata/es-data-20261108
ENVS=/workspace/workspace/mingdong/miniconda3/envs
AD=/workspace/workspace/mingdong/repo/amphiondata
export PATH=/workspace/workspace/mingdong/.local/bin:$PATH HF_HUB_OFFLINE=1 PYTHONUNBUFFERED=1 no_proxy='*'
mkdir -p $R/servers $R/clean
PIDS=""
QG=${QWEN_GPUS:-0,1,2,3} WG=${WHISPER_GPUS:-4,5,6,7}
CUDA_VISIBLE_DEVICES=$QG setsid $ENVS/vllm-serving/bin/vllm serve /workspace/model/Qwen3-ASR-1.7B --served-model-name Qwen3-ASR-1.7B \
  --host 127.0.0.1 --port 18101 --data-parallel-size $(echo $QG | tr ',' '\n' | wc -l) --max-model-len 4096 --gpu-memory-utilization 0.85 --max-num-seqs 256 \
  > $R/servers/qwen.log 2>&1 < /dev/null &
PIDS="$PIDS $!"
CUDA_VISIBLE_DEVICES=$WG setsid $ENVS/vllm-serving/bin/vllm serve /workspace/model/whisper-large-v3 --served-model-name whisper-large-v3 \
  --host 127.0.0.1 --port 18102 --data-parallel-size $(echo $WG | tr ',' '\n' | wc -l) --max-model-len 448 --gpu-memory-utilization 0.85 \
  > $R/servers/whisper.log 2>&1 < /dev/null &
PIDS="$PIDS $!"
trap 'for p in $PIDS; do kill -- -$p 2>/dev/null; done' EXIT
for port in 18101 18102; do
  for i in $(seq 1 120); do curl -s -m 3 http://127.0.0.1:$port/v1/models > /dev/null && break; sleep 10; done
  curl -s -m 3 http://127.0.0.1:$port/v1/models > /dev/null || { echo "port $port FAILED"; exit 1; }
  echo "port $port ready $(date -u +%T)"
done
while [ $# -ge 3 ]; do
  name=$1 sup=$2 rec=$3; shift 3
  echo "clean $name start $(date -u +%T)"
  $AD/.venv/bin/amphion-data --config $R/clean-es.toml clean $sup -r $rec -o $R/clean/$name --backend http \
    --language es -w 512 --io-workers 32 > $R/clean/$name.log 2>&1
  echo "clean $name exit $? $(date -u +%T)"
done

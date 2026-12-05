#!/usr/bin/env bash
# 热词打标提速 A/B：GPU 0 开前缀缓存、GPU 1 不开，同一份 4,800 句样本（每请求 12 句，同正式配方），比速度和输出；
# 再在开缓存的服务上试更高并发。GPU 2-7 同时继续正式打标（原配置）。
set -u; umask 000
R=/workspace/workspace/mingdong/data/amphiondata/es-data-20261108; B=$R/bench; D=/workspace/workspace/mingdong/scratch/acp-es
ENVS=/workspace/workspace/mingdong/miniconda3/envs; P=$ENVS/oal-train/bin/python
H=/workspace/workspace/mingdong/repo/adc-es-data/scripts/ts_hotwords/label_hotwords.py
PR=/workspace/workspace/mingdong/repo/amphiondata-es/src/amphiondata/llm/prompts.py
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONUNBUFFERED=1 no_proxy='*'
pkill -f 'ts_hotwords/label_hotwords.py'; echo "killed hotwords $(date -u +%T)"
until [ -f $D/done/hotwords8.exit ]; do sleep 5; done
for g in 0 1 2 3 4 5 6 7; do until ! curl -s -m 2 http://127.0.0.1:$((18501+g))/v1/models >/dev/null; do sleep 5; done; done
sleep 20; echo "old servers gone $(date -u +%T)"
cat > $D/inbox/hotwords6.sh <<EOS
#!/usr/bin/env bash
LLM_GPUS=2,3,4,5,6,7 exec bash $R/scripts/punc_hotwords.sh
EOS
PIDS=""; trap 'for p in $PIDS; do kill -- -$p 2>/dev/null; done' EXIT
serve() {  # gpu port extra-args
  local g=$1 port=$2; shift 2
  CUDA_VISIBLE_DEVICES=$g setsid $ENVS/vllm-serving/bin/vllm serve /workspace/model/Qwen3.8-27B --served-model-name qwen3.8-27b \
    --host 127.0.0.1 --port $port --tensor-parallel-size 1 --max-model-len 4096 --gpu-memory-utilization 0.92 \
    --limit-mm-per-prompt '{"image":0,"video":0}' "$@" > $B/server-$port.log 2>&1 < /dev/null &
  PIDS="$PIDS $!"
}
serve 0 18601 --max-num-seqs 256 --enable-prefix-caching
serve 1 18602 --max-num-seqs 64
for port in 18601 18602; do
  for i in $(seq 1 180); do curl -s -m 3 http://127.0.0.1:$port/v1/models > /dev/null && break; sleep 10; done
  curl -s -m 3 http://127.0.0.1:$port/v1/models > /dev/null || { echo "port $port FAILED"; tail -n 30 $B/server-$port.log; exit 1; }
  echo "port $port ready $(date -u +%T)"
done
run() {  # name port workers rows first-row (各轮用不同的句子，免得整段提示命中缓存)
  tail -n +$5 $B/sample.jsonl | head -n $4 > $B/in-$1.jsonl; rm -f $B/out-$1.jsonl
  local t0=$(date +%s.%N)
  $P $H $B/in-$1.jsonl $B/out-$1.jsonl $2 --prompts $PR --no-review --batch 12 --workers $3 > $B/log-$1.txt 2>&1
  echo "$1 port=$2 workers=$3 rows=$4 exit=$? $(python3 -c "print(round($4/($(date +%s.%N)-$t0),1))") rows/s"
  curl -s http://127.0.0.1:$2/metrics | grep -E '^vllm:prefix_cache_(queries|hits)_total' | tr '\n' ' '; echo
}
# 同并发（每服务 24，正式配置）：开 / 关 同时跑
run off24 18602 24 1200 1 & run on24 18601 24 1200 1 & wait
# 开缓存再加并发
run on64 18601 64 1200 1201
run on128 18601 128 1200 2401
run on256 18601 256 1200 3601
echo "bench done $(date -u +%T)"

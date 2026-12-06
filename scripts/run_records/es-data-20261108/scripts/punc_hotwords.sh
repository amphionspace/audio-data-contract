#!/usr/bin/env bash
# 西语书面化标点（es-v1）+ 热词，在 ACP 节点 dev runner 上执行。GPU 默认 4-7（LLM_GPUS 覆盖），每卡一个 Qwen3.8-27B。
# ① 老师直接跑 MLS es 全量（8 句一请求）和 CV es 参照集 2,000 句（原文自带人工标点，用来衡量老师准确率）；
# ② 导出 MLS 带标点的 supervisions 到 mls_es@es-train-v1-20261108，逐条回读核对；
# 服务开前缀缓存、每卡 128 并发（bench/：单卡热词 12.6 → 39.5 句/s，输出与不开缓存 98% 一致）。
# ③ 热词：CV es train 用原文，MLS es 用加标点后的文本；amphiondata 提示词，12 句一请求，不复核（同中英 hotwords-v1）。
set -u
umask 000
R=/workspace/workspace/mingdong/data/amphiondata/es-data-20261108
F=$R/punc/full
A=/workspace/workspace/mingdong/repo/amphiondata-es
H=/workspace/workspace/mingdong/repo/adc-es-data/scripts/ts_hotwords/label_hotwords.py
ENVS=/workspace/workspace/mingdong/miniconda3/envs
P=$ENVS/oal-train/bin/python
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONUNBUFFERED=1 no_proxy='*'
mkdir -p $R/servers $R/hotwords
PIDS=""
trap 'for p in $PIDS; do kill -- -$p 2>/dev/null; done' EXIT
PORTS=""
for g in $(echo ${LLM_GPUS:-4,5,6,7} | tr ',' ' '); do
  CUDA_VISIBLE_DEVICES=$g setsid $ENVS/vllm-serving/bin/vllm serve /workspace/model/Qwen3.8-27B --served-model-name qwen3.8-27b \
    --host 127.0.0.1 --port $((18501 + g)) --tensor-parallel-size 1 --max-model-len 4096 --gpu-memory-utilization 0.92 \
    --limit-mm-per-prompt '{"image":0,"video":0}' --max-num-seqs 128 --enable-prefix-caching > $R/servers/27b-$g.log 2>&1 < /dev/null &
  PIDS="$PIDS $!"
  PORTS="$PORTS,$((18501 + g))"
done
PORTS=${PORTS#,}
for port in ${PORTS//,/ }; do
  for i in $(seq 1 180); do curl -s -m 3 http://127.0.0.1:$port/v1/models > /dev/null && break; sleep 10; done
  curl -s -m 3 http://127.0.0.1:$port/v1/models > /dev/null || { echo "port $port FAILED"; exit 1; }
  echo "port $port ready $(date -u +%T)"
done
cd $A
# ① teacher
PYTHONPATH=src $P scripts/punctuation/punc_llm_en.py $R/punc/reference_cv.jsonl $R/punc/reference_cv.punc.jsonl \
  --port $PORTS --model qwen3.8-27b --batch 8 --workers 64 --spec es > $R/punc/reference.log 2>&1
echo "reference done $(date -u +%T): $(tail -1 $R/punc/reference.log)"
# 断线会让整个进程退出（2026-11-09 04:48 一次 connection reset 停在 160,000 句）；已完成的 id 会跳过，重跑接着做。
for try in 1 2 3; do
  PYTHONPATH=src $P scripts/punctuation/punc_llm_en.py $F/mls_es.input.jsonl $F/mls_es.punc.jsonl \
    --port $PORTS --model qwen3.8-27b --batch 8 --workers 96 --spec es >> $R/punc/teacher.log 2>&1 && break
done
[ $(wc -l < $F/mls_es.punc.jsonl) -eq $(wc -l < $F/mls_es.input.jsonl) ] || { echo "teacher FAILED: incomplete"; exit 1; }
echo "teacher done $(date -u +%T): $(tail -1 $R/punc/teacher.log)"
# ② export
PYTHONPATH=src $P scripts/punctuation/export_en.py --spec=es $F $R/punc/stats es-train-v1-20261108 mls_es > $R/punc/export.log 2>&1
echo "export exit $? $(date -u +%T): $(tail -2 $R/punc/export.log | tr '\n' ' ')"
# ③ hotwords
$P - <<'EOF'
import gzip, json
R = "/workspace/workspace/mingdong/data/amphiondata/es-data-20261108"
src = {"common_voice_es": "/workspace/data/datasets/common_voice_es/versions/legacy/manifests/cv-es_supervisions_train.jsonl.gz",
       "mls_es": "/workspace/data/datasets/mls_es/versions/es-train-v1-20261108/mls-spanish_supervisions_train_punc_written.jsonl.gz"}
with open(f"{R}/hotwords/input.jsonl", "w") as f:
    for name, path in src.items():
        n = 0
        for line in gzip.open(path, "rt", encoding="utf-8"):
            s = json.loads(line)
            if (s.get("text") or "").strip():
                f.write(json.dumps({"id": f"{name}:{s['id']}", "text": s["text"], "language": "es"}, ensure_ascii=False) + "\n")
                n += 1
        print(name, n, "rows", flush=True)
EOF
$P $H $R/hotwords/input.jsonl $R/hotwords/labels.jsonl $PORTS --prompts $A/src/amphiondata/llm/prompts.py \
  --no-review --batch 12 --workers $((128 * $(echo ${PORTS//,/ } | wc -w))) > $R/hotwords/label.log 2>&1
echo "hotwords exit $? $(date -u +%T): $(tail -1 $R/hotwords/label.log)"

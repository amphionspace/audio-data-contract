#!/usr/bin/env bash
# Language check (ml_lid_probe.py) of finalized ru/ja/ko/id/th sources on one GPU, as pt_lid_probe.sh: serves the original
# Qwen3-ASR-1.7B (ae model cache ar-lid-swap-origall-on1117, oal-clean-teacher serve.sh, read only), probes N rows per finalized
# source of each language in LANGS, prints the summary, stops the server. Works on a dev-box GPU or an ACP node (same paths).
#   GPU=<one free card> [PORT=18930] [N=300] [LANGS="ru ja ko id th"] [SOURCES="<source> ..."] [OUT=<run>/lid-probe]
#   [DRY_RUN=<dir>] bash ml_lid_probe.sh          (SOURCES: only these sources of each language, e.g. N=0 on a suspicious one)
# Never GPU 7 on the dev box (reserved, 12-03); set ON_ACP=1 on an ACP node to allow it there.
# Wall time (pt 11-30, GPU_UTIL 0.4, 16 threads: 2,400 rows in 2.3 min, 69k rows in 36 min, about 32 rows/s): server start 2-5 min
# (model fetch once), reading the Emilia supervisions to sample about 1 min per million rows, then N=300 x 18 sources = 5,400 rows
# about 3 min: about 15 min for all five languages; a full source (N=0) of 200k rows about 1.8 h.
set -u
: "${GPU:?set GPU=<card>}"
case ",$GPU," in *,7,*) [ "${ON_ACP:-0}" = 1 ] || { echo "GPU 7 is reserved on the dev box"; exit 2; };; esac
PORT=${PORT:-18930}; N=${N:-300}; LANGS=${LANGS:-ru ja ko id th}
R=/workspace/workspace/mingdong/data/amphiondata/ml-train-20261203
OUT=${OUT:-$R/lid-probe}; mkdir -p $OUT
C=ar-lid-swap-origall-on1117
E=/workspace/workspace/mingdong/repo/oal-clean-teacher/runs/ts-overlap-20261119
P=/workspace/workspace/mingdong/miniconda3/envs/oal-train/bin/python
export no_proxy=localhost,127.0.0.1 NO_PROXY=localhost,127.0.0.1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
M=$(bash /workspace/workspace/mingdong/scratch/acp-dev/ae-models.sh fetch $C) || { echo "fetch $C failed"; exit 2; }
CUDA_VISIBLE_DEVICES=$GPU MODEL=$M PYTHON=/workspace/workspace/mingdong/miniconda3/envs/vllm-serving/bin/python PORT=$PORT \
  NAME=lid-$C GPU_UTIL=${GPU_UTIL:-0.4} AMPHION_MTP_TOKENS=0 setsid bash $E/shared/pack-mtp-cap/serve.sh asr --max-num-seqs 32 \
  > $OUT/serve-$(hostname)-$PORT.log 2>&1 & a=$!
trap 'kill -TERM -$a 2>/dev/null' EXIT
until curl -s -m 5 http://127.0.0.1:$PORT/v1/models > /dev/null; do kill -0 $a 2>/dev/null || { echo "server died"; exit 2; }; sleep 15; done
echo "ready $(date -u +%FT%TZ)"
rc=0
for l in $LANGS; do
  $P $R/scripts/ml_lid_probe.py probe http://127.0.0.1:$PORT lid-$C $N $OUT/$l-probe-$N.jsonl $l ${SOURCES:-} ${DRY_RUN:+--dry-run $DRY_RUN} || rc=1
  echo "probe $l rc=$rc $(date -u +%FT%TZ)"
done
$P $R/scripts/ml_lid_probe.py summary $(for l in $LANGS; do [ -s $OUT/$l-probe-$N.jsonl ] && echo $OUT/$l-probe-$N.jsonl; done)
kill -TERM -$a; wait $a 2>/dev/null; while pgrep -g $a > /dev/null; do sleep 5; done; echo done
exit $rc

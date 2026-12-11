#!/bin/bash
# usage: run_asr_consensus.sh IN OUT LANG(zh|en)   [env THRESHOLD=0.10 BS=16 TMP=dir]
# Always runs on GPU 0 only.
set -e
IN=$1; OUT=$2; LANG_=$3
S=$(dirname "$(readlink -f "$0")")
E=/workspace/workspace/mingdong/miniconda3/envs
TMP=${TMP:-$S/../tmp-asr}; mkdir -p "$TMP"; B=$(basename "$OUT" .jsonl)
export CUDA_VISIBLE_DEVICES=0 https_proxy=http://127.0.0.1:7890 HTTPS_PROXY=http://127.0.0.1:7890 http_proxy=http://127.0.0.1:7890 HTTP_PROXY=http://127.0.0.1:7890
if [ "$LANG_" = zh ]; then PY=$E/fun-asr-nano/bin/python; A=paraformer; Bm=sensevoice; else PY=$E/nemo-asr/bin/python; A=whisper; Bm=parakeet; fi
$PY -I "$S/asr_consensus.py" run --model $A  --bs ${BS:-16} "$IN" "$TMP/$B.$A.jsonl"
$PY -I "$S/asr_consensus.py" run --model $Bm --bs ${BS:-16} "$IN" "$TMP/$B.$Bm.jsonl"
$E/nemo-asr/bin/python -I "$S/asr_consensus.py" merge --threshold ${THRESHOLD:-0.10} "$IN" "$TMP/$B.$A.jsonl" "$TMP/$B.$Bm.jsonl" "$OUT"

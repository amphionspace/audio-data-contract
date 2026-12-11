#!/bin/bash
# Run one baseline over benchmark sets on one GPU shard.
#   run_baselines.sh <ltr560|wesep> <gpu> <shard i/n> <set>...   (set = release/<set>/manifest.jsonl)
set -uo pipefail
V=/workspace/workspace/mingdong/data/amphiondata/tse-benchmark-v3-20261211
SYS=$1; GPU=$2; SHARD=$3; shift 3
export CUDA_VISIBLE_DEVICES=$GPU HF_HUB_OFFLINE=1
for SET in "$@"; do
  M=$V/release/$SET/manifest.jsonl; D=$V/release/$SET
  TSV=$V/eval/sys/lists/$SET.tsv; mkdir -p $(dirname $TSV)
  python3 -c "
import json,sys
for l in open('$M'):
    r=json.loads(l); print(r['id'], '$D/'+r['mixture'], '$D/'+r['enrollment'], sep='\t')" > $TSV.$$ && mv $TSV.$$ $TSV
  OUT=$V/eval/sys/$SYS/$SET; mkdir -p $OUT
  if [ $SYS = ltr560 ]; then
    cd $V/baselines/ltr && .venv/bin/python run_ltr.py --tsv $TSV --out-dir $OUT --chunk-size 560 --shard $SHARD
  else
    cd $V/baselines/wesep && .venv/bin/python run_wesep.py --tsv $TSV --out-dir $OUT --shard $SHARD
  fi
  echo "SET_DONE $SYS $SET $SHARD rc=$?"
done

#!/bin/bash
# score one system on one set: run_eval.sh <system: mixture|ltr560|wesep> <set> <gpu> <mode>
V=/workspace/workspace/mingdong/data/amphiondata/tse-benchmark-v3-20261211
SYS=$1; SET=$2; GPU=$3; MODE=$4
cd $V/eval && source $V/tools/env/bin/activate
export CUDA_VISIBLE_DEVICES=$GPU HF_HUB_OFFLINE=1
S=$SYS; [ $SYS != mixture ] && S=$V/eval/sys/$SYS/$SET
python evaluate_tse.py --manifest $V/release/$SET/manifest.jsonl --mode $MODE --system $S --name $SYS --out-dir $V/eval/runs/$SET-$SYS
echo "EVAL_DONE $SYS $SET rc=$?"

#!/bin/bash
# full synthetic build for one language: plan -> rir (gpuRIR) -> render -> check
set -euo pipefail
V=/workspace/workspace/mingdong/data/amphiondata/tse-benchmark-v3-20261211
L=$1; GPU=$2
cd $V/gen && source $V/tools/env/bin/activate
export CUDA_VISIBLE_DEVICES=$GPU
OUT=$V/release/syn-$L
python build.py plan --pool $V/gen/pool/pool-$L.jsonl.gz --noise $V/gen/noise-pool.json --lang $L --out $OUT --n 150
python build.py rir --out $OUT --backend gpurir
python build.py render --out $OUT --workers 48
python build.py check --out $OUT
echo "FULL_DONE $L"

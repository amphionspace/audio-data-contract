#!/bin/bash
# DiariZen on the SE'd enrollment candidates (leakage check), GPU 0. usage: bash scripts/run_leak_diar.sh IN_A IN_B OUT_A OUT_B
set -e
R=$(cd "$(dirname "$0")/.." && pwd)
export CUDA_VISIBLE_DEVICES=0 no_proxy=localhost,127.0.0.1 NO_PROXY=localhost,127.0.0.1 PYTORCH_ALLOC_CONF=expandable_segments:True
$R/env-diar/bin/python $R/scripts/diarize.py $1 $3 > $3.log 2>&1 &
p1=$!
$R/env-diar/bin/python $R/scripts/diarize.py $2 $4 > $4.log 2>&1 &
p2=$!
wait $p1; wait $p2
echo LEAK_DIAR_DONE

#!/bin/bash
# Full build of the synthetic TSE splits (zh + en), not registered. Run from the adc-tse-bench worktree.
set -e
R=/workspace/workspace/mingdong/data/amphiondata/tse-benchmark-20261209
cd /workspace/workspace/mingdong/repo/adc-tse-bench
run() {
  uv run -q --extra preparation --with pyroomacoustics --with pyyaml python scripts/ts_benchmark/build.py \
    --recipe scripts/ts_benchmark/$1 --roots $R/roots-build.json --workers 28 --no-register \
    --noise-cache /workspace/data/datasets/ts_asr_benchmark/source/$2/noise \
    --rir-cache /workspace/data/datasets/ts_asr_benchmark/source/v4-20261022/rir
}
run recipe-tse.yaml v4-20261022 > $R/logs/build-zh.log 2>&1 &
run recipe-tse-en.yaml en-v1-20261031 > $R/logs/build-en.log 2>&1 &
wait
echo done

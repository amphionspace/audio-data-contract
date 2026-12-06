#!/usr/bin/env bash
# 干扰人池 ts_interference_pool@ar-v1-20261129：声纹核对用开发机 GPU（默认 4，GPU=N 覆盖），71 约定 11-28 22:00 UTC 后 4/5 可用。
set -eu
R=/workspace/workspace/mingdong/data/amphiondata/ar-ts-train-20261129
source $R/scripts/env.sh
cd $A/scripts/ts_robust
O=/workspace/data/datasets/ts_interference_pool/versions/ar-v1-20261129
mkdir -p $O; CUDA_VISIBLE_DEVICES=${GPU:-4} $P build_interference_pool.py --output-dir $O --languages ar --version ar-v1-20261129 \
    --voice-check $N --device cuda:0 --workers 32 > $O/build.log 2>&1
echo "interference done $(date -u +%T)"

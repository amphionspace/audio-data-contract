#!/usr/bin/env bash
# 第二批（PR 2）：需要 babble_noise_train@ar-v1-20261129 已同步进注册表（2026-11-29 PR #335；两个构建脚本从注册表读取）。
# 背景人声空目标池 → 带背景人声的语音池 → 逐行核验（--stage 2）→ 背景人声语音池的评测隔离。本机 CPU 运行。同葡语。
set -eu
R=/workspace/workspace/mingdong/data/amphiondata/ar-ts-train-20261129
source $R/scripts/env.sh
cd $A
O=/workspace/data/datasets/ts_nonspeech_pool/versions/ar-babble-20261129
mkdir -p $O
$P scripts/ts_robust/build_nonspeech_pool.py --output-dir $O --source babble-ar --version ar-babble-20261129 --workers 32 > $O/build.log 2>&1
$P scripts/ts_robust/build_babble_speech_pool.py --version ar-v1-20261129 --languages ar --workers 32 \
  > $R/logs/babble_speech.log 2>&1
cd $R/scripts
$P verify.py --stage 2 > $R/verify-stage2.json
$P ts_eval_isolation.py $R/eval-isolation-babble-speech.json asr_babble_speech_pool@ar-v1-20261129
echo "stage2 done $(date -u +%T)"

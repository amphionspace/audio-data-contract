#!/usr/bin/env bash
# 第一批（PR 1）：五种场景池 + QC + punchw（scenes.sh，CPU）、单人记录 ar-1spk-v1-20261129（CPU）、
# 房间背景人声 babble_noise_train@ar-v1-20261129（CPU，登记条目写进 adc 工作树 catalog/babble_noise_train.yaml），并行跑。干扰人池要 GPU，单独由 interference.sh 跑。
# 2026-11-29：babble 这一步的输出被 babble.sh 重建替代（去掉 3 个声音像评测说话人的 CV 标签），原输出移到 source/ar-v1-20261129.superseded-20261129。
# 需要 emilia2@ar-train-v1-20261128 已同步进注册表（2026-11-28 PR #333）。任一步失败即非零退出。
set -u
R=/workspace/workspace/mingdong/data/amphiondata/ar-ts-train-20261129
source $R/scripts/env.sh
mkdir -p $R/logs
cd $A/scripts/ts_robust
$R/scripts/scenes.sh > $R/logs/scenes.log 2>&1 &
s=$!
( mkdir -p $V/ar-1spk-v1-20261129 && $P build_ts_1spk_es.py --language ar --identities $N/identities.json \
    --output-dir $V/ar-1spk-v1-20261129 > $R/logs/1spk.log 2>&1 ) &
o=$!
B=/workspace/data/datasets/babble_noise_train/source/ar-v1-20261129
( cd $A && $P scripts/ts_robust/build_babble_noise_room.py --output-dir $B --catalog $A/catalog --version ar-v1-20261129 \
    --languages ar --workers 24 --description "训练用阿拉伯语房间背景人声（babble）：与 v2-20261024、es-v1-20261110、pt-v1-20261117 同一渲染函数与参数（30 秒、16–24 人同时说话、SLR28 中/大模拟房间），说话人取自 common_voice_ar 与 emilia2 @ar-train-v1-20261128 train（这两个版本已去掉 CV 24.0 / 17.0 ar dev/test 说话人；与阿语评测集 asr_babble_bench@ar-v1-20261127 的背景人声说话人零重叠，构建时检查）。只有 ar 划分；用作普通 ASR 空目标片段（ts_nonspeech_pool@ar-babble-20261129）和背景人声语音池（asr_babble_speech_pool@ar-v1-20261129）的来源。脚本 scripts/ts_robust/build_babble_noise_room.py --languages ar。" \
    > $R/logs/babble_noise.log 2>&1 ) &
b=$!
fail=0
for name in scenes:$s 1spk:$o babble:$b; do
  wait ${name#*:} || { echo "${name%%:*} FAILED"; fail=1; }
done
echo "stage1 builds done $(date -u +%T) fail=$fail"; exit $fail

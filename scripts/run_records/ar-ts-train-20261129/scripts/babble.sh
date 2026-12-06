#!/bin/bash
# 2026-11-29 重建 babble_noise_train@ar-v1-20261129（替代 build_stage1.sh 里的 babble 那一步）：verify.py 查出原版本有 17 句话
# 来自 3 个声音像评测说话人的 CV 训练标签（ar_voice_identities.py 的 drop，cosine >= 0.8），用 --exclude-speakers 去掉后重建。
set -eu
R=/workspace/workspace/mingdong/data/amphiondata/ar-ts-train-20261129
source $R/scripts/env.sh
B=/workspace/data/datasets/babble_noise_train/source/ar-v1-20261129
cd $A && $P scripts/ts_robust/build_babble_noise_room.py --output-dir $B --catalog $A/catalog --version ar-v1-20261129 \
    --languages ar --workers 24 --exclude-speakers $R/babble-exclude-speakers.txt --description "训练用阿拉伯语房间背景人声（babble）：与 v2-20261024、es-v1-20261110、pt-v1-20261117 同一渲染函数与参数（30 秒、16–24 人同时说话、SLR28 中/大模拟房间），说话人取自 common_voice_ar 与 emilia2 @ar-train-v1-20261128 train（这两个版本已去掉 CV 24.0 / 17.0 ar dev/test 说话人；与阿语评测集 asr_babble_bench@ar-v1-20261127 的背景人声说话人零重叠，构建时检查），另去掉 3 个声音像评测说话人的 CV 训练标签（ts_scene_pool/source/ar-voice-identities-20261128 identities.json 的 drop，与评测说话人 cosine ≥ 0.8；--exclude-speakers）。只有 ar 划分；用作普通 ASR 空目标片段（ts_nonspeech_pool@ar-babble-20261129）和背景人声语音池（asr_babble_speech_pool@ar-v1-20261129）的来源。脚本 scripts/ts_robust/build_babble_noise_room.py --languages ar。"

#!/usr/bin/env bash
# 西语 TS 场景池：近邻表（ERes2NetV2，GPU ${NEIGHBOR_GPU:-0}）→ 五种场景池（规模同英文 cvaccent-*-20261101）→ QC。
# 需要 common_voice_es@es-train-v1-20261108 已正式登记（带 train supervisions）。在 ACP 节点 dev runner 上执行。
set -u
umask 000
A=/workspace/workspace/mingdong/repo/adc-es-ts/scripts/ts_robust
P=/workspace/workspace/mingdong/miniconda3/envs/oal-train/bin/python
export PYTHONPATH=/workspace/workspace/mingdong/repo/adc-es-ts/src PYTHONUNBUFFERED=1
V=/workspace/data/datasets/ts_scene_pool/versions
N=/workspace/data/datasets/ts_scene_pool/source/speaker-neighbors-es-accents-20261109
cd $A
if [ ! -s $N/neighbors.json ]; then
  mkdir -p $N
  $P speaker_neighbors.py --output-dir $N --es-accents --device cuda:${NEIGHBOR_GPU:-0} --workers 16 > $N/build.log 2>&1 \
    || { echo "neighbors FAILED"; exit 1; }
fi
echo "neighbors done $(date -u +%T): $(tail -n 1 $N/build.log)"
build() {  # version, count, options...
  local v=$1 n=$2; shift 2
  mkdir -p $V/$v
  $P build_ts_scene_pool.py --output-dir $V/$v --version $v --zh 0 --en 0 --es $n --neighbors $N/neighbors.json "$@" \
    > $V/$v/build.log 2>&1 && $P qc_ts_scene_pool.py --dir $V/$v --split es --files > $V/$v/qc.json 2> $V/$v/qc.err
  echo "$v exit $? $(date -u +%T)"
}
build es-near-20261109 60000 --multi --twin-share 0.3 &
build es-alt-twins-20261109 40000 --alt-twins --twin-share 0.3 &
build es-hard-20261109 25000 &
build es-handover-20261109 20000 --handover --twin-share 0.3 &
build es-solo-20261109 30000 --solo --twin-share 0.3 &
wait
echo "scenes done $(date -u +%T)"

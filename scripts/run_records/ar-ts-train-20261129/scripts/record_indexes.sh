#!/usr/bin/env bash
# 生成 catalog/ts_scene_pool_ar.yaml（并追加干扰人池条目），再逐个（串行：--register 改同一个 YAML，不能并发）建 Lance 记录索引。同葡语。
set -eu
A=/workspace/workspace/mingdong/repo/adc-ar-ts
B=/workspace/workspace/mingdong/miniconda3/envs/adc-dev/bin
R=/workspace/workspace/mingdong/data/amphiondata/ar-ts-train-20261129
V=/workspace/data/datasets/ts_scene_pool/versions
cd $A
python3 $R/scripts/register_pools.py catalog
PYTHONPATH=$A/src $B/python /workspace/workspace/mingdong/data/amphiondata/pt-ts-train-20261117/scripts/normalize_yaml.py catalog/ts_scene_pool_ar.yaml
for v in near alt-twins hard handover solo; do for s in "" -punchw-20261129; do
  ver=ar-$v-20261129$s
  rm -rf $V/$ver/record_index
  PYTHONPATH=$A/src $B/python -m audio_data_contract.cli build-record-index catalog ts_scene_pool $ver $V/$ver/record_index \
    --roots /workspace/data/registry/roots.json --register > $R/logs/ri-$ver.log 2>&1
  echo "$ver indexed"
done; done

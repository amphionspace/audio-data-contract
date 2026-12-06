#!/usr/bin/env bash
# 阿拉伯语 TS 场景池：五种场景（条数同葡语 pt-*-20261117）→ QC → punchw 热词版本。本机 CPU。
# 需要：emilia2@ar-train-v1-20261128 已同步进注册表；$N 下有 ar_voice_identities.py decide 的 identities.json / neighbors.json。
set -u
source "$(dirname "$0")/env.sh"
R=/workspace/workspace/mingdong/data/amphiondata/ar-ts-train-20261129
cd $A/scripts/ts_robust
[ -s $R/hotwords/scene_labels.jsonl ] || $P $R/scripts/scene_labels.py $N/identities.json $R/hotwords/scene_labels.jsonl
build() {  # version, count, options...
  local v=$1 n=$2; shift 2
  mkdir -p $V/$v
  $P build_ts_scene_pool.py --output-dir $V/$v --version $v --zh 0 --en 0 --ar $n --same-voice $N/identities.json \
    --neighbors $N/neighbors.json "$@" > $V/$v/build.log 2>&1 || { echo "$v build FAILED"; return 1; }
  $P qc_ts_scene_pool.py --dir $V/$v --split ar --files > $V/$v/qc.json 2> $V/$v/qc.err || { echo "$v qc FAILED"; return 1; }
  local p=$v-punchw-20261129
  mkdir -p $V/$p
  $P $A/scripts/ts_hotwords/add_scene_hotwords.py $V/$v/records_ar.jsonl.gz $R/hotwords/scene_labels.jsonl \
    $V/$p/records_ar.jsonl.gz $V/$p/stats.json > $V/$p/build.log 2>&1 || { echo "$p FAILED"; return 1; }
  echo "$v ok $(date -u +%T)"
}
build ar-near-20261129 60000 --multi --twin-share 0.3 &
build ar-alt-twins-20261129 40000 --alt-twins --twin-share 0.3 &
build ar-hard-20261129 25000 &
build ar-handover-20261129 20000 --handover --twin-share 0.3 &
build ar-solo-20261129 30000 --solo --twin-share 0.3 &
fail=0; for j in $(jobs -p); do wait $j || fail=1; done
echo "scenes done $(date -u +%T) fail=$fail"; exit $fail

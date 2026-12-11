#!/bin/bash
# Diarization recheck of all window candidates on GPU 0 (2 shards), then re-merge the deliverables.
# usage: bash scripts/run_diar.sh   (from $V/real)
set -e
R=$(cd "$(dirname "$0")/.." && pwd)
export CUDA_VISIBLE_DEVICES=0 no_proxy=localhost,127.0.0.1 NO_PROXY=localhost,127.0.0.1
mkdir -p $R/diar
split -n l/2 -d $R/diar/in.jsonl $R/diar/in.part
pids=()
for p in $R/diar/in.part0*; do
  i=${p##*.part}
  $R/env-diar/bin/python $R/scripts/diarize.py $p $R/diar/out.part$i.jsonl > $R/diar/log.part$i 2>&1 &
  pids+=($!)
done
for p in "${pids[@]}"; do wait $p; done
cat $R/diar/out.part*.jsonl > $R/diar/out.jsonl
cd $R/scripts && /workspace/workspace/mingdong/repo/adc-tse-bench/.venv/bin/python merge.py merge $R
echo DIAR_DONE

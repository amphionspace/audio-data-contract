#!/bin/bash
# Append the merged ts_scene_pool@realoverlap-pair-trial-20261209 entry to the registry copy of
# catalog/ts_scene_pool.yaml (the registry copy is older than main, so only this entry is added; see
# memory registry-sync-per-file). Usage: registry_sync.sh MERGE_COMMIT
set -euo pipefail
MERGE=$1
W=/workspace/workspace/mingdong/repo/adc-ts-realpair
REG=/workspace/data/registry
MIG=/workspace/data/migration/registry-sync-20261209-ts-realpair
PY=/workspace/workspace/mingdong/miniconda3/envs/oal-train/bin/python
mkdir -p $MIG/before $MIG/after $MIG/scratch
cp -p $REG/catalog/ts_scene_pool.yaml $MIG/before/
cd $W
git show $MERGE:catalog/ts_scene_pool.yaml > $MIG/main-ts_scene_pool.yaml
# the new entry: from its "- schema_version" line to the end of the file on main
python3 - "$MIG/main-ts_scene_pool.yaml" "$MIG/before/ts_scene_pool.yaml" "$MIG/after/ts_scene_pool.yaml" <<'EOF'
import sys
main, before, after = sys.argv[1:]
s = open(main).read()
i = s.index("  version: realoverlap-pair-trial-20261209\n")
j = s.rindex("- schema_version: dataset-catalog/2.0\n", 0, i)
entry = s[j:]
b = open(before).read()
assert "realoverlap-pair-trial-20261209" not in b
open(after, "w").write(b.rstrip("\n") + "\n" + entry)
print(len(entry.splitlines()), "lines appended")
EOF
# validate a scratch copy of the registry catalog with the new file
rm -rf $MIG/scratch/catalog && cp -r $REG/catalog $MIG/scratch/catalog && cp $MIG/after/ts_scene_pool.yaml $MIG/scratch/catalog/
PYTHONPATH=$W/src $PY -m audio_data_contract.cli validate-catalog $MIG/scratch/catalog
PYTHONPATH=$W/src $PY -m audio_data_contract.cli check-registration $MIG/scratch/catalog ts_scene_pool realoverlap-pair-trial-20261209 --roots $REG/roots.json
cp $MIG/after/ts_scene_pool.yaml $REG/catalog/.ts_scene_pool.yaml.tmp && mv $REG/catalog/.ts_scene_pool.yaml.tmp $REG/catalog/ts_scene_pool.yaml
rm -rf $MIG/scratch
cat > $MIG/README.txt <<EOF
2026-12-09 registry sync for adc PR #430 (merge $MERGE): appended ts_scene_pool@realoverlap-pair-trial-20261209 to
catalog/ts_scene_pool.yaml. The registry copy was older than main (no 12-05 provenance.build backfill, no ramc-* entries),
so only this entry was appended; the rest of the file is unchanged. before/ = registry copy before, after/ = registry copy
after, main-ts_scene_pool.yaml = the file on main at the merge. Validated a scratch copy (validate-catalog, check-registration).
EOF
echo done

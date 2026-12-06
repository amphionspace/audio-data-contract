"""Build and register the Lance record index of every final version whose starting version had one.
Run from the audio-data-contract clone: python -I build_indexes.py [catalog/<finals>.yaml]   (logs in <run_dir>/logs/index-*.log)"""
import subprocess
import sys
from pathlib import Path

from ruamel.yaml import YAML

RUN = Path("/workspace/workspace/mingdong/data/amphiondata/text-final-20261120")
PY = "/workspace/workspace/mingdong/miniconda3/envs/oal-train/bin/python"
entries = {}
for p in sorted(Path("catalog").glob("*.yaml")):
    for e in YAML(typ="safe").load(p.read_text()) or []:
        if isinstance(e, dict) and "dataset_id" in e:
            entries[(e["dataset_id"], str(e["version"]))] = e
finals = YAML(typ="safe").load(Path(sys.argv[1] if len(sys.argv) > 1 else "catalog/text_final_v1.yaml").read_text())
(RUN / "logs").mkdir(exist_ok=True)
for e in finals:
    ds, ver = e["dataset_id"], e["version"]
    start = entries[(ds, e["derived_from"].split("@", 1)[1])]
    if not any(a.get("kind") == "lance-record-index" for a in start["artifacts"]):
        continue
    if any(a.get("kind") == "lance-record-index" for a in e["artifacts"]):
        print("already", ds, ver, flush=True)
        continue
    dest = Path("/workspace/data/datasets") / ds / "versions" / ver / "record_index"
    with open(RUN / "logs" / f"index-{ds}-{ver}.log", "w") as log:
        code = subprocess.call([PY, "-c", "from audio_data_contract.cli import main; main()", "build-record-index",
                                "catalog", ds, ver, str(dest), "--roots", "/workspace/data/registry/roots.json",
                                "--register"], stdout=log, stderr=subprocess.STDOUT,
                               env={"PYTHONPATH": "src", "PATH": "/usr/bin:/bin"})
    print(f"{ds}@{ver} exit={code}", flush=True)
    if code:
        sys.exit(f"stopped at {ds}@{ver}")

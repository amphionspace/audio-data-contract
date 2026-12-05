"""check-registration for the v2 finals and the AISHELL-3 punctuation version (run from the audio-data-contract clone)."""
import json
import subprocess
import sys

from ruamel.yaml import YAML

y = YAML(typ="safe")
ents = y.load(open("catalog/text_final_v2.yaml")) + y.load(open("catalog/zh_punc_written_v1_aishell3.yaml"))
bad = warn = 0
for e in ents:
    idx = any(a["kind"] == "lance-record-index" for a in e["artifacts"])
    cmd = [sys.executable, "-m", "audio_data_contract.cli", "check-registration", "--roots", "/workspace/data/registry/roots.json",
           "catalog", e["dataset_id"], e["version"]] + (["--require-record-index"] if idx else [])
    r = subprocess.run(cmd, capture_output=True, text=True, env={"PYTHONPATH": "src", "PATH": "/usr/bin:/bin"})
    try:
        res = json.loads(r.stdout)
    except ValueError:
        res = {"ok": False}
    bad += not res.get("ok")
    if res.get("warnings"):
        warn += 1
        print("WARN", e["dataset_id"], e["version"], json.dumps(res["warnings"], ensure_ascii=False)[:300], flush=True)
    if not res.get("ok"):
        print("FAIL", e["dataset_id"], e["version"], r.stdout[-400:], r.stderr[-400:], flush=True)
print("checked", len(ents), "failed", bad, "warned", warn)

"""Rewrite the v4 text files of the given finals with the current scripts/text_final/build_v4.py and update their
expected_bytes / sha256 in catalog/text_final_v4.yaml (round-trip edit; nothing else changes).

2026-11-27: build_v4.py now drops a hotword that the rule makes equal to an earlier one in the same list
(大明王朝一五六六 and 大明王朝1566); the contract forbids duplicate hotwords, so hard_hw_sft failed its record index.
Run from the audio-data-contract clone with its venv:
    .venv/bin/python <this> hard_hw_sft@hard-20261014-final-v4-20261127 ...
Changed-record counts must equal the ones in each version's state.json; rebuild the record index afterwards.
"""

import importlib.util
import json
import sys
from pathlib import Path

from ruamel.yaml import YAML

from audio_data_contract.declarations import edit_declaration

spec = importlib.util.spec_from_file_location("build_v4", "scripts/text_final/build_v4.py")
b4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b4)

ROOT = Path("/workspace/data")
roots = json.loads(Path("/workspace/data/registry/roots.json").read_text())
entries, deployed = {}, {}
for path in sorted(Path("catalog").glob("*.yaml")):
    for e in YAML(typ="safe").load(path.read_text()) or []:
        if isinstance(e, dict) and "dataset_id" in e:
            entries[(e["dataset_id"], str(e["version"]))] = e
for path in sorted(Path("/workspace/data/registry/catalog").glob("*.yaml")):
    for e in YAML(typ="safe").load(path.read_text()) or []:
        if isinstance(e, dict) and "dataset_id" in e:
            deployed[(e["dataset_id"], str(e["version"]))] = e

for key in sys.argv[1:]:
    ds, ver = key.split("@", 1)
    v4 = entries[(ds, ver)]
    base_key = tuple(v4["derived_from"].split("@", 1))
    base = entries[base_key]
    b4.relocate(base, deployed.get(base_key), roots)
    base_arts = {a["name"]: a for a in base["artifacts"]}
    state = json.loads((ROOT / "datasets" / ds / "versions" / ver / "state.json").read_text())
    vtext = f"datasets/{ds}/versions/{ver}/text/"
    for a in v4["artifacts"]:
        if not a.get("relative_path", "").startswith(vtext):
            continue
        name = a["name"]
        src_a = base_arts[name]
        src = Path(roots[src_a.get("root_alias", "aidc_data")]) / src_a["relative_path"]
        dst = ROOT / a["relative_path"]
        res = b4.process((src, dst, b4.FIELDS[a["kind"]], None))
        assert res["counts"] == state["metadata"]["files"][name], (key, name, res["counts"])
        new = {"expected_bytes": res["expected_bytes"], "sha256": res["sha256"]}

        def edit(row, name=name, new=new):
            [art] = [x for x in row["artifacts"] if x["name"] == name]
            art.update(new)

        assert edit_declaration(Path("catalog/text_final_v4.yaml"), ds, ver, edit), key
        print(key, name, a["sha256"][:12], "->", new["sha256"][:12], new["expected_bytes"], flush=True)

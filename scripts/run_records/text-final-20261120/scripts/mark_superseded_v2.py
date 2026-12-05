"""Insert provenance.superseded_by into catalog/text_final_v1.yaml for each v1 final that a v2 final replaces.
Text insertion (no YAML round-trip) so the rest of the file is untouched. Run from the audio-data-contract clone."""
from pathlib import Path

from ruamel.yaml import YAML

V1 = Path("catalog/text_final_v1.yaml")
v2 = YAML(typ="safe").load(Path("catalog/text_final_v2.yaml").read_text())
target = {}
for e in v2:
    src = e["derived_from"]
    if src.endswith("-final-v1-20261120"):
        target[tuple(src.split("@", 1))] = f"{e['dataset_id']}@{e['version']}"
lines = V1.read_text().splitlines(keepends=True)
out, ds, ver, in_prov, done = [], None, None, False, set()
for line in lines:
    if in_prov and (line.startswith("- ") or (line.startswith("  ") and not line.startswith("    "))):
        key = (ds, ver)
        if key in target and key not in done:
            out.append(f"    superseded_by: {target[key]}\n")
            done.add(key)
        in_prov = False
    if line.startswith("- schema_version"):
        ds = ver = None
    elif line.startswith("  dataset_id: "):
        ds = line.split(": ", 1)[1].strip()
    elif line.startswith("  version: "):
        ver = line.split(": ", 1)[1].strip().strip("'\"")
    if line.startswith("  provenance:"):
        in_prov = True
    out.append(line)
assert not in_prov or (ds, ver) not in target, "provenance block at end of file"
V1.write_text("".join(out))
print("marked", len(done), "of", len(target))
missing = set(target) - done
print("missing", sorted(missing))

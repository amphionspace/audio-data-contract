"""Insert provenance.superseded_by for every final that a v4 final (catalog/text_final_v4.yaml) replaces.

The replaced versions live in several catalog files (text_final_v1/v2/v3 and the catalogs of sources whose original
version was the final). Text insertion, no YAML round-trip, so the rest of each file is untouched; a provenance block
that ends the file is handled. Run from the audio-data-contract clone: python3 mark_superseded_v4.py
"""
from pathlib import Path

import yaml

v4 = yaml.safe_load(Path("catalog/text_final_v4.yaml").read_text())
target = {tuple(e["derived_from"].split("@", 1)): f"{e['dataset_id']}@{e['version']}" for e in v4}
where, marked_before = {}, set()
for path in sorted(Path("catalog").glob("*.yaml")):
    if path.name == "text_final_v4.yaml":
        continue
    for e in yaml.safe_load(path.read_text()) or []:
        if isinstance(e, dict) and (e.get("dataset_id"), str(e.get("version"))) in target:
            key = (e["dataset_id"], str(e["version"]))
            have = (e.get("provenance") or {}).get("superseded_by")
            assert have in (None, target[key]), (key, have)
            if have:
                marked_before.add(key)  # marked on an earlier run
            else:
                where.setdefault(path, set()).add(key)
assert sum(map(len, where.values())) + len(marked_before) == len(target), set(target) - set().union(*where.values())

done = set()
for path, keys in where.items():
    lines = path.read_text().splitlines(keepends=True)
    out, ds, ver, indent, in_prov = [], None, None, None, False

    def close():
        key = (ds, ver)
        if in_prov and key in keys and key not in done:
            out.append(f"{indent}superseded_by: {target[key]}\n")
            done.add(key)

    for line in lines:
        if in_prov:
            stripped = line.lstrip(" ")
            depth = len(line) - len(stripped)
            if indent is None and stripped.strip():
                indent = " " * depth
            if stripped.strip() and depth <= 2 and not line.startswith("    "):
                close()
                in_prov = False
        if line.startswith("- schema_version"):
            ds = ver = None
        elif line.startswith("  dataset_id: "):
            ds = line.split(": ", 1)[1].strip()
        elif line.startswith("  version: "):
            ver = line.split(": ", 1)[1].strip().strip("'\"")
        if line.rstrip("\n") == "  provenance:":
            in_prov, indent = True, None
        out.append(line)
    if out and not out[-1].endswith("\n"):
        out[-1] += "\n"
    close()
    path.write_text("".join(out))
    print(path, len(keys & done), "of", len(keys))
print("marked", len(done), "already", len(marked_before), "of", len(target), "missing", sorted(set(target) - done - marked_before))

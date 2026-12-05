"""Apply a rebuild of the v4 finals (build_v4.py run with --root <rebuild>/root on the pre-v4 catalog) to the data area
and catalog/text_final_v4.yaml.

Versions are compared with the registered ones (the registry copy of text_final_v4.yaml, PR #318). For a version whose
text files differ: the new text files and state.json go to the data area (a v4 text file the rebuild no longer writes
is removed), and its catalog entry becomes the rebuilt one, keeping the record_index artifact and records_lance roles
of the working catalog (the index is rebuilt at the same place afterwards, which re-pins it), with
provenance.record_correction listing the registered sha256 of every replaced file. A version that is new in the rebuild
is appended. Versions equal to the registered ones are left alone. Writes <rebuild>/changed-versions.txt.
Run from the audio-data-contract clone: .venv/bin/python <this> <rebuild dir> [--dry-run]
"""

import copy
import io
import json
import re
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path

from ruamel.yaml import YAML

from audio_data_contract.declarations import edit_declaration

REBUILD = Path(sys.argv[1])
DRY = "--dry-run" in sys.argv
DATA = Path("/workspace/data")
CATALOG = Path("catalog/text_final_v4.yaml")
REGISTERED = Path("/workspace/data/registry/catalog/text_final_v4.yaml")
# Round 2026-11-28 (the 2026-11-27 round's text is kept in apply_v4_rebuild.py.round-20261127 and in the entries).
NOTE = (
    "2026-11-28 再次原地修正，版本名不变：专名保留约定写法（春风十里、降龙十八掌、党的十八大、十八届三中全会、十二指肠、"
    "十里堡、四句话十六字等，zh_numbers 专名词表）；字母后面的型号和版本号连小数一起改（PM2点五改为 PM2.5、Web3点零改为 "
    "Web3.0、iOS26点四点一改为 iOS26.4.1）；热词表里不在 target 中的词各自按规则 9 转换（原样出现在 target 里的不动）"
)
NOTE_PIPE = ""

y = YAML(typ="safe")
FINAL = re.compile(r"-final-v4-20261127$")
NOW = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
WHY_SAME = "按规则 9（zh-num-v1）检查后没有要改的数字（“四句话，十六字”是固定说法，保留汉字），文本与起点版本 {start} 相同"
new = {(e["dataset_id"], e["version"]): e for e in y.load((REBUILD / "catalog/text_final_v4.yaml").read_text())}
registered = {(e["dataset_id"], e["version"]): e for e in y.load(REGISTERED.read_text())}
current = {(e["dataset_id"], e["version"]): e for e in y.load(CATALOG.read_text())}
# Registered versions the rebuild no longer changes (police_terms_single_train after 四句话，十六字 joined the name
# lexicon): the v4 version stays, its text artifacts reference the start version's files again.
same = sorted(set(registered) - set(new))
assert set(current) - set(new) == set(same), set(current) - set(new)
starts = {}
for path in sorted((REBUILD / "catalog").glob("*.yaml")):
    for e in y.load(path.read_text()) or []:
        if isinstance(e, dict) and "dataset_id" in e:
            starts[f"{e['dataset_id']}@{e['version']}"] = e
MOVED = DATA / "migration" / "text-final-v4-20261128"


def text_arts(e):
    return {a["name"]: a for a in e["artifacts"] if f"versions/{e['version']}/text/" in a.get("relative_path", "")}


def pins(arts):
    return {k: (a["relative_path"], a["sha256"]) for k, a in arts.items()}


def put(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + ".tmp")
    shutil.copyfile(src, tmp)
    tmp.replace(dst)


changed = []
for key in sorted(new):
    n = text_arts(new[key])
    r = text_arts(registered[key]) if key in registered else None
    if r is not None and pins(r) == pins(n):
        continue
    c = text_arts(current[key]) if key in current else {}
    changed.append(key)
    label = "new version" if r is None else f"replaced {sorted(k for k in r if k not in n or n[k]['sha256'] != r[k]['sha256'])}"
    print(f"{key[0]}@{key[1]}", label, "added", sorted(set(n) - set(r or {})), "dropped", sorted(set(r or {}) - set(n)),
          flush=True)
    if DRY:
        continue
    vdir = Path("datasets") / key[0] / "versions" / key[1]
    for name, a in n.items():
        if c.get(name, {}).get("sha256") != a["sha256"]:
            put(REBUILD / "root" / a["relative_path"], DATA / a["relative_path"])
    for name in set(c) - set(n):
        (DATA / c[name]["relative_path"]).unlink(missing_ok=True)
    put(REBUILD / "root" / vdir / "state.json", DATA / vdir / "state.json")

    entry = copy.deepcopy(new[key])
    if r is None and key not in current:
        out = YAML()
        out.width = 4096
        buf = io.StringIO()
        out.dump([entry], buf)
        CATALOG.write_text(CATALOG.read_text() + buf.getvalue())
        continue
    old = current[key]
    if r is None:  # a new version applied before: replace it, keeping its index

        def edit(row, entry=entry, old=old):
            row.clear()
            row.update(entry)
            row["artifacts"] += [a for a in old["artifacts"] if a.get("kind") == "lance-record-index"]
            for split, s in old["splits"].items():
                if "records_lance" in (s.get("artifacts") or {}) and split in row["splits"]:
                    row["splits"][split]["artifacts"]["records_lance"] = s["artifacts"]["records_lance"]

        assert edit_declaration(CATALOG, key[0], key[1], edit), key
        continue
    entry["artifacts"] += [a for a in old["artifacts"] if a.get("kind") == "lance-record-index"]
    for split, s in old["splits"].items():
        if "records_lance" in (s.get("artifacts") or {}) and split in entry["splits"]:
            entry["splits"][split]["artifacts"]["records_lance"] = s["artifacts"]["records_lance"]
    replaced = {k: v["sha256"] for k, v in r.items() if k not in n or n[k]["sha256"] != v["sha256"]}
    note = NOTE + (NOTE_PIPE if any(k.endswith("-quarantine") for k in n) else "")
    earlier = (old.get("provenance") or {}).get("record_correction")
    entry["provenance"]["record_correction"] = (
        (earlier + "\n" if earlier else "")
        + note + "。被替换文件的原 sha256：" + "；".join(f"{k} {v}" for k, v in sorted(replaced.items()))
    )

    def edit(row, entry=entry):
        row.clear()
        row.update(entry)

    assert edit_declaration(CATALOG, key[0], key[1], edit), key
for key in same:
    old = current[key]
    start = starts[old["derived_from"]]
    src = {a["name"]: a for a in start["artifacts"]}
    r = text_arts(registered[key])
    changed.append(key)
    print(f"{key[0]}@{key[1]}", "now equal to", old["derived_from"], sorted(r), flush=True)
    if DRY:
        continue
    for name, a in r.items():
        moved = MOVED / a["relative_path"]
        moved.parent.mkdir(parents=True, exist_ok=True)
        if (DATA / a["relative_path"]).exists():
            shutil.move(DATA / a["relative_path"], moved)
    vdir = DATA / "datasets" / key[0] / "versions" / key[1]
    state = json.loads((vdir / "state.json").read_text())
    state["metadata"]["rules"] = WHY_SAME.format(start=old["derived_from"])
    state["metadata"].pop("files", None)
    state["updated_at"] = NOW
    (vdir / "state.json").write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n")

    def edit(row, src=src, r=r, start=old["derived_from"]):
        for a in row["artifacts"]:
            if a["name"] in r:
                b = src[a["name"]]
                for k in ("root_alias", "relative_path", "expected_bytes", "sha256", "metadata"):
                    if k in b:
                        a[k] = copy.deepcopy(b[k])
        why = WHY_SAME.format(start=start)
        row["recipe_parameters"]["rounds"] = why
        prov = row["provenance"]
        prov["description"] = f"{row['dataset_id']}@{FINAL.sub('', row['version'])} 的训练文本终版 v4：{why}。"
        for split in row["splits"].values():
            (split.get("statistics") or {}).pop("final_v4_changed_records", None)
        prov["record_correction"] = (
            (prov["record_correction"] + "\n" if prov.get("record_correction") else "")
            + "2026-11-28 原地修正，版本名不变：专名词表加入“四句话，十六字”后，规则 9 在本版本没有要改的数字，text 产物改为引用起点版本 "
            + start + " 的文件；原 v4 文件移到 /workspace/data/migration/text-final-v4-20261128/，原 sha256："
            + "；".join(f"{k} {v['sha256']}" for k, v in sorted(r.items()))
        )

    assert edit_declaration(CATALOG, key[0], key[1], edit), key
print("changed versions", len(changed), "of", len(new) + len(same))
(REBUILD / "changed-versions.txt").write_text("".join(f"{d} {v}\n" for d, v in changed))

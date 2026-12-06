"""Write provenance.superseded_by on the text-fix versions each final replaces: the recipe version when it is itself a
training-text derivation (-punc-, train-punc-v1, -punchw), and the -ctxclean- / -zhenfix- versions between it and the
final's starting point. Base datasets (legacy, raw turn-taking, pools without a text fix) are left alone: the final
does not replace them. Run from the audio-data-contract clone: python -I mark_superseded.py"""
import re
from pathlib import Path

from ruamel.yaml import YAML

TEXT_FIX = re.compile(r"(-punc-\d{8}|^train-punc-v1-\d{8}|-punchw2?-\d{8}|-ctxclean-\d{8}|-zhenfix-\d{8})")
finals = YAML(typ="safe").load(Path("catalog/text_final_v1.yaml").read_text())
target = {}
for e in finals:
    ds, fin = e["dataset_id"], e["version"]
    recipe = fin[: -len("-final-v1-20261120")]
    start = e["derived_from"].split("@", 1)[1]
    chain = [recipe] + [v for v in [start] if v != recipe]
    # intermediate versions between recipe and start (e.g. ...-ctxclean-20261110 when start is ...-zhenfix-20261117)
    tail = start[len(recipe):]
    parts = re.findall(r"-(?:ctxclean|zhenfix)-\d{8}", tail)
    for i in range(1, len(parts)):
        chain.append(recipe + "".join(parts[:i]))
    for v in chain:
        if TEXT_FIX.search(v):
            target[(ds, v)] = f"{ds}@{fin}"
yaml = YAML()
yaml.preserve_quotes = True
yaml.width = 4096
marked = 0
for path in sorted(Path("catalog").glob("*.yaml")):
    if path.name == "text_final_v1.yaml":
        continue
    text = path.read_text()
    if not any(f"version: {v}" in text or f"version: '{v}'" in text for (_, v) in target):
        continue
    data = yaml.load(text)
    hit = 0
    for e in data or []:
        k = (e.get("dataset_id"), str(e.get("version")))
        if k in target and (e.get("provenance") or {}).get("superseded_by") != target[k]:
            e.setdefault("provenance", {})["superseded_by"] = target[k]
            hit += 1
    if hit:
        head = "".join(line + "\n" for line in text.splitlines()[:5] if line.startswith("#"))
        with path.open("w") as w:
            body = __import__("io").StringIO()
            yaml.dump(data, body)
            out = body.getvalue()
            w.write(out if out.startswith("#") else head + out)
        marked += hit
        print(path.name, hit, flush=True)
print("marked", marked, "of", len(target))

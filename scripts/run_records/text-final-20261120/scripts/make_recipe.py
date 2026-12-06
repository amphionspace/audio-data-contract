"""Copy a training data config with every top-level train entry switched to its final text version
(<version>-final-v1-20261120, catalog/text_final_v1.yaml); everything else (weights, splits, exclude lists,
online_mix, eval entries) unchanged. Usage: python -I make_recipe.py IN.yaml OUT.yaml CATALOG_YAML"""
import sys
from pathlib import Path

from ruamel.yaml import YAML

src, dst, catalog = (Path(p) for p in sys.argv[1:4])
finals = {(e["dataset_id"], str(e["version"])) for e in YAML(typ="safe").load(catalog.read_text())}
yaml = YAML()
yaml.preserve_quotes = True
yaml.width = 4096
doc = yaml.load(src.read_text())
changed, kept = 0, []
for x in doc["train"]:
    final = f"{x['version']}-final-v1-20261120"
    if (x["dataset_id"], final) in finals:
        x["version"] = final
        changed += 1
    else:
        kept.append(f"{x['dataset_id']}@{x['version']}:{x.get('split')}")
with dst.open("w") as w:
    w.write(f"# {src.name} 的训练文本终版对照（2026-11-20）：train 里 {changed} 条换成 <版本>-final-v1-20261120，"
            "规范见 audio-data-contract docs/reference/training-text.md；其余内容不变。\n")
    yaml.dump(doc, w)
print("switched", changed, "kept", len(kept))
for k in kept:
    print("  kept", k)

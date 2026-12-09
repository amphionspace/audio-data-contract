"""Catalog declaration of a synthetic tse_benchmark version built with ``build.py --no-register``.

build.py writes the records and audio index before it stops at --no-register but does not keep the declaration;
this rebuilds the ``results`` it rendered from the files on disk and calls the same ``register`` (which rewrites
the same records and index) to get it. Run from the audio-data-contract checkout:
    uv run --extra preparation --with pyyaml python <this> RECIPE ROOTS_JSON OUT_YAML
"""
import gzip
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, "scripts/ts_benchmark")
import build  # noqa: E402


def main(recipe_path, roots_path, out):
    recipe = yaml.safe_load(Path(recipe_path).read_text())
    roots = json.loads(Path(roots_path).read_text())
    alias, version = recipe["dataset_id"], recipe["version"]
    data_root = Path(roots[alias])
    splits = build.expand_splits(recipe)
    index = {}
    with gzip.open(data_root / "versions" / version / "audio-index.jsonl.gz", "rt") as f:
        for line in f:
            e = json.loads(line)
            index[e["cut_id"]] = {"cut_id": e["cut_id"], "relative_path": e["relative_path"].split("/", 2)[2],
                                  "num_frames": e["num_frames"], "duration": e["duration"], "sha256": e["sha256"]}
    results = []
    for split in splits:
        with gzip.open(data_root / "versions" / version / "records" / f"{split['name']}.jsonl.gz", "rt") as f:
            for line in f:
                r = json.loads(line)
                slots = {s["name"]: s["ref"]["cut_id"] for s in r["audio_slots"]}
                entries = [index[slots["mixture"]], index[slots["enrollment"]]]
                entries += [index[slots[k]] for k in sorted(slots) if k.startswith("target_")]
                results.append({"split": split["name"], "index": int(r["id"].rsplit(":", 1)[1]), "target": r["target"],
                                "labels": r["labels"], "metadata": r["metadata"], "entries": entries})
    declaration = build.register(recipe, splits, results, data_root, alias)
    Path(out).write_text(yaml.safe_dump([declaration], allow_unicode=True, sort_keys=False, width=512),
                         encoding="utf-8")
    print(version, len(results), "records")


if __name__ == "__main__":
    main(*sys.argv[1:4])

"""Rebuild the Lance record indexes of the listed versions: builds run in parallel, registration (YAML edits) runs
one at a time in this process. Each version's old record_index directory is removed first, as build-record-index
needs an empty destination. Run from the audio-data-contract clone:
    .venv/bin/python <this> <catalog dir> <todo file: "dataset version" lines> <log> [workers]
"""

import json
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from audio_data_contract.catalog import load_catalog
from audio_data_contract.record_index import MANIFEST_NAME, build_index, catalog_ref, register_index
from audio_data_contract.roots import load_roots

ROOTS = "/workspace/data/registry/roots.json"


def build(catalog_dir, ds, ver, dest):
    t0 = time.time()
    shutil.rmtree(dest, ignore_errors=True)
    manifest = build_index(load_catalog(catalog_dir), ds, ver, dest, load_roots(ROOTS))
    return manifest["split_counts"], time.time() - t0


def main():
    catalog_dir, todo, log = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    jobs = [line.split() for line in todo.read_text().splitlines() if line.strip()]
    roots = load_roots(ROOTS)
    with ProcessPoolExecutor(workers) as pool, log.open("a") as out:
        futs = {}
        for ds, ver in jobs:
            dest = f"/workspace/data/datasets/{ds}/versions/{ver}/record_index"
            futs[pool.submit(build, catalog_dir, ds, ver, dest)] = (ds, ver, dest)
        bad = 0
        for fut in as_completed(futs):
            ds, ver, dest = futs[fut]
            try:
                counts, secs = fut.result()
                alias = load_catalog(catalog_dir).get(ds, ver).artifacts[0].root_alias
                ref = catalog_ref(Path(dest) / MANIFEST_NAME, name="record_index", roots=roots, root_alias=alias)
                register_index(catalog_dir, ds, ver, ref, counts)
                out.write(f"{ds}@{ver} rc=0 {secs:.0f}s {json.dumps(counts)}\n")
            except Exception as exc:  # report and go on; the log is checked afterwards
                bad += 1
                out.write(f"{ds}@{ver} rc=1 {type(exc).__name__}: {exc}\n")
            out.flush()
    print("done", len(jobs), "failed", bad)


if __name__ == "__main__":
    main()

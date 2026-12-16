#!/usr/bin/env python3
"""Exact-reproduction check of a released TSE benchmark set (AF-630 point 4, 李煦 12-14).

Regenerates every audio file of the set in a scratch dir, in a fresh process, from only what a user would get:
the sample list (synthetic: plan.jsonl.gz; real: manifest.jsonl), the room-response files (rir/*.npz; gpuRIR draws
its diffuse tail from an unseeded GPU random generator, so room responses are shipped rather than re-simulated),
these scripts and the source audio. Then compares every file byte for byte (sha256) with the released one, and the
regenerated manifest records with the released records. Real sets: only the enroll_degraded enrollments are
generated here (mixtures are cuts of the source recordings and original enrollments are DeepFilterNet3 output;
see repro/sources.md for those).

    python repro_check.py --set syn-zh-v4 --scratch /tmp/tse-repro-v4    # writes ../repro/check-<set>.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402

V = Path(__file__).resolve().parents[1]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def synthetic(rel, scratch, workers):
    out = scratch / rel.name
    (out / "rir").parent.mkdir(parents=True, exist_ok=True)
    (out / "rir").symlink_to(rel / "rir")
    shutil.copy(rel / "plan.jsonl.gz", out / "plan.jsonl.gz")
    plans = list(build.rows(out / "plan.jsonl.gz"))
    with ProcessPoolExecutor(workers) as pool:
        list(pool.map(build.render_job, [(p, str(out)) for p in plans], chunksize=1))
    new = {r["id"]: r for p in sorted((out / "manifest-parts").glob("*.jsonl")) for r in build.rows(p)}
    old = {r["id"]: r for r in build.rows(rel / "manifest.jsonl")}
    files = [r[k] for r in old.values() for k in ("mixture", "enrollment", "reference")]
    return new, old, files


def real(rel, scratch):
    out = scratch / rel.name
    new, files = {}, []
    for r in build.rows(rel / "manifest.jsonl"):
        new[r["id"]] = r
        if r["condition"] != "enroll_degraded":
            continue
        enroll = build.read_segment(rel / r["enroll_input"])
        z = np.load(rel / "rir" / f"{r['window_id']}.npz")
        spec = {"parts": r["enroll_noise_parts"], "snr_db": r["enroll_snr_db"]}
        deg, _ = build.add_noise(build.conv(enroll, z["full"], len(enroll)), spec)
        deg = build.fade_out(deg.astype(np.float32))
        deg *= min(1.0, build.PEAK / max(float(np.abs(deg).max()), 1e-9))
        build.write_wav(out / r["enrollment"], deg)
        files.append(r["enrollment"])
    return {}, {}, files  # records are not regenerated for real sets


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--workers", type=int, default=48)
    a = ap.parse_args()
    rel, scratch = V / "release" / a.set, Path(a.scratch)
    shutil.rmtree(scratch / a.set, ignore_errors=True)
    new, old, files = real(rel, scratch) if a.set.startswith("real") else synthetic(rel, scratch, a.workers)
    diff = [f for f in files if sha(rel / f) != sha(scratch / a.set / f)]
    rec_diff = [i for i in old if new.get(i) != old[i]]
    report = {"set": a.set, "files_compared": len(files), "files_identical": len(files) - len(diff),
              "file_diff_examples": diff[:10], "records_compared": len(old), "records_identical": len(old) - len(rec_diff),
              "record_diff_examples": rec_diff[:10]}
    (V / "repro").mkdir(exist_ok=True)
    (V / "repro" / f"check-{a.set}.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    shutil.rmtree(scratch / a.set)
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()

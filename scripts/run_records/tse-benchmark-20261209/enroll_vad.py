"""Speech (silero VAD) in the stored enrollment of every tse_benchmark record: whole file and first 5 s.

Prompted by the ts_asr_benchmark enroll-fix (ts-short1-fix-20261209): VCTK clips open with 0.6-0.8 s of silence.
    PYTHONPATH=<dir with silero_vad> python enroll_vad.py OUT.jsonl [VERSION ...]
Prints a per version / group table (default: the three v1 versions).
"""
import gzip
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf

ROOTS = json.loads(Path("/workspace/data/registry/roots.json").read_text())
DATA = Path(ROOTS["tse_benchmark"]) / "versions"
VERSIONS = ("v1-20261209", "en-v1-20261209", "real-v1-20261209")
_model = None


def speech(path):
    global _model
    import torch
    from silero_vad import get_speech_timestamps, load_silero_vad

    torch.set_num_threads(1)
    if _model is None:
        _model = load_silero_vad()
    w, sr = sf.read(path, dtype="float32")
    if w.ndim > 1:
        w = w.mean(axis=1)
    spans = [(t["start"] / sr, t["end"] / sr)
             for t in get_speech_timestamps(torch.from_numpy(w), _model, sampling_rate=sr)]
    first5 = sum(max(0.0, min(e, 5.0) - s) for s, e in spans if s < 5.0)
    return {"duration": round(len(w) / sr, 3), "speech": round(sum(e - s for s, e in spans), 3),
            "first5_speech": round(first5, 3), "onset": round(spans[0][0], 3) if spans else None}


def jobs(versions):
    for version in versions:
        index = {}
        for line in gzip.open(DATA / version / "audio-index.jsonl.gz", "rt"):
            e = json.loads(line)
            index[e["cut_id"]] = Path(ROOTS[e.get("root_alias") or "tse_benchmark"]) / e["relative_path"]
        for f in sorted((DATA / version / "records").glob("*.jsonl.gz")):
            for line in gzip.open(f, "rt"):
                r = json.loads(line)
                cut = next(s["ref"]["cut_id"] for s in r["audio_slots"] if s["name"] == "enrollment")
                lang = r.get("language") or ("en" if version.startswith("en") else "zh")
                yield {"version": version, "id": r["id"], "lang": lang, "group": r["labels"]["group"],
                       "kind": r["labels"]["kind"], "path": str(index[cut])}


def run(job):
    return {**{k: v for k, v in job.items() if k != "path"}, **speech(job["path"])}


def main(out, versions=VERSIONS):
    todo = list(jobs(versions))
    with ProcessPoolExecutor(16) as ex:
        rows = list(ex.map(run, todo, chunksize=32))
    with open(out, "w") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    by = defaultdict(list)
    for row in rows:
        by[(row["version"], row["lang"], row["group"])].append(row)
    print("version lang group n | speech p10/med (s) | first5 p10/med (s) | first5<3s | onset med (s)")
    for key, rs in sorted(by.items()):
        sp = np.array([r["speech"] for r in rs])
        f5 = np.array([r["first5_speech"] for r in rs])
        on = [r["onset"] for r in rs if r["onset"] is not None]
        print(*key, len(rs), "|", f"{np.percentile(sp, 10):.2f}/{np.median(sp):.2f}", "|",
              f"{np.percentile(f5, 10):.2f}/{np.median(f5):.2f}", "|", int((f5 < 3).sum()), "|",
              f"{np.median(on):.2f}" if on else "-")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:] or VERSIONS)

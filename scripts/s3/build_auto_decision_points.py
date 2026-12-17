#!/usr/bin/env python3
"""Decision points of split-track conversations without expert labels, from the acoustic reading alone.

Rows come from the paired-track index of AF-788 (/workspace/data/staging/fullduplex-20261211/stats/
paired-tracks-*.jsonl.gz): two mono FLAC files ("files") or one multi-channel FLAC inside a tar ("tar", "offset",
"size", "channels"). Each pair is read in CHUNK-second pieces, run through the same acoustic reading as
acoustic_cross_check.py (Silero VAD per track, leak-aware bleed suppression, short segments next to the other talker
as backchannels) and turned into events by build_decision_points.derive_events. Events carry source "auto"; they may
only be trained on for event types that passed a human agreement check.

--hold-out-participants marks sessions with a listed participant as the test split (Seamless file names end in
_P<digits>[letter]; see select_seamless_holdout.py); --only-test keeps only those sessions.

    python -I build_auto_decision_points.py --pairs paired-tracks-20261216.jsonl.gz --roots roots.json \
        --silero-jit silero_vad.jit --output <out>/auto_events.jsonl.gz [--dataset otospeech_full_duplex_280h] \
        [--limit 200] [--workers 16]
"""

import argparse
import collections
import gzip
import hashlib
import importlib.util
import io
import json
import re
from multiprocessing import Pool
from pathlib import Path


_acc = None
_args = None
_roots = None


def acc():
    global _acc
    if _acc is None:
        spec = importlib.util.spec_from_file_location("acc", Path(__file__).with_name("acoustic_cross_check.py"))
        _acc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_acc)
    return _acc


def read_pair(row):
    import soundfile as sf
    root = Path(_roots[row["dataset"]])
    if "files" in row:
        tracks = [sf.read(root / p, dtype="float32", always_2d=True) for p in row["files"]]
        return [t[0][:, 0] for t in tracks], tracks[0][1]
    with (root / row["tar"]).open("rb") as archive:
        archive.seek(row["offset"])
        audio, sr = sf.read(io.BytesIO(archive.read(row["size"])), dtype="float32", always_2d=True)
    return [audio[:, c] for c in row["channels"]], sr


def run(line):
    row = json.loads(line)
    tracks, sr = read_pair(row)
    n = min(len(t) for t in tracks)
    a = acc()
    p = {c: a.speech_probs(tracks[c][:n], sr) for c in (0, 1)}
    e = {c: a.energy_db(tracks[c][:n], sr) for c in (0, 1)}
    segments = a.acoustic_segments(p, e, [0, 1])
    events = a.builder().derive_events(segments) or []
    for x in events:
        x["source"] = "auto"
        x["conf"] = 0.5
    return {"id": f"{row['dataset']}:{row['session']}", "dataset_id": row["dataset"], "version": row["version"],
            "session": row["session"], "split": row.get("eval_split") or "train", "pair": row,
            "duration_s": round(n / sr, 3), "sample_rate_hz": sr, "events": events,
            "segments": [[round(x[0], 3), round(x[1], 3), x[2], x[3]] for x in segments]}


def init(args):
    global _args, _roots
    _args = args
    _roots = json.loads(Path(args.roots).read_text())
    acc().init(argparse.Namespace(threads=args.threads, silero_jit=args.silero_jit))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pairs", type=Path, required=True)
    parser.add_argument("--roots", default="/workspace/data/registry/roots.json")
    parser.add_argument("--silero-jit", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--dataset", action="append", help="only these datasets (repeatable)")
    parser.add_argument("--limit", type=int, help="first N sessions per dataset in a seeded hash order")
    parser.add_argument("--hold-out-participants", type=Path)
    parser.add_argument("--only-test", action="store_true", help="only sessions with a held-out participant")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--threads", type=int, default=4)
    args = parser.parse_args()
    held = set(args.hold_out_participants.read_text().split()) if args.hold_out_participants else set()
    rows = collections.defaultdict(list)
    with gzip.open(args.pairs, "rt", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            if args.dataset and row["dataset"] not in args.dataset:
                continue
            parts = {m for p in row.get("files", []) for m in re.findall(r"_P(\d+)[A-Za-z]?\.flac$", p)}
            if parts & held:
                row["eval_split"] = "test"
            elif args.only_test:
                continue
            key = hashlib.sha256(f"s3-auto\0{row['dataset']}\0{row['session']}".encode()).hexdigest()
            rows[row["dataset"]].append((key, json.dumps(row)))
    lines = []
    for dataset, items in sorted(rows.items()):
        items.sort()
        lines += [line for _, line in (items[:args.limit] if args.limit else items)]
    counts = collections.Counter()
    hours = collections.Counter()
    with Pool(args.workers, initializer=init, initargs=(args,)) as pool, \
            gzip.open(args.output, "wt", encoding="utf-8") as out:
        for result in pool.imap_unordered(run, lines, chunksize=2):
            hours[(result["dataset_id"], result["split"])] += result["duration_s"] / 3600
            for x in result["events"]:
                counts[(result["split"], x["type"])] += 1
            out.write(json.dumps(result, ensure_ascii=False) + "\n")
    report = {"sessions": len(lines), "hours": {f"{d}/{s}": round(h, 2) for (d, s), h in sorted(hours.items())},
              "events": {f"{s}/{t}": n for (s, t), n in sorted(counts.items())}}
    args.output.with_suffix("").with_suffix(".report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()

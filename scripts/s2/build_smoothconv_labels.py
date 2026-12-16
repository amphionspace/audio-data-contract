#!/usr/bin/env python3
"""Emotion and vocal-event segments of SmoothConv, kept apart from FastTurn-Testset and DuplexConv, for S2.

SmoothConv (smoothconv@hf-cd74b4fca285) has one multi-channel WAV per clip (one channel per talker) and a JSON whose
instances carry a 0-based channelIndex, start / end in seconds, and human labels: speaker (clip-local, e.g. B1),
gender, age, turn, emotion, "speech event" (laugh, cough, sigh ...) and the transcript. Each record here is one
instance: the talker's channel over the instance span, with the labels.

Recordings that must not be used (DATA-REQUEST item 5), removed by session (the token before "_seg" in the clip name,
so every cut of a recording goes):
- FastTurn-Testset: its keys are SmoothConv instance ids (--fastturn-data, the release's data.jsonl).
- DuplexConv: its file names carry no session, so sources are matched by transcript. A clip is the same recording as a
  DuplexConv file when >= 2 of its long sentences (>= 8 characters after normalization) re-appear in that one file,
  or one sentence of >= 15 characters appears in exactly one DuplexConv file. Spontaneous conversation rarely
  repeats such sentences; short common phrases (greetings, textbook lines) hit by chance and are not counted.

Kept instances: a labelled talker (not "unknown"), 0.3-30 s, with a known emotion or at least one vocal event in
EVENTS. labels.emotion4 maps neutral / happy / angry / sad; other emotions give null. A seeded hash order of sessions
picks the holdout split (sessions until they hold --holdout-fraction of the records).

    python -I build_smoothconv_labels.py --smoothconv-dir <smoothconv>/source/hf-cd74b4fca285 \
        --duplexconv-dir <duplexconv>/source/hf-0bb99da7ab7a --fastturn-data data.jsonl \
        --version s2-labels-20261216 --output-dir <smoothconv>/versions/s2-labels-20261216
"""

import argparse
import collections
import gzip
import hashlib
import io
import json
import re
import shutil
import tarfile
import wave
from pathlib import Path

EVENTS = {"laugh", "cough", "sigh", "throat clearing", "yawn", "cry", "sneeze", "hiccup", "whisper", "shouting",
          "screaming"}
FOUR = {"neutral", "happy", "angry", "sad"}
UNKNOWN_EMOTION = {None, "", "unknown emotion"}
TAG = re.compile(r"<[^>]*>|\[[^\]]*\]")
DROP = re.compile(r"[\W_]+", re.UNICODE)
MIN_CHARS, UNIQUE_CHARS = 8, 15


def norm(text):
    return DROP.sub("", TAG.sub("", text or "")).lower()


def session_of(clip_name):
    parts = clip_name.split("_")
    return parts[next(i for i, p in enumerate(parts) if p.startswith("seg")) - 1]


def as_list(value):
    if value is None:
        return []
    return list(value) if isinstance(value, (list, tuple)) else [value]


def write_jsonl_gz(path, rows):
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0) as gz:
        for row in rows:
            gz.write((json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n").encode())
    path.write_bytes(buf.getvalue())


def duplex_index(duplex_dir):
    index = collections.defaultdict(set)
    for sub in ("edu", "Edu", "none_Edu"):
        with tarfile.open(duplex_dir / sub / "jsons.tar.gz", "r:gz") as tar:
            for member in tar:
                if not (member.isfile() and member.name.endswith(".json")):
                    continue
                data = json.load(tar.extractfile(member))
                for track in data.get("asr") or []:
                    for utt in track or []:
                        text = norm((utt.get("labels") or {}).get("txt"))
                        if len(text) >= MIN_CHARS:
                            index[text].add(f"{sub}/{member.name}")
    return index


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--smoothconv-dir", type=Path, required=True)
    ap.add_argument("--duplexconv-dir", type=Path, required=True)
    ap.add_argument("--fastturn-data", type=Path, required=True)
    ap.add_argument("--version", required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    ap.add_argument("--source-version", default="hf-cd74b4fca285")
    ap.add_argument("--holdout-fraction", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=20261216)
    args = ap.parse_args()

    clips = {}
    for path in sorted(args.smoothconv_dir.glob("*/*.json")):
        clips[f"{path.parent.name}/{path.stem}"] = json.loads(path.read_text(encoding="utf-8")).get("instances", [])

    fastturn = {json.loads(line)["key"] for line in args.fastturn_data.read_text(encoding="utf-8").splitlines()}
    reasons = collections.defaultdict(set)
    for clip, insts in clips.items():
        if any(x.get("id") in fastturn for x in insts):
            reasons[session_of(clip.split("/")[1])].add("fastturn")
    index = duplex_index(args.duplexconv_dir)
    duplex_hits = {}
    for clip, insts in clips.items():
        texts = {t for t in (norm(x.get("text")) for x in insts) if len(t) >= MIN_CHARS}
        per_file = collections.Counter(f for t in texts for f in index.get(t, ()))
        unique_long = [t for t in texts if len(t) >= UNIQUE_CHARS and len(index.get(t, ())) == 1]
        if (per_file and per_file.most_common(1)[0][1] >= 2) or unique_long:
            reasons[session_of(clip.split("/")[1])].add("duplexconv")
            duplex_hits[clip] = {"best_file": per_file.most_common(1)[0][0] if per_file else None,
                                 "best_hits": per_file.most_common(1)[0][1] if per_file else 0,
                                 "unique_long": unique_long}

    kept, skipped = [], collections.Counter()
    for clip, insts in clips.items():
        session = session_of(clip.split("/")[1])
        if session in reasons:
            skipped["clip in an excluded session"] += len(insts)
            continue
        for x in insts:
            a = x.get("attributes") or {}
            speaker = a.get("speaker")
            emotion = as_list(a.get("emotion"))
            emotion = emotion[0] if len(emotion) == 1 else None
            events = sorted(set(as_list(a.get("speech event"))) & EVENTS)
            duration = x["end"] - x["start"]
            if speaker in (None, "", "unknown"):
                skipped["no talker label"] += 1
            elif not 0.3 <= duration <= 30:
                skipped["shorter than 0.3 s or longer than 30 s"] += 1
            elif emotion in UNKNOWN_EMOTION and not events:
                skipped["no emotion and no vocal event"] += 1
            else:
                kept.append((session, clip, x, speaker, None if emotion in UNKNOWN_EMOTION else emotion, events, a))

    sessions = collections.Counter(k[0] for k in kept)
    order = sorted(sessions, key=lambda s: hashlib.sha1(f"{args.seed}:{s}".encode()).hexdigest())
    held, covered = set(), 0
    for s in order:
        if covered >= args.holdout_fraction * len(kept):
            break
        held.add(s)
        covered += sessions[s]

    out = args.output_dir
    out.mkdir(parents=True, exist_ok=True)
    rows = {"train": [], "holdout": []}
    used = set()
    for session, clip, x, speaker, emotion, events, a in kept:
        split = "holdout" if session in held else "train"
        cut_id = f"smoothconv:{clip}"
        used.add(clip)
        turn = as_list(a.get("turn"))
        rows[split].append({
            "schema_version": "audio-record/1.0",
            "id": f"smoothconv:{clip}:{x['id']}",
            "task": "ser",
            "target": emotion or "unknown",
            "language": "zh",
            "labels": {"reference_kind": "human", "emotion": emotion,
                       "emotion4": emotion if emotion in FOUR else None, "events": events,
                       "speaker": f"smoothconv:{session}:{speaker}", "gender": a.get("gender"), "age": a.get("age"),
                       "turn": turn[0] if len(turn) == 1 else None},
            "hotwords": [],
            "audio_slots": [{"name": "primary", "ref": {
                "dataset_id": "smoothconv", "version": args.version, "split": split, "cut_id": cut_id,
                "channel": x["channelIndex"], "start": round(x["start"], 3), "duration": round(x["end"] - x["start"], 3)}}],
            "metadata": {"transcript": x.get("text"), "clip": clip, "session": session, "instance_id": x["id"],
                         "speech_events": as_list(a.get("speech event"))},
        })
    index_rows = []
    for clip in sorted(used):
        path = args.smoothconv_dir / f"{clip}.wav"
        with wave.open(str(path)) as w:
            rate, channels, frames = w.getframerate(), w.getnchannels(), w.getnframes()
        index_rows.append({"cut_id": f"smoothconv:{clip}", "root_alias": "smoothconv",
                           "relative_path": f"source/{args.source_version}/{clip}.wav", "sample_rate": rate,
                           "channels": channels, "num_frames": frames, "duration": frames / rate})
    for split, recs in rows.items():
        write_jsonl_gz(out / f"records_{split}.jsonl.gz", sorted(recs, key=lambda r: r["id"]))
    write_jsonl_gz(out / "audio_index.jsonl.gz", index_rows)
    clip_count = collections.Counter(session_of(c.split("/")[1]) for c in clips)
    (out / "excluded-sessions.tsv").write_text(
        "session\treasons\tclips\n" + "".join(f"{s}\t{','.join(sorted(r))}\t{clip_count[s]}\n"
                                               for s, r in sorted(reasons.items())), encoding="utf-8")
    shutil.copyfile(args.fastturn_data, out / "fastturn-testset-data.jsonl")

    def stats(recs):
        return {"records": len(recs), "hours": round(sum(r["audio_slots"][0]["ref"]["duration"] for r in recs) / 3600, 3),
                "sessions": len({r["metadata"]["session"] for r in recs}),
                "emotion": dict(collections.Counter(r["labels"]["emotion"] for r in recs).most_common()),
                "events": dict(collections.Counter(e for r in recs for e in r["labels"]["events"]).most_common()),
                "no_transcript": sum(not r["metadata"]["transcript"] for r in recs)}

    report = {"version": args.version, "params": {"holdout_fraction": args.holdout_fraction, "seed": args.seed,
                                                  "events": sorted(EVENTS), "min_chars": MIN_CHARS,
                                                  "unique_chars": UNIQUE_CHARS},
              "clips": len(clips), "fastturn_keys": len(fastturn),
              "excluded_sessions": {"fastturn": sum("fastturn" in r for r in reasons.values()),
                                    "duplexconv": sum("duplexconv" in r for r in reasons.values()),
                                    "union": len(reasons), "clips": sum(clip_count[s] for s in reasons)},
              "duplexconv_matches": duplex_hits, "skipped_instances": dict(skipped),
              "splits": {s: stats(r) for s, r in rows.items()}}
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("excluded_sessions", "skipped_instances", "splits")}, ensure_ascii=False,
                     indent=1))


if __name__ == "__main__":
    main()

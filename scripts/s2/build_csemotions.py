#!/usr/bin/env python3
"""Speech-emotion records of CSEMOTIONS with a speaker-disjoint test split, for AmphionLive next-gen S2 (gate G3).

CSEMOTIONS (huggingface.co/datasets/ATH-MaaS/CSEMOTIONS, see upstream NOTICE for ESD): 4,160 Mandarin utterances by 10 professional
voice actors (5 female, 5 male) in seven emotions (neutral, happy, angry, sad, surprise, playfulness, fearful),
studio WAV. The upstream release is parquet; each row holds the WAV bytes, the transcript, the emotion and the
speaker. This script writes each WAV out unchanged (audio/<speaker>/<shard>-<row>.wav) and builds records.

- target and labels.emotion are the emotion the actor performed; labels.emotion4 maps neutral / happy / angry / sad
  and is null for the other three.
- Each sentence is written for one emotion and read only in that emotion, so the words give the emotion away:
  a test score on this set does not show that the emotion was heard.
- Reserve --test-per-gender actors of each gender. Keep a seeded quarter of their normalized sentences for
  testing and exclude every recording of those sentences from training.

    python build_csemotions.py --source-dir <csemotions>/source/hf-19498e62 \
        --version ser-split-20261216 --output-dir <csemotions>/versions/ser-split-20261216
"""

import argparse
import collections
import gzip
import hashlib
import io
import json
import re
import unicodedata
import wave
from pathlib import Path

import pyarrow.parquet as pq

FOUR = {"neutral", "happy", "angry", "sad"}


def sentence(text):
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", text).lower())


def write_jsonl_gz(path, rows):
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0) as gz:
        for row in rows:
            gz.write((json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n").encode())
    path.write_bytes(buf.getvalue())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source-dir", type=Path, required=True)
    ap.add_argument("--version", required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    ap.add_argument("--test-per-gender", type=int, default=2)
    ap.add_argument("--seed", type=int, default=20261216)
    args = ap.parse_args()

    out = args.output_dir
    items = []
    for shard in sorted((args.source_dir / "data").glob("train-*.parquet")):
        table = pq.read_table(shard)
        for row, rec in enumerate(table.to_pylist()):
            items.append((shard.stem, row, rec))
    speakers = sorted({rec["speaker"] for _, _, rec in items})
    gender = {s: "female" if s.lower().startswith("female") else "male" if s.lower().startswith("male") else None
              for s in speakers}
    if None in gender.values():
        raise SystemExit(f"cannot tell the gender of {[s for s, g in gender.items() if g is None]}")
    order = sorted(speakers, key=lambda s: hashlib.sha1(f"{args.seed}:{s}".encode()).hexdigest())
    test = set()
    for g in ("female", "male"):
        test |= set([s for s in order if gender[s] == g][: args.test_per_gender])

    test_texts = {sentence(rec["text"]) for _, _, rec in items if rec["speaker"] in test}
    test_texts = {text for text in test_texts if int(hashlib.sha1(f"{args.seed}:{text}".encode()).hexdigest(), 16) % 4 == 0}
    rows = {"train": [], "test": []}
    index = []
    for shard, row, rec in items:
        speaker, emotion = rec["speaker"], rec["emotion"].strip().lower()
        if (speaker in test) != (sentence(rec["text"]) in test_texts):
            continue
        rel = f"audio/{speaker}/{shard}-{row:04d}.wav"
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        data = rec["audio"]["bytes"]
        path.write_bytes(data)
        with wave.open(str(path)) as w:
            rate, channels, frames = w.getframerate(), w.getnchannels(), w.getnframes()
        cut_id = f"csemotions:{speaker}:{shard}-{row:04d}"
        split = "test" if speaker in test else "train"
        index.append({"cut_id": cut_id, "root_alias": "csemotions", "relative_path": f"versions/{args.version}/{rel}",
                      "sample_rate": rate, "channels": channels, "num_frames": frames, "duration": frames / rate})
        rows[split].append({
            "schema_version": "audio-record/1.0",
            "id": cut_id,
            "task": "ser",
            "target": emotion,
            "language": "zh",
            "labels": {"reference_kind": "human", "emotion": emotion, "emotion4": emotion if emotion in FOUR else None,
                       "speaker": f"csemotions:{speaker}", "gender": gender[speaker]},
            "hotwords": [],
            "audio_slots": [{"name": "primary", "ref": {"dataset_id": "csemotions", "version": args.version, "split": split,
                                                        "cut_id": cut_id, "start": 0.0, "duration": round(frames / rate, 3)}}],
            "metadata": {"text": rec.get("text"), "upstream_file": rec["audio"].get("path"), "shard": shard, "row": row},
        })

    for split, recs in rows.items():
        write_jsonl_gz(out / f"records_{split}.jsonl.gz", recs)
    write_jsonl_gz(out / "audio_index.jsonl.gz", sorted(index, key=lambda r: r["cut_id"]))
    (out / "test-speakers.txt").write_text("".join(f"csemotions:{s}\n" for s in sorted(test)), encoding="utf-8")
    texts = collections.defaultdict(set)
    for _, _, rec in items:
        texts[rec["text"]].add(rec["emotion"].strip().lower())
    report = {"version": args.version, "params": {"test_per_gender": args.test_per_gender, "seed": args.seed},
              "speakers": {s: gender[s] for s in speakers}, "test_speakers": sorted(test),
              "test_sentences": len(test_texts), "excluded_for_isolation": len(items) - len(index),
              "distinct_texts": len(texts), "texts_in_several_emotions": sum(len(v) > 1 for v in texts.values()),
              "splits": {s: {"records": len(r), "hours": round(sum(x["audio_slots"][0]["ref"]["duration"] for x in r) / 3600, 3),
                             "speakers": len({x["labels"]["speaker"] for x in r}),
                             "emotion": dict(sorted(collections.Counter(x["labels"]["emotion"] for x in r).items())),
                             "emotion4_records": sum(x["labels"]["emotion4"] is not None for x in r)}
                         for s, r in rows.items()}}
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

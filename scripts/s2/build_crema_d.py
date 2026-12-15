#!/usr/bin/env python3
"""Speech-emotion records of CREMA-D with a speaker-disjoint test split, for AmphionLive next-gen S2 (gate G3).

CREMA-D: 7,442 clips of 91 actors (48 male, 43 female) reading 12 fixed sentences in six emotions (ANG, DIS, FEA,
HAP, NEU, SAD) at four levels (LO, MD, HI, XX = unspecified). File names are <actor>_<sentence>_<emotion>_<level>.

- target and labels.emotion are the emotion the actor was asked to portray; labels.emotion4 maps the four S2
  classes (neutral, happy, angry, sad) and is null for disgust and fear.
- metadata.voice_vote / voice_level are the crowd's audio-only majority vote(s) and mean intensity per vote
  (processedResults/summaryTable.csv), kept to filter clips whose sound does not carry the asked-for emotion.
- Clips whose WAV is shorter than --min-seconds, longer than --max-seconds or digitally silent are dropped (the
  README lists 1076_MTI_SAD_XX as having no audio: its WAV is 2.6 s of zeros); report.json names them.
- Test speakers: --test-per-sex actors of each sex, taken in seeded hash order; the rest train. Every split keeps
  all six emotions.

    python -I build_crema_d.py --source-dir <crema_d>/source/github-1658cd34 \
        --version ser-split-20261215 --output-dir <crema_d>/versions/ser-split-20261215
"""

import argparse
import array
import csv
import gzip
import hashlib
import io
import json
import wave
from collections import Counter
from pathlib import Path

EMOTIONS = {"ANG": "angry", "DIS": "disgust", "FEA": "fear", "HAP": "happy", "NEU": "neutral", "SAD": "sad"}
FOUR = {"angry", "happy", "neutral", "sad"}
LEVELS = {"LO": "low", "MD": "medium", "HI": "high", "XX": "unspecified"}
VOTES = {"A": "angry", "D": "disgust", "F": "fear", "H": "happy", "N": "neutral", "S": "sad"}
SENTENCES = {
    "IEO": "It's eleven o'clock.", "TIE": "That is exactly what happened.", "IOM": "I'm on my way to the meeting.",
    "IWW": "I wonder what this is about.", "TAI": "The airplane is almost full.",
    "MTI": "Maybe tomorrow it will be cold.", "IWL": "I would like a new alarm clock.",
    "ITH": "I think I have a doctor's appointment.", "DFA": "Don't forget a jacket.",
    "ITS": "I think I've seen this before.", "TSI": "The surface is slick.",
    "WSI": "We'll stop in a couple of minutes.",
}


def write_jsonl_gz(path, rows):
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0) as gz:
        for row in rows:
            gz.write((json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n").encode())
    path.write_bytes(buf.getvalue())


def read_csv(path):
    return list(csv.DictReader(path.read_text(encoding="utf-8").splitlines()))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source-dir", type=Path, required=True)
    ap.add_argument("--version", required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    ap.add_argument("--source-version", default="github-1658cd34")
    ap.add_argument("--test-per-sex", type=int, default=15)
    ap.add_argument("--min-seconds", type=float, default=0.5)
    ap.add_argument("--max-seconds", type=float, default=10.0)
    ap.add_argument("--seed", type=int, default=20261215)
    args = ap.parse_args()

    src, out = args.source_dir, args.output_dir
    actors = {r["ActorID"]: r for r in read_csv(src / "VideoDemographics.csv")}
    votes = {r["FileName"]: r for r in read_csv(src / "processedResults/summaryTable.csv")}
    order = sorted(actors, key=lambda a: hashlib.sha1(f"{args.seed}:{a}".encode()).hexdigest())
    test = set()
    for sex in ("Female", "Male"):
        test |= set([a for a in order if actors[a]["Sex"] == sex][: args.test_per_sex])

    rows = {"train": [], "test": []}
    index, dropped = [], {}
    for path in sorted((src / "AudioWAV").glob("*.wav")):
        name = path.stem
        actor, sentence, emotion, level = name.split("_")
        with wave.open(str(path)) as w:
            rate, channels, frames = w.getframerate(), w.getnchannels(), w.getnframes()
            samples = array.array("h", w.readframes(frames)) if w.getsampwidth() == 2 else None
        duration = frames / rate
        if not args.min_seconds <= duration <= args.max_seconds:
            dropped[name] = f"{duration:.3f} s"
            continue
        if samples is not None and not any(samples):
            dropped[name] = "silent"
            continue
        split = "test" if actor in test else "train"
        cut_id = f"crema_d:{name}"
        index.append({"cut_id": cut_id, "root_alias": "crema_d",
                      "relative_path": f"source/{args.source_version}/AudioWAV/{path.name}",
                      "sample_rate": rate, "channels": channels, "num_frames": frames, "duration": duration})
        demo, vote = actors[actor], votes.get(name, {})
        label = EMOTIONS[emotion]
        rows[split].append({
            "schema_version": "audio-record/1.0",
            "id": cut_id,
            "task": "ser",
            "target": label,
            "language": "en",
            "labels": {"reference_kind": "human", "emotion": label, "emotion4": label if label in FOUR else None,
                       "intensity": LEVELS[level], "speaker": f"crema_d:{actor}", "gender": demo["Sex"].lower()},
            "hotwords": [],
            "audio_slots": [{"name": "primary", "ref": {"dataset_id": "crema_d", "version": args.version, "split": split,
                                                        "cut_id": cut_id, "start": 0.0, "duration": round(duration, 3)}}],
            "metadata": {"sentence": sentence, "sentence_text": SENTENCES[sentence], "age": int(demo["Age"]),
                         "race": demo["Race"], "ethnicity": demo["Ethnicity"],
                         "voice_vote": [VOTES[v] for v in vote.get("VoiceVote", "").split(":") if v in VOTES],
                         "voice_level": [float(x) for x in vote.get("VoiceLevel", "").split(":") if x not in ("", "NA")]},
        })

    out.mkdir(parents=True, exist_ok=True)
    report = {"version": args.version, "params": vars(args) | {"source_dir": str(src), "output_dir": str(out)},
              "dropped": dropped, "test_speakers": sorted(f"crema_d:{a}" for a in test), "splits": {}}
    for split, recs in rows.items():
        write_jsonl_gz(out / f"records_{split}.jsonl.gz", recs)
        speakers = {r["labels"]["speaker"].split(":")[1] for r in recs}
        report["splits"][split] = {
            "records": len(recs),
            "hours": round(sum(r["audio_slots"][0]["ref"]["duration"] for r in recs) / 3600, 3),
            "speakers": len(speakers),
            "sex": dict(Counter(actors[a]["Sex"] for a in speakers)),
            "race": dict(Counter(actors[a]["Race"] for a in speakers)),
            "emotion": dict(sorted(Counter(r["labels"]["emotion"] for r in recs).items())),
            "emotion4_records": sum(r["labels"]["emotion4"] is not None for r in recs),
            "voice_vote_agrees": sum(r["labels"]["emotion"] in r["metadata"]["voice_vote"] for r in recs),
        }
    write_jsonl_gz(out / "audio_index.jsonl.gz", sorted(index, key=lambda r: r["cut_id"]))
    (out / "test-speakers.txt").write_text("".join(f"{s}\n" for s in report["test_speakers"]), encoding="utf-8")
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("dropped", "splits")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

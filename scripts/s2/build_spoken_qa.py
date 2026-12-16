#!/usr/bin/env python3
"""Spoken factual QA evaluation records for AmphionLive next-gen S2 (gate G7: content understanding is kept).

--mode voicebench (hlt-lab/voicebench): two subsets, the parquet rows hold the WAV bytes, the prompt and the reference.
  openbookqa  455 OpenBookQA multiple-choice questions read by Google TTS (synthetic speech); the prompt is the
              question, the options and an instruction; the reference is the option letter.
  sd-qa       SD-QA (TyDi-QA questions) read by real people, one split per English accent (11); the reference is a
              human-labelled short answer. Every accent split holds the same questions in the same order.
  WAVs are written unchanged to audio/<subset>/<split>/<row>.wav.
--mode vcb (tencent/VCB-Bench general_knowledge): 1,041 Chinese factual questions recorded by real people, with short
  reference answers; records point at the release's question WAVs.

labels.question_id is the same for one question in every accent (sd-qa), so per-question paired comparisons work.

    python build_spoken_qa.py --mode voicebench --source-dir <voicebench>/source/hf-b02edcef \
        --version qa-20261216 --output-dir <voicebench>/versions/qa-20261216
    python build_spoken_qa.py --mode vcb --source-dir <vcb_bench>/source/hf-c0a083c3 \
        --version gk-20261216 --output-dir <vcb_bench>/versions/gk-20261216
"""

import argparse
import collections
import gzip
import io
import json
import re
import wave
from pathlib import Path

import pyarrow.parquet as pq


def write_jsonl_gz(path, rows):
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0) as gz:
        for row in rows:
            gz.write((json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n").encode())
    path.write_bytes(buf.getvalue())


def header(path):
    with wave.open(str(path)) as w:
        return w.getframerate(), w.getnchannels(), w.getnframes()


def record(dataset, version, split, cut_id, duration, target, language, labels, metadata):
    return {"schema_version": "audio-record/1.0", "id": cut_id, "task": "spoken_qa", "target": target,
            "language": language, "labels": labels, "hotwords": [],
            "audio_slots": [{"name": "primary", "ref": {"dataset_id": dataset, "version": version, "split": split,
                                                        "cut_id": cut_id, "start": 0.0, "duration": round(duration, 3)}}],
            "metadata": metadata}


def voicebench(args):
    rows, index = collections.defaultdict(list), []
    prompts = {}
    for subset, kind in (("openbookqa", "tts_script"), ("sd-qa", "human")):
        for shard in sorted((args.source_dir / subset).glob("*.parquet")):
            accent = shard.name.split("-")[0]
            split = "openbookqa" if subset == "openbookqa" else f"sd_qa_{accent}"
            for row, rec in enumerate(pq.read_table(shard).to_pylist()):
                rel = f"audio/{subset}/{accent}/{row:04d}.wav"
                path = args.output_dir / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(rec["audio"]["bytes"])
                rate, channels, frames = header(path)
                cut_id = f"voicebench:{split}:{row:04d}"
                qid = f"voicebench:{subset}:{row:04d}"
                # the same row is the same question in every accent; check it instead of assuming it
                if subset == "sd-qa" and prompts.setdefault(row, rec["prompt"]) != rec["prompt"]:
                    raise SystemExit(f"sd-qa row {row} differs between accents")
                index.append({"cut_id": cut_id, "root_alias": "voicebench", "relative_path": f"versions/{args.version}/{rel}",
                              "sample_rate": rate, "channels": channels, "num_frames": frames, "duration": frames / rate})
                rows[split].append(record(
                    "voicebench", args.version, split, cut_id, frames / rate, str(rec["reference"]), "en",
                    {"reference_kind": kind, "question_id": qid, "answer": rec["reference"],
                     "question_text": rec["prompt"], "answer_type": "choice" if subset == "openbookqa" else "short"},
                    {"subset": subset, "accent": None if subset == "openbookqa" else accent,
                     "speech": "google_tts" if subset == "openbookqa" else "human"}))
    return rows, index


def vcb(args):
    base = args.source_dir / "vcb_bench/general_knowledge"
    rows, index = collections.defaultdict(list), []
    for line in (base / "general_knowledge.jsonl").read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        name = rec["audio_path"].rsplit("/", 1)[1]
        rate, channels, frames = header(base / "audio" / name)
        cut_id = f"vcb_bench:{rec['index']}"
        subject = re.match(r"gk_([a-z]+)_\d+", rec["index"]).group(1)
        index.append({"cut_id": cut_id, "root_alias": "vcb_bench",
                      "relative_path": f"source/{args.source_dir.name}/vcb_bench/general_knowledge/audio/{name}",
                      "sample_rate": rate, "channels": channels, "num_frames": frames, "duration": frames / rate})
        rows["general_knowledge"].append(record(
            "vcb_bench", args.version, "general_knowledge", cut_id, frames / rate, rec["answer"], "zh",
            {"reference_kind": "human", "question_id": cut_id, "answer": rec["answer"],
             "question_text": rec["audio_content"], "answer_type": "short", "subject": subject},
            {"speech": "human"}))
    return rows, index


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", choices=("voicebench", "vcb"), required=True)
    ap.add_argument("--source-dir", type=Path, required=True)
    ap.add_argument("--version", required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    args = ap.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    rows, index = (voicebench if args.mode == "voicebench" else vcb)(args)
    report = {"version": args.version, "mode": args.mode, "splits": {}}
    for split, recs in sorted(rows.items()):
        write_jsonl_gz(args.output_dir / f"records_{split}.jsonl.gz", recs)
        report["splits"][split] = {
            "records": len(recs), "hours": round(sum(r["audio_slots"][0]["ref"]["duration"] for r in recs) / 3600, 3),
            "subjects": dict(collections.Counter(r["labels"].get("subject") for r in recs).most_common())
            if args.mode == "vcb" else None}
    write_jsonl_gz(args.output_dir / "audio_index.jsonl.gz", sorted(index, key=lambda r: r["cut_id"]))
    (args.output_dir / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

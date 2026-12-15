#!/usr/bin/env python3
"""Select single-event FSD50K clips for sound-event multiple-choice training.

Input is FSD50K's dev part, `train` split only (the 4,170 `val` clips are the probe-e1 val/test lists and
are never read as candidates). A clip is kept when:

1. its Freesound license is CC0 1.0 or CC BY (CC BY-NC and Sampling+ are dropped);
2. after removing labels that are ontology ancestors of another validated label, exactly one validated
   label is left, and at least two raters judged it "present and predominant" (PP/PNP ratings);
3. its ground-truth labels form one chain in the AudioSet ontology with a single deepest label (the answer);
   a fork such as Choir -> {Singing, Musical instrument} has two right answers and is dropped;
4. the answer is not Speech_synthesizer (synthetic speech; the version declares real recordings).

FSD50K documents clips of 0.3-30 s, but a few dev files are longer (up to 160 s); a record spans the first
30 s of such a file, while the audio index keeps the file's real length.

The FSD50K file name is the Freesound sound ID, so de-duplicating by Freesound ID is checked, not assumed.
Each answer label keeps at most --cap clips. Within a label, clips are taken round-robin over uploaders
(so one sample library cannot fill a label), and inside an uploader clips already in the empty-output pool
ts_nonspeech_pool@events-fsd50k-20261205 come first, so the same audio can carry both instructions.

Output (registrable as fsd50k@<version>, split train):
  records_train.jsonl.gz, audio_index_train.jsonl.gz, labels_zh.tsv, audioset_ontology.json, report.json

    python -I build_single_event.py --fsd50k-dir <open_noise>/fsd50k/extracted --ontology ontology.json \
        --events-pool <aidc_data>/datasets/ts_nonspeech_pool/versions/events-fsd50k-20261205/records_all.jsonl.gz \
        --version single-event-train-20261215 --output-dir DIR
"""

import argparse
import csv
import gzip
import hashlib
import io
import json
import random
import shutil
import wave
from collections import Counter, defaultdict
from pathlib import Path

LICENSES = {
    "http://creativecommons.org/publicdomain/zero/1.0/": "CC0 1.0",
    "http://creativecommons.org/licenses/by/3.0/": "CC BY 3.0",
    "http://creativecommons.org/licenses/by/4.0/": "CC BY 4.0",
}
EXCLUDED_ANSWERS = {"Speech_synthesizer"}
MAX_SECONDS = 30.0
AUDIO_DIR = "fsd50k/extracted/FSD50K.dev_audio"  # relative to the open_noise root, as in catalog/open_noise.yaml


def ancestors_of(ontology):
    parents = defaultdict(set)
    for node in ontology.values():
        for child in node["child_ids"]:
            parents[child].add(node["id"])
    cache = {}

    def ancestors(mid):
        if mid not in cache:
            out = set()
            for parent in parents[mid]:
                out |= {parent} | ancestors(parent)
            cache[mid] = out
        return cache[mid]

    return ancestors


def deepest(mids, ancestors):
    return [m for m in mids if not any(m in ancestors(o) for o in mids if o != m)]


def write_jsonl_gz(path, rows):
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0) as gz:
        for row in rows:
            gz.write((json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n").encode())
    path.write_bytes(buf.getvalue())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fsd50k-dir", type=Path, required=True, help="FSD50K extracted/ directory")
    ap.add_argument("--ontology", type=Path, required=True, help="AudioSet ontology.json")
    ap.add_argument("--events-pool", type=Path, required=True, help="records of ts_nonspeech_pool@events-fsd50k-20261205")
    ap.add_argument("--vocabulary-zh", type=Path, default=Path(__file__).with_name("vocabulary_zh.tsv"))
    ap.add_argument("--version", required=True)
    ap.add_argument("--cap", type=int, default=120, help="clips per answer label")
    ap.add_argument("--seed", type=int, default=20261215)
    ap.add_argument("--output-dir", type=Path, required=True)
    args = ap.parse_args()

    root = args.fsd50k_dir

    def lines(path):
        return Path(path).read_text(encoding="utf-8").splitlines()

    def load_json(path):
        return json.loads(Path(path).read_text(encoding="utf-8"))

    gt = {r["fname"]: r for r in csv.DictReader(lines(root / "FSD50K.ground_truth/dev.csv"))}
    vocab = {row[2]: row[1] for row in csv.reader(lines(root / "FSD50K.ground_truth/vocabulary.csv"))}
    names = {label: mid for mid, label in vocab.items()}
    info = load_json(root / "FSD50K.metadata/dev_clips_info_FSD50K.json")
    ratings = load_json(root / "FSD50K.metadata/pp_pnp_ratings_FSD50K.json")
    ontology = {node["id"]: node for node in load_json(args.ontology)}
    ancestors = ancestors_of(ontology)
    zh = {row["label"]: row["zh"] for row in csv.DictReader(lines(args.vocabulary_zh), delimiter="\t")}
    if set(zh) != set(names) or set(vocab) - set(ontology):
        raise SystemExit("vocabulary_zh.tsv or the ontology does not cover the 200 FSD50K labels")
    in_pool = set()
    with gzip.open(args.events_pool, "rt") as fh:
        for line in fh:
            cut = json.loads(line)["audio_slots"][0]["ref"]["cut_id"]
            in_pool.add(cut.rsplit("/", 1)[1].removesuffix(".wav"))
    val_uploaders = {info[f]["uploader"] for f, r in gt.items() if r["split"] == "val"}

    funnel = Counter(dev=len(gt))
    dropped = Counter()
    candidates = []
    for fname, row in gt.items():
        if row["split"] != "train":
            continue
        funnel["train_split"] += 1
        license_name = LICENSES.get(info[fname]["license"])
        if license_name is None:
            dropped[f"license {info[fname]['license']}"] += 1
            continue
        funnel["cc0_or_cc_by"] += 1
        rated = ratings[fname]
        leaves = deepest(list(rated), ancestors)
        if len(leaves) != 1:
            dropped["more than one validated event"] += 1
            continue
        if rated[leaves[0]].count(1.0) < 2:
            dropped["validated event not rated predominant by two raters"] += 1
            continue
        funnel["single_predominant_event"] += 1
        mids = row["mids"].split(",")
        if not set(mids) <= {leaves[0]} | ancestors(leaves[0]):
            dropped["ground-truth labels outside the validated event's ancestry"] += 1
            continue
        answer = deepest(mids, ancestors)
        if len(answer) != 1:
            dropped["ontology fork: two deepest labels"] += 1
            continue
        funnel["single_answer_label"] += 1
        if vocab[answer[0]] in EXCLUDED_ANSWERS:
            dropped[f"answer {vocab[answer[0]]}"] += 1
            continue
        funnel["eligible"] += 1
        candidates.append((fname, answer[0], license_name))

    ids = Counter(int(f) for f, _, _ in candidates)
    duplicates = sum(c - 1 for c in ids.values() if c > 1)
    if duplicates:
        raise SystemExit(f"{duplicates} duplicated Freesound IDs")

    rng = random.Random(args.seed)
    by_answer = defaultdict(lambda: defaultdict(list))
    for fname, answer, license_name in sorted(candidates, key=lambda c: int(c[0])):
        by_answer[answer][info[fname]["uploader"]].append((fname, answer, license_name))
    chosen = []
    for answer in sorted(by_answer):
        ranked = []
        for uploader in sorted(by_answer[answer]):
            clips = by_answer[answer][uploader]
            rng.shuffle(clips)
            clips.sort(key=lambda c: c[0] not in in_pool)  # stable: pool clips first, shuffled order kept
            ranked += [(rank, rng.random(), clip) for rank, clip in enumerate(clips)]
        ranked.sort(key=lambda r: (r[0], r[1]))
        chosen += [clip for _, _, clip in ranked[: args.cap]]
    chosen.sort(key=lambda c: int(c[0]))

    out = args.output_dir
    out.mkdir(parents=True, exist_ok=True)
    records, index = [], []
    for fname, answer, license_name in chosen:
        path = root / "FSD50K.dev_audio" / f"{fname}.wav"
        with wave.open(str(path)) as wav:
            rate, channels, frames = wav.getframerate(), wav.getnchannels(), wav.getnframes()
        duration = frames / rate
        span = min(duration, MAX_SECONDS)
        cut_id = f"fsd50k:dev:{fname}"
        meta = info[fname]
        url = f"https://freesound.org/people/{meta['uploader']}/sounds/{fname}/"
        index.append({"cut_id": cut_id, "root_alias": "open_noise", "relative_path": f"{AUDIO_DIR}/{fname}.wav",
                      "sample_rate": rate, "channels": channels, "num_frames": frames, "duration": duration})
        records.append({
            "schema_version": "audio-record/1.0",
            "id": cut_id,
            "task": "sound_event",
            "target": vocab[answer],
            "language": "und",
            "labels": {
                "reference_kind": "human",
                "event": vocab[answer],
                "event_mid": answer,
                "fsd50k_labels": gt[fname]["labels"].split(","),
                "fsd50k_mids": gt[fname]["mids"].split(","),
            },
            "hotwords": [],
            "audio_slots": [{"name": "primary", "ref": {"dataset_id": "fsd50k", "version": args.version, "split": "train",
                                                        "cut_id": cut_id, "start": 0.0, "duration": round(span, 3)}}],
            "metadata": {
                "freesound_id": fname,
                "fsd50k_split": "train",
                "pp_pnp_ratings": {ontology[m]["name"] + f" ({m})": r for m, r in ratings[fname].items()},
                "license": meta["license"],
                "license_name": license_name,
                "title": meta["title"],
                "uploader": meta["uploader"],
                "freesound_url": url,
                "attribution": f'"{meta["title"]}" by {meta["uploader"]} ({url}), {license_name} ({meta["license"]}); '
                               "via FSD50K (https://zenodo.org/records/4060432)",
                "uploader_in_dev_val": meta["uploader"] in val_uploaders,
                "in_events_fsd50k_pool": fname in in_pool,
            },
        })
    write_jsonl_gz(out / "records_train.jsonl.gz", records)
    write_jsonl_gz(out / "audio_index_train.jsonl.gz", index)

    per_answer = Counter(r["labels"]["event"] for r in records)
    eligible_per_answer = Counter(vocab[a] for _, a, _ in candidates)
    with open(out / "labels_zh.tsv", "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, delimiter="\t", lineterminator="\n")
        writer.writerow(["label", "mid", "zh", "ancestors_in_vocabulary", "selected", "eligible"])
        for label in sorted(names):
            mid = names[label]
            above = sorted(vocab[a] for a in ancestors(mid) if a in vocab)
            writer.writerow([label, mid, zh[label], "|".join(above), per_answer[label], eligible_per_answer[label]])
    shutil.copyfile(args.ontology, out / "audioset_ontology.json")

    spans = [r["audio_slots"][0]["ref"]["duration"] for r in records]
    seconds = sum(spans)
    report = {
        "version": args.version,
        "params": {"cap": args.cap, "seed": args.seed, "max_seconds": MAX_SECONDS, "licenses": sorted(LICENSES.values()),
                   "excluded_answers": sorted(EXCLUDED_ANSWERS)},
        "inputs": {"ontology_sha256": hashlib.sha256(args.ontology.read_bytes()).hexdigest(),
                   "vocabulary_zh_sha256": hashlib.sha256(args.vocabulary_zh.read_bytes()).hexdigest()},
        "funnel": dict(funnel),
        "dropped": dict(sorted(dropped.items())),
        "duplicate_freesound_ids": duplicates,
        "selected": {
            "records": len(records),
            "hours": round(seconds / 3600, 3),
            "answer_labels": len(per_answer),
            "licenses": dict(Counter(r["metadata"]["license_name"] for r in records)),
            "uploaders": len({r["metadata"]["uploader"] for r in records}),
            "max_records_per_uploader": max(Counter(r["metadata"]["uploader"] for r in records).values()),
            "in_events_fsd50k_pool": sum(r["metadata"]["in_events_fsd50k_pool"] for r in records),
            "uploader_in_dev_val": sum(r["metadata"]["uploader_in_dev_val"] for r in records),
            "duration_s": {"min": min(spans), "max": max(spans), "mean": round(seconds / len(spans), 3)},
            "files_longer_than_max_seconds": sum(i["duration"] > MAX_SECONDS for i in index),
        },
        "eligible_not_selected": len(candidates) - len(records),
        "per_answer": dict(sorted(per_answer.items())),
    }
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({k: report[k] for k in ("funnel", "dropped", "selected")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

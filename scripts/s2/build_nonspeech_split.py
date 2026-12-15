#!/usr/bin/env python3
"""Split the cleaned speech-free pools and the heard distant-talk pool into train and held-out parts for S2.

AmphionLive next-gen S2 (Flow AF-795 / AF-894) trains "transcribe -> nothing" on speech-free audio and checks it
per sound source on held-out clips (gate G2); the same gate checks that heard distant speech is still written out.
This script copies existing records into one train and one holdout split per source, after removing every record
the delivery line's cleaning lists drop, so the S2 recipe needs no separate exclusion files.

Held-out parts are drawn by source group, so a file never feeds both a train and a holdout split: a MUSAN file, a
babble rendering, a Freesound uploader (event clips), a MagicData-RAMC session or an ICSI meeting. Groups are taken
in a seeded hash order until they hold at least --holdout-fraction of the source's records; all their records leave
the train split and form the holdout split, cut to an equal share per group when they exceed --holdout-cap.

--mode nonspeech (ts_nonspeech_pool, empty targets):
  musan_noise   v1-20261016 MUSAN noise, without the 13 clips (2 files) where two engines heard words (task 35)
  musan_music   v1-20261016 MUSAN music, only files no list flags: not the 232 files holding a clip with lyrics
                both engines wrote (task 32), not the 182 files flagged whole by Qwen3-ASR + whisper (round 6)
  babble_en     babble-20261024, without the clips where engines heard words (exclude-records-babble-heard-r7.txt);
                babble_zh is left out until its license is confirmed (LICENSE_HOLD)
  events        events-fsd50k-20261205 as registered (already double-engine checked); groups are uploaders.
                exclude-fsd50k-single-event-train.txt lists the fsd50k@single-event-train-20261215 records from
                the held-out uploaders, for S2 to exclude from its event questions.
--mode distant (asr_distant_talk_pool, targets are the transcripts):
  text_zh       v1-20261102-punc-20261102-final-v4-20261127 text_zh (the text the delivery line trains on)
  text_en       v1-20261102-final-v4-20261127 text_en

    python -I build_nonspeech_split.py --mode nonspeech --data-root /workspace/data --version s2-split-20261215 \
        --output-dir /workspace/data/datasets/ts_nonspeech_pool/versions/s2-split-20261215
"""

import argparse
import gzip
import hashlib
import io
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

POOL = "datasets/ts_nonspeech_pool/versions"
DISTANT = "datasets/asr_distant_talk_pool/versions"
EXCL = "ts-overlap-20261119"
MUSAN_ID = re.compile(r"(?:music|noise)-[a-z0-9-]+-\d{4}")
NONSPEECH = {
    "records": {
        "musan": f"{POOL}/v1-20261016/records_all.jsonl.gz",
        "babble": f"{POOL}/babble-20261024/records_all.jsonl.gz",
        "events": f"{POOL}/events-fsd50k-20261205/records_all.jsonl.gz",
    },
    "index": [
        f"{POOL}/v1-20261016/audio_index_all.jsonl.gz",
        f"{POOL}/babble-20261024/audio_index_all.jsonl.gz",
        f"{POOL}/events-fsd50k-20261205/audio_index_all.jsonl.gz",
    ],
    "exclude_records": [
        f"{EXCL}/task35-round8/exclude-musan-noise/ts_nonspeech_pool-musan-music-noise-exclude.txt",
        f"{POOL}/babble-20261024-final-v1-20261120/exclude-records-babble-heard-r7.txt",
    ],
    "exclude_files": [
        f"{EXCL}/task32-stage2/exclude-r7-musan-lyrics/musan-music-exclude-media.txt",
        f"{EXCL}/task35-round8/exclude-musan-noise/musan-noise-exclude-media.txt",
        "datasets/musan/versions/legacy-20260804/exclude-media-voice-r6-music.txt",
    ],
    "fsd50k_info": "datasets/noise_open/fsd50k/extracted/FSD50K.metadata/dev_clips_info_FSD50K.json",
    "fsd50k_events_train": "datasets/fsd50k/versions/single-event-train-20261215/records_train.jsonl.gz",
}
DISTANT_INPUTS = {
    "records": {
        "text_zh": f"{DISTANT}/v1-20261102-punc-20261102-final-v4-20261127/text/text_zh_records_punc.jsonl.gz",
        "text_en": f"{DISTANT}/v1-20261102/records_text_en.jsonl.gz",
    },
    "index": [f"{DISTANT}/v1-20261102/audio_index_text_zh.jsonl.gz", f"{DISTANT}/v1-20261102/audio_index_text_en.jsonl.gz"],
}
REFERENCE_KIND = {"text_zh": "human_final", "text_en": "human"}
# Left out until their license is confirmed: every zh babble rendering mixes KeSpeech speech, and the KeSpeech
# license (github.com/KeSpeech/KeSpeech dataset_license.md) grants "no rights to make Adaptations".
LICENSE_HOLD = {"babble_zh"}


def read_jsonl(path):
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh]


def write_jsonl_gz(path, rows):
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0) as gz:
        for row in rows:
            gz.write((json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n").encode())
    path.write_bytes(buf.getvalue())


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def nonspeech_sources(root, report):
    excluded = set()
    for rel in NONSPEECH["exclude_records"]:
        excluded |= set((root / rel).read_text(encoding="utf-8").split())
    flagged = set()
    for rel in NONSPEECH["exclude_files"]:
        lines = (root / rel).read_text(encoding="utf-8").split()
        flagged |= {line.rsplit("/", 1)[-1].removesuffix(".wav") for line in lines}
    info = json.loads((root / NONSPEECH["fsd50k_info"]).read_text(encoding="utf-8"))
    sources, dropped = defaultdict(list), Counter()
    for name, rel in NONSPEECH["records"].items():
        for rec in read_jsonl(root / rel):
            cut_id = rec["audio_slots"][0]["ref"]["cut_id"]
            if name == "musan":
                source = "musan_" + rec["metadata"]["source_dataset"].split(":")[1]
                file_id = cut_id.rsplit(":", 1)[1]
                if rec["id"] in excluded:
                    dropped[f"{source}: clip on a cleaning list"] += 1
                    continue
                if file_id in flagged:
                    dropped[f"{source}: file on a cleaning list"] += 1
                    continue
                group = file_id
            elif name == "babble":
                source = "babble_" + rec["language"]
                if source in LICENSE_HOLD:
                    dropped[f"{source}: license not confirmed"] += 1
                    continue
                if rec["id"] in excluded:
                    dropped[f"{source}: clip on a cleaning list"] += 1
                    continue
                group = rec["metadata"]["source_group"]
            else:
                source = "events"
                group = info[cut_id.rsplit("/", 1)[1].removesuffix(".wav")]["uploader"]
            labels = dict(rec.get("labels") or {}, reference_kind="none")
            sources[source].append((group, dict(rec, labels=labels)))
    report["dropped"] = dict(sorted(dropped.items()))
    report["inputs"] = {rel: sha256(root / rel) for rel in
                        [*NONSPEECH["records"].values(), *NONSPEECH["exclude_records"], *NONSPEECH["exclude_files"]]}
    return sources, NONSPEECH["index"]


def distant_sources(root, report):
    sources = defaultdict(list)
    for name, rel in DISTANT_INPUTS["records"].items():
        for rec in read_jsonl(root / rel):
            labels = dict(rec.get("labels") or {}, reference_kind=REFERENCE_KIND[name])
            sources[name].append((rec["metadata"]["source_dataset"], dict(rec, labels=labels)))
    report["inputs"] = {rel: sha256(root / rel) for rel in DISTANT_INPUTS["records"].values()}
    return sources, DISTANT_INPUTS["index"]


def split(items, fraction, cap, seed):
    """(train, holdout, held-out groups) for one source; see the module docstring."""
    by_group = defaultdict(list)
    for group, rec in items:
        by_group[group].append(rec)
    order = sorted(by_group, key=lambda g: hashlib.sha1(f"{seed}:{g}".encode()).hexdigest())
    held, covered = [], 0
    for group in order:
        if covered >= fraction * len(items):
            break
        held.append(group)
        covered += len(by_group[group])
    per_group = math.ceil(cap / len(held)) if cap and covered > cap else None
    holdout = []
    for group in held:
        recs = sorted(by_group[group], key=lambda r: hashlib.sha1(f"{seed}:{r['id']}".encode()).hexdigest())
        holdout += recs[:per_group]
    held_set = set(held)
    train = [rec for group, rec in items if group not in held_set]
    return train, sorted(holdout, key=lambda r: r["id"]), sorted(held)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", choices=("nonspeech", "distant"), required=True)
    ap.add_argument("--data-root", type=Path, required=True, help="the aidc_data root (/workspace/data)")
    ap.add_argument("--version", required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    ap.add_argument("--holdout-fraction", type=float, default=0.1)
    ap.add_argument("--holdout-cap", type=int, default=500, help="most holdout records per source (0: no cap)")
    ap.add_argument("--seed", type=int, default=20261215)
    args = ap.parse_args()

    root, out = args.data_root, args.output_dir
    dataset = "ts_nonspeech_pool" if args.mode == "nonspeech" else "asr_distant_talk_pool"
    cap = args.holdout_cap if args.mode == "nonspeech" else 0
    report = {"version": args.version, "mode": args.mode,
              "params": {"holdout_fraction": args.holdout_fraction, "holdout_cap": cap, "seed": args.seed}}
    sources, index_files = (nonspeech_sources if args.mode == "nonspeech" else distant_sources)(root, report)
    index = {}
    for rel in index_files:
        for row in read_jsonl(root / rel):
            index[row["cut_id"]] = row

    out.mkdir(parents=True, exist_ok=True)
    used, report["splits"], report["held_out_groups"] = set(), {}, {}
    for source in sorted(sources):
        train, holdout, held = split(sources[source], args.holdout_fraction, cap, args.seed)
        report["held_out_groups"][source] = held
        for part, recs in (("train", train), ("holdout", holdout)):
            name = f"{source}_{part}"
            rows = []
            for rec in recs:
                slots = [dict(s, ref=dict(s["ref"], dataset_id=dataset, version=args.version, split=name))
                         for s in rec["audio_slots"]]
                used |= {s["ref"]["cut_id"] for s in slots}
                rows.append(dict(rec, audio_slots=slots))
            write_jsonl_gz(out / f"records_{name}.jsonl.gz", rows)
            seconds = sum(s["ref"]["duration"] for r in rows for s in r["audio_slots"])
            report["splits"][name] = {"records": len(rows), "hours": round(seconds / 3600, 3),
                                      "groups": len({g for g, r in sources[source]} - set(held)) if part == "train"
                                      else len(held)}
        report["splits"][f"{source}_train"]["dropped_with_held_out_groups"] = (
            len(sources[source]) - report["splits"][f"{source}_train"]["records"]
            - report["splits"][f"{source}_holdout"]["records"])
    if args.mode == "nonspeech":
        held = set(report["held_out_groups"]["events"])
        rel = NONSPEECH["fsd50k_events_train"]
        ids = sorted(r["id"] for r in read_jsonl(root / rel) if r["metadata"]["uploader"] in held)
        (out / "exclude-fsd50k-single-event-train.txt").write_text("".join(f"{i}\n" for i in ids), encoding="utf-8")
        report["inputs"][rel] = sha256(root / rel)
        report["exclude_fsd50k_single_event_train"] = len(ids)
    missing = sorted(used - set(index))
    if missing:
        raise SystemExit(f"{len(missing)} cut_ids have no audio-index row, e.g. {missing[:3]}")
    write_jsonl_gz(out / "audio_index.jsonl.gz", [index[c] for c in sorted(used)])
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("splits", "dropped") if k in report}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

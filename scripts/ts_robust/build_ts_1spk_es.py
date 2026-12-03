#!/usr/bin/env python3
"""Spanish single-speaker TS-ASR records for online mixing, the counterpart of aishellmix / librimix ``train_1spk``.

Chinese and English TS-ASR training is led by ``train_1spk``: one clean utterance of the target and an enrollment of
the same speaker, mixed at training time (``online_mix``) with interferers from ``ts_interference_pool``, target
absence, speech-free windows, entry, lead and trail. The Spanish scene pools (ts_scene_pool es-*-20261109) name their
utterances and transcript, so training never blanks or re-mixes them. These records give Spanish the same online mix.

Targets are Common Voice es train utterances of common_voice_es@es-train-v1-20261108 (clean-pass rows only, its
written text and hotword labels) of the accent-labelled speakers, the targets of the es scene pools; the enrollment is
another utterance of the same speaker, drawn with a fixed seed. Speakers with a single utterance are left out; dev /
test speakers are not in the train split.

The speakers without an accent answer are interferers (ts_interference_pool@es-v2-20261110), so a target never
interferes with itself and a Common Voice voice is not always the target. es-1spk-20261110 took every speaker as a
target and its pool (es-v1) had no Common Voice; v70 trained on it tripled the false alarms of ts-asr-benchmark-es.

    python scripts/ts_robust/build_ts_1spk_es.py --output-dir /workspace/data/datasets/ts_scene_pool/versions/es-1spk-v2-20261110

Portuguese (``--language pt``, ts_scene_pool@pt-1spk-v1-20261117) is the same from common_voice_pt@pt-train-v1-20261117:
the targets are build_ts_scene_pool.pt_target_speakers() (Common Voice pt has too few accent answers), the other
speakers are interferers in ts_interference_pool@pt-v1-20261117.
Arabic (``--language ar --identities FILE``, ts_scene_pool@ar-1spk-v1-20261129) takes the targets of the Arabic scene
pools from two corpora: the Common Voice ar targets (every clean-pass utterance, as pt) and the Emilia2 target labels of
ar_voice_identities.py (only the utterances whose voice matches the rest of the label; AR_EMILIA2_SHARE / (1 -
AR_EMILIA2_SHARE) times as many records as Common Voice, spread evenly over the labels, a seeded subset one more, so the
two sources keep the scene pools' target shares, build_ts_scene_pool.AR_TARGET_WEIGHTS). The enrollment is another kept utterance of the same
label. Records carry labels.target_source (emilia2 / common_voice_ar).
Portuguese v2 (``--language pt --identities FILE``, ts_scene_pool@pt-1spk-v2-20261129) is the Arabic layout on Emilia2 pt
(emilia2@pt-train-v2-20261129) and Common Voice pt (ar_voice_identities.py --language pt; target shares
build_ts_scene_pool.PT_V2_TARGET_WEIGHTS), as the pt-v2 scene pools; only Common Voice pt rows are held to
pt_test_sentences() (the Emilia2 pt version holds no test sentence of 3 words or more). Its Emilia2 target labels hold
fewer kept utterances than the quota, so Common Voice pt is cut to the Emilia2 supply times (1 - share) / share instead,
spread evenly over the Common Voice targets (a seeded subset one more); the enrollment is still any other utterance.
ru / ja / ko / id / th (``--language <lang> --identities FILE``, ts_scene_pool@<lang>-1spk-v1-20261203) are the Arabic
layout on the language's main corpus and Common Voice <lang> train @ <lang>-train-v1-20261203
(build_ts_scene_pool.ML_LANGUAGES, target shares from its Common Voice share). ko and id take no Common Voice target, so
their main-corpus target labels get ML_NO_CV_RECORDS records between them, spread evenly (about the ar / ru size).
GigaSpeech 2 id's speaker is the video (build_ts_scene_pool.SPEAKER_FROM_ID) when the version has none.

    python scripts/ts_robust/register_records_pool.py --catalog catalog --yaml ts_scene_pool_es.yaml \
        --dataset-id ts_scene_pool --version es-1spk-v2-20261110 --task ts_asr --splits es --languages es ...
"""

import argparse
import gzip
import json
import os
import random
from collections import defaultdict
from pathlib import Path

import build_ts_scene_pool
from build_ts_scene_pool import (
    AR_TARGET_WEIGHTS,
    AR_TRAIN,
    IDENTITY_MAIN,
    ML_LANGUAGES,
    ML_TRAIN,
    PT_TRAIN,
    PT_V2_TARGET_WEIGHTS,
    PT_V2_TRAIN,
    SPEAKER_FROM_ID,
    _plain,
    accent_group,
    ar_identities,
    pt_target_speakers,
    pt_test_sentences,
)

from audio_data_contract import load_catalog, resolve_split
from audio_data_contract.roots import load_roots

CATALOG = os.environ.get("ADC_CATALOG", "/workspace/data/registry/catalog")
ROOTS = "/workspace/data/registry/roots.json"
ROOT_ALIAS = "aidc_data"
DATASET_ID = "ts_scene_pool"
# language: ((source dataset, version, split), ...), version, seed
LANGUAGES = {"es": ((("common_voice_es", "es-train-v1-20261108", "train"),), "es-1spk-v2-20261110", 20261110),
             "pt": ((("common_voice_pt", "pt-train-v1-20261117", "train"),), "pt-1spk-v1-20261117", 20261117),
             "ar": ((("emilia2", AR_TRAIN, "train"), ("common_voice_ar", AR_TRAIN, "train")), "ar-1spk-v1-20261129", 20261129),
             **{language: (tuple((d, ML_TRAIN.format(language), "train") for d in ((main, cv) if share else (main,))),
                           f"{language}-1spk-v1-20261203", 20261203)
                for language, (main, cv, share, _) in ML_LANGUAGES.items()}}
# ko / id (no Common Voice target): records of the main corpus's target labels, about the ar (48,867) / ru size
ML_NO_CV_RECORDS = 40000
# --language pt --identities: the second Portuguese version (pt-v2, as build_ts_scene_pool.py --pt --same-voice)
PT_V2 = ((("emilia2", PT_V2_TRAIN, "train"), ("common_voice_pt", PT_TRAIN, "train")), "pt-1spk-v2-20261129", 20261129)
AR_EMILIA2_SHARE = AR_TARGET_WEIGHTS["emilia2"]
# The online mix crops the enrollment to 1-20 s; a shorter clip leaves almost nothing of the voice.
MIN_ENROLL_SECONDS = 1.5


def lines(path, keep=None):
    """The rows of a Lhotse manifest; with ``keep`` (a set of IDs) only those, skipped before they are parsed."""
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            if keep is None or build_ts_scene_pool._row_id(line) in keep:
                yield json.loads(line)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--language", choices=sorted(LANGUAGES), default="es")
    parser.add_argument("--identities", type=Path, help="identities.json of ar_voice_identities.py (required with --language ar; "
                        "with --language pt, the pt-v2 version)")
    args = parser.parse_args()
    ml = args.language in ML_LANGUAGES
    if (args.language == "ar" or ml) and not args.identities or args.identities and args.language not in ("ar", "pt", *ML_LANGUAGES):
        parser.error("--language ar / ru / ja / ko / id / th needs --identities, and --identities is for them or pt")
    SOURCES, VERSION, SEED = PT_V2 if args.language == "pt" and args.identities else LANGUAGES[args.language]
    SPLIT = args.language
    if args.identities:
        build_ts_scene_pool.AR_IDENTITIES = str(args.identities)
    identities = ar_identities() if args.identities else None
    chosen = pt_target_speakers() if args.language == "pt" and identities is None else None
    share = PT_V2_TARGET_WEIGHTS["emilia2"] if args.language == "pt" else 1 - ML_LANGUAGES[args.language][2] if ml \
        else AR_EMILIA2_SHARE
    main = SOURCES[0][0]  # the corpus whose labels are used through the kept utterances (emilia2, gigaspeech2_id)
    test = pt_test_sentences() if args.language == "pt" else frozenset()
    catalog, roots = load_catalog(CATALOG), load_roots(ROOTS)
    root = Path(roots[ROOT_ALIAS])
    recordings = {}
    by_speaker, labelled = defaultdict(list), set()
    for SOURCE in SOURCES:
        keep = None
        if identities and SOURCE[0] in IDENTITY_MAIN:  # the kept utterances of the target labels only (of 10.4M rows)
            keep = frozenset().union(*(v for k, v in identities["utterances"].items() if k in identities["targets"]))
        for path in resolve_split(catalog, *SOURCE, "recordings", roots):
            for rec in lines(path, keep):
                recordings[(SOURCE[0], rec["id"])] = rec
        for path in resolve_split(catalog, *SOURCE, "supervisions", roots):
            for sup in lines(path, keep):
                custom = sup.get("custom") or {}
                speaker = sup.get("speaker") or (SPEAKER_FROM_ID[SOURCE[0]](sup["id"]) if SOURCE[0] in SPEAKER_FROM_ID else None)
                name = f"{SOURCE[0]}:{speaker}"
                if identities is not None:
                    target = name in identities["targets"]
                else:
                    target = sup["speaker"] in chosen if chosen is not None else accent_group(custom.get("accents"), "common_voice_es")
                if target:
                    labelled.add(name)
                if custom.get("clean", {}).get("pass") and (SOURCE[0], sup["recording_id"]) in recordings \
                        and (SOURCE[0] in IDENTITY_MAIN or _plain(sup["text"]) not in test):
                    by_speaker[name].append((SOURCE, sup))
    unlabelled = set(by_speaker) - labelled
    for speaker in unlabelled:
        del by_speaker[speaker]
    rng = random.Random(SEED)
    quota = None
    if identities is not None:
        # Emilia2 labels: an even share of a budget of share (AR_EMILIA2_SHARE) : the rest of the Common Voice records
        cv = sum(len(v) for k, v in by_speaker.items() if not k.startswith(f"{main}:") and len(v) >= 2)
        labels = sorted(k for k, v in by_speaker.items() if k.startswith(f"{main}:") and len(v) >= 2)
        budget = ML_NO_CV_RECORDS if share >= 1 else round(share / (1 - share) * cv)
        base, extra = divmod(budget, max(len(labels), 1))
        bonus = set(rng.sample(labels, extra))
        quota = {k: base + (k in bonus) for k in labels}
        supply = sum(min(len(by_speaker[k]), quota[k]) for k in labels)
        if supply < base * len(labels) + extra and share < 1:
            # the Emilia2 labels hold fewer kept utterances than their quota (pt-v2: about 9 a label): Common Voice gets
            # (1 - share) / share times the Emilia2 supply instead, spread evenly over its speakers, a seeded subset one more
            speakers = sorted(k for k, v in by_speaker.items() if not k.startswith(f"{main}:") and len(v) >= 2)
            budget, cap, most = round((1 - share) / share * supply), 0, max(len(by_speaker[k]) for k in speakers)
            while cap < most and sum(min(len(by_speaker[k]), cap + 1) for k in speakers) <= budget:
                cap += 1
            room = [k for k in speakers if len(by_speaker[k]) > cap]
            cv_quota = {k: min(len(by_speaker[k]), cap) for k in speakers}
            for k in rng.sample(room, min(len(room), budget - sum(cv_quota.values()))):
                cv_quota[k] += 1
            quota.update(cv_quota)
    records, index, skipped = [], {}, {"single_utterance": 0, "no_enrollment": 0, "non_target_speakers": len(unlabelled)}
    for speaker in sorted(by_speaker):
        SOURCE = by_speaker[speaker][0][0]
        sups = sorted((s for _, s in by_speaker[speaker]), key=lambda s: s["id"])
        if len(sups) < 2:
            skipped["single_utterance"] += 1
            continue
        mixtures = sups
        if quota is not None and speaker in quota and len(sups) > quota[speaker]:
            mixtures = sorted(rng.sample(sups, quota[speaker]), key=lambda s: s["id"])
        for sup in mixtures:
            others = [o for o in sups if o["id"] != sup["id"] and o["duration"] >= MIN_ENROLL_SECONDS]
            if not others:
                skipped["no_enrollment"] += 1
                continue
            enroll = rng.choice(others)
            slots = []
            for name, item in (("enrollment", enroll), ("mixture", sup)):
                cut = f"{SOURCE[0]}:{item['recording_id']}"
                slots.append({"name": name, "purpose": name,
                              "ref": {"dataset_id": DATASET_ID, "version": VERSION, "split": SPLIT, "cut_id": cut}})
                if cut not in index:
                    rec = recordings[(SOURCE[0], item["recording_id"])]
                    index[cut] = {"cut_id": cut, "root_alias": ROOT_ALIAS,
                                  "relative_path": str(Path(rec["sources"][0]["source"]).relative_to(root)),
                                  "sample_rate": rec["sampling_rate"], "channels": len(rec["channel_ids"]),
                                  "num_frames": rec["num_samples"], "duration": rec["duration"]}
            custom = sup.get("custom") or {}
            labels = {"n_spk": 1, "target_present": True, **({"target_source": SOURCE[0]} if identities is not None else {})}
            records.append({
                "schema_version": "audio-record/1.0", "id": f"{DATASET_ID}:{SPLIT}:1spk:{sup['id']}", "task": "ts_asr",
                "target": sup["text"], "language": SPLIT, "labels": labels,
                "hotwords": list(custom.get("hotwords") or []), "audio_slots": slots,
                "metadata": {"source_dataset": f"{SOURCE[0]}@{SOURCE[1]}", "source_record_id": sup["id"],
                             "target_speaker": speaker, "accent": custom.get("accents", "")}})
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for stem, items in ((f"records_{SPLIT}", records), (f"audio_index_{SPLIT}", sorted(index.values(), key=lambda r: r["cut_id"]))):
        with gzip.open(args.output_dir / f"{stem}.jsonl.gz", "wt", encoding="utf-8") as stream:
            for item in items:
                stream.write(json.dumps(item, ensure_ascii=False) + "\n")
    hours = sum(index[r["audio_slots"][1]["ref"]["cut_id"]]["duration"] for r in records) / 3600
    report = {"records": len(records), "speakers": len({r["metadata"]["target_speaker"] for r in records}),
              **({"emilia2_records_per_label": sorted({v for k, v in quota.items() if k.startswith(f"{main}:")}), "by_source": {
                  d: sum(r["labels"]["target_source"] == d for r in records) for d, _, _ in SOURCES}} if quota is not None else {}),
              "target_hours": round(hours, 1), "files": len(index),
              "with_hotwords": sum(bool(r["hotwords"]) for r in records), "skipped": skipped}
    (args.output_dir / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()

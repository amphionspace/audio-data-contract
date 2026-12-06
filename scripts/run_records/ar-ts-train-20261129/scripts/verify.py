#!/usr/bin/env python3
"""Zero-overlap and speaker-separation checks of the Arabic TS training data; exits 1 when any check fails.

Overlap, line by line (as ../pt-ts-train-20261117/scripts/verify.py): every utterance a version names (scene targets,
other speakers and enrollments, 1spk targets and enrollments, interferer clips, babble talkers' utterances, babble-speech
targets) is resolved to its source row; its speaker must not be a speaker of the Arabic test sets (Common Voice 24.0 ar
dev / test and 17.0 dev / test, the asr_babble_bench@ar-v1-20261127 babble talkers) and its sentence must not be a test
sentence (build_manifests.norm of the ar-train run: CV 24.0 dev / test, MGB-2 dev / test, FLEURS test, Casablanca,
CV 17.0 test). Sources without speaker labels (MGB-2, MASC, YODAS): sentences only.

Speaker separation (ar_voice_identities.py identities.json, option (b) of 2026-11-28):
- every enrolled speaker (present or twin) is a target-half label; a Common Voice non-target is never enrolled;
- a Common Voice target is another speaker only as the former target of a twin record;
- no two speakers of a scene have mean-embedding cosine >= same_voice; Emilia2 utterances of scenes, 1spk and the
  interference pool are kept ones only (babble talkers come from every train row; the identities cover a sample);
- no utterance anywhere of a label dropped as like an eval speaker;
- labels.target_source on every scene and 1spk record, equal to the enrolled speaker's corpus;
- the interference pool holds no target label, no eval-like label, and no clip at or above the voice-check bars
  (stored cosines are rounded to 4 decimals: a stored value equal to a bar is below it).
Group gates: scene-pool QC passed and present share within 0.02 of the Portuguese pool of the same kind; punchw records
equal to their base. Reported for open-audio-llm-71: the Common Voice share of the interference pool and the number of
records per Common Voice target.

    python verify.py [--stage 1|2] > verify.json
"""

import argparse
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, "/workspace/workspace/mingdong/repo/adc-ar-ts/scripts/ts_robust")
sys.path.insert(1, "/workspace/workspace/mingdong/data/amphiondata/ar-train-20261128/scripts")
import build_interference_pool as ip  # noqa: E402
import build_ts_scene_pool as b  # noqa: E402
from build_manifests import eval_sets, norm  # noqa: E402

D = Path("/workspace/data/datasets")
V = D / "ts_scene_pool/versions"
N = D / "ts_scene_pool/source/ar-voice-identities-20261128"
DAY = "20261129"
TRAIN = "ar-train-v1-20261128"
KINDS = ["near", "alt-twins", "hard", "handover", "solo"]
BABBLE_BENCH = D / "asr_babble_bench/source/ar-v1-20261127/babble/manifest.jsonl"
PRESENT_TOLERANCE = 0.02


def read(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def rows(dataset, version, split):
    return b.lhotse_rows(b.catalog_entry(dataset, version), split, "supervisions")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", type=int, default=1, help="2 also checks the babble-derived pools")
    args = parser.parse_args()
    sentences, eval_speakers, _ = eval_sets()
    held_speakers = {f"common_voice_ar:{s}" for s in eval_speakers}
    for line in BABBLE_BENCH.read_text().splitlines():
        held_speakers |= {t["speaker"] for t in json.loads(line)["talkers"]}
    identities = json.loads((N / "identities.json").read_text())
    targets, others, drop = set(identities["targets"]), set(identities["others"]), set(identities["drop"])
    kept = {i for ids in identities["utterances"].values() for i in ids}
    z = np.load(N / "centroids.npz")
    vectors = dict(zip(z["names"].tolist(), z["vectors"]))
    same_voice = identities["parameters"]["same_voice"]
    cv_targets = {n for n in targets if n.startswith("common_voice_ar:")}
    cv_others = {n for n in others if n.startswith("common_voice_ar:")}
    # Source rows: cut id "<dataset>:<recording id>" (one file per utterance) or, for MGB-2 segments, "mgb2:<supervision id>".
    source = {}
    for dataset in ("common_voice_ar", "emilia2"):
        for r in rows(dataset, TRAIN, "train"):
            source[f"{dataset}:{r['recording_id']}"] = (f"{dataset}:{r['speaker']}", norm(r["text"]))
    for dataset, version in (("yodas_ar", "ar-train-v1.1-20261128"), ("masc", TRAIN)):
        for r in rows(dataset, version, "train"):
            source[f"{dataset}:{r['recording_id']}"] = (None, norm(r["text"]))
    for r in rows("mgb2", TRAIN, "train"):
        source[f"mgb2:{r['id']}"] = (None, norm(r["text"]))
    report = {"test_speakers": len(held_speakers), "test_sentences": len(sentences),
              "identities": {"targets": len(targets), "others": len(others), "dropped_like_eval": len(drop),
                             "common_voice_targets": sorted(cv_targets), "common_voice_others": sorted(cv_others),
                             "eval_speakers_among_labels": len((targets | others) & held_speakers)}}
    failures = Counter()
    failures["identities: eval speaker among the labels"] += report["identities"]["eval_speakers_among_labels"]
    failures["identities: a label on both sides"] += len(targets & others)

    def check(version, cuts, identity_rows=True):
        # identity_rows: the speakers are identities.json labels (scenes, 1spk, interference), so Emilia2 utterances
        # must be kept ones; babble talkers are drawn from every train row, the identities cover a sample of Emilia2.
        missing = [c for c in cuts if c not in source]
        spk = {source[c][0] for c in cuts if c in source} - {None}
        out = {"utterances": len(cuts), "speakers": len(spk), "unresolved": len(missing),
               "test_speaker_rows": sum(source[c][0] in held_speakers for c in cuts if c in source),
               "test_sentence_rows": sum(source[c][1] in sentences for c in cuts if c in source),
               "eval_like_label_rows": sum(source[c][0] in drop for c in cuts if c in source)}
        if identity_rows:
            out["emilia2_not_kept"] = sum(1 for c in cuts if c.startswith("emilia2:") and c.split(":", 1)[1] not in kept)
        for key in ("unresolved", "test_speaker_rows", "test_sentence_rows", "eval_like_label_rows", "emilia2_not_kept"):
            failures[f"{version}: {key}"] += out.get(key, 0)
        return out

    cv_uses = Counter()
    pt_present = {k: json.load(open(V / f"pt-{k}-20261117/qc.json"))["summary"]["present_share"] for k in KINDS}
    for kind in KINDS:
        version = f"ar-{kind}-{DAY}"
        qc = json.load(open(V / version / "qc.json"))
        recs = read(V / version / "records_ar.jsonl.gz")
        cuts, sep, uses = set(), Counter(), Counter()
        for r in recs:
            scene = r["metadata"]["scene"]
            cuts |= {t["cut_id"] for t in scene["targets"]} | {u["cut_id"] for o in scene["interferers"] for u in o["utts"]}
            cuts.add(scene["enrollment"]["cut_id"])
            enrolled = scene["target_speaker"]
            speakers = [o["speaker"] for o in scene["interferers"]]
            twin = "twin_enrollment" in r["labels"]
            sep["enrolled not a target label"] += enrolled not in targets
            sep["Common Voice other enrolled"] += enrolled in cv_others
            sep["Common Voice target as other outside a twin"] += (not twin) and any(s in cv_targets for s in speakers)
            sep["no or wrong target_source"] += r["labels"].get("target_source") != enrolled.split(":", 1)[0]
            names = [enrolled, *speakers]
            sep["same-voice pair in a scene"] += sum(
                1 for i in range(len(names)) for j in range(i + 1, len(names))
                if names[i] in vectors and names[j] in vectors and float(vectors[names[i]] @ vectors[names[j]]) >= same_voice)
            if scene["targets"] and enrolled in cv_targets:
                uses[enrolled] += 1
        cv_uses.update(uses)
        out = check(version, cuts)
        out.update(qc_passed=qc["passed"], present_share=qc["summary"]["present_share"], pt_present_share=pt_present[kind],
                   target_sources=dict(Counter(r["labels"].get("target_source") for r in recs if r["labels"]["target_present"])),
                   separation=dict(sep), common_voice_target_records_median=float(np.median(list(uses.values()))) if uses else 0)
        failures[f"{version}: qc failed"] += not qc["passed"]
        failures[f"{version}: present share off the Portuguese pool"] += abs(out["present_share"] - pt_present[kind]) > PRESENT_TOLERANCE
        for key, value in sep.items():
            failures[f"{version}: {key}"] += value
        punchw = read(V / f"{version}-punchw-{DAY}" / "records_ar.jsonl.gz")
        same = len(punchw) == len(recs) and all(p["id"] == r["id"] and p["target"] == r["target"] for p, r in zip(punchw, recs))
        failures[f"{version}-punchw: records differ from the base"] += not same
        out["punchw_with_target_hotwords"] = sum(bool(p["hotwords"]) for p in punchw)
        report[version] = out
    one = read(V / f"ar-1spk-v1-{DAY}/records_ar.jsonl.gz")
    cuts = {s["ref"]["cut_id"] for r in one for s in r["audio_slots"]}
    out = check(f"ar-1spk-v1-{DAY}", cuts)
    spk = {r["metadata"]["target_speaker"] for r in one}
    enroll_other = sum(source[r["audio_slots"][0]["ref"]["cut_id"]][0] != r["metadata"]["target_speaker"] for r in one)
    sources = Counter(r["labels"].get("target_source") for r in one)
    one_uses = Counter(r["metadata"]["target_speaker"] for r in one if r["metadata"]["target_speaker"] in cv_targets)
    cv_uses.update(one_uses)
    out.update(records=len(one), target_speakers=len(spk), outside_targets=len(spk - targets),
               enrollment_of_another_speaker=enroll_other, by_source=dict(sources),
               emilia2_share=round(sources["emilia2"] / len(one), 3))
    failures["ar-1spk: target outside the target labels"] += out["outside_targets"]
    failures["ar-1spk: enrollment of another speaker"] += enroll_other
    failures["ar-1spk: record without target_source"] += sum(1 for r in one if "target_source" not in r["labels"])
    report[f"ar-1spk-v1-{DAY}"] = out
    pool = read(D / f"ts_interference_pool/versions/ar-v1-{DAY}/records_ar.jsonl.gz")
    cuts = {r["id"] if r["metadata"]["source_dataset"] == "mgb2" else r["audio_slots"][0]["ref"]["cut_id"] for r in pool}
    out = check(f"ts_interference_pool@ar-v1-{DAY}", cuts)
    by_source = Counter(r["metadata"]["source_dataset"] for r in pool)
    labelled = {r["metadata"].get("speaker") for r in pool} - {None}
    out.update(records=len(pool), by_source=dict(by_source),
               cv_share=round(by_source["common_voice_ar"] / len(pool), 3),
               cv_speakers=len({s for s in labelled if s.startswith("common_voice_ar:")}),
               target_labels=len(labelled & targets), dropped_labels=len(labelled & drop),
               target_cosine_max=max(r["metadata"]["target_cosine_max"] for r in pool),
               eval_cosine_max=max(r["metadata"]["eval_cosine_max"] for r in pool))
    failures["interference: target label"] += out["target_labels"]
    failures["interference: eval-like label"] += out["dropped_labels"]
    # The builder drops a clip when the raw cosine is >= the bar and stores the cosine rounded to 4 decimals, so a
    # stored value equal to the bar is a raw value just below it; only a stored value above the bar is a failure.
    failures["interference: clip above the target voice bar"] += sum(r["metadata"]["target_cosine_max"] > ip.VOICE_MAX for r in pool)
    failures["interference: clip above the eval voice bar"] += sum(r["metadata"]["eval_cosine_max"] > ip.EVAL_MAX for r in pool)
    out["clips_rounded_to_the_target_bar"] = sum(r["metadata"]["target_cosine_max"] == ip.VOICE_MAX for r in pool)
    failures["interference: Common Voice share outside 0.1-0.3"] += not 0.1 <= out["cv_share"] <= 0.3
    report[f"ts_interference_pool@ar-v1-{DAY}"] = out
    clips = [json.loads(line) for line in (D / f"babble_noise_train/source/ar-v1-{DAY}/manifest.jsonl").read_text().splitlines()]
    cuts = {u["id"] for c in clips for t in c["talkers"] for u in t["utts"]}
    out = check(f"babble_noise_train@ar-v1-{DAY}", cuts, identity_rows=False)
    talkers = Counter(c["num_talkers"] for c in clips)
    out.update(clips=len(clips), talkers_min_max=[min(talkers), max(talkers)],
               talker_rows_test_speaker=sum(t["speaker"] in held_speakers for c in clips for t in c["talkers"]))
    failures["babble: clip count"] += len(clips) != 3000
    failures["babble: talkers outside 16-24"] += not (16 <= min(talkers) and max(talkers) <= 24)
    failures["babble: test speaker talking"] += out["talker_rows_test_speaker"]
    report[f"babble_noise_train@ar-v1-{DAY}"] = out
    if args.stage >= 2:
        speech = read(D / f"asr_babble_speech_pool/versions/ar-v1-{DAY}/records_ar.jsonl.gz")
        texts = [norm(r["target"]) for r in speech]
        out = {"records": len(speech), "test_sentence_rows": sum(t in sentences for t in texts),
               "empty_targets": sum(not t for t in texts),
               "other_language_babble": sum(not r["metadata"]["babble"]["clip"].startswith("babble-train-ar-") for r in speech)}
        failures["babble speech: test sentence"] += out["test_sentence_rows"]
        failures["babble speech: empty target"] += out["empty_targets"]
        report[f"asr_babble_speech_pool@ar-v1-{DAY}"] = out
        empty = read(D / f"ts_nonspeech_pool/versions/ar-babble-{DAY}/records_all.jsonl.gz")
        out = {"records": len(empty), "non_empty_targets": sum(bool(r["target"]) for r in empty),
               "languages": dict(Counter(r["language"] for r in empty))}
        failures["nonspeech: non-empty target"] += out["non_empty_targets"]
        report[f"ts_nonspeech_pool@ar-babble-{DAY}"] = out
    report["for_71"] = {"interference_cv_share": report[f"ts_interference_pool@ar-v1-{DAY}"]["cv_share"],
                        "records_per_cv_target_median_all_pools": float(np.median(list(cv_uses.values()))) if cv_uses else 0,
                        "cv_targets_used": len(cv_uses)}
    failed = {k: v for k, v in failures.items() if v}
    json.dump({"passed": not failed, "failures": failed, "report": report}, sys.stdout, ensure_ascii=False, indent=1)
    print()
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

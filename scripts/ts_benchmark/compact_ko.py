"""Build a balanced Korean regression panel from the two verified bilingual speakers."""

import gzip
import json
from collections import Counter
from pathlib import Path


def read_rows(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def isolate(recipe, roots, pools):
    datasets = Path(roots["aidc_data"]) / "datasets"
    source = datasets / "ts_asr_crosslingual/source/pools"
    blocked = set(
        json.loads((source / "ar-v1-20261127/ts-training-targets.json").read_text())
    )
    checks = json.loads(
        (source / "ko-v1-20261203/cv-bilingual-identity.json").read_text()
    )["speakers"]
    korean = datasets / "common_voice_ko/versions"
    seen = set()
    for path in (
        "legacy/manifests/cv-ko_supervisions_train.jsonl.gz",
        "ko-train-v1-20261203/common_voice_ko_supervisions_train.jsonl.gz",
    ):
        for row in read_rows(korean / path):
            blocked.add(row["speaker"])
            seen.add(row["id"])
    targets = set(pools["cv_ko"]["speakers"])
    if len(targets) != 2 or targets != set(pools["cv_en"]["speakers"]):
        raise ValueError("expected both bilingual targets in each language")
    for name in ("cv_ko", "cv_en", "cvi_ko"):
        manifest = recipe["pools"][name]["sources"][0]["manifest"]
        for row in read_rows(Path(roots[manifest["alias"]]) / manifest["path"]):
            speaker = row["speaker"]
            if name != "cv_en" and (
                row["split"] not in {"dev", "test"} or row["id"] in seen
            ):
                raise ValueError("Korean train overlap")
            if name == "cvi_ko":
                if f"cv_bilingual:{speaker}" in targets or speaker in blocked:
                    pools[name]["speakers"].pop(f"common_voice_ko:{speaker}", None)
                continue
            check = checks[speaker]
            if (
                speaker in blocked
                or not check["kept"]
                or check["cosine"][row["id"]] < 0.5
            ):
                raise ValueError("training speaker or unverified enrollment")
    for speaker, clips in pools["cv_ko"]["speakers"].items():
        prompts = sorted(
            (clip for clip in clips if clip.duration >= 3.5), key=lambda clip: clip.id
        )[:6]
        if len(prompts) < 5 or len(pools["cv_en"]["speakers"][speaker]) < 5:
            raise ValueError("insufficient enrollment clips")
        pools["ko_prompt"]["speakers"][speaker] = prompts
        pools["cv_ko"]["speakers"][speaker] = [
            clip for clip in clips if clip not in prompts
        ]


def plan_pairs(recipe, splits, pools, draw):
    used = set()
    planned = {split["name"]: [] for split in splits}
    by_name = {split["name"]: split for split in splits}
    for same in sorted(name for name in by_name if name.endswith("-same")):
        cross = same.removesuffix("-same") + "-cross"
        counts = Counter()
        candidates = [
            draw(recipe, dict(by_name[name], n=1200), pools, None)
            for name in (same, cross)
        ]
        for control, alternate in zip(*candidates, strict=True):
            speaker = control["target_speaker"]
            if counts[speaker] >= 5 or control["attempt"] != alternate["attempt"]:
                continue
            clips = [
                clip
                for track in control["tracks"]
                if track.role == "target"
                for clip, _ in track.items
            ]
            if len(clips) != int(by_name[same]["params"]["kind"] == "pos"):
                continue
            if clips and clips[0].text in used:
                continue
            used.update(clip.text for clip in clips)
            counts[speaker] += 1
            planned[same].append(control)
            planned[cross].append(alternate)
            if len(planned[same]) == by_name[same]["n"]:
                break
        if sorted(counts.values()) != [5, 5]:
            raise ValueError(f"insufficient unique sentences for {same}")
    return planned


def verify(report, results):
    if len(report["groups"]) != 5 or any(
        group["identical_mixtures"] != 10 or group["speakers"] != 2
        for group in report["groups"].values()
    ):
        raise ValueError("expected five balanced groups with identical mixtures")
    controls = [row for row in results if row["split"].endswith("-same")]
    targets = [
        clip["id"] for row in controls for clip in row["metadata"]["target_utts"]
    ]
    prompts = {
        clip["id"]
        for row in results
        for clip in [
            row["metadata"]["enrollment_utt"],
            *row["metadata"].get("enrollment_extra_utts", []),
        ]
    }
    if len(targets) != 30 or len(set(targets)) != 30 or set(targets) & prompts:
        raise ValueError("repeated target or enrollment leakage")
    if len({row["entries"][0]["sha256"] for row in controls}) != 50:
        raise ValueError("repeated mixture")

#!/usr/bin/env python3
"""Build training babble like asr_babble_bench@v2-20261023's, from training speakers, as babble_noise_train v2.

On asr_babble_bench@v2-20261023 the TS-ASR models answer babble alone with invented text far more often than the
base Qwen3-ASR (zh-babble-mid 13-55% across checkpoints against 9.5%). Their plain-ASR training has no babble-only
clip with an empty transcript: ts_nonspeech_pool@v1-20261016 is MUSAN noise and music, and the registered training
babble (babble_noise_train@v1-20261017, 5-20 talkers, no room) can hold intelligible words, so it cannot be taught as
"nothing". This renders the benchmark's kind of babble instead, with the benchmark's own renderer
(scripts/asr_babble_bench/build.py ``render_babble``): 30 s clips, 16-24 talkers at once, each at its own position
in one SLR28 medium or large room, so no single talker can be followed. The talkers come from training splits (zh:
AISHELL-2 and KeSpeech train; en: LibriSpeech train), none of them a benchmark babble or target speaker.

    python scripts/ts_robust/build_babble_noise_room.py --output-dir /workspace/data/datasets/babble_noise_train/source/v2-20261024 \\
        --catalog CATALOG --version v2-20261024 [--clips 3000 --workers 24]

ru / ja / ko / id / th (version <lang>-v1-20261203, ``--languages <lang>``): talkers from Common Voice <lang> and the main
corpus of the TS pools @ <lang>-train-v1-20261203 (Emilia2; id: GigaSpeech 2 id, one talker a video), none of them a talker
of asr_babble_bench@<lang>-v1-20261203; pass the labels ar_voice_identities.py dropped as like an eval speaker with
``--exclude-speakers``. ``ADC_CATALOG`` (environment) reads the catalog from another directory than the registry's.

Writes babble/<language>/*.flac, manifest.jsonl (room, talkers, utterances and their times in each clip),
recordings/babble_<language>_recordings.jsonl.gz and appends the catalog entry to CATALOG/babble_noise_train.yaml.
"""

import argparse
import hashlib
import importlib.util
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from lhotse import AudioSource, Recording, RecordingSet
from ruamel.yaml import YAML

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
_spec = importlib.util.spec_from_file_location("babble_bench", REPO / "scripts" / "asr_babble_bench" / "build.py")
bench = importlib.util.module_from_spec(_spec)
sys.modules["babble_bench"] = bench  # the worker pool pickles render_babble by its module name
_spec.loader.exec_module(bench)

from audio_data_contract import load_catalog
from audio_data_contract.roots import load_roots

DATA = Path("/workspace/data")
ROOT_ALIAS = "aidc_data"
BENCH_RECIPE = REPO / "scripts" / "asr_babble_bench" / "recipe.yaml"
BENCH_MANIFEST = DATA / "datasets/asr_babble_bench/source/v2-20261023/babble/manifest.jsonl"
SEED = 20261024
TALKERS = {
    "zh": [{"dataset": "aishell2", "version": "legacy-20260804", "split": "train"},
           {"dataset": "kespeech", "version": "legacy-20260804", "split": "train"}],
    "en": [{"dataset": "librispeech", "version": "legacy-20260804", "split": "train"}],
    # Spanish (2026-11-10, version es-v1-20261110 with --languages es): the Spanish training corpora.
    "es": [{"dataset": "common_voice_es", "version": "es-train-v1-20261108", "split": "train"},
           {"dataset": "mls_es", "version": "legacy", "split": "train"}],
    # Portuguese (2026-11-17, version pt-v1-20261117 with --languages pt): the Portuguese training versions.
    "pt": [{"dataset": "common_voice_pt", "version": "pt-train-v1-20261117", "split": "train"},
           {"dataset": "mls_pt", "version": "pt-train-v1-20261117", "split": "train"}],
    # Arabic (2026-11-29, version ar-v1-20261129 with --languages ar): the Arabic training versions with whole-file
    # utterances and speaker labels (MGB-2 is segments of long programmes, MASC / YODAS have no speaker labels).
    "ar": [{"dataset": "common_voice_ar", "version": "ar-train-v1-20261128", "split": "train"},
           {"dataset": "emilia2", "version": "ar-train-v1-20261128", "split": "train"}],
}
# ml-ts-train-20261203: Common Voice <lang> and the TS pools' main corpus (GigaSpeech 2 id: the talker is the video, read
# off its <archive>-<video>-<segment> IDs when the version has no speaker)
ML_VERSION = "{}-train-v1-20261203"
for _language, _main in (("ru", "emilia2"), ("ja", "emilia2"), ("ko", "emilia2"), ("id", "gigaspeech2_id"), ("th", "emilia2")):
    TALKERS[_language] = [{"dataset": f"common_voice_{_language}", "version": ML_VERSION.format(_language), "split": "train"},
                          {"dataset": _main, "version": ML_VERSION.format(_language), "split": "train",
                           **({"speaker_from_id": True} if _main == "gigaspeech2_id" else {})}]
# --pt-emilia2 (version pt-v2-20261129): the Portuguese talkers also from Emilia2 pt, as the pt-v2 TS pools; pass the
# labels ar_voice_identities.py --language pt dropped as like an eval speaker with --exclude-speakers.
PT_EMILIA2 = {"dataset": "emilia2", "version": "pt-train-v2-20261129", "split": "train"}
# The Portuguese benchmark's babble talkers (CV 27.0 pt dev, MLS pt dev / test) are held out too.
PT_BENCH_MANIFEST = DATA / "datasets/asr_babble_bench/source/pt-v1-20261117/babble/manifest.jsonl"
# The Arabic benchmark's babble talkers (CV 24.0 ar dev) are held out too.
AR_BENCH_MANIFEST = DATA / "datasets/asr_babble_bench/source/ar-v1-20261127/babble/manifest.jsonl"
# The other languages' benchmark babble talkers (CV dev; ko: Zeroth-Korean held-out speakers)
BENCH_MANIFESTS = {"pt": PT_BENCH_MANIFEST, "ar": AR_BENCH_MANIFEST,
                   **{language: DATA / f"datasets/asr_babble_bench/source/{language}-v1-20261203/babble/manifest.jsonl"
                      for language in ("ru", "ja", "ko", "id", "th")}}
DESCRIPTION = (
    "训练用房间背景人声（babble）：按 asr_babble_bench@v2-20261023 的合成方法（同一个渲染函数）用训练划分的说话人生成，"
    "每段 30 秒、16–24 人同时连续说话、每人站在 SLR28 中/大模拟房间的不同位置，听不出某一个人说的内容；"
    "中文说话人取自 AISHELL-2、KeSpeech train，英文取自 LibriSpeech train，与评测的背景人声和目标说话人互不重叠。"
    "按 Lhotse 录音清单登记，可作为 noise_sources、nonspeech_sources 或普通 ASR 空目标片段的来源。"
    "v1-20261017 是 5–20 人、无混响，可能听得清某句话。脚本 scripts/ts_robust/build_babble_noise_room.py。")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--clips", type=int, default=3000, help="clips per language")
    parser.add_argument("--workers", type=int, default=24)
    parser.add_argument("--languages", nargs="+", default=["zh", "en"])
    parser.add_argument("--description", default=DESCRIPTION)
    parser.add_argument("--exclude-speakers", type=Path,
                        help="file of speaker labels (<dataset>:<speaker>, one per line) left out of the talker pools, "
                             "e.g. the labels ar_voice_identities.py dropped as like an eval speaker")
    parser.add_argument("--pt-emilia2", action="store_true", help="pt talkers from Emilia2 pt too (pt-v2, PT_EMILIA2)")
    args = parser.parse_args()
    if args.pt_emilia2 and "pt" not in args.languages:
        parser.error("--pt-emilia2 is for --languages pt")
    excluded = set(args.exclude_speakers.read_text().split()) if args.exclude_speakers else set()
    languages = {language: TALKERS[language] + ([PT_EMILIA2] if language == "pt" and args.pt_emilia2 else [])
                 for language in args.languages}
    import yaml
    recipe = {**yaml.safe_load(BENCH_RECIPE.read_text()), "seed": SEED}
    catalog = load_catalog(os.environ.get("ADC_CATALOG", str(DATA / "registry/catalog")))
    roots = load_roots(str(DATA / "registry/roots.json"))
    manifests = (BENCH_MANIFEST, *(BENCH_MANIFESTS[language] for language in languages if language in BENCH_MANIFESTS))
    held = {t["speaker"] for manifest in manifests for line in manifest.read_text().splitlines() if line.strip()
            for t in json.loads(line)["talkers"]}
    talkers = {}
    for language, sources in languages.items():
        speakers = {}
        for source in sources:
            speakers.update(bench.load_utterances(source, language, catalog, roots))
        talkers[language] = {s: u for s, u in sorted(speakers.items())
                             if len(u) >= recipe["babble_min_utterances"] and s not in excluded}
        overlap = held & set(talkers[language])
        if overlap:
            raise SystemExit(f"{language}: benchmark babble talkers in the training pool: {sorted(overlap)[:5]}")
        print(language, "talkers", len(talkers[language]), flush=True)
    bench.G.update(recipe=recipe, talkers=talkers, rooms=bench.babble_rooms(recipe, catalog, roots))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    jobs = [(language, index, args.output_dir) for language in languages for index in range(args.clips)]
    with ProcessPoolExecutor(args.workers, mp_context=bench.FORK) as pool:
        clips = list(pool.map(bench.render_babble, jobs, chunksize=8))
    for clip in clips:  # the renderer names clips like the benchmark's; keep the training ones apart
        clip["id"] = clip["id"].replace("babble-", "babble-train-", 1)
    with open(args.output_dir / "manifest.jsonl", "w", encoding="utf-8") as stream:
        for clip in clips:
            stream.write(json.dumps(clip, ensure_ascii=False) + "\n")
    (args.output_dir / "recordings").mkdir(exist_ok=True)
    rate = bench.SR
    artifacts, splits = [], {}
    for language in languages:
        rows = [c for c in clips if c["language"] == language]
        recordings = [Recording(id=c["id"], sources=[AudioSource("file", [0], str(args.output_dir / c["path"]))],
                                sampling_rate=rate, num_samples=round(c["duration"] * rate), duration=c["duration"])
                      for c in rows]
        target = args.output_dir / "recordings" / f"babble_{language}_recordings.jsonl.gz"
        RecordingSet.from_recordings(recordings).to_file(target)
        hours = sum(r.duration for r in recordings) / 3600
        artifacts.append({"name": f"{language}-recordings", "kind": "lhotse-recordings", "root_alias": ROOT_ALIAS,
                          "relative_path": target.relative_to(DATA).as_posix(), "expected_bytes": target.stat().st_size,
                          "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
                          "metadata": {"record_count": len(recordings)}})
        splits[language] = {"artifacts": {"recordings": [f"{language}-recordings"]}, "task": "noise",
                            "statistics": {"records": len(recordings), "duration_hours": round(hours, 2),
                                           "talkers_in_pool": len(talkers[language])}}
        print(language, len(recordings), round(hours, 2), flush=True)
    entry = {"schema_version": "dataset-catalog/2.0", "dataset_id": "babble_noise_train", "version": args.version,
             "languages": list(languages), "tasks": ["noise"], "aliases": [], "artifacts": artifacts, "splits": splits,
             "provenance": {"status": "complete", "synthetic": "full", "snapshot_date": args.version.split("-")[-1],
                            "sources": [f"{s['dataset']}@{s['version']}:{s['split']}" for ss in languages.values() for s in ss]
                            + ["sim_rir_slr28@legacy-20260804:all"], "description": args.description}}
    yaml_rt = YAML()
    yaml_rt.allow_unicode = True
    yaml_rt.width = 4096
    yaml_rt.indent(mapping=2, sequence=2, offset=0)
    path = args.catalog / "babble_noise_train.yaml"
    entries = yaml_rt.load(path.read_text(encoding="utf-8")) if path.exists() else []
    if any(e["version"] == args.version for e in entries):
        raise SystemExit(f"babble_noise_train {args.version} is already in {path}")
    entries.append(entry)
    with open(path, "w", encoding="utf-8") as stream:
        yaml_rt.dump(entries, stream)


if __name__ == "__main__":
    main()

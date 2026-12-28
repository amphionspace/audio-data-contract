"""Build evaluation-only, explicitly empty Common Voice hotword controls."""

import argparse
import gzip
import hashlib
import json
import math
import subprocess
import unicodedata
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml
from common import DATASETS, iter_jsonl, order_key, sha256_file
from scipy.signal import resample_poly

RECIPE = Path(__file__).with_name("recipe-negative-v1.yaml")
RATE = 16000


def text_key(text):
    return "".join(
        char
        for char in unicodedata.normalize("NFKD", text.casefold())
        if char.isalnum()
    )


def digest(items):
    return hashlib.sha256(json.dumps(items, ensure_ascii=False).encode()).hexdigest()


def empty_label(sup, label):
    if sup["id"] != label["source_id"] or sup["text"] != label["text"]:
        raise ValueError("Supervision and label disagree")
    return label.get("hotwords") == [] and label.get("extracted") == []


def freeze(words, language, seed, size, expected):
    from amphion_eval.native import hotword_bench, scoring

    if scoring.VERSION != 7 or digest(sorted(words)) != expected:
        raise ValueError(f"{language}: scoring protocol or vocabulary changed")
    kinds = {hotword_bench._kind(language), scoring.variety(language)}
    forms = {kind: defaultdict(set) for kind in kinds}
    prompt = []
    for word in sorted(words, key=lambda word: order_key(seed, language, word)):
        unique = True
        for kind, index in forms.items():
            tokens = tuple(scoring.tokens(word, kind))
            if not tokens or tokens in index[tokens[0]]:
                unique = False
            if tokens:
                index[tokens[0]].add(tokens)
        if unique and len(prompt) < size and not any(char in word for char in ",\r\n"):
            prompt.append(word)
    if not prompt or len(prompt) != size:
        raise ValueError(f"{language}: insufficient distinct distractors")

    def clean(text):
        for kind, index in forms.items():
            tokens = tuple(scoring.tokens(text, kind))
            if not tokens or any(
                tokens[start : start + len(form)] == form
                for start, token in enumerate(tokens)
                for form in index.get(token, ())
            ):
                return False
        return True

    return prompt, clean


def ts_exclusions(root, recipe, language, version):
    sources = list(recipe["ts_sources"])
    if language != "ko":
        sources.append("crosslingual")
    ids, texts = set(), set()
    for source in sources:
        base = (
            "es-v1-20261110" if language == "es" and source == "benchmark" else version
        )
        directory = root / f"ts_asr_{source}/versions/{base}/records"
        paths = sorted(directory.glob("*.jsonl.gz"))
        if not paths:
            raise FileNotFoundError(directory)
        for path in paths:
            for row in iter_jsonl(path):
                meta = row["metadata"]
                utterances = [
                    meta["enrollment_utt"],
                    *meta.get("enrollment_extra_utts", []),
                    *meta["target_utts"],
                ]
                for speaker in meta["interferers"]:
                    utterances.extend(speaker["utts"])
                for utterance in utterances:
                    ids.add(utterance["id"].split(":")[-1])
                    texts.add(text_key(utterance["text"]))
    return ids, texts


def train_exclusions(root, paths, wanted):
    ids, speakers, texts = set(), set(), set()
    for path in paths:
        for row in iter_jsonl(root / path):
            if path.startswith("common_voice_"):
                ids.update((row["id"], row["recording_id"]))
                if row.get("speaker"):
                    speakers.add(row["speaker"])
            for text in (row["text"], row.get("custom", {}).get("source_text")):
                if text and (key := text_key(text)) in wanted:
                    texts.add(key)
    return ids, speakers, texts


def select(root, recipe, language, seen_texts):
    settings = recipe["languages"][language]
    parent = yaml.safe_load(
        Path(__file__).with_name(f"recipe-{language}-v1.yaml").read_text()
    )
    source = parent["sources"][f"cv_{language}"]
    positive = root / "hotword_bench/versions" / parent["version"]
    words, positive_ids, positive_texts = set(), set(), set()
    for path in sorted((positive / "records").glob("*.jsonl.gz")):
        for row in iter_jsonl(path):
            words.update(row["hotwords"])
            positive_ids.add(row["metadata"]["upstream_id"])
            positive_texts.add(text_key(row["target"]))
    prompt, clean = freeze(
        words,
        language,
        recipe["seed"],
        recipe["list_size"],
        settings["vocabulary_sha256"],
    )
    label_path = root / parent["labels"]["path"]
    if sha256_file(label_path) != parent["labels"]["sha256"]:
        raise ValueError(f"{language}: label digest mismatch")
    labels = {}
    for label in iter_jsonl(label_path):
        if label["source"] == source["label_source"]:
            if label["source_id"] in labels or label["language"] != language:
                raise ValueError(f"{language}: ambiguous label")
            labels[label["source_id"]] = label
            if label["hotwords"]:
                positive_texts.add(text_key(label["text"]))
    ts_ids, ts_texts = ts_exclusions(root, recipe, language, parent["version"])
    train_paths = sorted(set(settings["train"] + parent["overlap"]["supervisions"]))
    train_ids, train_speakers, train_texts = train_exclusions(
        root, train_paths, {text_key(label["text"]) for label in labels.values()}
    )
    recordings = {row["id"]: row for row in iter_jsonl(root / source["recordings"])}
    counts = Counter()
    selected = []
    for sup in sorted(
        iter_jsonl(root / source["supervisions"]),
        key=lambda row: order_key(recipe["seed"], language, row["id"]),
    ):
        label = labels.pop(sup["id"])
        key = text_key(sup["text"])
        ids = {sup["id"], sup["recording_id"]}
        if not empty_label(sup, label):
            counts["not_explicitly_empty"] += 1
        elif not key or not sup.get("speaker") or not 1 <= sup["duration"] <= 20:
            counts["invalid"] += 1
        elif ids & positive_ids or key in positive_texts:
            counts["positive"] += 1
        elif ids & ts_ids or key in ts_texts:
            counts["ts"] += 1
        elif ids & train_ids or sup["speaker"] in train_speakers or key in train_texts:
            counts["train"] += 1
        elif key in seen_texts:
            counts["duplicate"] += 1
        elif not clean(sup["text"]):
            counts["vocabulary"] += 1
        else:
            seen_texts.add(key)
            selected.append((sup, label["id"], recordings[sup["recording_id"]]))
    if labels or min(len(selected), recipe["max_records"]) != settings["records"]:
        raise ValueError(f"{language}: unmatched labels or unexpected negative count")
    counts["eligible"] = len(selected)
    print(language, dict(counts), flush=True)
    return source, parent, prompt, selected[: recipe["max_records"]], counts


def materialize(directory, recipe, split, item):
    sup, _, recording = item
    (source,) = recording["sources"]
    if (
        source["type"] != "file"
        or sup["start"]
        or abs(sup["duration"] - recording["duration"]) > 0.01
    ):
        raise ValueError(f"{split}: expected a whole recording")
    samples, rate = sf.read(source["source"], dtype="float32", always_2d=True)
    if (
        rate != recording["sampling_rate"]
        or abs(len(samples) / rate - sup["duration"]) > 0.1
    ):
        raise ValueError(f"{split}: duration or sample rate mismatch")
    divisor = math.gcd(RATE, rate)
    audio = resample_poly(samples.mean(axis=1), RATE // divisor, rate // divisor)
    if not np.isfinite(audio).all() or np.std(audio) < 0.0001:
        raise ValueError(f"{split}: invalid or silent audio")
    cut = order_key(recipe["version"], split, sup["id"])
    relative = Path("source") / recipe["version"] / split / f"{cut}.wav"
    destination = directory / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    sf.write(destination, np.clip(audio, -1, 1), RATE, subtype="PCM_16")
    return {
        "cut_id": cut,
        "root_alias": recipe["dataset_id"],
        "relative_path": str(relative),
        "sample_rate": RATE,
        "channels": 1,
        "num_frames": len(audio),
        "duration": len(audio) / RATE,
        "sha256": sha256_file(destination),
    }


def artifact(directory, path, name, kind, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.GzipFile(filename=str(path), mode="wb", mtime=0) as stream:
        for row in rows:
            stream.write(
                (json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n").encode()
            )
    return {
        "name": name,
        "kind": kind,
        "root_alias": directory.name,
        "relative_path": str(path.relative_to(directory)),
        "sha256": sha256_file(path),
        "metadata": {"record_count": len(rows)},
    }


def build(root, output, workers):
    recipe = yaml.safe_load(RECIPE.read_text())
    dataset, version = recipe["dataset_id"], recipe["version"]
    directory = output / dataset
    directory.mkdir(parents=True)
    version_dir = directory / "versions" / version
    sources, artifacts, splits, report = [], [], {}, {}
    seen_texts, seen_audio, positives = set(), set(), set()
    for language, settings in recipe["languages"].items():
        source, parent, prompt, selected, counts = select(
            root, recipe, language, seen_texts
        )
        base = parent["version"]
        sources.extend(
            [source["dataset"], f"ts_asr_hotwords@{base}", f"hotword_bench@{base}"]
        )
        positives.update(
            row["sha256"]
            for row in iter_jsonl(
                root / f"hotword_bench/versions/{base}/audio-index.jsonl.gz"
            )
        )
        split = f"cv_{language}_negative"
        with ThreadPoolExecutor(workers) as pool:
            index = list(
                pool.map(partial(materialize, directory, recipe, split), selected)
            )
        records = []
        for (sup, label_id, _), audio in zip(selected, index):
            if audio["sha256"] in seen_audio:
                raise ValueError(f"{split}: duplicate audio")
            seen_audio.add(audio["sha256"])
            ref = {
                "dataset_id": dataset,
                "version": version,
                "split": split,
                "cut_id": audio["cut_id"],
                "duration": audio["duration"],
            }
            records.append(
                {
                    "schema_version": "audio-record/1.0",
                    "id": f"{version}:{split}:{audio['cut_id']}",
                    "task": "asr_hotwords",
                    "language": language,
                    "target": sup["text"],
                    "hotwords": [],
                    "audio_slots": [
                        {"name": "primary", "purpose": "primary", "ref": ref}
                    ],
                    "labels": {"source": split, "reference_kind": "unknown"},
                    "metadata": {
                        "upstream_id": sup["id"],
                        "hotword_label_id": label_id,
                        "source_dataset": source["dataset"],
                        "vocabulary_sha256": settings["vocabulary_sha256"],
                        "bias_lists": {"k50_no_gold": prompt},
                    },
                }
            )
        roles = {}
        for role, kind, rows in [
            ("records", "audio-records", records),
            ("audio_index", "audio-index", index),
        ]:
            name = f"{split}-{role}"
            artifacts.append(
                artifact(
                    directory,
                    version_dir / role / f"{split}.jsonl.gz",
                    name,
                    kind,
                    rows,
                )
            )
            roles[role] = [name]
        stats = {
            "records": len(records),
            "duration_hours": round(
                sum(entry["duration"] for entry in index) / 3600, 6
            ),
            "duration_basis": "recognized clip",
            "records_with_hotwords": 0,
            "gold_words": 0,
            "conditions": {"k50_no_gold": len(records)},
            "prompt_sha256": digest(prompt),
        }
        splits[split] = {
            "artifacts": roles,
            "task": "asr_hotwords",
            "statistics": stats,
            "provenance": {
                "description": f"{source['dataset']} 整句，机器空标注，固定 50 个干扰词。"
            },
        }
        report[language] = dict(
            **stats,
            filtering=dict(counts),
            speakers=len({sup["speaker"] for sup, _, _ in selected}),
            vocabulary_sha256=settings["vocabulary_sha256"],
            labels_sha256=parent["labels"]["sha256"],
        )
    if positives & seen_audio:
        raise ValueError("Negative audio overlaps a positive recording")
    script = "scripts/hotword_bench/build_negative.py"
    build_info = {
        "repo": "https://github.com/amphionspace/audio-data-contract",
        "commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        "script": script,
        "command": f"python {script} --output out",
        "seed": recipe["seed"],
        "determinism": "exact",
        "params_file": {
            "path": f"scripts/hotword_bench/{RECIPE.name}",
            "sha256": sha256_file(RECIPE),
        },
        "note": "AmphionEval native v7 tokenization, numpy 2.5.3, SoundFile 0.14.0 (libsndfile 1.2.2) PCM16, SciPy 1.18.1 resample_poly.",
    }
    provenance = {
        "audio_construction": "real_recording",
        "text_source": "unknown",
        "speaker_source": "corpus_labels",
        "listening": {"status": "none"},
        "allowed_uses": ["model_selection"],
        "status": "complete",
        "synthetic": "none",
        "usage": "evaluation_only",
        "summary": "八语种热词负例，机器空标注，固定干扰词，仅供评测",
        "sources": sources,
        "build": build_info,
        "description": "八语种 Common Voice test 原句，按来源和 ID 逐字核对参考。仅选 Qwen 抽取与热词字段均为空列表的记录。按旧版正例全集冻结词表，先定每语种 50 个干扰词，后排除全词表命中。",
        "limitations": "未经人工听审。与普通 ASR 共享上游测试语料。训练排除限配方所列清单，不能证明所有模型预训练隔离。",
    }
    spec = {
        "schema_version": "dataset-catalog/2.0",
        "dataset_id": dataset,
        "version": version,
        "languages": list(recipe["languages"]),
        "tasks": ["asr_hotwords"],
        "artifacts": artifacts,
        "splits": splits,
        "provenance": provenance,
    }
    (output / f"{dataset}.yaml").write_text(
        yaml.safe_dump([spec], allow_unicode=True, sort_keys=False)
    )
    (output / "qc.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datasets", type=Path, default=DATASETS)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    build(args.datasets, args.output, args.workers)

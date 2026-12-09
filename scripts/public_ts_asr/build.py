#!/usr/bin/env python3
"""Build the public target-speaker ASR test sets with their official mixtures and enrollment lists.

- ``librispeechmix@official-test-v1-20261209``: LibriSpeechMix test-clean 1/2/3mix (Kanda et al. 2020). The
  mixtures follow the official ``list/test-clean-*mix.jsonl`` and ``utils/mix_wavs.py``; the enrollment of a
  target is its official ``speaker_profile`` (two other utterances of the same speaker), joined by 0.5 s of silence.
- ``librimix_test@speakerbeam-v1-20261209``: Libri2Mix / Libri3Mix test (16 kHz, max, mix_clean; 3,000 mixtures
  each) made from the official LibriMix metadata exactly as ``create_librimix_from_metadata.py`` does; the
  enrollment of a target is the source signal named by BUT SpeakerBeam's ``map_mixture2enrollment``
  (the same speaker's source in another test mixture, 16 kHz max).

Every speaker of a mixture is the target once (one record each). Mixtures and enrollments are written as 16-bit
WAV under ``<dataset>/source/<version>/audio/``; records and the audio index under ``<dataset>/versions/<version>/``.
The upstream lists must be in ``<dataset>/source/<version>/lists/`` (see ``UPSTREAM``).

    python scripts/public_ts_asr/build.py --workers 32 --eval-set <path to eval-set yaml>

Writes ``catalog/librispeechmix.yaml`` and ``catalog/librimix_test.yaml``; a rerun with unchanged inputs writes
identical files.
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml
from scipy.signal import resample_poly

DATA = Path("/workspace/data/datasets")
LIBRISPEECH = DATA / "librispeech" / "source" / "LibriSpeech-ba0339a1" / "LibriSpeech"
LIBRISPEECH_REF = "librispeech@legacy-20260804:test_clean"
REPOSITORY = Path(__file__).resolve().parents[2]
RATE = 16000
PROFILE_GAP_S = 0.5

LSM_ID, LSM_VERSION = "librispeechmix", "official-test-v1-20261209"
LMX_ID, LMX_VERSION = "librimix_test", "speakerbeam-v1-20261209"
UPSTREAM = {
    "librispeechmix": {
        "repository": "https://github.com/NaoyukiKanda/LibriSpeechMix",
        "commit": "869aa26ab37b60418898549447ff62d596c73ec6",
        "files": {f"test-clean-{n}mix.jsonl": f"list/test-clean-{n}mix.jsonl" for n in (1, 2, 3)},
        "license": "MIT",
    },
    "librimix": {
        "repository": "https://github.com/JorisCos/LibriMix",
        "commit": "b898ca375c03e4039cdb3dbe3dd485aad58ec7d1",
        "files": {f"libri{n}mix_test-clean.csv": f"metadata/Libri{n}Mix/libri{n}mix_test-clean.csv" for n in (2, 3)},
        "license": "MIT",
    },
    "speakerbeam": {
        "repository": "https://github.com/BUTSpeechFIT/speakerbeam",
        "commit": "91af02cc617afa35fedfbdbf32533012cd0a8672",
        "files": {f"libri{n}mix_test_map_mixture2enrollment": f"egs/libri{n}mix/data/wav8k/min/test/map_mixture2enrollment"
                  for n in (2, 3)},
        "license": "BUT/NTT Software Evaluation License（仅限内部测试与评估，不得对外分发）",
    },
    "librispeech": {
        "repository": "https://www.openslr.org/12",
        "commit": "test-clean.tar.gz md5 32fa31d27d2e1cad72775fee3f4849a9",
        "files": {"librispeech_test-clean.trans.txt": "LibriSpeech/test-clean/*/*/*.trans.txt（87 个文件按行排序合并）"},
        "license": "CC BY 4.0",
    },
}


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def write_jsonl_gz(path, rows):
    """Deterministic gzip JSONL (no file name or time stamp in the gzip header)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    buffer = io.BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode="wb", mtime=0) as stream:
        for row in rows:
            stream.write((json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n").encode())
    path.write_bytes(buffer.getvalue())


def flac(relative):
    """LibriSpeech path as written in the upstream lists (``test-clean/.../x.wav`` or ``.flac``)."""
    return LIBRISPEECH / Path(relative).with_suffix(".flac")


def write_wav(dest, audio):
    """soundfile's default WAV subtype (PCM_16), as both upstream scripts write; skip files already built."""
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        partial = dest.with_name(dest.name + ".partial")
        sf.write(partial, audio, RATE, format="WAV")
        partial.rename(dest)
    info = sf.info(dest)
    return {"channels": info.channels, "sample_rate": info.samplerate, "num_frames": info.frames,
            "duration": round(info.frames / info.samplerate, 6), "sha256": sha256_file(dest)}


# ---- LibriSpeechMix -------------------------------------------------------------------------------------------

def lsm_mixture(job):
    """utils/mix_wavs.py: float64 read, delay by int(delay * 16000) zeros, zero-pad to the longest, sum."""
    dest, wavs, delays = job
    audio = None
    for wav, delay in zip(wavs, delays):
        signal, rate = sf.read(flac(wav))
        assert rate == RATE, wav
        signal = np.append(np.zeros(int(delay * RATE)), signal) if int(delay * RATE) else signal
        if audio is None:
            audio = signal
        else:
            length = max(len(audio), len(signal))
            audio = np.pad(audio, (0, length - len(audio))) + np.pad(signal, (0, length - len(signal)))
    return write_wav(dest, audio)


def lsm_profile(job):
    dest, wavs = job
    parts = []
    for i, wav in enumerate(wavs):
        if i:
            parts.append(np.zeros(int(PROFILE_GAP_S * RATE)))
        signal, rate = sf.read(flac(wav))
        assert rate == RATE, wav
        parts.append(signal)
    return write_wav(dest, np.concatenate(parts))


def utt_id(wav):
    return Path(wav).stem


def build_librispeechmix(pool):
    root = DATA / LSM_ID
    source = Path("source") / LSM_VERSION
    lines = {}
    for n in (1, 2, 3):
        with open(root / source / "lists" / f"test-clean-{n}mix.jsonl") as stream:
            lines[n] = [json.loads(line) for line in stream]
    mixtures, profiles = {}, {}
    for n, rows in lines.items():
        for row in rows:
            mixtures[f"{source}/audio/{row['mixed_wav']}"] = (row["wavs"], row["delays"])
            for index in row["speaker_profile_index"]:
                wavs = row["speaker_profile"][index]
                profiles[f"{source}/audio/profile/{'+'.join(map(utt_id, wavs))}.wav"] = wavs
    facts = run_jobs(pool, root, lsm_mixture, {k: (root / k, *v) for k, v in mixtures.items()})
    facts |= run_jobs(pool, root, lsm_profile, {k: (root / k, v) for k, v in profiles.items()})

    index = [{"cut_id": cut_id(relative), "root_alias": LSM_ID, "relative_path": relative, **fact}
             for relative, fact in facts.items()]
    splits, artifacts = {}, []
    for n, rows in lines.items():
        split = f"test-clean-{n}mix"
        records = []
        for line_no, row in enumerate(rows, 1):
            mix_rel = f"{source}/audio/{row['mixed_wav']}"
            for i, (wav, text) in enumerate(zip(row["wavs"], row["texts"])):
                profile = row["speaker_profile"][row["speaker_profile_index"][i]]
                enr_rel = f"{source}/audio/profile/{'+'.join(map(utt_id, profile))}.wav"
                records.append(ts_record(
                    LSM_ID, LSM_VERSION, split, f"{split}:{Path(row['mixed_wav']).stem}:{utt_id(wav)}", text,
                    (enr_rel, facts[enr_rel]), (mix_rel, facts[mix_rel]),
                    labels={"corpus": "LibriSpeechMix", "n_spk": n, "target_index": i,
                            "target_speaker": row["speakers"][i], "target_gender": row["genders"][i],
                            "target_delay_s": round(row["delays"][i], 3), "enroll_utts": len(profile)},
                    metadata={"mixture_id": row["id"], "list_line": line_no, "wavs": row["wavs"],
                              "delays": row["delays"], "speakers": row["speakers"], "texts": row["texts"],
                              "speaker_profile_index": row["speaker_profile_index"][i],
                              "enrollment_wavs": profile, "enrollment_gap_s": PROFILE_GAP_S},
                ))
        splits[split] = split_entry(split, records, len(rows),
                                    description=(f"LibriSpeechMix test-clean {n}mix：官方列表 {len(rows)} 段混音"
                                                 f"{'（单人，无干扰）' if n == 1 else '（部分重叠，随机延迟）'}，"
                                                 f"每个说话人轮流当目标，共 {len(records)} 条；注册为官方 speaker_profile 的 2 句。"))
        artifacts.append(write_records(root, LSM_ID, LSM_VERSION, split, records))
    artifacts.insert(0, write_index(root, LSM_ID, LSM_VERSION, index))
    artifacts += list_artifacts(root, LSM_ID, LSM_VERSION, ("librispeechmix",))
    entry = catalog_entry(LSM_ID, LSM_VERSION, artifacts, splits, {
        "summary": "LibriSpeechMix 官方 TS 测试",
        "description": (
            "Kanda 等 2020 年发布的 LibriSpeechMix（SOT、SA-ASR 论文的评测集），按官方 list/test-clean-{1,2,3}mix.jsonl "
            "与 utils/mix_wavs.py 从 LibriSpeech test-clean 生成：float64 读取、按 int(delay×16000) 前补零、末尾补零对齐后直接相加，"
            "16 kHz 16 位 WAV。每段混音里每个说话人轮流当目标（与 CONF-TSASR、Maeda 2025 等 TS-ASR 论文一致），"
            "注册音频为该目标的官方 speaker_profile（同一人另 2 句，不与混音里的句子重复），两句之间补 0.5 秒静音拼成一段；"
            "评测按客户端口径截取前 N 秒。参考文本为 LibriSpeech 原文（大写、无标点）。只用于评测，不进训练。"
        ),
        "sources": [LIBRISPEECH_REF],
        "upstream": upstream_info(root, LSM_VERSION, ("librispeechmix",)),
        "license": "列表 MIT；音频 LibriSpeech CC BY 4.0",
        "build_script": "scripts/public_ts_asr/build.py",
        "synthetic": "full",
    })
    write_catalog("librispeechmix.yaml", "LibriSpeechMix test-clean 官方 TS-ASR 评测记录", entry)


# ---- Libri2Mix / Libri3Mix (SpeakerBeam enrollment) ---------------------------------------------------------

def lmx_sources(row, n):
    """create_librimix_from_metadata.py for 16 kHz max: float32 read, gain, resample_poly(16k, 16k), end zero-pad."""
    sources = []
    for i in range(1, n + 1):
        signal, rate = sf.read(LIBRISPEECH / row[f"source_{i}_path"], dtype="float32")
        assert rate == RATE, row[f"source_{i}_path"]
        sources.append(resample_poly(signal * float(row[f"source_{i}_gain"]), RATE, RATE))
    length = max(len(s) for s in sources)
    return [np.pad(s, (0, length - len(s)), mode="constant") for s in sources]


def lmx_mixture(job):
    dest, row, n = job
    sources = lmx_sources(row, n)
    mixture = np.zeros_like(sources[0])
    for signal in sources:
        mixture += signal
    return write_wav(dest, mixture)


def lmx_source(job):
    dest, row, n, k = job
    return write_wav(dest, lmx_sources(row, n)[k - 1])


def transcripts(path):
    """LibriSpeech test-clean transcripts (the local audio copy has no ``*.trans.txt``)."""
    with open(path) as stream:
        return dict(line.rstrip("\n").split(" ", 1) for line in stream)


def build_librimix(pool):
    root = DATA / LMX_ID
    source = Path("source") / LMX_VERSION
    texts = transcripts(root / source / "lists" / "librispeech_test-clean.trans.txt")
    plan = {}
    for n in (2, 3):
        with open(root / source / "lists" / f"libri{n}mix_test-clean.csv") as stream:
            rows = list(csv.DictReader(stream))
        enrollment = {}
        with open(root / source / "lists" / f"libri{n}mix_test_map_mixture2enrollment") as stream:
            for line in stream:
                mix_id, target, enr = line.split()
                enrollment[mix_id, target] = enr
        plan[n] = (rows, enrollment)

    jobs = {}
    for n, (rows, enrollment) in plan.items():
        by_id = {row["mixture_ID"]: row for row in rows}
        for row in rows:
            rel = f"{source}/audio/libri{n}mix/mix_clean/{row['mixture_ID']}.wav"
            jobs[rel] = (lmx_mixture, (DATA / LMX_ID / rel, row, n))
        for enr in set(enrollment.values()):
            slot, enr_mix = enr.split("/")
            rel = f"{source}/audio/libri{n}mix/{slot}/{enr_mix}.wav"
            jobs[rel] = (lmx_source, (DATA / LMX_ID / rel, by_id[enr_mix], n, int(slot[1:])))
    facts = {}
    for fn in (lmx_mixture, lmx_source):
        facts |= run_jobs(pool, root, fn, {k: job for k, (f, job) in jobs.items() if f is fn})

    index = [{"cut_id": cut_id(relative), "root_alias": LMX_ID, "relative_path": relative, **fact}
             for relative, fact in facts.items()]
    splits, artifacts = {}, []
    for n, (rows, enrollment) in plan.items():
        split = f"libri{n}mix-test"
        records, same = [], 0
        for row in rows:
            mix_id = row["mixture_ID"]
            mix_rel = f"{source}/audio/libri{n}mix/mix_clean/{mix_id}.wav"
            utts = mix_id.split("_")
            for i, utt in enumerate(utts):
                slot, enr_mix = enrollment[mix_id, utt].split("/")
                enr_utt = enr_mix.split("_")[int(slot[1:]) - 1]
                same += enr_utt == utt
                enr_rel = f"{source}/audio/libri{n}mix/{slot}/{enr_mix}.wav"
                records.append(ts_record(
                    LMX_ID, LMX_VERSION, split, f"{split}:{mix_id}:{utt}", texts[utt],
                    (enr_rel, facts[enr_rel]), (mix_rel, facts[mix_rel]),
                    labels={"corpus": f"Libri{n}Mix", "n_spk": n, "target_index": i,
                            "target_speaker": utt.split("-")[0], "enroll_same_utterance": enr_utt == utt},
                    metadata={"mixture_id": mix_id,
                              "source_paths": [row[f"source_{k}_path"] for k in range(1, n + 1)],
                              "source_gains": [float(row[f"source_{k}_gain"]) for k in range(1, n + 1)],
                              "enrollment_id": f"{slot}/{enr_mix}", "enrollment_utt": enr_utt},
                ))
        splits[split] = split_entry(split, records, len(rows),
                                    description=(f"Libri{n}Mix test（16 kHz、max、mix_clean）官方 3,000 段，每个说话人轮流当目标，"
                                                 f"共 {len(records)} 条；注册为 SpeakerBeam map_mixture2enrollment 指定的同一人在另一段混音里的源信号"
                                                 + (f"（其中 {same} 条注册句与目标句是同一句，照原列表保留）" if same else "") + "。"),
                                    extra={"enroll_same_utterance": same})
        artifacts.append(write_records(root, LMX_ID, LMX_VERSION, split, records))
    artifacts.insert(0, write_index(root, LMX_ID, LMX_VERSION, index))
    artifacts += list_artifacts(root, LMX_ID, LMX_VERSION, ("librimix", "speakerbeam", "librispeech"))
    entry = catalog_entry(LMX_ID, LMX_VERSION, artifacts, splits, {
        "summary": "LibriMix 官方测试 + SpeakerBeam 注册",
        "description": (
            "LibriMix（Cosentino 等 2020）test 的 2 人、3 人混音各 3,000 段，按官方 metadata 与 create_librimix_from_metadata.py "
            "的 16 kHz、max、mix_clean 配方从 LibriSpeech test-clean 生成（float32 读取、乘增益、末尾补零、相加，16 位 WAV），"
            "全部与本机已有的 LibriMix 官方生成（librimix 源目录 LibriMix_960-e58e26ef/Libri{2,3}Mix/wav16k/max/test/mix_clean）逐样本相同。"
            "每段混音里每个说话人轮流当目标；注册音频按 BUT SpeakerBeam 的 map_mixture2enrollment（TSE 通用列表，TCP、SQ-Whisper 等 TS-ASR 论文沿用）"
            "取同一测试集另一段混音里此人的源信号（同一配方的 16 kHz max 源，增益相同、末尾补零到那段混音的长度）。"
            "参考文本为 LibriSpeech 原文（大写、无标点），取自 OpenSLR 官方 test-clean 包的 *.trans.txt；"
            "本机 LibriSpeech test-clean 的 2,620 个 flac 与该官方包逐字节相同。只用于评测，不进训练。"
        ),
        "sources": [LIBRISPEECH_REF],
        "upstream": upstream_info(root, LMX_VERSION, ("librimix", "speakerbeam", "librispeech")),
        "license": "LibriMix 元数据 MIT；SpeakerBeam 列表为 BUT/NTT Software Evaluation License（仅限内部测试与评估，不得对外分发）；音频 LibriSpeech CC BY 4.0",
        "known_issues": [("SpeakerBeam 的 Libri2Mix test 列表有 71 条注册句与目标句是同一 LibriSpeech 句（来自另一段混音、增益不同），"
                          "照原列表保留并在 labels.enroll_same_utterance 标出。")],
        "build_script": "scripts/public_ts_asr/build.py",
        "synthetic": "full",
    })
    write_catalog("librimix_test.yaml", "Libri2Mix / Libri3Mix test 官方 TS-ASR 评测记录（SpeakerBeam 注册）", entry)


# ---- shared ---------------------------------------------------------------------------------------------------

def cut_id(relative):
    """``source/<version>/audio/a/b.wav`` -> ``a/b``."""
    return Path(*Path(relative).parts[3:]).with_suffix("").as_posix()


def run_jobs(pool, root, fn, jobs):
    keys = sorted(jobs)
    facts = dict(zip(keys, pool.map(fn, [jobs[k] for k in keys], chunksize=16)))
    print(json.dumps({"dataset": root.name, "step": fn.__name__, "files": len(keys)}), flush=True)
    return facts


def ts_record(dataset_id, version, split, record_id, text, enrollment, mixture, labels, metadata):
    def slot(name, rel_fact):
        rel, fact = rel_fact
        return {"name": name, "purpose": name,
                "ref": {"dataset_id": dataset_id, "version": version, "split": split,
                        "cut_id": cut_id(rel), "duration": fact["duration"]}}

    labels = {**labels, "target_present": True, "enroll_seconds": enrollment[1]["duration"],
              "duration_s": mixture[1]["duration"]}
    return {"schema_version": "audio-record/1.0", "id": record_id, "task": "ts_asr", "language": "en",
            "target": text, "audio_slots": [slot("enrollment", enrollment), slot("mixture", mixture)],
            "hotwords": [], "labels": labels, "metadata": metadata}


def split_entry(split, records, mixtures, description, extra=None):
    hours = sum(r["audio_slots"][1]["ref"]["duration"] for r in records) / 3600
    unique = {r["audio_slots"][1]["ref"]["cut_id"]: r["audio_slots"][1]["ref"]["duration"] for r in records}
    return {
        "artifacts": {"records": [f"{split}-records"], "audio_index": ["audio-index"]},
        "group": "test",
        "task": "ts_asr",
        "statistics": {"records": len(records), "duration_hours": round(hours, 4),
                       "duration_basis": "sum of mixture durations over records (each mixture once per target)",
                       "unique_mixture_count": mixtures,
                       "unique_mixture_duration_hours": round(sum(unique.values()) / 3600, 4),
                       **(extra or {})},
        "provenance": {"description": description},
    }


def write_records(root, dataset_id, version, split, records):
    path = root / "versions" / version / "records" / f"{split}.jsonl.gz"
    write_jsonl_gz(path, records)
    return {"name": f"{split}-records", "kind": "audio-records", "root_alias": dataset_id,
            "relative_path": path.relative_to(root).as_posix(), "sha256": sha256_file(path),
            "metadata": {"record_count": len(records)}}


def write_index(root, dataset_id, version, index):
    index.sort(key=lambda row: row["cut_id"])
    path = root / "versions" / version / "audio-index.jsonl.gz"
    write_jsonl_gz(path, index)
    return {"name": "audio-index", "kind": "audio-index", "root_alias": dataset_id,
            "relative_path": path.relative_to(root).as_posix(), "sha256": sha256_file(path),
            "metadata": {"record_count": len(index)}}


def list_artifacts(root, dataset_id, version, upstreams):
    artifacts = []
    for name in upstreams:
        for local in UPSTREAM[name]["files"]:
            path = root / "source" / version / "lists" / local
            artifacts.append({"name": f"upstream-{Path(local).stem}", "kind": "upstream-list", "root_alias": dataset_id,
                              "relative_path": path.relative_to(root).as_posix(), "sha256": sha256_file(path),
                              "expected_bytes": path.stat().st_size})
    return artifacts


def upstream_info(root, version, upstreams):
    info = []
    for name in upstreams:
        spec = UPSTREAM[name]
        info.append({"repository": spec["repository"], "commit": spec["commit"], "license": spec["license"],
                     "files": [{"path": path, "local": f"source/{version}/lists/{local}",
                                "sha256": sha256_file(root / "source" / version / "lists" / local)}
                               for local, path in spec["files"].items()]})
    return info


def catalog_entry(dataset_id, version, artifacts, splits, provenance):
    synthetic = provenance.pop("synthetic")
    return {
        "schema_version": "dataset-catalog/2.0",
        "dataset_id": dataset_id,
        "version": version,
        "languages": ["en"],
        "tasks": ["ts_asr"],
        "aliases": [],
        "artifacts": artifacts,
        "splits": splits,
        "provenance": {"status": "complete", "synthetic": synthetic, "snapshot_date": "2026-12-09",
                       "owner": "mingdong", **provenance},
    }


def write_catalog(name, title, entry):
    path = REPOSITORY / "catalog" / name
    path.write_text(f"# {title}（scripts/public_ts_asr/build.py 生成）。\n"
                    + yaml.safe_dump([entry], allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
    print(json.dumps({"catalog": str(path)}), flush=True)


def write_eval_set(path):
    """The amphion-eval data config (publish with ae eval-sets publish)."""
    lsm = [(f"test-clean-{n}mix", f"LibriSpeechMix {n}mix", f"LibriSpeechMix test-clean {n}mix") for n in (1, 2, 3)]
    lsm_kind = {"test-clean-1mix": "单人无干扰（带注册）", "test-clean-2mix": "2 人部分重叠", "test-clean-3mix": "3 人部分重叠"}
    lmx = [(f"libri{n}mix-test", f"Libri{n}Mix", f"Libri{n}Mix test（16k、max、clean）") for n in (2, 3)]
    evaluation = (
        [{"dataset_id": LSM_ID, "version": LSM_VERSION, "split": split, "task": "ts_asr", "label": f"librispeechmix-{split}",
          "display": display, "description": f"{desc}，官方混音；注册为官方 speaker_profile 的 2 句（客户端取前 N 秒）"}
         for split, display, desc in lsm]
        + [{"dataset_id": LMX_ID, "version": LMX_VERSION, "split": split, "task": "ts_asr", "label": split,
            "display": display, "description": f"{desc}官方 3,000 段；注册按 BUT SpeakerBeam map_mixture2enrollment（客户端取前 N 秒）"}
           for split, display, desc in lmx]
    )
    groups = (
        [{"name": display, "section": "LibriSpeechMix（官方列表）", "labels": [f"librispeechmix-{split}"],
          "description": f"{desc}：{lsm_kind[split]}，每个说话人轮流当目标，按全集累计词错率"} for split, display, desc in lsm]
        + [{"name": display, "section": "LibriMix（SpeakerBeam 注册）", "labels": [split],
            "description": f"{desc}：完全重叠（左对齐），每个说话人轮流当目标，按全集累计词错率"} for split, display, desc in lmx]
    )
    tags = ["en", "target-speaker"]
    for item in evaluation:
        item["tags"] = tags
    config = {"tags": tags, "groups": groups, "sampling_rate": RATE, "enroll_seconds": 5, "evaluation": evaluation}
    header = (
        f"# 公开 TS-ASR 评测（{LSM_ID}@{LSM_VERSION}、{LMX_ID}@{LMX_VERSION}；scripts/public_ts_asr/build.py 生成）。\n"
        "# 发布：ae eval-sets publish <本文件> --namespace asr --name public-ts-asr-en --version <版本>\n"
    )
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(header + yaml.safe_dump(config, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
    print(json.dumps({"eval_set": str(path), "sources": len(evaluation)}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--workers", type=int, default=32)
    parser.add_argument("--eval-set", type=Path, help="also write the amphion-eval data config here")
    args = parser.parse_args()
    with cf.ProcessPoolExecutor(args.workers) as pool:
        build_librispeechmix(pool)
        build_librimix(pool)
    if args.eval_set:
        write_eval_set(args.eval_set)


if __name__ == "__main__":
    main()

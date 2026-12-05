#!/usr/bin/env python3
"""Catalog entries of the Spanish TS scene pools (es-*-20261109 and their -punchw-20261109 versions), written to
CATALOG_YAML; the record indexes are added afterwards with ``audio-data-contract build-record-index --register``.

    python register_pools.py CATALOG_YAML
"""

import gzip
import hashlib
import json
import os
import sys

import yaml

D = "/workspace/data"
V = "datasets/ts_scene_pool/versions"
R = "/workspace/workspace/mingdong/data/amphiondata/es-data-20261108"
NEIGHBORS = "speaker-neighbors-es-accents-20261109"
SOURCES = ["common_voice_es:legacy", "common_voice_es:es-train-v1-20261108"]
POOLS = {
    "es-near-20261109": "多句场景（目标说 2–5 句，1–4 个他人各一条轨道），约 30% 缺席孪生（同一场景换人注册，一半取目标近邻，转写为空）",
    "es-alt-twins-20261109": "alternate/burst/short 轮流与插话场景，约 30% 缺席孪生（一半近邻注册）",
    "es-hard-20261109": "相近声音场景：他人之一是目标 ERes2NetV2 最近邻前 10 名之一，约 55% 目标缺席（转写为空）",
    "es-handover-20261109": "交接场景：目标与另一人各说一句、先后不重叠（一半另一人取目标近邻），约 30% 缺席孪生",
    "es-solo-20261109": "短句单人场景：目标单独说一句 1–3.5 秒的话，没有其他说话人，约 30% 缺席孪生（一半近邻注册）",
}
COMMON = ("Common Voice 西语 train 带口音标注的目标说话人（至少 6 句 1–8 秒，按 11 个口音组抽取：每组占比为说话人数平方根、单组不超过 15%），他人一半同批口音说话人、一半无口音标注的"
          "CV es 说话人（MLS es 没有 ≤8 s 的句子，不进场景）；文本、清洗通过标记取自 common_voice_es@es-train-v1-20261108（未通过的句子不用），"
          f"labels.accent 记注册人口音组；近邻表 {NEIGHBORS}（ERes2NetV2）；剔除 CV es dev/test 说话人。规模、模式同英文 cvaccent-*-20261101。")


def sha(path):
    with open(path, "rb") as stream:
        return hashlib.sha256(stream.read()).hexdigest()


def records(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def hours(rows):
    return round(sum(next(s["ref"]["duration"] for s in r["audio_slots"] if s["purpose"] == "mixture") for r in rows) / 3600, 2)


def art(name, kind, rel, **metadata):
    out = {"name": name, "kind": kind, "root_alias": "aidc_data", "relative_path": rel,
           "expected_bytes": os.path.getsize(f"{D}/{rel}"), "sha256": sha(f"{D}/{rel}")}
    return {**out, "metadata": metadata} if metadata else out


def entry(version, records_rel, audio_rel, rows, n_audio, description, sources, derived_from=None):
    out = {"schema_version": "dataset-catalog/2.0", "dataset_id": "ts_scene_pool", "version": version,
           "languages": ["es"], "tasks": ["ts_asr"], "aliases": []}
    if derived_from:
        out["derived_from"] = derived_from
    out["artifacts"] = [art("es-records", "audio-records", records_rel, record_count=len(rows)),
                        art("es-audio-index", "audio-index", audio_rel, record_count=n_audio)]
    out["splits"] = {"es": {"artifacts": {"records": ["es-records"], "audio_index": ["es-audio-index"]}, "task": "ts_asr",
                            "statistics": {"records": len(rows), "duration_hours": hours(rows),
                                           "duration_basis": "clip duration (segment span, or the whole file)"}}}
    out["provenance"] = {"status": "complete", "synthetic": "none", "snapshot_date": "2026-11-09",
                         "description": description, "sources": sources, "run_dir": R}
    return out


def main():
    entries = []
    for base, what in POOLS.items():
        audio_rel = f"{V}/{base}/audio_index_es.jsonl.gz"
        with gzip.open(f"{D}/{audio_rel}", "rt") as stream:
            n_audio = sum(1 for line in stream if line.strip())
        rows = records(f"{D}/{V}/{base}/records_es.jsonl.gz")
        entries.append(entry(base, f"{V}/{base}/records_es.jsonl.gz", audio_rel, rows, n_audio,
                             f"{base}：{what}。{COMMON} QC 见版本目录 qc.json（通过）。", SOURCES))
        punchw = f"{base}-punchw-20261109"
        stats = json.load(open(f"{D}/{V}/{punchw}/stats.json"))
        rows = records(f"{D}/{V}/{punchw}/records_es.jsonl.gz")
        entries.append(entry(
            punchw, f"{V}/{punchw}/records_es.jsonl.gz", audio_rel, rows, n_audio,
            f"ts_scene_pool@{base} 的带标点 + 热词版本，供 TS + 热词训练：目标文本本身是 CV es 的书面句子（带标点、大小写），不改；hotwords 为目标所说的热词，"
            f"metadata.interferer_hotwords 为他人所说、目标没说的热词（Qwen3.8-27B + amphiondata 热词提示词，整词匹配，写法同所在句）。其余字段、场景与音频同源版本"
            f"（记录引用源版本音频）。{stats['records']} 条，带目标热词 {stats['with target hotwords']}，带他人热词 {stats['with interferer hotwords']}。",
            [f"ts_scene_pool:{base}", "common_voice_es:es-train-v1-20261108"], derived_from=f"ts_scene_pool@{base}"))
    with open(sys.argv[1], "w") as stream:
        stream.write("# 西班牙语 TS 场景池（2026-11-09）：五种场景及其带标点 + 热词（punchw）版本，目标与他人均取 Common Voice es。\n")
        dumper = type("NoAlias", (yaml.SafeDumper,), {"ignore_aliases": lambda self, data: True})
        yaml.dump(entries, stream, Dumper=dumper, allow_unicode=True, sort_keys=False, width=120)
    print(len(entries), "entries")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Catalog entries of the Arabic TS training pools (first batch, 2026-11-29), as ../pt-ts-train-20261117/scripts/register_pools.py:

- catalog/ts_scene_pool_ar.yaml (written whole): the five scene pools ar-*-20261129, their -punchw-20261129 versions and
  the single-speaker records ar-1spk-v1-20261129;
- catalog/ts_interference_pool.yaml: the entry ts_interference_pool@ar-v1-20261129 (replaced or appended).
babble_noise_train@ar-v1-20261129 is appended by its builder (build_babble_noise_room.py --catalog). The scene pools'
record indexes are added afterwards with ``audio-data-contract build-record-index --register`` (record_indexes.sh).
A version with records whose target is an Arabic test sentence (ts_eval_isolation.py) gets the list as the
record-id-list artifact train_exclude_records (catalog/README.md: used as exclude_records, records stay).

    python register_pools.py CATALOG_DIR
"""

import gzip
import hashlib
import json
import os
import sys
from collections import Counter

import yaml

D = "/workspace/data"
V = "datasets/ts_scene_pool/versions"
R = "/workspace/workspace/mingdong/data/amphiondata/ar-ts-train-20261129"
IDS = f"{D}/datasets/ts_scene_pool/source/ar-voice-identities-20261128"
TRAIN = "ar-train-v1-20261128"
SOURCES = [f"emilia2:{TRAIN}", f"common_voice_ar:{TRAIN}"]
POOLS = {
    "ar-near-20261129": "多句场景（目标说 2–5 句，1–4 个他人各一条轨道），约 30% 缺席孪生（同一场景换人注册，一半取目标近邻，转写为空）",
    "ar-alt-twins-20261129": "alternate/burst/short 轮流与插话场景，约 30% 缺席孪生（一半近邻注册）",
    "ar-hard-20261129": "相近声音场景：他人之一是目标 ERes2NetV2 最近邻前 10 名之一，约 55% 目标缺席（转写为空）",
    "ar-handover-20261129": "交接场景：目标与另一人各说一句、先后不重叠（一半另一人取目标近邻），约 30% 缺席孪生",
    "ar-solo-20261129": "短句单人场景：目标单独说一句 1–3.5 秒的话，没有其他说话人，约 30% 缺席孪生（一半近邻注册）",
}
ISOLATION = json.load(open(f"{R}/eval-isolation-scenes.json"))["versions"]
INTERFERENCE_ISOLATION = f"{R}/eval-isolation-interference.json"


def sha(path):
    with open(path, "rb") as stream:
        return hashlib.sha256(stream.read()).hexdigest()


def records(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def count(path):
    with gzip.open(path, "rt") as stream:
        return sum(1 for line in stream if line.strip())


def art(name, kind, rel, **metadata):
    out = {"name": name, "kind": kind, "root_alias": "aidc_data", "relative_path": rel,
           "expected_bytes": os.path.getsize(f"{D}/{rel}"), "sha256": sha(f"{D}/{rel}")}
    return {**out, "metadata": metadata} if metadata else out


def identities():
    report = json.load(open(f"{IDS}/report.json"))
    return (f"说话人分组见 ts_scene_pool/source/ar-voice-identities-20261128（ar_voice_identities.py，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的"
            f"说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），{report['labels']:,} 个标签得到 "
            f"{report['voices']:,} 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与 CV 24.0 ar dev/test 说话人余弦 ≥0.8 的标签剔除"
            f"（{report['dropped: like an eval speaker (cosine >= EVAL_SAME)']} 个，都是 CV train 说话人）。声音按 build_ts_scene_pool.pt_target_speakers 的方式"
            f"对半分（排序两两配对，每对 sha256 较小者为目标），含 CV 说话人的声音先单独对半分：CV {report['common voice targets']} 人作目标，"
            f"{report['common voice others']} 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 {report['emilia2 targets']:,} 个标签在目标侧、"
            f"{report['emilia2 others']:,} 个在另一侧。")


COMMON = ("阿拉伯语版的葡语 / 西语同名场景池（pt-*-20261117、es-*-20261109，同一构建脚本、参数与条数）。目标与他人取 emilia2@ar-train-v1-20261128 与 "
          "common_voice_ar@ar-train-v1-20261128 train（清洗通过的 1–8 秒句子、训练文本 ar-v1），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 "
          "labels.target_source。{ids}他人一半取目标侧、一半取另一侧（同葡语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），"
          "近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。剔除 CV 24.0 / 17.0 ar dev/test 说话人（阿语测试集所用）。")


def exclude(version, entry):
    """train_exclude_records of a version with test-sentence targets, and the note in its description."""
    hits = ISOLATION[f"ts_scene_pool@{version}"]["excluded"]
    note = ("评测隔离（ts_eval_isolation.py，规则同阿语训练版本：open-audio-llm PR #175，目标或其中一句与阿语测试句相同）"
            + (f"命中 {hits} 条，名单为 train_exclude_records（训练时作 exclude_records，记录保留）。" if hits else "没有命中。"))
    entry["provenance"]["description"] += note
    if hits:
        rel = f"{V}/{version}/exclude-records-eval-isolation.txt"
        entry["artifacts"].append(art("train_exclude_records", "record-id-list", rel, record_count=hits,
                                      description=f"目标文本是阿拉伯语测试句的记录 ID（{hits} 条），可作 exclude_records"))
    return entry


def entry(version, records_rel, audio_rel, n_records, n_audio, hours, basis, description, sources, derived_from=None):
    out = {"schema_version": "dataset-catalog/2.0", "dataset_id": "ts_scene_pool", "version": version,
           "languages": ["ar"], "tasks": ["ts_asr"], "aliases": []}
    if derived_from:
        out["derived_from"] = derived_from
    out["artifacts"] = [art("ar-records", "audio-records", records_rel, record_count=n_records),
                        art("ar-audio-index", "audio-index", audio_rel, record_count=n_audio)]
    out["splits"] = {"ar": {"artifacts": {"records": ["ar-records"], "audio_index": ["ar-audio-index"]}, "task": "ts_asr",
                            "statistics": {"records": n_records, "duration_hours": hours, "duration_basis": basis}}}
    out["provenance"] = {"status": "complete", "synthetic": "none", "snapshot_date": "2026-11-29",
                         "description": description, "sources": sources, "run_dir": R}
    return exclude(version, out)


def scene_hours(rows):
    return round(sum(next(s["ref"]["duration"] for s in r["audio_slots"] if s["purpose"] == "mixture") for r in rows) / 3600, 2)


def shares(rows):
    c = Counter(r["labels"].get("target_source") for r in rows)
    return "、".join(f"{k} {v:,}" for k, v in sorted(c.items(), key=lambda kv: -kv[1]))


def scene_entries():
    entries, basis = [], "clip duration (segment span, or the whole file)"
    common = COMMON.format(ids=identities())
    for base, what in POOLS.items():
        audio_rel = f"{V}/{base}/audio_index_ar.jsonl.gz"
        n_audio = count(f"{D}/{audio_rel}")
        rows = records(f"{D}/{V}/{base}/records_ar.jsonl.gz")
        present = sum(1 for r in rows if r["labels"].get("target_present"))
        entries.append(entry(base, f"{V}/{base}/records_ar.jsonl.gz", audio_rel, len(rows), n_audio, scene_hours(rows), basis,
                             f"{base}：{what}。{common}{len(rows):,} 条，目标在场 {present / len(rows):.1%}；目标来源 {shares(rows)}。"
                             "QC 见版本目录 qc.json（通过）。", SOURCES))
        punchw = f"{base}-punchw-20261129"
        stats = json.load(open(f"{D}/{V}/{punchw}/stats.json"))
        rows = records(f"{D}/{V}/{punchw}/records_ar.jsonl.gz")
        entries.append(entry(
            punchw, f"{V}/{punchw}/records_ar.jsonl.gz", audio_rel, len(rows), n_audio, scene_hours(rows), basis,
            f"ts_scene_pool@{base} 的带标点 + 热词版本（同葡语 -punchw-20261117），供 TS + 热词训练：目标文本本身是 ar-v1 训练文本（已带阿拉伯标点），不改；"
            "hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ar @ar-train-v1-20261128 的 "
            "custom.hotwords：Qwen3.8-27B + amphiondata 热词提示词，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。"
            f"{stats['records']:,} 条，带目标热词 {stats['with target hotwords']:,}，带他人热词 {stats['with interferer hotwords']:,}。",
            [f"ts_scene_pool:{base}", *SOURCES], derived_from=f"ts_scene_pool@{base}"))
    one = "ar-1spk-v1-20261129"
    report = json.load(open(f"{D}/{V}/{one}/report.json"))
    by = report["by_source"]
    entries.append(entry(
        one, f"{V}/{one}/records_ar.jsonl.gz", f"{V}/{one}/audio_index_ar.jsonl.gz", report["records"], report["files"],
        report["target_hours"], "duration of the target (mixture slot) files",
        f"阿拉伯语单人 TS-ASR 记录（对应葡语 pt-1spk-v1-20261117，供 online_mix 在线混音）：目标是 emilia2 或 common_voice_ar @ar-train-v1-20261128 train 一句"
        f"（清洗通过、ar-v1 训练文本与热词），注册是同一人的另一句（≥1.5 s，固定种子；Emilia2 的“同一人”是同一说话人标签）。目标侧说话人与阿语场景池相同"
        f"（见 ar-voice-identities-20261128 的对半分），目标来源按 Emilia2 0.7 / CV 0.3 定额：Emilia2 {by.get('emilia2', 0):,} 条、CV {by.get('common_voice_ar', 0):,} 条，"
        f"每条写 labels.target_source；另一侧（含 CV 只作干扰人的说话人）不作目标，目标不会和干扰人是同一人。{report['records']:,} 条、"
        f"{report['speakers']:,} 个目标标签、目标 {report['target_hours']} h，{report['with_hotwords']:,} 条带热词。CV 24.0 / 17.0 ar dev / test 说话人不在 train。"
        "生成脚本 scripts/ts_robust/build_ts_1spk_es.py --language ar --identities。",
        [f"emilia2@{TRAIN}:train", f"common_voice_ar@{TRAIN}:train"]))
    return entries


def interference_entry():
    version = "ar-v1-20261129"
    rel = f"datasets/ts_interference_pool/versions/{version}"
    report = json.load(open(f"{D}/{rel}/report.json"))
    sources = {k: v for k, v in report.items() if isinstance(v, dict) and "count" in v}
    n_records, n_audio = count(f"{D}/{rel}/records_ar.jsonl.gz"), count(f"{D}/{rel}/audio_index_ar.jsonl.gz")
    hours = round(sum(v["hours"] for v in sources.values()), 2)
    total = sum(v["count"] for v in sources.values())
    assert total == n_records, (total, n_records)
    names = {"mgb2:train": "MGB-2 train 段落", "masc:train": "MASC train", "yodas_ar:train": "YODAS ar（v1.1）",
             "emilia2:train": "Emilia2 另一侧标签", "common_voice_ar:train": "Common Voice ar train 非目标说话人"}
    parts = "，".join(f"{names.get(k, k)} {v['count']:,} 条 / {v['hours']} h（{v['groups']:,} 组）" for k, v in sources.items())
    cv = sources.get("common_voice_ar:train", {}).get("count", 0)
    isolation = json.load(open(INTERFERENCE_ISOLATION))["versions"][f"ts_interference_pool@{version}"]
    out = {"schema_version": "dataset-catalog/2.0", "dataset_id": "ts_interference_pool", "version": version,
           "languages": ["ar"], "tasks": ["ts_asr_interference"], "aliases": [],
           "artifacts": [art("ar-records", "audio-records", f"{rel}/records_ar.jsonl.gz", record_count=n_records),
                         art("ar-audio-index", "audio-index", f"{rel}/audio_index_ar.jsonl.gz", record_count=n_audio)],
           "splits": {"ar": {"artifacts": {"records": ["ar-records"], "audio_index": ["ar-audio-index"]}, "task": "ts_asr_interference",
                             "statistics": {"records": n_records, "duration_hours": hours,
                                            "duration_basis": "clip duration (segment span, or the whole file)"}}},
           "provenance": {"status": "complete", "synthetic": "none", "snapshot_date": "2026-11-29",
                          "description": (
                              f"阿拉伯语干扰人素材池（对应葡语 pt-v1-20261117，同一构建脚本与质量门槛）：{parts}。CV 声音约占 {cv / n_records:.0%}，"
                              "所以 CV 的声音并不总是目标（西语 v70 的错误）。阿语 TS 目标（ts_scene_pool ar-*-20261129、ar-1spk-v1-20261129）是 "
                              "ar-voice-identities-20261128 对半分的目标侧：这里的 Emilia2 与 CV 只取另一侧（不含目标侧标签和与评测说话人相像而剔除的标签），"
                              "并逐条声纹核对（ERes2NetV2）：与任一目标声音余弦 ≥0.7、与 CV 24.0 ar dev/test 说话人余弦 ≥0.8 的片段丢掉（没有说话人标签的 MGB-2 / "
                              "MASC / YODAS 同样核对），每条记 target_cosine_max / eval_cosine_max。CV 24.0 / 17.0 ar dev/test 说话人不在 train；与阿语测试句相同的片段已剔除。"
                              f"评测隔离（ts_eval_isolation.py，规则同阿语训练版本）命中 {isolation['excluded']} 条。共 {n_records:,} 条 / {hours} h。"
                              f"生成脚本 scripts/ts_robust/build_interference_pool.py --languages ar --version {version} --voice-check。"),
                          "sources": [f"mgb2@{TRAIN}:train", f"masc@{TRAIN}:train", "yodas_ar@ar-train-v1.1-20261128:train",
                                      f"emilia2@{TRAIN}:train", f"common_voice_ar@{TRAIN}:train"]}}
    if isolation["excluded"]:
        hits = isolation["excluded"]
        out["artifacts"].append(art("train_exclude_records", "record-id-list", f"{rel}/exclude-records-eval-isolation.txt",
                                    record_count=hits, description=f"文本是阿拉伯语测试句的干扰片段 ID（{hits} 条），可作 exclude_records"))
    return out


def dump(path, entries, head):
    with open(path, "w") as stream:
        stream.write(head)
        dumper = type("NoAlias", (yaml.SafeDumper,), {"ignore_aliases": lambda self, data: True})
        yaml.dump(entries, stream, Dumper=dumper, allow_unicode=True, sort_keys=False, width=120)


def main():
    catalog = sys.argv[1]
    scenes = scene_entries()
    dump(f"{catalog}/ts_scene_pool_ar.yaml", scenes,
         "# 阿拉伯语 TS 场景池（2026-11-29）：五种场景及其带标点 + 热词（punchw）版本、单人在线混音记录，目标取 Emilia2（0.7）与 Common Voice ar（0.3）。\n")
    # appended as text so the other languages' entries keep their layout (run on a checkout without the entry)
    path = f"{catalog}/ts_interference_pool.yaml"
    new = interference_entry()
    with open(path) as stream:
        text = stream.read()
    assert all(e["version"] != new["version"] for e in yaml.safe_load(text)), "entry already there"
    dumper = type("NoAlias", (yaml.SafeDumper,), {"ignore_aliases": lambda self, data: True})
    with open(path, "a") as stream:
        stream.write(("" if text.endswith("\n") else "\n")
                     + yaml.dump([new], Dumper=dumper, allow_unicode=True, sort_keys=False, width=120))
    print(len(scenes), "scene entries; interference entry appended")


if __name__ == "__main__":
    main()

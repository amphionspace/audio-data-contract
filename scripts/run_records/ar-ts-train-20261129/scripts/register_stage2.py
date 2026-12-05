#!/usr/bin/env python3
"""Catalog entries of the second batch (as the Portuguese PR #273): ts_nonspeech_pool@ar-babble-20261129 and
asr_babble_speech_pool@ar-v1-20261129, appended as text to catalog/ts_nonspeech_pool.yaml and
catalog/asr_babble_speech_pool.yaml so the other languages' entries keep their layout (run on a checkout without them).
The eval-isolation hits of the babble speech pool (eval-isolation-babble-speech.json) become train_exclude_records.

    python register_stage2.py CATALOG_DIR
"""

import json
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from register_pools import D, R, TRAIN, art, count, records  # noqa: E402

BASIS = "clip duration (segment span, or the whole file)"
BABBLE = "babble_noise_train@ar-v1-20261129"


def hours(rows):
    return round(sum(r["audio_slots"][0]["ref"]["duration"] for r in rows) / 3600, 2)


def base(dataset, version, split, rel, records_file, audio_file, description, sources):
    rows = records(f"{D}/{rel}/{records_file}")
    n_audio = count(f"{D}/{rel}/{audio_file}")
    return {"schema_version": "dataset-catalog/2.0", "dataset_id": dataset, "version": version, "languages": ["ar"],
            "tasks": ["asr"], "aliases": [],
            "artifacts": [art(f"{split}-records", "audio-records", f"{rel}/{records_file}", record_count=len(rows)),
                          art(f"{split}-audio-index", "audio-index", f"{rel}/{audio_file}", record_count=n_audio)],
            "splits": {split: {"artifacts": {"records": [f"{split}-records"], "audio_index": [f"{split}-audio-index"]},
                               "task": "asr", "statistics": {"records": len(rows), "duration_hours": hours(rows),
                                                             "duration_basis": BASIS}}},
            "provenance": {"status": "complete", "synthetic": "none", "snapshot_date": "2026-11-29",
                           "description": description(rows), "sources": sources, "run_dir": R}}


def nonspeech():
    version = "ar-babble-20261129"
    return base("ts_nonspeech_pool", version, "all", f"datasets/ts_nonspeech_pool/versions/{version}", "records_all.jsonl.gz",
                "audio_index_all.jsonl.gz",
                lambda rows: (f"阿拉伯语普通 ASR 的背景人声空输出训练数据（对应葡语 pt-babble-20261117、西语 es-babble-20261110）：取 {BABBLE} 的房间"
                              f"背景人声（16–24 人同时说话，听不出某一个人说的内容）片段，时长 0.3–26 s（对数均匀），共 {len(rows):,} 条 / {hours(rows)} h，"
                              "目标为空，语言 ar。电平在训练时按数据源配置随机。脚本 scripts/ts_robust/build_nonspeech_pool.py --source babble-ar。"),
                [f"{BABBLE}:ar"])


def babble_speech():
    version = "ar-v1-20261129"
    rel = f"datasets/asr_babble_speech_pool/versions/{version}"
    hits = json.load(open(f"{R}/eval-isolation-babble-speech.json"))["versions"][f"asr_babble_speech_pool@{version}"]["excluded"]

    def description(rows):
        other = sum(1 for r in rows if not r["metadata"]["babble"]["clip"].startswith("babble-train-ar-"))
        return (f"阿拉伯语普通 ASR 的语句，前后和下方叠加房间背景人声（对应葡语 pt-v1-20261117、西语 es-v1-20261110，同一渲染参数）：每条的目标是 "
                f"common_voice_ar@{TRAIN} train 的一句话（1–15 s，训练文本 ar-v1），前后各有 0–5 s 背景人声，语句下方的 SNR 为 0–20 dB。"
                f"{(len(rows) - other) / len(rows):.0%} 用阿语背景人声（{BABBLE}），其余 {other:,} 条随机用中文或英文的（v2-20261024）。"
                "已剔除与阿语测试集句子相同的目标（含 asr_babble_bench@ar-v1-20261127 的目标句）。"
                "评测隔离（ts_eval_isolation.py，规则同阿语训练版本：open-audio-llm PR #175）"
                + (f"另命中 {hits} 条，名单为 train_exclude_records（训练时作 exclude_records，记录保留）。" if hits else "没有命中。")
                + f"共 {len(rows):,} 条 / {hours(rows)} h。脚本 scripts/ts_robust/build_babble_speech_pool.py --languages ar。")

    out = base("asr_babble_speech_pool", version, "ar", rel, "records_ar.jsonl.gz", "audio_index_ar.jsonl.gz", description,
               [f"common_voice_ar@{TRAIN}:train", f"{BABBLE}:ar", "babble_noise_train@v2-20261024:zh",
                "babble_noise_train@v2-20261024:en"])
    if hits:
        out["artifacts"].append(art("train_exclude_records", "record-id-list", f"{rel}/exclude-records-eval-isolation.txt",
                                    record_count=hits, description=f"目标文本是阿拉伯语测试句的记录 ID（{hits} 条），可作 exclude_records"))
    return out


def append(path, new):
    with open(path) as stream:
        text = stream.read()
    assert all(e["version"] != new["version"] for e in yaml.safe_load(text)), f"{new['version']} already in {path}"
    dumper = type("NoAlias", (yaml.SafeDumper,), {"ignore_aliases": lambda self, data: True})
    with open(path, "a") as stream:
        stream.write(("" if text.endswith("\n") else "\n")
                     + yaml.dump([new], Dumper=dumper, allow_unicode=True, sort_keys=False, width=120))


def main():
    catalog = sys.argv[1]
    append(f"{catalog}/ts_nonspeech_pool.yaml", nonspeech())
    append(f"{catalog}/asr_babble_speech_pool.yaml", babble_speech())
    print("2 entries appended")


if __name__ == "__main__":
    main()

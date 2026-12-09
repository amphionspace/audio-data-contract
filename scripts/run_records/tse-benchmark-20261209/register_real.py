"""Write the real-recording version of tse_benchmark from the windows select_real.py picked.

Records are derived from the TS-ASR benchmark records: same audio (the audio index points at the source files),
same target text; task tse; no clean target reference (real recordings). Split = {language}-{category}-{kind}.
Record id / cut id carry the source: "{lang}:{dataset}:{source id}". The catalog declaration goes to OUT_DECL.
Usage: python register_real.py SELECTED_JSONL VERSION OUT_DECL_YAML
"""
import gzip
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path("/workspace/data/datasets")
DATASET = "tse_benchmark"
CORPUS_NAME = {"ramc": "MagicData-RAMC 手机通话", "alimeeting": "AliMeeting 会议", "aishell4": "AISHELL-4 会议",
               "icsi": "ICSI 会议（耳麦混音）", "ami": "AMI 会议", "notsofar": "NOTSOFAR-1 会议",
               "chime6": "CHiME-6 家庭聚餐", "dipco": "DiPCo 家庭聚餐"}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(selected, version, out_decl):
    picks = [json.loads(line) for line in open(selected)]
    want = defaultdict(dict)
    for p in picks:
        want[(p["dataset"], p["version"], p["split"])][p["id"]] = p
    index_src = {}
    out = ROOT / DATASET / "versions" / version
    if out.exists():
        raise FileExistsError(out)
    by_split, index_rows = defaultdict(list), {}
    for (ds, ver, split), ids in sorted(want.items()):
        if (ds, ver) not in index_src:
            with gzip.open(ROOT / ds / "versions" / ver / "audio-index.jsonl.gz", "rt") as f:
                index_src[(ds, ver)] = {r["cut_id"]: r for r in map(json.loads, f)}
        with gzip.open(ROOT / ds / "versions" / ver / "records" / f"{split}.jsonl.gz", "rt") as f:
            for line in f:
                r = json.loads(line)
                p = ids.get(r["id"])
                if p is None:
                    continue
                lang = p["set"]
                name = f"{lang}-{p['category']}-{p['kind']}"
                slots = []
                for s in r["audio_slots"]:
                    src = s["ref"]
                    entry = index_src[(src["dataset_id"], src["version"])][src["cut_id"]]
                    cut = f"{lang}:{src['dataset_id']}:{src['cut_id']}"
                    index_rows[cut] = {**entry, "cut_id": cut}
                    slots.append({"name": s["name"], "purpose": s.get("purpose", s["name"]),
                                  "ref": {"dataset_id": DATASET, "version": version, "split": name, "cut_id": cut,
                                          "duration": src["duration"]}})
                labels = {**r.get("labels", {}), "group": p["category"], "scene": p["category"],
                          "corpus": p["corpus"], "source": "real", "max_talkers_observed": p["max_concurrent"]}
                metadata = {**r.get("metadata", {}),
                            "source_record": {"dataset_id": ds, "version": ver, "split": split, "id": r["id"]}}
                by_split[name].append({"schema_version": "audio-record/1.0", "id": f"{lang}:{ds}:{r['id']}",
                                       "task": "tse", "audio_slots": slots, "target": r.get("target", ""),
                                       "language": r.get("language", lang), "labels": labels, "metadata": metadata})
    (out / "records").mkdir(parents=True)
    artifacts, splits = [], {}
    with gzip.open(out / "audio-index.jsonl.gz", "wt") as f:
        for cut in sorted(index_rows):
            f.write(json.dumps(index_rows[cut], ensure_ascii=False) + "\n")
    rel = f"versions/{version}"
    artifacts.append({"name": "audio-index", "kind": "audio-index", "root_alias": DATASET,
                      "relative_path": f"{rel}/audio-index.jsonl.gz", "sha256": sha256_file(out / "audio-index.jsonl.gz"),
                      "metadata": {"record_count": len(index_rows)}})
    for name in sorted(by_split):
        recs = sorted(by_split[name], key=lambda r: r["id"])
        path = out / "records" / f"{name}.jsonl.gz"
        with gzip.open(path, "wt") as f:
            for r in recs:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        artifacts.append({"name": f"{name}-records", "kind": "audio-records", "root_alias": DATASET,
                          "relative_path": f"{rel}/records/{name}.jsonl.gz", "sha256": sha256_file(path),
                          "metadata": {"record_count": len(recs)}})
        seconds = sum(next(s["ref"]["duration"] for s in r["audio_slots"] if s["name"] == "mixture") for r in recs)
        corpora = Counter(r["labels"]["corpus"] for r in recs)
        splits[name] = {"artifacts": {"records": [f"{name}-records"], "audio_index": ["audio-index"]},
                        "task": "tse",
                        "statistics": {"records": len(recs), "duration_hours": round(seconds / 3600, 4),
                                       "duration_basis": "Mixture duration", "corpora": dict(sorted(corpora.items()))},
                        "provenance": {"description": "、".join(f"{CORPUS_NAME[c]} {n}" for c, n in sorted(corpora.items()))}}
        print(name, len(recs), dict(corpora))
    decl = {"schema_version": "dataset-catalog/2.0", "dataset_id": DATASET, "version": version,
            "languages": sorted({r["language"] for v in by_split.values() for r in v}), "tasks": ["tse"],
            "artifacts": artifacts, "splits": splits,
            "provenance": {"status": "complete", "synthetic": "none", "source": "ts_asr_real / ts_asr_nearfar",
                           "description": (
                               "目标说话人提取（TSE）评测集的真实录音部分：从 ts-asr-benchmark@v18-20261208（中文）和 "
                               "ts-asr-benchmark-en@v1-20261031（英文）的真实会议、通话窗口中挑选，沿用原音频（audio-index 指向源文件）"
                               "与目标转写，没有干净目标参考。按场所归类：近讲（RAMC 通话、AliMeeting 耳麦混音、ICSI 耳麦混音）、"
                               "小房间（AliMeeting、AISHELL-4、AMI、NOTSOFAR 远场会议）、中房间（CHiME-6、DiPCo 家庭聚餐）。"
                               "只留注册来自同一视角、不含他人声的原始变体；目标在场的窗口目标语音 ≥2 秒；任意时刻最多 2 人同时说话"
                               "（按标注语句边界）；同一录音里选中的时间段互不重叠。挑选脚本见 "
                               "scripts/run_records/tse-benchmark-20261209。")}}
    Path(out_decl).write_text(yaml.safe_dump([decl], allow_unicode=True, sort_keys=False, width=512), encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:4])

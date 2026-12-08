#!/usr/bin/env python3
"""ts_asr_real filler-v2 / filler-own-v2: the filler windows of filler-v1-20261207 (neg) and filler-own-v1-20261208
(pos) without the windows that a listening review or two automatic checks reject.

A listening review of 54 windows (inputs under ``source/filler-v2-20261208/qc/``) found far-field windows where the
annotated filler cannot be heard (the speaker's headset has it, the far-field mixture does not), and windows with
unannotated speech. Each window gets one mark, the human answer first, else the automatic one:

* silent: the mixture's Silero VAD peak is below ``SILENT_VAD`` and its RMS below ``SILENT_DBFS`` (human silent 9/9;
  1 of 45 other reviewed windows also hit);
* extra: Qwen3-ASR-1.7B (forced zh or auto language, temperature 0) writes a CJK character that is not a filler
  (human extra 3/6, no hit on the 45 other reviewed windows; faint background speech is missed);
* unsure: the reviewer could not tell (kept as a drop: neither split's reference can be trusted).

neg and pos share their windows (same mixture cut), so a marked window leaves both. Records keep their v1 IDs and
audio (the index points at v1's files), so results on v1 carry over record by record; ``quarantine.jsonl`` lists each
dropped window with its mark and evidence.

    python scripts/ts_real/filler_screen.py --roots /workspace/data/registry/roots.json
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
from collections import Counter
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("meeting_quarantine", HERE / "meeting_quarantine.py")
quarantine = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(quarantine)
DATASET_ID, REPO = quarantine.DATASET_ID, quarantine.REPO
QC_VERSION = "filler-v2-20261208"
PAIRS = (("filler-v1-20261207", "filler-v2-20261208"), ("filler-own-v1-20261208", "filler-own-v2-20261208"))
SILENT_VAD = 0.1
SILENT_DBFS = -53.5
FILLERS = set("嗯啊呃哎诶欸哦噢喔唉哼呀哈额嘿喂嗨")
REVIEWS = ("review-r1-answers.json", "review-r2-answers.json")


def human_mark(answer):
    choice, note = answer.get("choice") or "", answer.get("note", "")
    if choice == "只有这个语气词":
        return "ok"
    if choice == "听不到语气词" or "没有人" in note:
        return "silent"
    if choice == "还有别的说话" or (not choice and note):
        return "extra"
    return "unsure"


def auto_mark(asr, vad_max):
    if vad_max < SILENT_VAD and asr["rms_dbfs"] < SILENT_DBFS:
        return "silent"
    words = max(sum(c not in FILLERS for c in re.sub(r"[^一-鿿]", "", text)) for text in asr["asr"].values())
    return "extra" if words else "ok"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--no-register", action="store_true")
    args = parser.parse_args()
    data_root = Path(json.loads(args.roots.read_text())[DATASET_ID])
    for _, version in PAIRS:
        if (data_root / "versions" / version).exists():
            raise FileExistsError(f"refusing to replace registered version {version}")
    qc = data_root / "source" / QC_VERSION / "qc"
    asr = {r["neg_id"]: r for r in quarantine.read_jsonl(qc / "asr.jsonl")}
    vad = {r["neg_id"]: r["vad_max"] for r in quarantine.read_jsonl(qc / "vad.jsonl")}
    human = {}
    for name in REVIEWS:
        for key, answer in json.loads((qc / name).read_text())["answers"].items():
            human[key] = human_mark(answer)
    marks = {}
    for key, a in asr.items():
        auto = auto_mark(a, vad[key])
        mark = human.get(key, auto)
        marks[a["mix"]] = {"window": key.split(":", 1)[1], "corpus": a["corpus"], "mixture": a["mix"], "mark": mark,
                           "source": "human" if key in human else "auto", "human": human.get(key), "auto": auto,
                           "vad_max": vad[key], "rms_dbfs": a["rms_dbfs"], "filler": a["filler"], "asr": a["asr"]}
    drop = {cut for cut, m in marks.items() if m["mark"] != "ok"}
    out = data_root / "source" / QC_VERSION
    with open(out / "quarantine.jsonl", "w", encoding="utf-8") as stream:
        stream.writelines(json.dumps(m, ensure_ascii=False) + "\n" for m in marks.values() if m["mixture"] in drop)
    reviewed = [m for m in marks.values() if m["human"] is not None]
    report = {"windows": len(marks), "dropped_windows": len(drop),
              "by_mark": dict(Counter((m["corpus"], m["mark"]) for m in marks.values() if m["mixture"] in drop)),
              "by_source": dict(Counter(m["source"] for m in marks.values() if m["mixture"] in drop)),
              "human_vs_auto": dict(Counter(f"{m['human']}->{m['auto']}" for m in reviewed)),
              "rule": {"silent_vad": SILENT_VAD, "silent_dbfs": SILENT_DBFS, "fillers": "".join(sorted(FILLERS))},
              "versions": {}}
    report["by_mark"] = {f"{c}:{k}": v for (c, k), v in sorted(report["by_mark"].items())}
    declarations = []
    for source, version in PAIRS:
        spec = next(s for s in yaml.safe_load((REPO / "catalog" / f"{DATASET_ID}.yaml").read_text())
                    if s["version"] == source)
        splits = tuple(sorted(spec["splits"]))
        records = {split: quarantine.read_jsonl(data_root / "versions" / source / "records" / f"{split}.jsonl.gz")
                   for split in splits}
        quarantine.SPLITS = splits
        artifacts, split_decl, dropped = quarantine.derive(
            data_root, source, version, records, drop, "；去掉了听不到语气词、有标注外说话或听不出的窗口")
        report["versions"][version] = {"dropped": dict(dropped),
                                       "records": {s: split_decl[s]["statistics"]["records"] for s in splits}}
        declarations.append((source, {
            "schema_version": "dataset-catalog/2.0", "dataset_id": DATASET_ID, "version": version, "languages": ["zh"],
            "tasks": ["ts_asr"], "artifacts": artifacts, "splits": split_decl, "provenance": {
                "summary": spec["provenance"]["summary"], "status": "complete", "synthetic": "none",
                "description": (
                    f"{DATASET_ID}@{source} 去掉 {len(drop)} 个有问题的窗口（filler-v2 与 filler-own-v2 共用窗口，两边同时去掉），"
                    f"其余记录、ID 与音频不变（音频索引指向 {source} 的文件）。人工听审 54 个窗口后定的规则：听不到语气词"
                    f"（远场混合音频 Silero VAD 峰值 < {SILENT_VAD} 且 RMS < {SILENT_DBFS} dBFS；说话人耳麦里有，远场录不到）、"
                    "有标注外的说话（Qwen3-ASR-1.7B 转写里有语气词以外的汉字；很小声的背景说话抓不到）、听审听不出；"
                    "听过的窗口以人工判断为准。输入在 source/filler-v2-20261208/qc/，去掉的窗口与证据见 "
                    "source/filler-v2-20261208/quarantine.jsonl，统计见 report.json。只用于评测，不进训练。"
                    "生成脚本 scripts/ts_real/filler_screen.py。"),
                "sources": [f"{DATASET_ID}@{source}"]}}))
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=1), flush=True)
    if args.no_register:
        return
    for source, declaration in declarations:
        quarantine.register(source, declaration["version"], declaration)
        print("registered", declaration["version"], flush=True)


if __name__ == "__main__":
    main()

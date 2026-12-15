#!/usr/bin/env python3
"""Plain ASR of everyone in real conversations: does a model drop the people who speak after the first one?
(交付线任务 42，请求 4)

scene-asr (``police_scene_bench``) found the TS-trained models dropping later speakers in plain ASR, mostly where the
first speaker talks alone for >= 10 s before anyone else (``scene_opening_report.py``), but its dialogues are spliced
single sentences. This version asks the same question on recorded conversations, with no enrollment:

* ``allspk-clear`` / ``allspk-unclear``: the 317 positive windows of ``ts_asr_real@ownerprobe-v1-20261212``, their
  mixtures as they are (the audio index points at v1's files), split by whether a window holds an utterance v1 marks
  ``excluded`` (unintelligible: its words are missing from the transcript, so a full transcription scores insertions
  there). Record ``allspk:NNNN`` is v1's ``owner-pos:NNNN``.
* ``longopen``: one more window per recording of v1's sources (not overlapping a v1 window), cut the way v1 cuts them
  (whole utterances, ``op.WINDOW`` s, 2-3 speakers), chosen among those where one person talks alone for at least
  ``LONG_OPENING`` s before anyone else starts and the later speakers say at least ``LATER_MIN_CHARS`` characters; no
  unintelligible utterance, no recording-header text. v1 has only 24 windows that open that way.

The answer is every utterance's text in start order (``op.join``). ``metadata.segments`` (the field
``scene_asr_drops.py`` and ``scene_opening_report.py`` read) lists every utterance with speaker, start, duration and
text, plus ``speaker_order`` (1 for whoever speaks first in the window), ``later_speaker`` (order >= 2),
``overlap_s`` (seconds overlapping another speaker's utterance) and ``excluded``. Labels give the opening (seconds
before the second speaker starts, and its ``scene_opening_report.py`` bin), counts of later speakers' utterances and
characters, and the overlap.

    owner_probe_allspk.py --roots ROOTS --extract-dir V1_EXTRACT
"""

from __future__ import annotations

import argparse
import gzip
import importlib.util
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

import yaml

from audio_data_contract import AudioRecord, load_catalog
from audio_data_contract.catalog import validate_catalog
from audio_data_contract.types import DatasetSpec

HERE = Path(__file__).resolve().parent


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


op = _load("ts_real_owner_probe", "owner_probe.py")
real, synth, ms = op.real, op.synth, op.ms
REPO = HERE.parents[1]
SR = op.SR
DATASET_ID = op.DATASET_ID
VERSION = "ownerprobe-allspk-v1-20261213"
SOURCE = op.VERSION
SEED = 20261213
LONG_OPENING = 10.0
LATER_MIN_CHARS = 10
OPENING_BINS = ((0, 3), (3, 6), (6, 10), (10, None))  # scene_opening_report.py
LONGOPEN_SOURCES = [name for name in op.SOURCES if name != "mstream"]  # the sources v1's windows come from
UNITS = re.compile(r"[一-鿿]|[A-Za-z]+")  # scene_asr_drops.py's characters: CJK characters and Latin words


def read_jsonl(path):
    with gzip.open(path, "rt") as stream:
        return [json.loads(line) for line in stream]


def opening_bin(seconds):
    for lo, hi in OPENING_BINS:
        if hi is None or seconds < hi:
            return f"{lo}-{hi}s" if hi is not None else f">={lo}s"
    raise ValueError(seconds)


def overlap(a, b, spans):
    return sum(max(0.0, min(b, e) - max(a, s)) for s, e in spans)


def segments(utts):
    """``metadata.segments`` from ``window_utts``-style rows, in start order."""
    utts = sorted(utts, key=lambda u: (u["start"], u["start"] + u["duration"]))
    order = {}
    for u in utts:
        order.setdefault(u["speaker"], len(order) + 1)
    others = {spk: op.union([(v["start"], v["start"] + v["duration"]) for v in utts if v["speaker"] != spk]) for spk in order}
    out = []
    for u in utts:
        s, e = u["start"], u["start"] + u["duration"]
        out.append({"speaker": u["speaker"], "start": u["start"], "duration": u["duration"], "text": u["text"],
                    "speaker_order": order[u["speaker"]], "later_speaker": order[u["speaker"]] > 1,
                    "overlap_s": round(overlap(s, e, others[u["speaker"]]), 3),
                    **({"excluded": u["excluded"]} if u.get("excluded") else {})})
    return out


def window_labels(segs, duration):
    """Opening, later speakers and overlap of one window."""
    first = segs[0]
    second = next(x for x in segs if x["speaker_order"] == 2)
    opening = round(second["start"] - first["start"], 3)
    later = [x for x in segs if x["later_speaker"]]
    spans = defaultdict(list)
    for x in segs:
        spans[x["speaker"]].append((x["start"], x["start"] + x["duration"]))
    both = []  # time two or more people speak at once
    speakers = sorted(spans)
    for k, a in enumerate(speakers):
        for b in speakers[k + 1:]:
            for s, e in op.union(spans[a]):
                for c, d in op.union(spans[b]):
                    if min(e, d) > max(s, c):
                        both.append((max(s, c), min(e, d)))
    overlap_s = round(sum(e - s for s, e in op.union(both)), 3)
    return {"duration_s": round(duration, 3), "speakers_in_window": len(spans), "first_speaker": first["speaker"],
            "opening_s": opening, "opening_bin": opening_bin(opening),
            "utts": len(segs), "chars": sum(len(UNITS.findall(x["text"])) for x in segs),
            "later_utts": len(later), "later_chars": sum(len(UNITS.findall(x["text"])) for x in later),
            "later_seconds": round(sum(x["duration"] for x in later), 3),
            "overlap_utts": sum(x["overlap_s"] > 0 for x in segs), "overlap_s": overlap_s, "has_overlap": overlap_s > 0,
            "unclear_utts": sum(bool(x.get("excluded")) for x in segs)}


def record(rid, split, cut_id, duration, utts, labels, extra_meta):
    segs = segments(utts)
    rec = {"schema_version": "audio-record/1.0", "id": rid, "task": "asr", "language": "zh",
           "target": op.join([x["text"] for x in segs]), "hotwords": [],
           "audio_slots": [{"name": "primary", "purpose": "primary",
                            "ref": {"cut_id": cut_id, "dataset_id": DATASET_ID, "duration": duration, "split": split,
                                    "version": VERSION}}],
           "labels": {**labels, **window_labels(segs, duration), "annotation": "human", "reference_kind": "human"},
           "metadata": {"segments": segs, "split": split, **extra_meta}}
    return AudioRecord.from_dict(rec).to_dict()


def from_v1(data_root):
    """Records and audio index rows of the v1 windows."""
    v1 = data_root / "versions" / SOURCE
    index = {r["cut_id"]: r for r in read_jsonl(v1 / "audio-index.jsonl.gz")}
    rows, index_rows = [], {}
    for r in read_jsonl(v1 / "records" / "owner-pos.jsonl.gz"):
        n = r["id"].split(":")[1]
        mix = next(s["ref"] for s in r["audio_slots"] if s["name"] == "mixture")
        utts = r["metadata"]["window_utts"]
        split = "allspk-unclear" if any(u.get("excluded") for u in utts) else "allspk-clear"
        L = r["labels"]
        labels = {"corpus": L["corpus"], "recording": L["recording"], "window_id": L["window_id"],
                  "window_start_s": L["window_start_s"], "train_split_speaker": L["train_split_speaker"],
                  "window_source": "ownerprobe-v1", "v1_id": r["id"],
                  "v1_target_speaker": r["metadata"]["target_speaker"]}
        rows.append((split, record(f"allspk:{n}", split, mix["cut_id"], mix["duration"], utts, labels, {})))
        index_rows[mix["cut_id"]] = index[mix["cut_id"]]
    return rows, index_rows


def longopen_candidates(entry, taken):
    """Closed windows of one recording that open with one speaker alone for ``LONG_OPENING`` s."""
    out = []
    excluded = entry.get("excluded", {})
    for lo, hi, utts in op.closed_windows(entry):
        if not 2 <= len({u[2] for u in utts}) <= 3 or any(lo < b and a < hi for a, b in taken):
            continue
        s1 = utts[0][2]
        if next(u for u in utts if u[2] != s1)[0] - lo < LONG_OPENING:
            continue
        if any((u[0], u[1], u[2]) in excluded for u in utts) or any(op.HEADER.search(u[3]) for u in utts):
            continue
        if sum(len(UNITS.findall(u[3])) for u in utts if u[2] != s1) < LATER_MIN_CHARS:
            continue
        out.append((lo, hi, utts))
    return out


def longopen(args, data_root, partial, report):
    """Records and audio index rows of the long-opening windows."""
    catalog = load_catalog(args.catalog)
    roots = json.loads(args.roots.read_text())
    taken = defaultdict(list)
    for r in read_jsonl(data_root / "versions" / SOURCE / "records" / "owner-pos.jsonl.gz"):
        L = r["labels"]
        taken[(L["corpus"], L["recording"])].append((L["window_start_s"], L["window_start_s"] + L["duration_s"]))
    rows, index_rows = [], {}
    load_report = {"train_split_speaker": [], "mdt_alignment": {}, "mdt_dropped": [], "recordings": {}}
    for name in LONGOPEN_SOURCES:
        recs = op.load_source(name, catalog, roots, args.extract_dir, load_report)
        got = Counter()
        for rid, entry in sorted(recs.items()):
            items = longopen_candidates(entry, taken[(name, rid)])
            got["recordings"] += 1
            got["with_candidates"] += bool(items)
            if not items:
                continue
            lo, hi, utts = random.Random(f"{SEED}:{name}:{rid}").choice(items)
            mix = real.cut(recs, rid, lo, hi)
            if abs(len(mix) / SR - (hi - lo)) > 0.05:
                raise ValueError(f"{name}/{rid}: the audio is shorter than its annotation")
            n = len(rows)
            cut_id = f"longopen-{name}-{n:04d}-mix"
            e = ms._write(partial, f"longopen-{name}", cut_id, mix)
            index_rows[cut_id] = {**e, "root_alias": DATASET_ID, "sample_rate": SR, "channels": 1,
                                  "relative_path": f"source/{VERSION}/{e['relative_path']}"}
            labels = {"corpus": name, "recording": rid, "window_id": f"longopen-{name}-{n:04d}", "window_start_s": round(lo, 3),
                      "train_split_speaker": bool(entry.get("train_split_speaker")), "window_source": "longopen"}
            wutts = op.window_utts(name, lo, utts, entry.get("excluded", {}))
            rows.append(("longopen", record(f"longopen:{n:04d}", "longopen", cut_id, e["duration"], wutts, labels, {})))
        report["longopen_recordings"][name] = dict(got)
        print(name, dict(got), flush=True)
    return rows, index_rows


def register(rows, index_rows, data_root, args):
    def rel(*parts):
        return "/".join(("versions", VERSION, *parts))

    artifacts, splits = [], {}
    path = rel("audio-index.jsonl.gz")
    synth.write_jsonl_gz(data_root / path, sorted(index_rows.values(), key=lambda e: e["cut_id"]))
    artifacts.append({"name": "audio-index", "kind": "audio-index", "root_alias": DATASET_ID, "relative_path": path,
                      "sha256": synth.sha256_file(data_root / path), "metadata": {"record_count": len(index_rows)}})
    for name in ("allspk-clear", "allspk-unclear", "longopen"):
        records = [r for s, r in rows if s == name]
        if not records:
            continue
        path = rel("records", f"{name}.jsonl.gz")
        synth.write_jsonl_gz(data_root / path, records)
        artifacts.append({"name": f"{name}-records", "kind": "audio-records", "root_alias": DATASET_ID, "relative_path": path,
                          "sha256": synth.sha256_file(data_root / path), "metadata": {"record_count": len(records)}})
        seconds = sum(r["audio_slots"][0]["ref"]["duration"] for r in records)
        splits[name] = {
            "artifacts": {"records": [f"{name}-records"], "audio_index": ["audio-index"]}, "task": "asr",
            "statistics": {"records": len(records), "duration_hours": round(seconds / 3600, 4), "duration_basis": "Window duration",
                           "recordings": len({(r["labels"]["corpus"], r["labels"]["recording"]) for r in records}),
                           "by_corpus": dict(sorted(Counter(r["labels"]["corpus"] for r in records).items())),
                           "by_opening": dict(sorted(Counter(r["labels"]["opening_bin"] for r in records).items()))},
            "provenance": {"description": SPLITS[name]}}
    catalog_path = REPO / "catalog" / f"{DATASET_ID}.yaml"
    entries = list(yaml.safe_load(catalog_path.read_text()))
    at = next((k for k, e in enumerate(entries) if e["version"] == VERSION), None)
    sources = [f"{DATASET_ID}@{SOURCE}:owner-pos", *(ref for name in LONGOPEN_SOURCES for ref in op.source_refs(name))]
    entry = {"schema_version": "dataset-catalog/2.0", "dataset_id": DATASET_ID, "version": VERSION, "languages": ["zh"],
             "tasks": ["asr"], "artifacts": artifacts, "splits": splits,
             "provenance": {"summary": "普通识别评测：真实对话全转，查后开口的人是否被丢", "status": "complete",
                            "synthetic": "partial", "description": DESCRIPTION, "sources": sources}}
    if at is None:
        entries.append(entry)
    else:
        entries[at] = entry
    validate_catalog([*(s for s in load_catalog(REPO / "catalog") if not (s.dataset_id == DATASET_ID and s.version == VERSION)),
                      DatasetSpec.from_dict(entry)])
    if not args.no_register:
        catalog_path.write_text(yaml.safe_dump(entries, allow_unicode=True, sort_keys=False, width=512), encoding="utf-8")
        print("registered", VERSION, Counter(s for s, _ in rows), flush=True)


SPLITS = {
    "allspk-clear": "ownerprobe-v1 owner-pos 里没有不清楚句子的窗口，混音不变，答案为所有人的话；记录 allspk:NNNN 对应 v1 的 owner-pos:NNNN",
    "allspk-unclear": "ownerprobe-v1 owner-pos 里含不清楚句子（v1 标 excluded，转写缺字）的窗口，全转时这些位置会多出插入错误，可整体排除；记录 id 规则同上",
    "longopen": "同来源每段录音补一个窗口：第一个人先单独说 ≥10 s 后才有别人开口，不与 v1 窗口重叠，无不清楚句子",
}
DESCRIPTION = (
    "交付线任务 42 请求 4：真实对话上的“全转”普通识别评测（task asr，无注册音），用来查普通识别会不会丢掉后开口的人。答案为窗口内所有人的话按开始时间"
    "拼接（人工标注）。allspk-clear / allspk-unclear：ownerprobe-v1-20261212 的 317 个正样本窗口，混音与 v1 相同（音频索引指向 v1 的文件），按窗口里"
    "有没有 v1 标 excluded 的不清楚句子分开。longopen：同来源（RAMC dev/test、MagicHub 四个对话集、AliMeeting Test/Eval 和 AISHELL-4 test 远场通道 0）"
    "每段录音补一个按 v1 方法切的完整窗口（40–70 s，2–3 人），要求第一个人先单独说 ≥10 s 后才有别人开口、后开口的人至少 10 个字，不与 v1 窗口重叠。"
    "metadata.segments 每句写说话人、起止、文本、speaker_order（窗口里第几个开口）、later_speaker、overlap_s 和 excluded；labels 写 opening_s"
    "（第二个人开口前的秒数）和 opening_bin（scene_opening_report.py 的分档）、later_utts / later_chars、overlap_s / has_overlap。"
)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, default=Path("/workspace/data/registry/catalog"))
    parser.add_argument("--extract-dir", type=Path, required=True, help="where v1 unpacked the MagicHub archives")
    parser.add_argument("--no-register", action="store_true")
    args = parser.parse_args()
    data_root = Path(json.loads(args.roots.read_text())[DATASET_ID])
    final = data_root / "source" / VERSION
    if final.exists() or (data_root / "versions" / VERSION / "records").exists():
        raise FileExistsError(f"refusing to replace {VERSION}")
    partial = data_root / "source" / (VERSION + ".partial")
    if partial.exists():
        import shutil

        shutil.rmtree(partial)
    partial.mkdir(parents=True)
    report = {"longopen_recordings": {}}
    rows, index_rows = from_v1(data_root)
    more, more_index = longopen(args, data_root, partial, report)
    rows += more
    index_rows.update(more_index)
    for split in sorted({s for s, _ in rows}):
        recs = [r for s, r in rows if s == split]
        report.setdefault("splits", {})[split] = {
            "records": len(recs), "by_opening": dict(sorted(Counter(r["labels"]["opening_bin"] for r in recs).items())),
            "later_utts": sum(r["labels"]["later_utts"] for r in recs), "unclear_utts": sum(r["labels"]["unclear_utts"] for r in recs),
            "windows_with_overlap": sum(r["labels"]["has_overlap"] for r in recs),
            "overlap_s": round(sum(r["labels"]["overlap_s"] for r in recs), 1),
            "hours": round(sum(r["labels"]["duration_s"] for r in recs) / 3600, 3)}
    (partial / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=1), flush=True)
    partial.rename(final)
    register(rows, index_rows, data_root, args)


if __name__ == "__main__":
    main()

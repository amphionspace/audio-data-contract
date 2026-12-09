#!/usr/bin/env python3
"""Build and register hotword_bench gsb-vd-v1-20261209 from GigaSpeechBench Vertical-Domain (CPU only).

GigaSpeechBench Vertical-Domain has 12 domains x Chinese / English. Each WebDataset shard holds whole
recordings (``<aid>.wav``) and their segments (``<aid>.json``: ``sid``, ``begin_time``, ``end_time``,
``text``, ``speaker``, ``entities``). The upstream ``entities`` of a segment are its hotwords; a word that
does not occur in the segment text (``common.occurrences``) is dropped and kept in
``metadata.upstream_entities_not_in_text``.

Splits (``recipe-gsb-vd-v1.yaml``):

- ``gsb_vd_zh`` / ``gsb_vd_en``: segments with at least one hotword, the first ``short.records`` per
  language by sha256(sid); ``labels.domain`` is the domain code (AGR, MED, ...);
- ``gsb_vd_zh_long`` / ``gsb_vd_en_long``: windows of adjacent segments of one recording, in time order,
  at most ``long.max_seconds`` long and cut at a gap over ``long.max_gap`` s; a window needs
  ``long.min_segments`` segments and ``long.min_hotwords`` distinct hotwords, the first ``long.records``
  per language by sha256(window id). Hotwords are the window's entities, deduplicated; the target joins the
  segment texts (Chinese directly, English with a space). It measures recalling several hotwords in one
  long utterance.

Lists, as the pool50 condition of v2-v3 (``pool.py``): the pool of a language is every entity of its
Vertical-Domain part, one spelling per normalized form. The reference text is the query; Chinese scores
with ``pool.score_all`` (open-audio-llm ``_retrieve_zh``), English with the score of open-audio-llm
``_retrieve_en`` (substring 3.0 + content-word overlap 2.0 + best substring similarity 1.5 + LCS ratio 0.5
- short-word penalty). Entries that pass the retriever's own cut (Chinese: score > 1.0; English: its per-word
verification) come first by score (``retrieved``), the rest fill up in sha256 order (``random``); the
retrievers' top-k is not applied. An entry the normalized reference contains is never a distractor.

- ``gold``: the gold words;
- ``pool50``: gold + the best distractors, ``list_size`` in all;
- ``pool50_no_gold``: the best ``list_size`` distractors.

Audio is cut from the recordings (16 kHz mono PCM16) into ``<source>/audio/<split>/``.

    python scripts/hotword_bench/build_gsb_vd.py --workers 48
    python scripts/hotword_bench/build_gsb_vd.py --smoke 50 --out <scratch dir>
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
import tarfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml
from rapidfuzz import fuzz, process
from rapidfuzz.distance import LCSseq

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import ROOT_ALIAS, SR, cjk_join, index_row
from build_es import register
from common import (
    DATA_ROOT,
    DATASETS,
    contains,
    normalize,
    occurrences,
    order_key,
    sha256_file,
    write_jsonl,
)
from pool import _normalize, entry_features, sample, score_all

from audio_data_contract import AudioRecord

HERE = Path(__file__).resolve().parent


def sha_order(key: str) -> str:
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def safe_id(key: str) -> str:
    return key.replace("#", "_")


def word_key(word: str) -> str:
    """One entry per spoken form: normalized, spaces dropped ("YouTube" / "You Tube", "AI" / "A I")."""
    return normalize(word).replace(" ", "")


def unique(words):
    """First spelling of each ``word_key``, in order."""
    seen, out = set(), []
    for word in words:
        if word_key(word) not in seen:
            seen.add(word_key(word))
            out.append(word)
    return out


# ----------------------------------------------------------------- source ---

def scan_shard(path):
    """Recordings of one shard: aid, wav member offset / size, segments."""
    wavs, out = {}, []
    with tarfile.open(path) as tar:
        for member in tar:
            if member.name.endswith(".wav"):
                wavs[member.name[:-4]] = (member.offset_data, member.size)
            elif member.name.endswith(".json"):
                row = json.load(tar.extractfile(member))
                out.append(row)
    for row in out:
        row["shard"] = str(path)
        row["wav"] = wavs[row["aid"]]
    return out


def scan(recipe, workers):
    root = DATASETS / recipe["source"]
    shards = sorted(root.glob("*/test/*.tar"))
    with ProcessPoolExecutor(workers) as pool:
        recordings = [r for rows in pool.map(scan_shard, shards) for r in rows]
    for row in recordings:
        domain, suffix = row["language"].rsplit("-", 1)
        row["domain"], row["lang"] = domain, recipe["languages"][suffix]
        for seg in row["segments"]:
            seg["begin"], seg["end"] = float(seg["begin_time"]), float(seg["end_time"])
            seg["entities"] = [" ".join(w.split()) for w in seg.get("entities") or [] if w.strip()]
        row["segments"].sort(key=lambda s: (s["begin"], s["end"]))
    print(f"shards {len(shards)}, recordings {len(recordings)}", file=sys.stderr)
    return recordings


def hotword_pool(recordings, language):
    """Every entity of the language, one spelling (the most frequent) per ``word_key``."""
    spellings = defaultdict(Counter)
    for rec in recordings:
        if rec["lang"] == language:
            for seg in rec["segments"]:
                for word in seg["entities"]:
                    if word_key(word):
                        spellings[word_key(word)][word] += 1
    return sorted(min(c, key=lambda w: (-c[w], w)) for c in spellings.values())


# ------------------------------------------------------------------ items ---

def audio_of(rec, start, end):
    return {"path": rec["shard"], "member": rec["aid"] + ".wav", "offset": rec["wav"][0], "size": rec["wav"][1],
            "start": round(start, 3), "duration": round(end - start, 3)}


def short_items(recipe, recordings, language, stats):
    spec, split = recipe["short"], recipe["short"]["splits"][language]
    positives = []
    for rec in recordings:
        if rec["lang"] != language:
            continue
        for seg in rec["segments"]:
            if not seg["entities"]:
                continue
            stats[f"{split}: segments with entities"] += 1
            gold = unique(occurrences(seg["text"], seg["entities"], language))
            if not gold:
                stats[f"{split}: no entity in text"] += 1
                continue
            item = {"split": split, "id": safe_id(seg["sid"]), "upstream_id": seg["sid"], "language": language,
                    "text": seg["text"], "gold": gold, "labels": {"source": split, "domain": rec["domain"]},
                    "audio": audio_of(rec, seg["begin"], seg["end"]), "speaker": seg.get("speaker"),
                    "order": sha_order(seg["sid"]), "quarantine": None}
            missing = [w for w in seg["entities"] if not contains(seg["text"], w, language)]
            if missing:
                item["upstream_entities_not_in_text"] = missing
            duration = seg["end"] - seg["begin"]
            if duration < spec["min_seconds"] or duration > spec["max_seconds"]:
                item["quarantine"] = f"duration {duration:.3f} s outside [{spec['min_seconds']}, {spec['max_seconds']}] s"
            positives.append(item)
    return take(positives, spec["records"], split, stats)


def windows(rec, spec):
    """Greedy windows over the time-ordered segments of one recording."""
    current = []
    for seg in rec["segments"]:
        if current and (seg["begin"] - max(s["end"] for s in current) > spec["max_gap"]
                        or seg["end"] - current[0]["begin"] > spec["max_seconds"]):
            yield current
            current = []
        current.append(seg)
    if current:
        yield current


def long_items(recipe, recordings, language, stats):
    spec, split = recipe["long"], recipe["long"]["splits"][language]
    joiner = "" if language == "zh" else " "
    positives = []
    for rec in recordings:
        if rec["lang"] != language:
            continue
        for segs in windows(rec, spec):
            start, end = segs[0]["begin"], max(s["end"] for s in segs)
            stats[f"{split}: windows"] += 1
            if len(segs) < spec["min_segments"] or end - start > spec["max_seconds"]:
                continue
            text = joiner.join(s["text"].strip() for s in segs)
            entities = list(dict.fromkeys(w for s in segs for w in s["entities"]))
            gold = unique(occurrences(text, entities, language))  # "AI" / "ai" in two segments: one word
            if len(gold) < spec["min_hotwords"]:
                continue
            key = f"{rec['aid']}#{segs[0]['begin_time']}#{segs[-1]['end_time']}"
            item = {"split": split, "id": safe_id(key), "upstream_id": key, "language": language, "text": text,
                    "gold": gold, "labels": {"source": split, "domain": rec["domain"]},
                    "audio": audio_of(rec, start, end), "segments": [s["sid"] for s in segs],
                    "speakers": sorted({s.get("speaker") for s in segs if s.get("speaker")}),
                    "order": sha_order(key), "quarantine": None}
            missing = [w for w in entities if not contains(text, w, language)]
            if missing:
                item["upstream_entities_not_in_text"] = missing
            positives.append(item)
    return take(positives, spec["records"], split, stats)


def take(positives, cap, split, stats):
    """The first ``cap`` unquarantined items by sha256, plus the quarantined ones before the last taken."""
    positives.sort(key=lambda it: it["order"])
    scored = [it for it in positives if not it["quarantine"]][:cap]
    horizon = positives.index(scored[-1]) + 1 if scored else len(positives)
    stats[f"{split}: candidates"] = len(positives)
    return scored + [it for it in positives[:horizon] if it["quarantine"]]


# ------------------------------------------------------------------ lists ---

EN_STOPWORDS = frozenset({  # open-audio-llm retrieve_hotwords._STOPWORDS
    "a", "an", "the", "of", "in", "on", "at", "to", "for", "and",
    "or", "is", "was", "are", "were", "be", "been", "has", "had",
    "do", "did", "not", "no", "but", "by", "with", "from", "as",
    "it", "its", "he", "she", "we", "they", "his", "her", "my",
    "this", "that", "which", "who", "what", "how", "all", "each",
})


def en_features(word):
    norm = _normalize(word)
    words = set(norm.split())
    clen = len(norm.replace(" ", ""))
    penalty = 0.35 if clen <= 3 else 0.20 if clen <= 4 else 0.10 if clen <= 5 else 0.0
    return word, norm.replace(" ", ""), words, words - EN_STOPWORDS, penalty, f" {norm} "


def score_en(entries, compacts, query):
    """open-audio-llm ``_retrieve_en`` score of every entry against ``query``: (score, passes its checks, word).

    The checks are its per-word verification with the default thresholds (``min_substring_sim`` 0.65,
    ``min_lcs_ratio`` 0.60, stricter for 5-letter words, an exact word or substring for 4 letters or fewer);
    its top-k and its top-vs-10th discrimination cut are not applied. One change: the substring bonus needs
    whole words. The original looks in the space-free text, where any spelled-out letter entity of the pool
    ("H", "E R T") is a substring of nearly every query and passes the check.
    """
    q_norm = _normalize(query)
    q_compact, q_words = q_norm.replace(" ", ""), set(q_norm.split())
    partial = process.cdist(compacts, [q_compact], scorer=fuzz.partial_ratio, dtype=np.float32)[:, 0] / 100
    common = process.cdist(compacts, [q_compact], scorer=LCSseq.similarity, dtype=np.int32)[:, 0]
    scored = []
    q_spaced = f" {q_norm} "
    for (word, norm, words, content, penalty, spaced), sub, same in zip(entries, partial, common):
        if content:
            overlap = len(content & q_words) / len(content)
        else:
            overlap = 1.0 if words and words <= q_words else 0.0
        sub, lcs = float(sub), int(same) / len(norm)
        substring = 1.0 if spaced in q_spaced else 0.0
        score = substring * 3.0 + overlap * 2.0 + sub * 1.5 + lcs * 0.5 - penalty
        if len(norm) <= 4:
            passed = substring >= 1.0 or overlap >= 1.0
        elif overlap >= 0.8 or substring >= 1.0:
            passed = True
        else:
            min_sim, min_lcs = (0.75, 0.70) if len(norm) == 5 and overlap == 0 else (0.65, 0.60)
            passed = sub >= min_sim and lcs >= min_lcs and not (
                len(words) >= 2 and overlap < 0.01 and (sub < 0.80 or lcs < 0.75))
        scored.append((score, passed, word))
    return scored


def score_zh(entries, query):
    """``pool.score_all`` (open-audio-llm ``_retrieve_zh``): (score, above its 1.0 cut, word)."""
    return [(score, score > 1.0, word) for score, word in score_all(entries, query)]


G = {}  # language -> (entries, compacts, tie keys), set before the pool forks


def item_lists(item):
    language, text, gold, seed = item["language"], item["text"], list(item["gold"]), G["seed"]
    size = G["list_size"]
    entries, compacts, tie = G[language]
    scored = score_zh(entries, text) if language == "zh" else score_en(entries, compacts, text)
    gold_keys = {word_key(w) for w in gold}
    # entries passing the retriever's checks by score, then the rest in sha256 (random) order
    ranked = sorted(scored, key=lambda s: (not s[1], -s[0] if s[1] else 0, tie[s[2]]))
    distractors, kinds = [], {}
    for _, passed, word in ranked:
        if len(distractors) >= size:
            break
        if word_key(word) in gold_keys or contains(text, word, language):
            continue
        distractors.append(word)
        kinds[word] = "retrieved" if passed else "random"
    lists = {"gold": sample(seed, item["id"], "gold", gold),
             "pool50": sample(seed, item["id"], "pool50", gold + distractors[: max(0, size - len(gold))]),
             "pool50_no_gold": sample(seed, item["id"], "pool50_no_gold", distractors)}
    used = set(lists["pool50"]) | set(lists["pool50_no_gold"])
    return item["split"], item["id"], lists, {w: k for w, k in kinds.items() if w in used}


def build_lists(recipe, pools, items, workers):
    for language, words in pools.items():
        if language == "zh":
            entries, compacts = [entry_features(w) for w in words], None
        else:
            entries = [e for e in map(en_features, words) if e[1]]
            compacts = [e[1] for e in entries]
        G[language] = (entries, compacts, {w: order_key(recipe["seed"], "tie", w) for w in words})
    G.update(seed=recipe["seed"], list_size=recipe["list_size"])
    jobs = [it for it in items if not it["quarantine"]]
    ctx = __import__("multiprocessing").get_context("fork")
    with ProcessPoolExecutor(workers, mp_context=ctx) as pool:
        out = {(s, i): (lists, kinds) for s, i, lists, kinds in pool.map(item_lists, jobs, chunksize=4)}
    for item in items:
        item["bias_lists"], item["distractor_kinds"] = out.get((item["split"], item["id"]), ({}, {}))


# ------------------------------------------------------------------ audio ---

def cut_recording(job):
    (path, offset, size), clips = job
    with open(path, "rb") as stream:
        stream.seek(offset)
        wav, rate = sf.read(io.BytesIO(stream.read(size)), dtype="float32", always_2d=True)
    if rate != SR or wav.shape[1] != 1:
        raise ValueError(f"{path}: expected {SR} Hz mono, got {rate} Hz x{wav.shape[1]}")
    rows = []
    for cut_id, start, duration, destination in clips:
        clip = wav[round(start * SR): round((start + duration) * SR), 0]
        destination.parent.mkdir(parents=True, exist_ok=True)
        sf.write(destination, clip, SR, subtype="PCM_16")
        rows.append(index_row(destination, cut_id))
    return rows


def build_audio(items, audio_root, workers):
    jobs = defaultdict(list)
    for item in items:
        item["cut_id"] = f"{item['split']}:{item['id']}"
        audio = item["audio"]
        jobs[(audio["path"], audio["offset"], audio["size"])].append(
            (item["cut_id"], audio["start"], audio["duration"], audio_root / item["split"] / f"{item['id']}.wav"))
    with ProcessPoolExecutor(workers) as pool:
        rows = [row for batch in pool.map(cut_recording, jobs.items()) for row in batch]
    return {row["cut_id"]: row for row in rows}


# --------------------------------------------------------------------- qc ---

def quality_check(recipe, by_split, items):
    gates, size, failures, report = recipe["qc"], recipe["list_size"], [], {}
    for kind in ("short", "long"):
        spec = recipe[kind]
        for language, split in spec["splits"].items():
            rows = by_split.get(split, [])
            candidates = [it for it in items if it["split"] == split]
            quarantined = sum(1 for it in candidates if it["quarantine"])
            bad_lists, kinds, drift = 0, Counter(), 0.0
            for r in rows:
                lists, gold, target = r["metadata"]["bias_lists"], r["hotwords"], r["target"]
                pool50, no_gold = lists.get("pool50", []), lists.get("pool50_no_gold", [])
                distractors = [w for w in pool50 if w not in gold] + no_gold
                keys = [word_key(w) for w in pool50]
                if (not gold or sorted(lists.get("gold", [])) != sorted(gold)
                        or len(pool50) != max(size, len(gold)) or len(no_gold) != size
                        or set(gold) - set(pool50) or set(gold) & set(no_gold)
                        or len(set(keys)) != len(keys) or len({word_key(w) for w in no_gold}) != len(no_gold)
                        or any(not contains(target, w, language) for w in gold)
                        or any(contains(target, w, language) for w in distractors)
                        or (kind == "long" and len(gold) < spec["min_hotwords"])
                        or (kind == "long" and r["audio_slots"][0]["ref"]["duration"] > spec["max_seconds"] + 0.01)):
                    bad_lists += 1
                kinds.update(r["metadata"]["distractor_kinds"][w] for w in no_gold)
                drift = max(drift, abs(r["audio_slots"][0]["ref"]["duration"] - r["metadata"]["audio_source"]["duration"]))
            seconds = sum(r["audio_slots"][0]["ref"]["duration"] for r in rows)
            gold_words = sum(len(r["hotwords"]) for r in rows)
            stats = {"records": len(rows), "hours": round(seconds / 3600, 3),
                     "mean_seconds": round(seconds / max(len(rows), 1), 2),
                     "max_seconds": round(max((r["audio_slots"][0]["ref"]["duration"] for r in rows), default=0), 2),
                     "gold_words": gold_words, "gold_per_record": round(gold_words / max(len(rows), 1), 3),
                     "domains": dict(sorted(Counter(r["labels"]["domain"] for r in rows).items())),
                     "no_gold_retrieved_fraction": round(kinds["retrieved"] / max(sum(kinds.values()), 1), 3),
                     "quarantined": quarantined, "bad_lists": bad_lists, "max_duration_drift": round(drift, 3)}
            report[split] = stats
            checks = [
                (len(rows) == spec["records"], f"records {len(rows)} != {spec['records']}"),
                (quarantined <= gates["max_quarantine_fraction"] * max(len(candidates), 1),
                 f"quarantined {quarantined} of {len(candidates)}"),
                (bad_lists == 0, f"{bad_lists} records with a malformed list"),
                (drift <= gates["max_duration_drift"], f"audio duration drift {drift:.3f} s"),
            ]
            failures += [f"{split}: {message}" for ok, message in checks if not ok]
    return failures, report


# ------------------------------------------------------------------- main ---

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--recipe", type=Path, default=HERE / "recipe-gsb-vd-v1.yaml")
    parser.add_argument("--workers", type=int, default=32)
    parser.add_argument("--smoke", type=int, help="first N items per split, needs --out (no registration)")
    parser.add_argument("--out", type=Path, help="write here instead of the version directory (no registration)")
    args = parser.parse_args()
    if args.smoke and not args.out:
        parser.error("--smoke needs --out")
    recipe = yaml.safe_load(args.recipe.read_text())
    version, dataset_id = recipe["version"], recipe["dataset_id"]
    version_dir = args.out or DATASETS / dataset_id / "versions" / version
    source = (args.out / "source") if args.out else DATASETS / dataset_id / "source" / version
    for path in (version_dir, source):
        if path.exists():
            raise FileExistsError(f"refusing to replace: {path}")

    recordings = scan(recipe, args.workers)
    stats = Counter()
    pools, items = {}, []
    for language in recipe["languages"].values():
        pools[language] = hotword_pool(recordings, language)
        stats[f"{language}: pool"] = len(pools[language])
        for rows in (short_items(recipe, recordings, language, stats), long_items(recipe, recordings, language, stats)):
            items += rows[: args.smoke] if args.smoke else rows
    print(dict(stats), file=sys.stderr)
    build_lists(recipe, pools, items, args.workers)

    index = build_audio(items, source / "audio", args.workers)
    by_split = defaultdict(list)
    for item in items:
        split = "quarantine" if item["quarantine"] else item["split"]
        labels = dict(item["labels"])
        if split == "quarantine":
            labels.update(quarantine_reason=item["quarantine"], intended_split=item["split"])
        metadata = {"bias_lists": item["bias_lists"], "distractor_kinds": item["distractor_kinds"],
                    "upstream_id": item["upstream_id"],
                    "audio_source": {k: item["audio"][k] for k in ("path", "member", "start", "duration")}}
        for key in ("speaker", "speakers", "segments", "upstream_entities_not_in_text"):
            if item.get(key):
                metadata[key] = item[key]
        by_split[split].append(AudioRecord.from_dict({
            "schema_version": "audio-record/1.0",
            "id": f"{version}:{item['split']}:{item['id']}",
            "task": "asr_hotwords",
            "audio_slots": [{"name": "primary", "purpose": "primary", "ref": {
                "dataset_id": dataset_id, "version": version, "split": split, "cut_id": item["cut_id"],
                "duration": index[item["cut_id"]]["duration"]}}],
            "target": item["text"], "language": item["language"], "hotwords": item["gold"],
            "labels": labels, "metadata": metadata,
        }).to_dict())

    failures, report = ([], {}) if args.smoke else quality_check(recipe, by_split, items)
    print(yaml.safe_dump(report, allow_unicode=True, sort_keys=False), file=sys.stderr)
    for split, rows in by_split.items():
        write_jsonl(version_dir / "records" / f"{split}.jsonl.gz", rows)
    write_jsonl(version_dir / "audio-index.jsonl.gz", sorted(index.values(), key=lambda e: e["cut_id"]))
    write_jsonl(version_dir / "hotword-pools.jsonl.gz",
                [{"language": language, "words": words} for language, words in pools.items()])
    (version_dir / "qc.yaml").write_text(yaml.safe_dump(
        {"passed": not failures, "failures": failures, "splits": report}, allow_unicode=True, sort_keys=False))
    if failures:
        sys.exit("QC failed, not registered:\n  " + "\n  ".join(failures))
    if args.out:
        return
    register(declaration(recipe, by_split, index, version_dir, pools, report))


DESCRIPTIONS = {
    "gsb_vd_zh": "GigaSpeechBench Vertical-Domain 中文 12 个领域的真实录音分段，上游实体作热词，带实体的段按 sha256(sid) 取前 2,000 段；labels.domain 为领域",
    "gsb_vd_en": "GigaSpeechBench Vertical-Domain 英文 12 个领域的真实录音分段，上游实体作热词，带实体的段按 sha256(sid) 取前 2,000 段；labels.domain 为领域",
    "gsb_vd_zh_long": "中文长段：同一录音相邻分段合并成不超过 30 秒的窗口（间隔超过 2 秒断开），至少 2 段、至少 2 个不同实体，按 sha256(窗口 id) 取前 1,000 个；考察一段长语音里召回多个热词",
    "gsb_vd_en_long": "英文长段：同一录音相邻分段合并成不超过 30 秒的窗口（间隔超过 2 秒断开），至少 2 段、至少 2 个不同实体，按 sha256(窗口 id) 取前 1,000 个；考察一段长语音里召回多个热词",
    "quarantine": "不参与打分：时长越界的条目，保留原因",
}


def declaration(recipe, by_split, index, version_dir, pools, report):
    version, dataset_id = recipe["version"], recipe["dataset_id"]

    def artifact(name, kind, path, count):
        return {"name": name, "kind": kind, "root_alias": ROOT_ALIAS,
                "relative_path": str(path.relative_to(DATA_ROOT)), "sha256": sha256_file(path),
                "metadata": {"record_count": count}}

    pool_path = version_dir / "hotword-pools.jsonl.gz"
    artifacts = [artifact("audio-index", "audio-index", version_dir / "audio-index.jsonl.gz", len(index)),
                 {**artifact("hotword-pools", "jsonl-metadata", pool_path, len(pools)),
                  "metadata": {"record_count": len(pools), **{f"{lang}_words": len(w) for lang, w in pools.items()}}},
                 {**artifact("qc", "quality-report", version_dir / "qc.yaml", 0), "metadata": {"passed": True}}]
    splits = {}
    for split, rows in sorted(by_split.items()):
        artifacts.append(artifact(f"{split}-records", "audio-records",
                                  version_dir / "records" / f"{split}.jsonl.gz", len(rows)))
        seconds = sum(r["audio_slots"][0]["ref"]["duration"] for r in rows)
        conditions = Counter(c for r in rows for c in r["metadata"]["bias_lists"])
        statistics = {"records": len(rows), "duration_hours": round(seconds / 3600, 4),
                      "duration_basis": "recognized clip",
                      "records_with_hotwords": sum(1 for r in rows if r["hotwords"]),
                      "gold_words": sum(len(r["hotwords"]) for r in rows),
                      "conditions": dict(sorted(conditions.items()))}
        if split in report:
            statistics["gold_per_record"] = report[split]["gold_per_record"]
        splits[split] = {
            "artifacts": {"records": [f"{split}-records"], "audio_index": ["audio-index"]},
            "group": "test", "task": "asr_hotwords", "statistics": statistics,
            "provenance": {"description": DESCRIPTIONS[split]},
        }
    short, long = recipe["short"], recipe["long"]
    return {
        "schema_version": "dataset-catalog/2.0", "dataset_id": dataset_id, "version": version,
        "languages": sorted(recipe["languages"].values()), "tasks": ["asr_hotwords"],
        "artifacts": artifacts, "splits": splits,
        "provenance": {
            "status": "complete", "synthetic": "none", "usage": "evaluation_only",
            "description": cjk_join(f"""GigaSpeechBench Vertical-Domain 热词评测集，只用于评测，不进训练。上游 12 个垂直领域（AGR、AIT、ART、BIO、ECM、ENG、ENT、FIN、HUM、LAW、MED、MIL）的中英文真实录音，人工转写，每段自带实体标注（口语写法，如“F 十六战机”“complementary D N A”），实体作热词，只保留出现在文本里的。短段 gsb_vd_zh / gsb_vd_en：
                带实体的段按 sha256(sid) 各取前 {short['records']:,} 段；长段 gsb_vd_zh_long / gsb_vd_en_long：同一录音相邻分段合并成不超过
                {long['max_seconds']:g} 秒的窗口（间隔超过 {long['max_gap']:g} 秒断开），至少 {long['min_segments']} 段、
                {long['min_hotwords']} 个不同实体，按 sha256(窗口 id) 各取前 {long['records']:,} 个，热词为窗口内实体去重，
                目标为各段文本拼接（中文直接拼接，英文加空格）。labels.domain 为领域代码。每条记录存好固定的热词列表（metadata.bias_lists，已打乱顺序），评测器另跑不给列表的 none 条件：gold；pool50 = 正确词 + 从该语言词池检索出的干扰词，
                共 {recipe['list_size']} 个；pool50_no_gold 为检索出的前 {recipe['list_size']} 个干扰词。词池为该语言 Vertical-Domain
                全部实体去重（中文 {len(pools['zh']):,} 词、英文 {len(pools['en']):,} 词，见 hotword-pools.jsonl.gz）；以参考文本为查询，
                中文按 open-audio-llm 规则召回的打分公式（同 v2 pool.py），英文按其英文打分公式（子串加分改为整词匹配，否则拼读字母实体如“E R T”几乎总算子串命中）；过了该检索器自身门槛的近似词（中文得分大于 1.0，英文按其逐词校验）按得分在前，不够的按 sha256 随机补满，
                metadata.distractor_kinds 标出 retrieved / random。生成脚本 scripts/hotword_bench/build_gsb_vd.py，配方 recipe-gsb-vd-v1.yaml。"""),
            "sources": [f"GigaSpeechBench (speechcolab/GigaSpeechBench, CC BY 4.0) Vertical-Domain test, {recipe['source']}"],
            "limitations": cjk_join("""热词为上游实体标注，含普通术语（如 bacteria、vitamins），未按专名筛选；检索器是文本规则召回、以参考文本为查询，
                不是现网的音频双塔 RAG，召回失败由 pool50_no_gold 单独衡量；没有近音词挖掘；长段窗口内相邻两段之间不超过 2 秒的空隙可能有未转写的语音；同一条录音的多个段或窗口会同时入选。"""),
        },
    }


if __name__ == "__main__":
    main()

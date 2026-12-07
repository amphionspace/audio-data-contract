#!/usr/bin/env python3
"""Add distractor hotwords to the Arabic / Portuguese ASR hotword training rows (CPU only).

The Arabic and Portuguese counterpart of ``build_es_train_confusables.py`` (es-train-hwconf-v1), asked for by
open-audio-llm-b2 for the round-10 hotword robustness run (Flow AF-474). For every row of the recipe's training
versions that has hotwords (``custom.hotwords``; every such row passed cleaning), writes an ``asr_hotwords``
AudioRecord whose ``metadata.confusable_hotwords`` holds up to ``confusables_per_word`` distractors for each of the
row's hotwords; ``metadata.confusable_kinds`` tells where each came from. Audio is not copied: the audio index
points at the parent's source files, record ids are the parent's supervision ids (its exclude lists still apply).

Two candidate sources, merged per hotword (sound-alike 1, neighbor 1, sound-alike 2, ...), duplicates dropped:

* ``sound``: real hotwords whose reading is close (the hotword_bench reading key of the language,
  ``build_ar.py`` / ``build_pt.py``, and ``build_es.mine``: edit distance, closest first), from a vocabulary of the
  training hotword labels (seen at least ``min_candidate_count`` times) minus every held-out gold word;
* ``neighbor``: the retriever's text neighbor table (``neighbors.table``: "word<TAB>n1 ... n20", most similar
  first), after dropping, in this order and counted per reason: held-out gold words; (d) other-script garbage
  (Arabic with Latin letters, Portuguese with non-Latin letters); (b) the same word up to punctuation, hyphens,
  spaces, case, accents / diacritics and hamza seats; (a) one contains the other; (c) the same word in a simple
  inflected form (Portuguese plural endings; Arabic clitic prefixes و ف ب ك ل ال and the endings ون ين ات ان ة);
  (e) abbreviations (initials of the other); then the LLM pass (``neighbors.synonym_judgements``, files of
  judge_confusables.py rows, optional): same entity / synonym / translation (e_synonym), the same word in another
  form (c_wordform_llm) and not a real term (d_garbage_llm) are dropped, and with judgements a candidate the pass
  never saw is dropped too (unjudged). The sound candidates get the same checks.

Per row, as es: a candidate is skipped when it is a spelling variant of one of the row's hotwords (reading key
without word breaks), or occurs in the row's text (also compared without diacritics / accents).

Each dataset is checked (``qc``); the script exits non-zero without registering when one fails, and appends the
declarations to the recipe's ``catalog`` file.

    python scripts/hotword_bench/build_ml_train_confusables.py --recipe scripts/hotword_bench/recipe-ar-train-hwconf-v1.yaml
    python scripts/hotword_bench/build_ml_train_confusables.py --recipe ... --out <scratch dir>
"""

from __future__ import annotations

import argparse
import importlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_es
import build_es_train_confusables as es_train
from build import REPO, ROOT_ALIAS, cjk_join
from common import (
    DATA_ROOT,
    DATASETS,
    contains,
    iter_jsonl,
    normalize,
    sha256_file,
    write_jsonl,
)

from audio_data_contract import AudioRecord

HERE = Path(__file__).resolve().parent
SAMPLES = 20
DUMP = 8  # candidates per word sent to the LLM pass: enough to still fill 3 after its drops
ARABIC = re.compile("[؀-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-﻿]")
LATIN = re.compile("[A-Za-zÀ-ɏ]")
STOP = {"de", "do", "da", "dos", "das", "e", "o", "a", "os", "as", "of", "the", "and", "em", "no", "na"}
AR_SPELLING = str.maketrans({"ى": "ي", "ة": "ه"})
AR_PREFIX = re.compile("^(?:و|ف)?(?:ب|ك|ل)?(?:ال|لل)?")
AR_SUFFIX = re.compile("(?:ون|ين|ات|ان|ة)$")
PT_PLURAL = [("oes", "ao"), ("aes", "ao"), ("aos", "ao"), ("ais", "al"), ("eis", "el"), ("ois", "ol"), ("uis", "ul"),
             ("ns", "m"), ("res", "r"), ("zes", "z"), ("ses", "s"), ("s", "")]


class Lang:
    """reading_key / strip_accents of the language module (it patches build_es on import, so build_es.mine uses
    them), plus the comparison forms the filters need."""

    def __init__(self, language):
        self.language = language
        module = importlib.import_module({"ar": "build_ar", "pt": "build_pt"}[language])
        self.reading_key, self.strip_accents = module.reading_key, module.strip_accents
        assert build_es.reading_key is module.reading_key

    def plain(self, word):
        """Lowercase, accents / diacritics folded, punctuation as spaces."""
        return " ".join(self.strip_accents(normalize(word)).split())

    def squash(self, word):
        """Letters and digits only; Arabic also folds ى / ي and ة / ه (spelling, not a different word)."""
        text = "".join(c for c in self.plain(word) if c.isalnum())
        return text.translate(AR_SPELLING) if self.language == "ar" else text

    def variant_key(self, word):
        return self.reading_key(word).replace(" ", "")

    def stem(self, token):
        if self.language == "ar":
            token = AR_PREFIX.sub("", token) or token
            stem = AR_SUFFIX.sub("", token)
            return stem if len(stem) >= 2 else token
        for old, new in PT_PLURAL:
            if token.endswith(old) and len(token) > len(old) + 2:
                return token[: -len(old)] + new
        return token

    def script(self, word):
        """'mixed' when one token holds Arabic and Latin letters (or other letters), else 'arabic' / 'latin' / None."""
        kinds = set()
        for token in word.split():
            k = {"arabic" if ARABIC.match(c) else "latin" if LATIN.match(c) else "other" for c in token if c.isalpha()}
            if len(k) > 1 or "other" in k:
                return "mixed"
            kinds |= k
        return kinds.pop() if len(kinds) == 1 else ("mixed" if kinds else None)

    def garbage(self, word, gold=None):
        """Other-script garbage: a token mixing scripts ("إgypt"), or a script the gold word does not use
        (an English word offered for an Arabic name)."""
        s = self.script(word)
        if s == "mixed":
            return True
        home = self.script(gold) if gold else ("arabic" if self.language == "ar" else "latin")
        return s is not None and home in ("arabic", "latin") and s != home

    def in_text(self, text, word):
        return contains(text, word, self.language) or f" {self.plain(word)} " in f" {self.plain(text)} "


def neighbor_reason(lang, gold, cand, heldout):
    """Why a table neighbor is not a distractor for ``gold`` (None when it is one)."""
    if es_train.is_heldout(cand, heldout) or lang.plain(cand) in heldout:
        return "heldout_gold"
    if lang.garbage(cand, gold):
        return "d_garbage"
    g, c = lang.squash(gold), lang.squash(cand)
    if not c or g == c:
        return "b_format"
    if c in g or g in c:
        return "a_contains"
    gt, ct = lang.plain(gold).split(), lang.plain(cand).split()
    if len(gt) == len(ct) and all(lang.stem(x) == lang.stem(y) for x, y in zip(gt, ct)):
        return "c_wordform"
    if lang.variant_key(cand) == lang.variant_key(gold):
        return "spelling_variant"
    if abbreviation(gold, cand) or abbreviation(cand, gold):
        return "e_abbreviation"
    return None


def abbreviation(long, short):
    """``short`` is written as the initials of ``long`` ("EPL" / "English Premier League", "PT" / "Partido dos
    Trabalhadores"), stop words optional."""
    s = "".join(c for c in short if c.isalnum())
    if " " in short.strip() or not 2 <= len(s) <= 8 or not s.isupper():
        return False
    words = [w for w in re.split(r"[\s\-]+", long) if w]
    if len(words) < 2:
        return False
    full = "".join(w[0] for w in words).upper()
    content = "".join(w[0] for w in words if w.lower() not in STOP).upper()
    return s.upper() in (full, content)


def load_table(path, wanted):
    table = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            word, *neighbors = line.rstrip("\n").split("\t")
            if word in wanted:
                table[word] = [n for n in neighbors if n.strip()]
    return table


def candidate_lists(lang, queries, mined, table, heldout, judged, require_judged, drops):
    """{hotword: [(candidate, kind), ...]} interleaved sound / neighbor, before the per-row checks."""
    out = {}
    for word in queries:
        sound = []
        for c in mined.get(word, []):  # the same checks as the neighbors (the reading key already drops spelling variants)
            reason = neighbor_reason(lang, word, c["confusable"], heldout)
            if reason is None and (word, c["confusable"]) in judged:
                reason = judged[(word, c["confusable"])] or None
            elif reason is None and require_judged:
                reason = "unjudged"
            if reason:
                drops[f"sound_{reason}"] += 1
                continue
            sound.append(c["confusable"])
        near = []
        for cand in table.get(word, []):
            reason = neighbor_reason(lang, word, cand, heldout)
            if reason is None and (word, cand) in judged:
                reason = judged[(word, cand)] or None
            elif reason is None and require_judged:
                reason = "unjudged"
            if reason:
                drops[reason] += 1
                if len(drops["examples"][reason]) < 10:
                    drops["examples"][reason].append([word, cand])
                continue
            drops["neighbor_kept"] += 1
            near.append(cand)
        merged = []
        for i in range(max(len(sound), len(near))):
            merged += [(c, "sound") for c in sound[i:i + 1]] + [(c, "neighbor") for c in near[i:i + 1]]
        out[word] = merged
    return out


def pick(lang, hotwords, text, lists, per_word, drops):
    own = {lang.variant_key(h) for h in hotwords}
    own_plain = {lang.squash(h) for h in hotwords}
    chosen, kinds, kept = [], {}, set()
    for word in hotwords:
        taken = 0
        for cand, kind in lists.get(word, []):
            if taken == per_word:
                break
            key = lang.variant_key(cand)
            if key in own or lang.squash(cand) in own_plain:
                drops["row_spelling_variant"] += 1
                continue
            if lang.in_text(text, cand):
                drops["row_in_text"] += 1
                continue
            if key in kept or cand in kinds:
                continue
            kept.add(key)
            chosen.append(cand)
            kinds[cand] = kind
            taken += 1
    return chosen, kinds


def build(dataset_id, spec, recipe, lang, lists):
    version = spec["version"]
    records, index = [], {}
    drops = Counter()
    for sup, recording in es_train.load_rows(spec):
        hotwords = list(sup["custom"]["hotwords"])
        confusables, kinds = pick(lang, hotwords, sup["text"], lists, recipe["confusables_per_word"], drops)
        index[sup["id"]] = es_train.audio_index_row(sup, recording)
        metadata = {"confusable_hotwords": confusables, "confusable_kinds": kinds}
        if sup.get("speaker") not in (None, ""):
            metadata["speaker"] = sup["speaker"]
        records.append(AudioRecord.from_dict({
            "schema_version": "audio-record/1.0", "id": sup["id"], "task": "asr_hotwords",
            "audio_slots": [{"name": "primary", "purpose": "primary", "ref": {
                "dataset_id": dataset_id, "version": version, "split": "train", "cut_id": sup["id"],
                "start": sup["start"], "duration": sup["duration"]}}],
            "target": sup["text"], "language": lang.language, "hotwords": hotwords, "labels": {}, "metadata": metadata,
        }).to_dict())
    return records, index, dict(drops)


def quality_check(dataset_id, spec, recipe, lang, records, heldout):
    gates = recipe["qc"]
    counts, kinds = Counter(), Counter()
    forbidden = Counter({k: 0 for k in ("heldout_gold", "own_hotword", "format_variant", "spelling_variant", "in_text",
                                        "duplicate", "over_cap", "garbage")})
    words = 0
    for r in records:
        confusables, hotwords = r["metadata"]["confusable_hotwords"], r["hotwords"]
        words += len(hotwords)
        counts[len(confusables)] += 1
        kinds.update(r["metadata"]["confusable_kinds"].values())
        own_norm = {normalize(h) for h in hotwords}
        own_squash = {lang.squash(h) for h in hotwords}
        own_variant = {lang.variant_key(h) for h in hotwords}
        for c in confusables:
            forbidden["heldout_gold"] += es_train.is_heldout(c, heldout) or lang.plain(c) in heldout
            forbidden["own_hotword"] += normalize(c) in own_norm
            forbidden["format_variant"] += lang.squash(c) in own_squash
            forbidden["spelling_variant"] += lang.variant_key(c) in own_variant
            forbidden["in_text"] += lang.in_text(r["target"], c)
            forbidden["garbage"] += all(lang.garbage(c, h) for h in hotwords)
        forbidden["duplicate"] += len(confusables) - len({lang.variant_key(c) for c in confusables})
        forbidden["over_cap"] += len(confusables) > recipe["confusables_per_word"] * len(hotwords)
    with_any = sum(n for k, n in counts.items() if k)
    total = sum(counts.values())
    n_conf = sum(k * n for k, n in counts.items())
    report = {
        "records": len(records),
        "duration_hours": round(sum(r["audio_slots"][0]["ref"]["duration"] for r in records) / 3600, 2),
        "hotwords": words,
        "records_with_confusables": with_any,
        "records_with_confusables_fraction": round(with_any / max(len(records), 1), 4),
        "confusables": n_conf,
        "confusables_by_kind": dict(kinds),
        "mean_confusables_when_any": round(n_conf / max(with_any, 1), 3),
        "confusables_per_hotword": round(n_conf / max(words, 1), 3),
        "confusables_per_record": {str(k): counts[k] for k in sorted(counts)},
        "forbidden": dict(forbidden),
    }
    low, high = gates["confusables_per_hotword_range"]
    checks = [
        (len(records) == spec["rows_with_hotwords"] == total,
         f"records {len(records)} != parent rows_with_hotwords {spec['rows_with_hotwords']}"),
        (report["records_with_confusables_fraction"] >= gates["min_records_with_confusables"],
         f"records with confusables {report['records_with_confusables_fraction']} < {gates['min_records_with_confusables']}"),
        (low <= report["confusables_per_hotword"] <= high,
         f"confusables per hotword {report['confusables_per_hotword']} outside [{low}, {high}]"),
        *((n <= gates["max_forbidden"], f"{n} confusables are {kind}") for kind, n in forbidden.items()),
    ]
    return [f"{dataset_id}: {m}" for ok, m in checks if not ok], report


def heldout_forms(recipe, lang):
    gold = set()
    for path in recipe["heldout"]["records"]:
        for row in iter_jsonl(DATASETS / path):
            gold.update(row.get("hotwords") or [])
    return {normalize(w) for w in gold} | {es_train.strip_accents(normalize(w)) for w in gold} | {lang.plain(w) for w in gold}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--recipe", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=32)
    parser.add_argument("--out", type=Path, help="write here instead of the version directories (no registration)")
    parser.add_argument("--dump-pairs", type=Path, help="write each word's first DUMP candidates (for the LLM pass) and stop")
    args = parser.parse_args()
    recipe = yaml.safe_load(args.recipe.read_text())
    recipe["recipe_file"] = args.recipe.name
    lang = Lang(recipe["language"])
    es_train.reading_key = lang.reading_key
    for dataset_id, spec in recipe["sources"].items():
        spec["version"] = f"{spec['parent']}-{recipe['version_suffix']}"
    targets = {d: (args.out / d if args.out else DATASETS / d / "versions" / s["version"]) for d, s in recipe["sources"].items()}
    for path in targets.values():
        if path.exists() and not args.dump_pairs:
            raise FileExistsError(f"refusing to replace: {path}")

    heldout = heldout_forms(recipe, lang)
    seen = es_train.label_counts(recipe)
    words = [w for w in build_es.vocabulary(recipe, {})
             if not es_train.is_heldout(w, heldout) and lang.plain(w) not in heldout
             and seen[normalize(w)] >= recipe["confusables"]["min_candidate_count"]]
    rows = {d: es_train.load_rows(spec) for d, spec in recipe["sources"].items()}
    queries = sorted({h for rs in rows.values() for sup, _ in rs for h in sup["custom"]["hotwords"]})
    mined = build_es.mine(words, queries, recipe["confusables"], recipe["seed"], args.workers)
    print(f"sound: vocabulary {len(words)} (heldout forms {len(heldout)}), queries {len(queries)}, "
          f"with any {sum(1 for v in mined.values() if v)}", file=sys.stderr)
    table = load_table(recipe["neighbors"]["table"], set(queries))
    # (word, candidate) -> drop reason from the LLM passes (judge_confusables.py), "" when kept or left unjudged;
    # a pair dropped by any pass stays dropped; with judgements, a candidate no pass saw is dropped ("unjudged")
    judged = {}
    reasons = {"same_entity": "e_synonym", "variant": "c_wordform_llm", "garbled": "d_garbage_llm"}
    for path in recipe["neighbors"].get("synonym_judgements") or []:
        for row in iter_jsonl(Path(path)):
            key = (row["word"], row["candidate"])
            judged[key] = judged.get(key) or reasons.get(row["verdict"], "")
    require_judged = bool(judged) and not args.dump_pairs
    drops = Counter()
    drops["examples"] = defaultdict(list)
    lists = candidate_lists(lang, queries, mined, table, heldout, judged, require_judged, drops)
    examples = drops.pop("examples")
    print(f"neighbors: table rows for {len(table)} of {len(queries)} queries; {dict(drops)}", file=sys.stderr)
    if args.dump_pairs:  # the next DUMP unjudged candidates of words with fewer than confusables_per_word judged ones
        dump = []
        for w in queries:
            seen = [c for c, _ in lists.get(w, []) if (w, c) in judged]
            new = [c for c, _ in lists.get(w, []) if (w, c) not in judged][:DUMP]
            if new and len(seen) < recipe["confusables_per_word"]:
                dump.append({"word": w, "candidates": new})
        write_jsonl(args.dump_pairs, dump)
        print(f"candidates of {len(dump)} words -> {args.dump_pairs}", file=sys.stderr)
        return

    failures, reports, outputs = [], {}, {}
    for dataset_id, spec in recipe["sources"].items():
        records, index, row_drops = build(dataset_id, spec, recipe, lang, lists)
        fails, report = quality_check(dataset_id, spec, recipe, lang, records, heldout)
        report["row_drops"] = row_drops
        with_any = [r for r in records if r["metadata"]["confusable_hotwords"]]
        report["samples"] = [{"id": r["id"], "text": r["target"], "hotwords": r["hotwords"],
                              "confusable_hotwords": r["metadata"]["confusable_hotwords"],
                              "confusable_kinds": r["metadata"]["confusable_kinds"]}
                             for r in random.Random(f"{recipe['seed']}:{dataset_id}").sample(with_any, min(SAMPLES, len(with_any)))]
        failures += fails
        reports[dataset_id] = report
        outputs[dataset_id] = (records, index)
    print(yaml.safe_dump({k: {x: y for x, y in v.items() if x != "samples"} for k, v in reports.items()},
                         allow_unicode=True, sort_keys=False), file=sys.stderr)
    neighbor_filter = {"dropped": {k: v for k, v in drops.items() if k != "neighbor_kept"},
                       "kept": drops.get("neighbor_kept", 0), "examples": {k: v for k, v in examples.items()}}
    specs = []
    for dataset_id, (records, index) in outputs.items():
        spec, out = recipe["sources"][dataset_id], targets[dataset_id]
        used = sorted({h for r in records for h in r["hotwords"]})
        write_jsonl(out / "records" / "train.jsonl.gz", records)
        write_jsonl(out / "audio_index" / "audio-index.jsonl.gz", sorted(index.values(), key=lambda e: e["cut_id"]))
        write_jsonl(out / "mined" / "confusables.jsonl.gz",
                    [{"term": w, "reading_key": lang.reading_key(w), "sound": mined.get(w, []),
                      "candidates": [{"confusable": c, "kind": k} for c, k in lists.get(w, [])]} for w in used])
        (out / "qc.yaml").write_text(yaml.safe_dump(
            {"passed": not failures, "failures": [f for f in failures if f.startswith(f"{dataset_id}:")],
             **reports[dataset_id], "neighbor_filter_all_sources": neighbor_filter},
            allow_unicode=True, sort_keys=False))
        if spec.get("exclude_records"):
            (out / "exclude-records.txt").write_bytes((DATASETS / spec["exclude_records"]).read_bytes())
        report = reports[dataset_id]
        (out / "state.json").write_text(json.dumps({
            "schema_version": "dataset-state/1.0", "dataset_id": dataset_id, "version": spec["version"],
            "state": "prepared", "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "error": None, "metadata": {"owner": "mingdong", "records": report["records"],
                                        "with_confusables": report["records_with_confusables"]},
        }, indent=1, ensure_ascii=False) + "\n")
        if not args.out:
            specs.append(declaration(dataset_id, recipe, out, report, len(words), neighbor_filter))
    if failures:
        sys.exit("QC failed, not registered:\n  " + "\n  ".join(failures))
    if specs:
        es_train.register(specs, REPO / "catalog" / recipe["catalog"])


def declaration(dataset_id, recipe, out, report, vocabulary_size, neighbor_filter):
    spec = recipe["sources"][dataset_id]
    version, parent = spec["version"], f"{dataset_id}@{spec['parent']}"
    language = {"ar": "阿语", "pt": "葡语"}[recipe["language"]]

    def artifact(name, kind, path, metadata=None):
        row = {"name": name, "kind": kind, "root_alias": ROOT_ALIAS, "relative_path": str(path.relative_to(DATA_ROOT)),
               "expected_bytes": path.stat().st_size, "sha256": sha256_file(path)}
        return {**row, "metadata": metadata} if metadata else row

    statistics = {key: report[key] for key in ("records", "duration_hours", "hotwords", "records_with_confusables",
                                                "records_with_confusables_fraction", "confusables", "confusables_by_kind",
                                                "mean_confusables_when_any", "confusables_per_hotword",
                                                "confusables_per_record")}
    statistics["duration_basis"] = "sum of supervision durations"
    artifacts = [
        artifact("preparation_state", "dataset-state", out / "state.json"),
        artifact("train", "audio-records", out / "records" / "train.jsonl.gz", {"record_count": report["records"]}),
        artifact("audio_index", "audio-index", out / "audio_index" / "audio-index.jsonl.gz",
                 {"record_count": report["records"], "audio": f"source files of {parent}, not copied"}),
        artifact("confusables", "jsonl-metadata", out / "mined" / "confusables.jsonl.gz"),
        artifact("qc", "quality-report", out / "qc.yaml", {"passed": True}),
    ]
    split_artifacts = {"records": ["train"], "audio_index": ["audio_index"], "preparation_state": ["preparation_state"]}
    if spec.get("exclude_records"):
        n = sum(1 for line in (out / "exclude-records.txt").read_text().splitlines() if line.strip())
        artifacts.append(artifact("train_exclude_records", "record-id-list", out / "exclude-records.txt",
                                  {"record_count": n, "description": f"父版本 {parent} 的 exclude_records 名单原样复制（记录 ID 与父版本相同）"}))
    dropped = neighbor_filter["dropped"]
    return {
        "schema_version": "dataset-catalog/2.0", "dataset_id": dataset_id, "version": version,
        "languages": [recipe["language"]], "tasks": ["asr_hotwords"], "aliases": [], "derived_from": parent,
        "artifacts": artifacts,
        "splits": {"train": {"artifacts": split_artifacts, "statistics": statistics,
                             "provenance": {"preparation_status": "prepared"}}},
        "recipe_parameters": {
            "confusables_per_word": recipe["confusables_per_word"],
            "reading_key": f"scripts/hotword_bench/build_{recipe['language']}.py reading_key",
            "max_reading_distance": recipe["confusables"]["max_distance"],
            "min_key_length": recipe["confusables"]["min_key_length"],
            "vocabulary": f"{vocabulary_size} training hotword labels minus every held-out gold word",
            "neighbor_table": recipe["neighbors"]["table"],
            "llm_judgements": recipe["neighbors"].get("synonym_judgements") or [],
        },
        "provenance": {
            "preparation_status": "prepared", "owner": "mingdong",
            "description": cjk_join(f"""{parent} 里有热词的行（{report['records']:,} 条）的热词训练版本，做法同 es-train-hwconf-v1：每行一条 asr_hotwords 记录，
                记录 ID、文本、热词与父版本相同，metadata.confusable_hotwords 为干扰词（训练时按 hotword_confusable_prob 放进列表），
                metadata.confusable_kinds 标明来源。每个热词最多 {recipe['confusables_per_word']} 个，两种来源交替取：
                sound 为读音相近的真实{language}热词（hotword_bench 的{language}读音键与编辑距离，词库是各训练集的热词标注、至少出现两次，{vocabulary_size:,} 个）；
                neighbor 为检索器文本近邻表里的词，先删掉评测正确词 {dropped.get('heldout_gold', 0):,} 个、其他文字乱码 {dropped.get('d_garbage', 0):,} 个、
                只差标点空格大小写和重音（{'元音符号、hamza 写法' if recipe['language'] == 'ar' else '重音'}）的 {dropped.get('b_format', 0):,} 个、互相包含的 {dropped.get('a_contains', 0):,} 个、
                简单词形变化（{'冠词与前缀、复数与阴性词尾' if recipe['language'] == 'ar' else '复数词尾'}）的 {dropped.get('c_wordform', 0):,} 个、读音键相同的拼写变体 {dropped.get('spelling_variant', 0):,} 个、
                缩写 {dropped.get('e_abbreviation', 0):,} 个；再由 LLM 判断（judge_confusables.py：qwen-plus 判每个词的前 8 个候选，可用的不足 3 个时补判下一批 8 个，
                qwen3.7-plus 复核 qwen-plus 留下的），任一轮判为同指、同义或译名的 {dropped.get('e_synonym', 0):,} 个、同一个词换形式的 {dropped.get('c_wordform_llm', 0):,} 个、
                不是真实词的 {dropped.get('d_garbage_llm', 0):,} 个删掉，没送 LLM 判过的 {dropped.get('unjudged', 0):,} 个不用，留下 {neighbor_filter['kept']:,} 个（各数字是全部来源合计的候选次数）；
                sound 候选做同样的检查。
                逐行再删与本行热词只是写法不同的、出现在本行文本里的。评测正确词（{'、'.join(recipe['heldout']['datasets'])}）不进候选，重叠 0。
                {report['records_with_confusables']:,} 条（{report['records_with_confusables_fraction']:.1%}）有干扰词，平均每条 {report['mean_confusables_when_any']} 个。
                录音不复制，audio_index 指向父版本的源文件。open-audio-llm-b2 第十轮热词抗干扰实验（Flow AF-474）要求。质检与 20 条样例见 qc.yaml。"""),
            "sources": [parent, *[f"{d} (gold words excluded)" for d in recipe["heldout"]["datasets"]], recipe["neighbors"]["table"]],
            "scripts": ["scripts/hotword_bench/build_ml_train_confusables.py", "scripts/hotword_bench/judge_confusables.py",
                        f"scripts/hotword_bench/{recipe['recipe_file']}"],
            "limitations": cjk_join("""近音按拼写推出的读音键检索，不是声学相似度；近邻表是检索器的文本相似度，过滤规则（包含、词形、缩写）是启发式的，
                同义、变形与乱码靠 LLM 判断，会有漏网（复核抽样里 qwen-plus 留下的约一成被 qwen3.7-plus 删掉）；热词是 LLM 抽取、未经人工核对。"""),
        },
    }


if __name__ == "__main__":
    main()

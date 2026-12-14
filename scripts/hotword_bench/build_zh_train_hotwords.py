#!/usr/bin/env python3
"""Chinese hotword training rows with distractors from WenetSpeech spoken-style speech (CPU only).

The Chinese counterpart of ``build_ml_train_confusables.py`` (ar/pt hwconf), asked for by open-audio-llm-b2 for the
round-10 hotword robustness run (Flow AF-474). The parent (wenetspeech_clean@...-final-v6) has no hotword labels, so
this script also takes them: ``labels.files`` are label_hotwords.py outputs (Qwen3.8-27B, amphiondata
EXTRACT_HOTWORD prompt, 12 rows a request, no review) over spoken-style rows picked by the run dir's
select_rows.py. Every labelled row with at least one hotword becomes an ``asr_hotwords`` AudioRecord (record id =
the parent's supervision id, text = the parent's text unchanged, audio not copied). ``metadata.confusable_hotwords``
holds two kinds of distractors, counted apart (``metadata.confusable_kinds``; ``metadata.confusable_targets`` names
the word each one imitates):

* (a) hotword distractors, up to ``confusables_per_word`` per hotword, interleaved ``sound`` / ``neighbor``;
* (b) span distractors (kinds ``span_sound`` / ``span_neighbor``): for up to ``span_confusables_per_row`` 2-4
  character words of the text that are not hotwords (forward maximum matching over the jieba dictionary, minus the
  most frequent words and words with a function character), one distractor each (a random one of its closest three). Reason: in the 12.05 rerun most
  biasing errors came from list entries resembling the non-hotword part (SpeechIO non-hotword CER 4.50 -> 5.01).

Candidates for both are terms, never common words (these are what a hotword list holds): ``sound`` searches the
training hotword labels seen in ``min_candidate_count`` rows (the neighbor table's keys are too noisy to add).
``sound``: same number of syllables, pinyin cost per syllable 0 same toned / 0.25 tone only / 0.5 fuzzy (z/zh c/ch
s/sh n/l, an/ang en/eng in/ing ian/iang uan/uang) / 1 same initial or final, total within ``max_cost`` by length;
homophones written with other characters are kept (the ASR error to teach). ``neighbor``: the retriever table
(``neighbors.table``). Both are filtered, counted per reason: held-out gold words; (d) script mismatch / mixed
scripts; (b) the same word up to punctuation, space, case or simplified / traditional characters (OpenCC t2s);
(a) one contains the other; (e) abbreviation (the shorter word's characters in order inside the longer); then the
LLM pass (judge_confusables.py rows): same entity / synonym (e_synonym), another form (c_wordform_llm), not a real
term (d_garbage_llm); with judgements, a candidate no pass saw is dropped (unjudged).

Per row: a candidate is skipped when it equals (after t2s / squash) one of the row's hotwords or chosen
distractors, or occurs in the row's text (also in t2s form).

A later parent that rewrote some rows (``labels.labelled_on``: the version and supervisions the labels were taken on)
keeps the labels: a rewritten row keeps the words that still occur in its new text, and is left out when none does;
rows in ``source.exclude_records`` (the parent's eval-isolation list) are left out.
``reference_kind`` and ``provenance`` (the five declared fields) go into the records and the catalog entry;
``--build-commit`` records the pushed commit of this script.

    python scripts/hotword_bench/build_zh_train_hotwords.py --recipe scripts/hotword_bench/recipe-zh-train-hwconf-v1.yaml [--out DIR] [--build-commit SHA]
    python scripts/hotword_bench/build_zh_train_hotwords.py --recipe ... --dump-pairs DIR   # LLM pass input, (a) and (b) apart
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path

import yaml
from opencc import OpenCC
from pypinyin import Style, lazy_pinyin

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_es_train_confusables as es_train
from build import REPO, ROOT_ALIAS, cjk_join
from common import DATA_ROOT, DATASETS, iter_jsonl, normalize, sha256_file, write_jsonl

from audio_data_contract import AudioRecord

SAMPLES = 20
DUMP = 8  # candidates per word sent to the LLM pass
HAN = re.compile(r"^[一-鿿]+$")
HAN_RUN = re.compile(r"[一-鿿]+")
LATIN = re.compile(r"[A-Za-z]")
INITIALS = ("zh", "ch", "sh", "b", "p", "m", "f", "d", "t", "n", "l", "g", "k", "h", "j", "q", "x", "r", "z", "c", "s",
            "y", "w")
FUZZY_INITIAL = {"zh": "z", "ch": "c", "sh": "s", "n": "l"}
FUZZY_FINAL = {"ang": "an", "eng": "en", "ing": "in", "iang": "ian", "uang": "uan"}
T2S = OpenCC("t2s")


# ---------------------------------------------------------------- pinyin

def syllables(word):
    """[(toned, toneless, fuzzy_initial, fuzzy_final)] or None when the word is not all Han characters."""
    if not HAN.match(word):
        return None
    out = []
    for s in lazy_pinyin(word, style=Style.TONE3, neutral_tone_with_five=True):
        plain = s.rstrip("012345")
        ini = next((i for i in INITIALS if plain.startswith(i)), "")
        fin = plain[len(ini):]
        out.append((s, plain, FUZZY_INITIAL.get(ini, ini), FUZZY_FINAL.get(fin, fin)))
    return out


def syllable_cost(a, b):
    if a[0] == b[0]:
        return 0.0
    if a[1] == b[1]:
        return 0.25
    if a[2:] == b[2:]:
        return 0.5
    if a[2] == b[2] or a[3] == b[3]:
        return 1.0
    return 99.0


_VOCAB = _PY = _INDEX = _COUNT = _LIMITS = None


def _init(vocab, py, index, count, limits):
    global _VOCAB, _PY, _INDEX, _COUNT, _LIMITS
    _VOCAB, _PY, _INDEX, _COUNT, _LIMITS = vocab, py, index, count, limits


def _mine_one(word):
    q = syllables(word)
    if not q or len(q) < 2:
        return word, []
    limit = _LIMITS.get(len(q), 0.5 * len(q))
    fz = [s[2] + s[3] for s in q]
    seen, scored = set(), []
    for i in range(len(q)):
        for j in _INDEX.get((len(q), i, tuple(fz[:i] + fz[i + 1:])), ()):
            if j in seen:
                continue
            seen.add(j)
            cand = _VOCAB[j]
            if T2S.convert(cand) == T2S.convert(word):
                continue
            cost = sum(syllable_cost(x, y) for x, y in zip(q, _PY[j]))
            if cost <= limit:
                scored.append((cost, -_COUNT.get(cand, 0), cand))
    scored.sort()
    return word, [c for _, _, c in scored[:DUMP * 2]]


def mine(vocab, counts, queries, limits, workers):
    """{query: [candidates, closest first]} over the term vocabulary (index: one syllable wildcarded)."""
    py = [syllables(w) for w in vocab]
    index = defaultdict(list)
    for j, p in enumerate(py):
        fz = [s[2] + s[3] for s in p]
        for i in range(len(p)):
            index[(len(p), i, tuple(fz[:i] + fz[i + 1:]))].append(j)
    with Pool(workers, initializer=_init, initargs=(vocab, py, dict(index), counts, limits)) as pool:
        return dict(pool.imap_unordered(_mine_one, queries, chunksize=200))


# ---------------------------------------------------------------- comparisons

def squash(word):
    return "".join(c for c in T2S.convert(normalize(word)) if c.isalnum())


def script(word):
    han = bool(HAN_RUN.search(word))
    latin = bool(LATIN.search(word))
    return "mixed" if han and latin else "han" if han else "latin" if latin else None


def garbage(cand, gold):
    """Mixed Han + Latin in one candidate when the gold word is not, or a script the gold word does not use."""
    s, g = script(cand), script(gold)
    return s != g and (s == "mixed" or g != "mixed")


def subsequence(short, long):
    it = iter(long)
    return all(c in it for c in short)


def heldout_forms(words):
    return {f for w in words for f in (normalize(w), normalize(T2S.convert(w)), squash(w)) if f}


def is_heldout(word, heldout):
    return normalize(word) in heldout or normalize(T2S.convert(word)) in heldout or squash(word) in heldout


def reason_for(gold, cand, heldout):
    """Why ``cand`` is not a distractor for ``gold`` (None when it is one)."""
    if is_heldout(cand, heldout):
        return "heldout_gold"
    if garbage(cand, gold):
        return "d_garbage"
    g, c = squash(gold), squash(cand)
    if not c or g == c:
        return "b_trad_simp" if normalize(gold) != normalize(cand) and normalize(T2S.convert(gold)) == normalize(T2S.convert(cand)) else "b_format"
    if c in g or g in c:
        return "a_contains"
    short, long = sorted((g, c), key=len)
    if len(short) >= 2 and len(long) > len(short) and subsequence(short, long):
        return "e_abbreviation"
    return None


def in_text(text, word):
    w = squash(word)
    return bool(w) and (w in squash(text))


# ---------------------------------------------------------------- spans

class Segmenter:
    """Forward maximum matching over the jieba dictionary (words seen ``min_freq`` times); spans are 2-4 Han
    characters, not among the ``stop_top`` most frequent words and without a function character."""

    def __init__(self, spec):
        freq = {}
        for line in Path(spec["dictionary"]).read_text(encoding="utf-8").splitlines():
            w, f, *_ = line.split()
            if HAN.match(w):
                freq[w] = int(f)
        self.words = {w for w, f in freq.items() if f >= spec["min_freq"] and 2 <= len(w) <= 4}
        top = sorted((w for w in freq if len(w) >= 2), key=lambda w: -freq[w])[: spec["stop_top"]]
        self.stop = set(top)
        self.function = set(spec["function_chars"])

    def spans(self, text, taken):
        """(start, word) of the eligible spans; ``taken`` = character positions covered by hotwords."""
        out = []
        for m in HAN_RUN.finditer(text):
            run, i = m.group(), 0
            while i < len(run):
                for n in (4, 3, 2, 1):
                    w = run[i:i + n]
                    if n == 1 or w in self.words:
                        break
                pos = m.start() + i
                if (n >= 2 and w not in self.stop and not set(w) & self.function
                        and not any(p in taken for p in range(pos, pos + n))):
                    out.append((pos, w))
                i += n
        return out


def hotword_positions(text, hotwords):
    taken = set()
    for h in sorted(hotwords, key=len, reverse=True):
        start = text.find(h)
        while start >= 0:
            taken.update(range(start, start + len(h)))
            start = text.find(h, start + 1)
    return taken


# ---------------------------------------------------------------- candidates

def candidate_lists(queries, mined, table, heldout, judged, require_judged, drops, prefix):
    out = {}
    for word in queries:
        lists = {}
        for kind, cands in (("sound", mined.get(word, [])), ("neighbor", table.get(word, []))):
            kept = []
            for cand in cands:
                reason = reason_for(word, cand, heldout)
                if reason is None and (word, cand) in judged:
                    reason = judged[(word, cand)] or None
                elif reason is None and require_judged:
                    reason = "unjudged"
                if reason:
                    drops[f"{prefix}{kind}:{reason}"] += 1
                    if len(drops["examples"][f"{prefix}{reason}"]) < 10:
                        drops["examples"][f"{prefix}{reason}"].append([word, cand])
                    continue
                drops[f"{prefix}{kind}:kept"] += 1
                kept.append(cand)
            lists[kind] = kept
        sound, near = lists["sound"], lists["neighbor"]
        merged = []
        for i in range(max(len(sound), len(near))):
            merged += [(c, "sound") for c in sound[i:i + 1]] + [(c, "neighbor") for c in near[i:i + 1]]
        out[word] = merged
    return out


def pick(hotwords, spans, text, lists, span_lists, recipe, rng, drops):
    blocked = {squash(h) for h in hotwords}
    chosen, kinds, targets = [], {}, {}

    def take(cand, kind, target):
        key = squash(cand)
        if key in blocked:
            drops["row_own_or_duplicate"] += 1
            return False
        if in_text(text, cand):
            drops["row_in_text"] += 1
            return False
        blocked.add(key)
        chosen.append(cand)
        kinds[cand], targets[cand] = kind, target
        return True

    for word in hotwords:
        taken = 0
        for cand, kind in lists.get(word, []):
            if taken == recipe["confusables_per_word"]:
                break
            taken += take(cand, kind, word)
    order = [w for _, w in spans if span_lists.get(w)]
    order = list(dict.fromkeys(order))
    rng.shuffle(order)
    used = 0
    for word in order:
        if used == recipe["span_confusables_per_row"]:
            break
        options = span_lists[word][:3]  # a random one of the closest three, so a common span does not always get the same
        rng.shuffle(options)
        for cand, kind in options:
            if take(cand, f"span_{kind}", word):
                used += 1
                break
    return chosen, kinds, targets


# ---------------------------------------------------------------- rows

def load_labels(recipe):
    labels = {}
    for path in recipe["labels"]["files"]:
        for row in iter_jsonl(Path(path)):
            labels[row["id"]] = row
    return labels


def load_rows(recipe, labels):
    """(sup, recording, hotwords) of the labelled parent rows with hotwords; hotwords kept only as substrings."""
    src = recipe["source"]
    recordings = {r["id"]: r for r in iter_jsonl(DATASETS / src["recordings"])}
    labelled_on = recipe["labels"].get("labelled_on")
    earlier = ({s["id"]: s["text"] for s in iter_jsonl(DATASETS / labelled_on["supervisions"]) if s["id"] in labels}
               if labelled_on else {})
    exclude = set()
    if src.get("exclude_records"):
        lines = (DATASETS / src["exclude_records"]).read_text(encoding="utf-8").splitlines()
        exclude = {line.strip().rsplit(":", 1)[-1] for line in lines if line.strip()}
    rows, stats = [], Counter()
    for sup in iter_jsonl(DATASETS / src["supervisions"]):
        lab = labels.get(sup["id"])
        if lab is None:
            continue
        stats["labelled"] += 1
        rewritten = lab["text"] != sup["text"]
        if rewritten and lab["text"] != earlier.get(sup["id"]):
            raise ValueError(f"{sup['id']}: label text differs from the parent text")
        words = list(dict.fromkeys(w for w in lab["hotwords"] if w in sup["text"]))
        stats["words_not_in_text"] += len(lab["hotwords"]) - len(words)
        if rewritten:
            stats["rewritten"] += 1
            stats["rewritten_with_hotwords"] += bool(words)
            stats["rewritten_left_out"] += bool(lab["hotwords"]) and not words
            lab["hotwords_in_text"] = words  # for the labels artifact; the vocabulary still counts the labels as taken
        if words and sup["id"] in exclude:
            stats["in_exclude_list"] += 1
        elif words:
            rows.append((sup, recordings[sup["recording_id"]], words))
    stats["with_hotwords"] = len(rows)
    if stats["labelled"] != len(labels):
        raise ValueError(f"{len(labels) - stats['labelled']} labels have no parent row")
    return rows, stats


def term_vocabulary(recipe, labels, heldout):
    counts = Counter()
    for path in recipe["vocabulary"]["label_files"]:
        for row in iter_jsonl(DATASETS / path):
            counts.update((row.get("custom") or {}).get("hotwords") or [])
    for row in labels.values():
        counts.update(row["hotwords"])
    # labels only: the neighbor table's own keys are noisy (可宪, 莱点, 赖织 in the pilot) and stay a neighbor source
    vocab = sorted(w for w, n in counts.items() if n >= recipe["vocabulary"]["min_candidate_count"]
                   and HAN.match(w) and len(w) >= 2 and not is_heldout(w, heldout))
    return vocab, counts


def load_table(path, wanted):
    table = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            word, *neighbors = line.rstrip("\n").split("\t")
            if word in wanted:
                table[word] = [n for n in neighbors if n.strip()]
    return table


def build(recipe, rows, lists, span_lists, segmenter):
    version, dataset_id = recipe["version"], recipe["dataset_id"]
    records, index, drops = [], {}, Counter()
    for sup, recording, hotwords in rows:
        spans = segmenter.spans(sup["text"], hotword_positions(sup["text"], hotwords))
        rng = random.Random(f"{recipe['seed']}:{sup['id']}")
        confusables, kinds, targets = pick(hotwords, spans, sup["text"], lists, span_lists, recipe, rng, drops)
        index[sup["id"]] = es_train.audio_index_row(sup, recording)
        records.append(AudioRecord.from_dict({
            "schema_version": "audio-record/1.0", "id": sup["id"], "task": "asr_hotwords",
            "audio_slots": [{"name": "primary", "purpose": "primary", "ref": {
                "dataset_id": dataset_id, "version": version, "split": "train", "cut_id": sup["id"],
                "start": sup["start"], "duration": sup["duration"]}}],
            "target": sup["text"], "language": "zh", "hotwords": hotwords,
            "labels": {"reference_kind": recipe["reference_kind"]} if recipe.get("reference_kind") else {},
            "metadata": {"confusable_hotwords": confusables, "confusable_kinds": kinds, "confusable_targets": targets},
        }).to_dict())
    return records, index, dict(drops)


def quality_check(recipe, records, heldout, expected):
    gates = recipe["qc"]
    kinds, forbidden = Counter(), Counter({k: 0 for k in ("heldout_gold", "own_hotword", "in_text", "duplicate",
                                                          "over_cap", "garbage")})
    words = with_a = with_b = n_a = n_b = 0
    for r in records:
        conf, hot, kind = r["metadata"]["confusable_hotwords"], r["hotwords"], r["metadata"]["confusable_kinds"]
        words += len(hot)
        a = [c for c in conf if not kind[c].startswith("span_")]
        b = [c for c in conf if kind[c].startswith("span_")]
        n_a, n_b = n_a + len(a), n_b + len(b)
        with_a, with_b = with_a + bool(a), with_b + bool(b)
        kinds.update(kind.values())
        own = {squash(h) for h in hot}
        for c in conf:
            forbidden["heldout_gold"] += is_heldout(c, heldout)
            forbidden["own_hotword"] += squash(c) in own
            forbidden["in_text"] += in_text(r["target"], c)
            forbidden["garbage"] += garbage(c, r["metadata"]["confusable_targets"][c])
        forbidden["duplicate"] += len(conf) - len({squash(c) for c in conf})
        forbidden["over_cap"] += (len(a) > recipe["confusables_per_word"] * len(hot)
                                  or len(b) > recipe["span_confusables_per_row"])
    n = max(len(records), 1)
    report = {
        "records": len(records),
        "duration_hours": round(sum(r["audio_slots"][0]["ref"]["duration"] for r in records) / 3600, 2),
        "hotwords": words,
        "records_with_hotword_confusables": with_a,
        "records_with_hotword_confusables_fraction": round(with_a / n, 4),
        "hotword_confusables": n_a,
        "hotword_confusables_per_hotword": round(n_a / max(words, 1), 3),
        "records_with_span_confusables": with_b,
        "records_with_span_confusables_fraction": round(with_b / n, 4),
        "span_confusables": n_b,
        "span_confusables_per_record": round(n_b / n, 3),
        "confusables_by_kind": dict(kinds),
        "forbidden": dict(forbidden),
    }
    low, high = gates["hotword_confusables_per_hotword_range"]
    checks = [
        (len(records) == expected, f"records {len(records)} != labelled rows with hotwords {expected}"),
        (report["records_with_hotword_confusables_fraction"] >= gates["min_records_with_hotword_confusables"],
         f"records with hotword confusables {report['records_with_hotword_confusables_fraction']}"),
        (report["records_with_span_confusables_fraction"] >= gates["min_records_with_span_confusables"],
         f"records with span confusables {report['records_with_span_confusables_fraction']}"),
        (low <= report["hotword_confusables_per_hotword"] <= high,
         f"hotword confusables per hotword {report['hotword_confusables_per_hotword']} outside [{low}, {high}]"),
        *((v <= gates["max_forbidden"], f"{v} confusables are {k}") for k, v in forbidden.items()),
    ]
    return [m for ok, m in checks if not ok], report


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--recipe", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=32)
    parser.add_argument("--out", type=Path, help="write here instead of the version directory (no registration)")
    parser.add_argument("--dump-pairs", type=Path, help="write each word's next DUMP unjudged candidates and stop")
    parser.add_argument("--build-commit", help="pushed audio-data-contract commit holding this script and the recipe")
    args = parser.parse_args()
    recipe = yaml.safe_load(args.recipe.read_text())
    recipe["recipe_file"] = args.recipe.name
    recipe["version"] = f"{recipe['source']['parent']}-{recipe['version_suffix']}"
    target = args.out or DATASETS / recipe["dataset_id"] / "versions" / recipe["version"]
    if target.exists() and not args.dump_pairs:
        raise FileExistsError(f"refusing to replace: {target}")

    heldout_words = [w.strip() for p in recipe["heldout"]["files"] for w in Path(p).read_text(encoding="utf-8").splitlines() if w.strip()]
    heldout = heldout_forms(heldout_words)
    labels = load_labels(recipe)
    rows, label_stats = load_rows(recipe, labels)
    print(f"labels: {dict(label_stats)}", file=sys.stderr)
    vocab, counts = term_vocabulary(recipe, labels, heldout)
    segmenter = Segmenter(recipe["spans"])
    hot_queries = sorted({h for _, _, hs in rows for h in hs})
    span_queries = sorted({w for sup, _, hs in rows for _, w in segmenter.spans(sup["text"], hotword_positions(sup["text"], hs))})
    limits = {int(k): v for k, v in recipe["sound"]["max_cost"].items()}
    mined = mine(vocab, counts, sorted(set(hot_queries) | set(span_queries)), limits, args.workers)
    table = load_table(recipe["neighbors"]["table"], set(hot_queries) | set(span_queries))
    print(f"vocabulary {len(vocab)}, heldout forms {len(heldout)}; queries: hotwords {len(hot_queries)}, spans "
          f"{len(span_queries)}; sound hits {sum(1 for v in mined.values() if v)}, table rows {len(table)}", file=sys.stderr)

    reasons = {"same_entity": "e_synonym", "variant": "c_wordform_llm", "garbled": "d_garbage_llm"}
    judged = {}
    for path in recipe.get("judgements") or []:
        for row in iter_jsonl(Path(path)):
            key = (row["word"], row["candidate"])
            judged[key] = judged.get(key) or reasons.get(row["verdict"], "")
    require_judged = bool(judged) and not args.dump_pairs
    drops = Counter()
    drops["examples"] = defaultdict(list)
    lists = candidate_lists(hot_queries, mined, table, heldout, judged, require_judged, drops, "")
    span_lists = candidate_lists(span_queries, mined, table, heldout, judged, require_judged, drops, "span_")
    examples = drops.pop("examples")
    if args.dump_pairs:
        args.dump_pairs.mkdir(parents=True, exist_ok=True)
        for name, queries, ls, need in (("hotword", hot_queries, lists, recipe["confusables_per_word"]),
                                        ("span", span_queries, span_lists, 1)):
            dump = []
            for w in queries:
                seen = [c for c, _ in ls.get(w, []) if (w, c) in judged]
                new = [c for c, _ in ls.get(w, []) if (w, c) not in judged][:DUMP]
                if new and len(seen) < need:
                    dump.append({"word": w, "candidates": new})
            write_jsonl(args.dump_pairs / f"candidates-{name}.jsonl.gz", dump)
            print(f"{name}: candidates of {len(dump)} words ({sum(len(d['candidates']) for d in dump)} pairs)", file=sys.stderr)
        return

    records, index, row_drops = build(recipe, rows, lists, span_lists, segmenter)
    failures, report = quality_check(recipe, records, heldout, label_stats["with_hotwords"])
    report["labels"] = dict(label_stats)
    report["row_drops"] = row_drops
    report["candidate_filter"] = {"counts": {k: v for k, v in sorted(drops.items())}, "examples": dict(examples)}
    rng = random.Random(recipe["seed"])
    with_any = [r for r in records if r["metadata"]["confusable_hotwords"]]
    report["samples"] = [{"id": r["id"], "text": r["target"], "hotwords": r["hotwords"],
                          "confusable_hotwords": r["metadata"]["confusable_hotwords"],
                          "confusable_kinds": r["metadata"]["confusable_kinds"],
                          "confusable_targets": r["metadata"]["confusable_targets"]}
                         for r in rng.sample(with_any, min(SAMPLES, len(with_any)))]
    print(yaml.safe_dump({k: v for k, v in report.items() if k not in ("samples", "candidate_filter")},
                         allow_unicode=True, sort_keys=False), file=sys.stderr)
    used = sorted({h for r in records for h in r["hotwords"]})
    used_spans = sorted({t for r in records for c, t in r["metadata"]["confusable_targets"].items()
                         if r["metadata"]["confusable_kinds"][c].startswith("span_")})
    write_jsonl(target / "records" / "train.jsonl.gz", records)
    write_jsonl(target / "audio_index" / "audio-index.jsonl.gz", sorted(index.values(), key=lambda e: e["cut_id"]))
    write_jsonl(target / "labels" / "hotword-labels.jsonl.gz",
                [{"id": i, "hotwords": labels[i].get("hotwords_in_text", labels[i]["hotwords"]), "extracted": labels[i].get("extracted")}
                 for i in sorted(labels)])
    write_jsonl(target / "mined" / "confusables.jsonl.gz",
                [{"term": w, "kind": "hotword", "candidates": [{"confusable": c, "kind": k} for c, k in lists.get(w, [])]} for w in used]
                + [{"term": w, "kind": "span", "candidates": [{"confusable": c, "kind": k} for c, k in span_lists.get(w, [])]} for w in used_spans])
    (target / "qc.yaml").write_text(yaml.safe_dump({"passed": not failures, "failures": failures, **report},
                                                   allow_unicode=True, sort_keys=False))
    (target / "state.json").write_text(json.dumps({
        "schema_version": "dataset-state/1.0", "dataset_id": recipe["dataset_id"], "version": recipe["version"],
        "state": "prepared", "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "error": None,
        "metadata": {"owner": "mingdong", "records": report["records"]},
    }, indent=1, ensure_ascii=False) + "\n")
    if failures:
        sys.exit("QC failed, not registered:\n  " + "\n  ".join(failures))
    if not args.out:
        es_train.register([declaration(recipe, target, report, len(vocab), args.build_commit)],
                          REPO / "catalog" / recipe["catalog"])


def declaration(recipe, out, report, vocabulary_size, build_commit=None):
    parent = f"{recipe['dataset_id']}@{recipe['source']['parent']}"
    labelled_on = recipe["labels"].get("labelled_on")
    carried = ""
    if labelled_on:
        lab = report["labels"]
        carried = (f"热词是在 {labelled_on['version']} 的文本上标的；父版本改了文字的 {lab.get('rewritten', 0):,} 行沿用原标注，"
                   f"只留仍原样出现在新文本里的词（{lab['words_not_in_text']:,} 个词不再出现，{lab.get('rewritten_left_out', 0):,} 行因此没有热词、不收；"
                   f"labels/hotword-labels.jsonl.gz 里这些行的 hotwords 也只列新文本里的词，extracted 是模型原始输出）。"
                   f"父版本评测隔离名单里的行不收（{lab.get('in_exclude_list', 0):,} 行）。")
    build = {}
    if build_commit:
        build = {"build": {
            "repo": "https://github.com/amphionspace/audio-data-contract", "commit": build_commit,
            "script": "scripts/hotword_bench/build_zh_train_hotwords.py",
            "command": f"python scripts/hotword_bench/build_zh_train_hotwords.py --recipe scripts/hotword_bench/{recipe['recipe_file']} --build-commit <commit>",
            "seed": recipe["seed"], "determinism": "exact",
            "note": "给定配方里的热词标注和 LLM 判定文件逐字节确定（每行的随机数按 seed 和记录 ID 取）；标注和判定由 LLM 生成，不保证逐字节复现。",
        }}

    def artifact(name, kind, path, metadata=None):
        row = {"name": name, "kind": kind, "root_alias": ROOT_ALIAS, "relative_path": str(path.relative_to(DATA_ROOT)),
               "expected_bytes": path.stat().st_size, "sha256": sha256_file(path)}
        return {**row, "metadata": metadata} if metadata else row

    keys = ("records", "duration_hours", "hotwords", "records_with_hotword_confusables",
            "records_with_hotword_confusables_fraction", "hotword_confusables", "hotword_confusables_per_hotword",
            "records_with_span_confusables", "records_with_span_confusables_fraction", "span_confusables",
            "span_confusables_per_record", "confusables_by_kind")
    statistics = {k: report[k] for k in keys}
    statistics["rows_labelled"] = report["labels"]["labelled"]
    statistics["rows_with_hotwords"] = report["labels"]["with_hotwords"]
    statistics["duration_basis"] = "sum of supervision durations"
    c = Counter()
    for k, v in report["candidate_filter"]["counts"].items():
        c[k.split(":")[-1]] += v
    return {
        "schema_version": "dataset-catalog/2.0", "dataset_id": recipe["dataset_id"], "version": recipe["version"],
        "languages": ["zh"], "tasks": ["asr_hotwords"], "aliases": [], "derived_from": parent,
        "artifacts": [
            artifact("preparation_state", "dataset-state", out / "state.json"),
            artifact("train", "audio-records", out / "records" / "train.jsonl.gz", {"record_count": report["records"]}),
            artifact("audio_index", "audio-index", out / "audio_index" / "audio-index.jsonl.gz",
                     {"record_count": report["records"], "audio": f"source files of {parent}, not copied"}),
            artifact("hotword_labels", "jsonl-metadata", out / "labels" / "hotword-labels.jsonl.gz",
                     {"record_count": report["labels"]["labelled"],
                      "description": "全部送标的行（含没有热词的）：id、hotwords（模型抽取并在文本中出现的词）、extracted（模型原始输出）"}),
            artifact("confusables", "jsonl-metadata", out / "mined" / "confusables.jsonl.gz"),
            artifact("qc", "quality-report", out / "qc.yaml", {"passed": True}),
        ],
        "splits": {"train": {"artifacts": {"records": ["train"], "audio_index": ["audio_index"],
                                           "preparation_state": ["preparation_state"]},
                             "statistics": statistics, "provenance": {"preparation_status": "prepared"}}},
        "recipe_parameters": {
            "row_selection": recipe["selection"],
            "hotword_labels": recipe["labels"]["method"],
            "confusables_per_word": recipe["confusables_per_word"],
            "span_confusables_per_row": recipe["span_confusables_per_row"],
            "sound_max_cost": recipe["sound"]["max_cost"],
            "vocabulary": f"{vocabulary_size} terms: training hotword labels (>= {recipe['vocabulary']['min_candidate_count']} rows), minus every held-out gold word",
            "neighbor_table": recipe["neighbors"]["table"],
            "span_segmentation": {k: recipe["spans"][k] for k in ("dictionary", "min_freq", "stop_top", "function_chars")},
            "llm_judgements": recipe.get("judgements") or [],
        },
        "provenance": {
            "preparation_status": "prepared", "owner": "mingdong",
            "description": cjk_join(f"""{parent} 口语录音里有热词的行（{report['records']:,} 条，{report['duration_hours']:,} h）的热词训练版本。
                选句：按录音统计含语气词或口头禅（啊、呃、嗯、吧、呢、就是、然后、那个等）的句子占比，取占比不低于 0.3 的录音（播客、访谈、热线、影视对白，不含新闻播报和朗读），
                每段录音最多 100 句、每句至少 10 个汉字，随机取 {report['labels']['labelled']:,} 句送标；文本沿用父版本（保留语气词和数字写法，不书面化），v6 的评测隔离名单里的行不选。
                热词：Qwen3.8-27B 用 amphiondata 的 extract_hotword 提示词抽取（12 句一请求，不复核，同 hotwords-v1），只保留文本里出现的词，{report['labels']['with_hotwords']:,} 句有热词。{carried}
                metadata.confusable_hotwords 是两类干扰词，metadata.confusable_kinds 标明类别和来源，metadata.confusable_targets 记它模仿的词：
                (a) 热词的近似词（sound / neighbor），每个热词最多 {recipe['confusables_per_word']} 个，{report['hotword_confusables']:,} 个；
                (b) 句中非热词片段的近似词（span_sound / span_neighbor），片段是按 jieba 词典最大匹配切出的 2–4 字词（去掉最常用的 {recipe['spans']['stop_top']} 个词和含虚词字的词），
                每句最多 {recipe['span_confusables_per_row']} 个片段、每个片段 1 个（从最近的 3 个里随机取），{report['span_confusables']:,} 个。
                两类候选都是术语而不是普通词：sound 为拼音近似的训练热词（各训练集热词标注里至少出现在两行的词，{vocabulary_size:,} 个；同音不同字保留，声调、平翘舌、前后鼻音、n/l 按代价计），
                neighbor 为检索器文本近邻表 zh.tsv。规则删去评测正确词 {c['heldout_gold']:,} 个、文字混杂 {c['d_garbage']:,} 个、只差简繁写法的 {c['b_trad_simp']:,} 个、只差标点空格大小写的 {c['b_format']:,} 个、
                互相包含的 {c['a_contains']:,} 个、缩写 {c['e_abbreviation']:,} 个；LLM 判为同指或同义的 {c['e_synonym']:,} 个、同一个词换形式的 {c['c_wordform_llm']:,} 个、不是真实词的 {c['d_garbage_llm']:,} 个，
                没判过的 {c['unjudged']:,} 个不用（候选次数）。逐行再删与本行热词相同或出现在本行文本里的。评测正确词（{'、'.join(recipe['heldout']['datasets'])}）不进候选，重叠 0。
                录音不复制，audio_index 指向父版本的源文件。open-audio-llm-b2 第十轮热词抗干扰实验（Flow AF-474）要求。质检与 20 条样例见 qc.yaml。"""),
            "sources": [parent, *[f"{d} (gold words excluded)" for d in recipe["heldout"]["datasets"]], recipe["neighbors"]["table"]],
            "run_dir": recipe["run_dir"],
            "scripts": ["scripts/hotword_bench/build_zh_train_hotwords.py", "scripts/hotword_bench/judge_confusables.py",
                        "scripts/ts_hotwords/label_hotwords.py", f"scripts/hotword_bench/{recipe['recipe_file']}",
                        f"{recipe['run_dir']}/select_rows.py"],
            "limitations": cjk_join("""口语判定按语气词占比，是启发式；热词为 LLM 抽取、未经人工核对；近音按拼音推出（多音字靠 pypinyin 词组判断），不是声学相似度；
                片段切词用 jieba 词典最大匹配，不是分词模型；同义、变形与乱码靠 LLM 判断，会有漏网。"""),
            **build,
            **recipe.get("provenance", {}),
        },
    }


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Eval isolation of the ru/ja/ko/id/th training versions @ <lang>-train-v1-20261203 under open-audio-llm PR #175 (as
../ar-train-20261128/scripts/eval_isolation.py and adc scripts/eval_overlap/check_text.py): training rows whose final text is
a test reference after norm() (NFKC, lower case, every non-word character removed, spaces too; byte-identical to PR #175, so
Thai vowel and tone marks go too) are listed as train_exclude_records; the version keeps them.

A reference counts when it is long enough by PR #175's own rule (check_text.long_enough: 8 characters if it has kana or kanji,
else 6 words) OR by the language's rule, so the list is never smaller than what PR #175 / check_text.py find:
- ru, id: 5 words. 6 English words are 5.3 Russian / 5.4 Indonesian words on FLEURS parallel sentences (no articles), as ar
  took 5 for its clitics.
- ja: 8 characters, PR #175's CJK rule itself (kana and kanji are in its CJK class).
- ko: 10 characters after norm(). Hangul is not in PR #175's CJK class, so the loader counts eojeol (6), which carry particles
  and make a reference count only from about 9 English words; 10 Hangul syllables = 8 Chinese characters on FLEURS parallel
  sentences (2.15 vs 1.64 per English word).
- th: 20 characters after norm(). Thai has no word spaces, so a 6-"word" rule almost never counts a Thai sentence; 20 base
  letters (norm() drops the marks) = 8 Chinese characters on FLEURS parallel sentences (4.22 vs 1.64 per English word).
report.json also holds a sweep: training rows matched at other thresholds, to show the choice does not hinge on a cliff.

Test side (each expected set must yield references, or the run fails): every <lang>-eval-v1-20261203 eval source split
(CV 24.0 / 17.0 dev+test, FLEURS test, Golos, GigaSpeechBench, GigaSpeech 2 id/th test (+th dev), Zeroth-Korean test +
heldout), CV 17.0 test tsv (+ dev where on disk: id, th), multilingual_asr_bench v2 slices of the language, the eval sets @ <lang>-v1-20261203 (TS,
farfield, handover, noise, shortseg, singing, cross-lingual, babble; hotword_bench and ts_asr_hotwords once built): each
target utterance (metadata.target_utts), the babble utterance, and the record target; plus every built-in amphion-eval eval set
as of 2026-11-28 (contamination-20261128/eval-refs.pkl, PR #175 thresholds, = eval_overlap@oal-text-v1-20261128).
Training side: the final supervisions of finalize_ml.py; IDs as the loader matches lhotse splits, <dataset>@<version>:train:<id>.

    python ml_eval_isolation.py LANG [SOURCE ...] [--dry-run DIR]
-> <run>/eval-isolation/<lang>/<source>.json, matches/<dataset>@<version>.jsonl (id, eval sets), test-side.json
"""

import argparse
import csv
import glob
import json
import os
import pickle
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finalize_ml import SOURCES, R, iter_jsonl, sha256
from ml_eval_text import BENCH, BENCH_SLICES

DS = Path("/workspace/data/datasets")
EVAL_REFS = Path("/workspace/workspace/mingdong/data/amphiondata/contamination-20261128/eval-refs.pkl")
NON_WORD = re.compile(r"[\W_]+")
CJK = re.compile(r"[぀-ヿ㐀-鿿豈-﫿]")  # check_text.py / PR #175
OWN = {"ru": ("words", 5), "id": ("words", 5), "ja": ("chars", 8), "ko": ("chars", 10), "th": ("chars", 20)}
SWEEP = {"words": [3, 4, 5, 6, 8], "chars": [4, 6, 8, 10, 12, 15, 20, 25, 30]}
EVAL_SETS = ["ts_asr_benchmark", "ts_asr_farfield", "ts_asr_handover", "ts_asr_noise", "ts_asr_shortseg", "ts_asr_singing",
             "ts_asr_crosslingual", "asr_babble_bench", "hotword_bench", "ts_asr_hotwords"]
OPTIONAL = {"hotword_bench", "ts_asr_hotwords"}  # built after the GPU labels; their texts come from the eval sources above
EXPECTED_SOURCES = {  # eval-source dataset -> splits that must be read
    "ru": {"common_voice_ru": ["dev", "test"], "fleurs_ru": ["test"], "golos": ["crowd", "farfield"]},
    "ja": {"common_voice_ja": ["dev", "test"], "fleurs_ja": ["test"], "gigaspeech_bench": ["test"]},
    "ko": {"common_voice_ko": ["dev", "test"], "fleurs_ko": ["test"], "gigaspeech_bench": ["test"],
           "zeroth_korean": ["test", "heldout"]},
    "id": {"common_voice_id": ["dev", "test"], "fleurs_id": ["test"], "gigaspeech2_id": ["test"], "gigaspeech_bench": ["test"]},
    "th": {"common_voice_th": ["dev", "test"], "fleurs_th": ["test"], "gigaspeech2_th": ["dev", "test"], "gigaspeech_bench": ["test"]},
}


def norm(text):
    return NON_WORD.sub("", unicodedata.normalize("NFKC", text or "").lower())


def pr175(text):
    """check_text.long_enough (open-audio-llm PR #175)."""
    if CJK.search(text):
        return len(norm(text)) >= 8
    return len(text.split()) >= 6


def measure(text, lang):
    return len(text.split()) if OWN[lang][0] == "words" else len(norm(text))


def long_enough(text, lang):
    return pr175(text) or measure(text, lang) >= OWN[lang][1]


def test_sets(lang):
    """{set name: [texts]}; fails when an expected set reads nothing."""
    sets = defaultdict(list)
    found = set()
    for path in sorted(glob.glob(str(DS / f"*/versions/{lang}-eval-v1-20261203/manifests/*_supervisions_*.jsonl.gz"))):
        dataset = Path(path).parts[-5]
        split = Path(path).name.split("_supervisions_")[1].removesuffix(".jsonl.gz")
        sets[f"{dataset}@{lang}-eval-v1-20261203:{split}"] += [r.get("text") or "" for r in iter_jsonl(path)]
        found.add((dataset, split))
    missing = [(d, s) for d, splits in EXPECTED_SOURCES[lang].items() for s in splits if (d, s) not in found]
    assert not missing, f"{lang}: eval sources not found: {missing}"
    csv.field_size_limit(sys.maxsize)
    for split in ("dev", "test"):  # CV 17.0: test on disk for every language, dev only for id / th
        path = DS / f"common_voice_{lang}/source/hf-8262c16bf297/transcript/{lang}/{split}.tsv"
        if split == "dev" and not path.exists():
            continue
        with open(path, encoding="utf-8", newline="") as stream:
            sets[f"common_voice_{lang}@hf-8262c16bf297:{split}"] += [
                r["sentence"] for r in csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE)]
    for s in BENCH_SLICES[lang]:
        sets[f"multilingual_asr_bench@v2-20261110:{s}"] += [r.get("target") or "" for r in iter_jsonl(BENCH / f"{s}.jsonl.gz")]
    for name in EVAL_SETS:
        files = sorted(glob.glob(str(DS / f"{name}/versions/{lang}-v1-20261203/records/*.jsonl.gz")))
        if not files:
            assert name in OPTIONAL or (name == "ts_asr_crosslingual" and lang == "ko"), f"{lang}: no records of {name}"
            continue
        for path in files:
            for r in iter_jsonl(path):
                m = r.get("metadata") or {}
                texts = [u.get("text") for u in m.get("target_utts") or []]
                texts.append((m.get("utterance") or {}).get("text") if isinstance(m.get("utterance"), dict) else None)
                texts.append(r.get("target") if isinstance(r.get("target"), str) else None)
                sets[f"{name}@{lang}-v1-20261203"] += [t for t in texts if t]
        sets.setdefault(f"{name}@{lang}-v1-20261203", [])  # singing, ko shortseg: every record has no target (absent / nonspeech)
    empty = [k for k, v in sets.items() if not any(v) and k.split("@")[0] not in EVAL_SETS]
    assert not empty, f"{lang}: test sets with no text: {empty}"
    return sets


def references(lang):
    """(refs: norm -> set names, all_refs: norm -> (words, chars, pr175) for the sweep, test-side stats)."""
    refs, sizes, stats = defaultdict(set), {}, {}
    for name, texts in test_sets(lang).items():
        long = 0
        for t in texts:
            k = norm(t)
            if not k:
                continue
            prev = sizes.get(k, (0, 0, False))
            sizes[k] = (max(prev[0], len(t.split())), len(k), prev[2] or pr175(t))
            if long_enough(t, lang):
                refs[k].add(name)
                long += 1
        stats[name] = {"texts": len(texts), "long_enough": long}
    aeval = pickle.loads(EVAL_REFS.read_bytes())
    for k, names in aeval.items():
        refs[k] |= {f"amphion-eval {n}" for n in names}
    stats["amphion-eval built-in eval sets (eval-refs.pkl, 2026-11-28)"] = {"references": len(aeval)}
    return refs, sizes, stats


def check(lang, source, refs, sizes, report_dir):
    fin = json.loads((report_dir / f"finalize/{lang}/{source}.json").read_text())
    path = fin["files"]["supervisions"]["file"]
    assert sha256(path) == fin["files"]["supervisions"]["sha256"], f"{path} changed after finalize"
    dataset, ver = fin["dataset"], fin["version"]
    kind, own = OWN[lang]
    n, hits, by_eval = 0, [], Counter()
    sweep = Counter()
    for r in iter_jsonl(path):
        n += 1
        k = norm(r["text"])
        if k in sizes:
            words, chars, default = sizes[k]
            value = words if kind == "words" else chars
            for x in SWEEP[kind]:
                sweep[f"{kind} >= {x} (or PR #175)"] += default or value >= x
        if k in refs:
            hits.append({"id": f"{dataset}@{ver}:train:{r['id']}", "eval": sorted(refs[k]), "text": r["text"]})
            by_eval.update(refs[k])
    out = report_dir / f"eval-isolation/{lang}"
    (out / "matches").mkdir(parents=True, exist_ok=True)
    match_path = out / f"matches/{dataset}@{ver}.jsonl"
    with open(match_path, "w", encoding="utf-8") as stream:
        stream.writelines(json.dumps(h, ensure_ascii=False) + "\n" for h in hits)
    report = {"dataset": dataset, "version": ver, "supervisions": path, "supervisions_sha256": fin["files"]["supervisions"]["sha256"],
              "records": n, "matched": len(hits), "share": round(len(hits) / max(n, 1), 6), "matches": str(match_path),
              "by_eval": dict(by_eval.most_common()), "sweep_training_rows_matched": dict(sweep),
              "rule": f"PR #175 norm; reference counts if PR #175 long_enough (CJK >= 8 chars, else >= 6 words) or "
                      f"{kind} >= {own}"}
    assert n == fin["records"], (source, n, fin["records"])
    (out / f"{source}.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n")
    print(lang, source, json.dumps({k: report[k] for k in ("records", "matched", "sweep_training_rows_matched")},
                                   ensure_ascii=False), flush=True)
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("lang", choices=sorted(SOURCES))
    ap.add_argument("sources", nargs="*")
    ap.add_argument("--dry-run", type=Path)
    args = ap.parse_args()
    report_dir = args.dry_run / "run" if args.dry_run else R
    sources = args.sources or [s for s in SOURCES[args.lang] if (report_dir / f"finalize/{args.lang}/{s}.json").exists()]
    refs, sizes, stats = references(args.lang)
    out = report_dir / f"eval-isolation/{args.lang}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "test-side.json").write_text(json.dumps({"language": args.lang, "rule": OWN[args.lang], "references": len(refs),
                                                   "sets": stats}, ensure_ascii=False, indent=1) + "\n")
    for source in sources:
        check(args.lang, source, refs, sizes, report_dir)


if __name__ == "__main__":
    main()

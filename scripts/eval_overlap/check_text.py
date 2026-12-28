#!/usr/bin/env python3
"""Same-sentence eval isolation check for a version about to be registered (catalog/README.md, 评测隔离).

Compare normalized whole sentences, including single-word non-CJK prompts. Keep the original
eight-character CJK minimum. Arabic marks and common spelling variants are folded for isolation only.

- ``train``: a training version. The eval side is every evaluation entry of amphion-eval's built-in eval sets
  (``--eval-sets``, ``src/amphion_eval/defaults/eval-sets``). Per split, it prints how many records have an eval
  reference as their text, and from which eval sets. It writes ``OUT/<dataset>@<version>@<split>.txt`` with the
  record ids. Register that list in the version as a ``record-id-list`` artifact and give the counts in provenance;
  recipes use it as ``exclude_records``.
- ``eval``: an eval split. The training side is the ``train:`` sources of the given data configs. It prints the share
  of the split's records whose sentence occurs in that training text, and writes ``OUT/<dataset>@<version>@<split>.txt``
  with the seen ids, for a clean-subset report.

Record ids are the ones the open-audio-llm loader matches: records keep their ``id``; splits built from lhotse
supervisions or cuts use ``<dataset>@<version>:<split>:<supervision id>``.

    python scripts/eval_overlap/check_text.py train CATALOG DATASET VERSION --roots ROOTS --eval-sets DIR --out OUT \
        [--split S ...] [--workers N]
    python scripts/eval_overlap/check_text.py eval CATALOG DATASET VERSION --split S --roots ROOTS \
        --configs CONFIG ... --out OUT [--workers N]
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import unicodedata
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import yaml

from audio_data_contract import load_catalog, resolve_split

MIN_CHARS = 8
ARABIC_FOLD = str.maketrans(
    "أإآٱىةکی٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "اااايهكي01234567890123456789", "ـ"
)
CJK = re.compile(r"[぀-ヿ㐀-鿿豈-﫿]")
NON_WORD = re.compile(r"[\W_]+")
TEXT_TASKS = {
    "asr",
    "ts_asr",
    "asr_hotwords",
    "context_correction",
    "hotwords",
    "sot",
    "ts_sot",
    "speech_translation",
}
_STATE: dict = {}


def norm(text: str | None) -> str:
    text = unicodedata.normalize("NFKC", text or "").lower()
    return NON_WORD.sub("", text.translate(ARABIC_FOLD))


def long_enough(text: str) -> bool:
    if CJK.search(text):
        return len(norm(text)) >= MIN_CHARS
    return bool(norm(text))


def record_text(row: dict) -> str:
    target = row.get("target")
    if isinstance(target, str):
        return target
    if isinstance(target, dict):
        return target.get("text") or ""
    return (row.get("labels") or {}).get("text") or ""


def _jsonl(path: Path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def read_texts(key: tuple[str, str, str]):
    """(record id, text) of one split: records, else lhotse supervisions, else the supervisions inside lhotse cuts."""
    catalog, roots = _STATE["catalog"], _STATE["roots"]
    prefix = f"{key[0]}@{key[1]}:{key[2]}:"
    for path in resolve_split(catalog, *key, "records", roots):
        for row in _jsonl(path):
            yield row["id"], record_text(row)
    for path in resolve_split(catalog, *key, "supervisions", roots):
        for row in _jsonl(path):
            yield prefix + row["id"], row.get("text") or ""
    for path in resolve_split(catalog, *key, "cuts", roots):
        for cut in _jsonl(path):
            for sup in cut.get("supervisions") or ():
                yield prefix + sup["id"], sup.get("text") or ""


def _init(catalog_dir: str, roots_path: str, refs: dict | None = None):
    _STATE["catalog"] = load_catalog(Path(catalog_dir))
    _STATE["roots"] = json.loads(Path(roots_path).read_text())
    _STATE["refs"] = refs


def _references(key):
    try:
        return key, [norm(t) for _, t in read_texts(key) if t and long_enough(t)], None
    except (
        KeyError,
        OSError,
        ValueError,
    ) as e:  # e.g. a version the registry lacks: reported, not fatal
        return key, [], f"{type(e).__name__}: {e}"[:300]


def _matches(key):
    """(record id, normalized text, refs value) of the split's records whose text is in refs."""
    refs = _STATE["refs"]
    try:
        return (
            key,
            [(rid, k, refs[k]) for rid, t in read_texts(key) if (k := norm(t)) in refs],
            None,
        )
    except (KeyError, OSError, ValueError) as e:
        return key, [], f"{type(e).__name__}: {e}"[:300]


def eval_entries(eval_sets: Path) -> dict[tuple[str, str, str], str]:
    out = {}
    for f in sorted(eval_sets.glob("*/*@*/eval-set.yaml")):
        spec = yaml.safe_load(f.read_text())
        for e in spec.get("evaluation") or []:
            if e.get("task") in TEXT_TASKS or spec.get("task") == "asr":
                out[(e["dataset_id"], str(e["version"]), e["split"])] = (
                    f.parent.relative_to(eval_sets).as_posix()
                )
    return out


def write_ids(out: Path, key, ids) -> Path:
    path = out / ("@".join(key).replace("/", "_") + ".txt")
    path.write_text("".join(i + "\n" for i in ids), encoding="utf-8")
    return path


def check_train(args, catalog) -> dict:
    spec = catalog.get(args.dataset, args.version)
    splits = args.split or list(spec.splits)
    entries = eval_entries(Path(args.eval_sets))
    refs, unreadable = defaultdict(set), {}
    with ProcessPoolExecutor(
        args.workers, initializer=_init, initargs=(args.catalog, args.roots)
    ) as pool:
        for key, texts, err in pool.map(_references, entries):
            for t in texts:
                refs[t].add("@".join(key))
            if err:
                unreadable["@".join(key)] = err
    _init(args.catalog, args.roots, refs)
    report = {
        "eval_entries": len(entries),
        "references": len(refs),
        "unreadable_eval_entries": unreadable,
        "splits": {},
    }
    for split in splits:
        key = (args.dataset, args.version, split)
        _, hits, err = _matches(key)
        if err:
            raise RuntimeError(f"{'@'.join(key)}: {err}")
        by_eval = Counter(e for *_, es in hits for e in es)
        report["splits"][split] = {
            "matched": len(hits),
            "top_eval": by_eval.most_common(5),
            "list": str(write_ids(args.out, key, [rid for rid, *_ in hits]))
            if hits
            else None,
        }
    return report


def check_eval(args, catalog) -> dict:
    key = (args.dataset, args.version, args.split[0])
    _init(args.catalog, args.roots)
    rows = [(rid, norm(t)) for rid, t in read_texts(key) if t and long_enough(t)]
    refs = {t: True for _, t in rows}
    train = sorted(
        {
            (s["dataset_id"], str(s["version"]), s["split"])
            for c in args.configs
            for s in (yaml.safe_load(Path(c).read_text()) or {}).get("train") or []
        }
    )
    found, sources, unreadable = set(), Counter(), {}
    with ProcessPoolExecutor(
        args.workers, initializer=_init, initargs=(args.catalog, args.roots, refs)
    ) as pool:
        for src, hits, err in pool.map(_matches, train):
            texts = {k for _, k, _ in hits}
            found |= texts
            sources["@".join(src)] = len(texts)
            if err:
                unreadable["@".join(src)] = err
    seen = [rid for rid, t in rows if t in found]
    path = write_ids(args.out, key, seen)
    return {
        "records_long_enough": len(rows),
        "seen": len(seen),
        "seen_share": round(len(seen) / max(len(rows), 1), 4),
        "training_sources": len(train),
        "unreadable_training_sources": unreadable,
        "top_training_sources": sources.most_common(5),
        "list": str(path),
    }


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("mode", choices=["train", "eval"])
    p.add_argument("catalog")
    p.add_argument("dataset")
    p.add_argument("version")
    p.add_argument("--split", action="append")
    p.add_argument("--roots", required=True)
    p.add_argument("--eval-sets")
    p.add_argument("--configs", nargs="+")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--workers", type=int, default=16)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    catalog = load_catalog(Path(args.catalog))
    if args.mode == "train":
        if not args.eval_sets:
            p.error("train needs --eval-sets")
        report = check_train(args, catalog)
    else:
        if not args.configs or not args.split or len(args.split) != 1:
            p.error("eval needs one --split and --configs")
        report = check_eval(args, catalog)
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

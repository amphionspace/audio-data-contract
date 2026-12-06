#!/usr/bin/env python3
"""Fault-injection run dirs for the finalize_ml -> ml_eval_isolation -> register_ml dry run (CPU, scratch only): the real data
has no eval-speaker row and no PR #175 hit, so the drop / list / fail paths are exercised on altered copies of two small ko
sources. Real files are only read (clean/, inputs/ and finals reports are symlinked or copied).

- f1 (fleurs_ko, must fail QC): a row whose text (input and finals) is a ko eval sentence, one with Cyrillic in it, one whose
  finals text is the punctuation-free clean output, one row with no label, one label made on other text.
- f2 (common_voice_ko, must pass and list): a row whose text is a Zeroth-Korean heldout sentence (not in eval-text, so only the
  PR #175 isolation finds it), a row of a CV ko dev/test speaker, a row of speaker zeroth_korean:104.
- f3: eval-speakers/ko.txt without the zeroth_korean:* lines, for running f2 again: the Zeroth QC must fail.

    python ml_dryrun_faults.py OUT   -> OUT/f1/src, OUT/f2/src (run dirs for finalize_ml.py --run-dir), OUT/f3-speakers.txt
"""

import gzip
import json
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finalize_ml import EVAL_SPEAKERS, R, iter_jsonl, stub_words
from ml_eval_text import eval_sentences, plain
from prepare_text_ml import tidy

D = Path("/workspace/data/datasets")


def write_gz(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as stream:
        stream.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


def build(out, source, edit_rows, edit_finals, edit_labels):
    src = out / "src"
    clean = R / f"clean/full-ko-{source}"
    (src / "clean").mkdir(parents=True, exist_ok=True)
    (src / "inputs").mkdir(exist_ok=True)
    os.symlink(R / "inputs/ko", src / "inputs/ko")
    cdir = src / f"clean/full-ko-{source}"
    cdir.mkdir()
    shutil.copy(clean / "run_manifest.json", cdir / "run_manifest.json")
    annotated = [r for r in iter_jsonl(clean / f"{source}_supervisions.jsonl.gz")]
    edit_rows(annotated)
    write_gz(cdir / f"{source}_supervisions.jsonl.gz", annotated)
    finals = list(iter_jsonl(R / f"finals/ko/{source}.jsonl.gz"))
    edit_finals(finals, annotated)
    write_gz(src / f"finals/ko/{source}.jsonl.gz", finals)
    shutil.copy(R / f"finals/ko/{source}.report.json", src / f"finals/ko/{source}.report.json")
    labels = [{"id": f"{source}:{f['id']}", "text": f["text"], "language": "ko", "extracted": stub_words(f["text"], "ko"),
               "hotwords": stub_words(f["text"], "ko"), "review": None} for f in finals]
    (src / "hotwords").mkdir()
    with open(src / f"hotwords/in-ko-{source}-00.jsonl", "w", encoding="utf-8") as stream:
        stream.writelines(json.dumps({k: r[k] for k in ("id", "text", "language")}, ensure_ascii=False) + "\n" for r in labels)
    edit_labels(labels)
    with open(src / f"hotwords/labels-ko-{source}-00.jsonl", "w", encoding="utf-8") as stream:
        stream.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in labels)


def main():
    out = Path(sys.argv[1])
    sentences = sorted(eval_sentences("ko"))
    passing = lambda rows: [i for i, r in enumerate(rows) if r["custom"]["clean"]["pass"]]

    # f1: fleurs_ko, faults that must stop registration
    eval_sentence = next(s for s in sentences if len(s) > 12)  # plain() form: still a plain() match as text
    def f1_rows(rows):
        k = passing(rows)
        rows[k[0]]["text"] = eval_sentence
        rows[k[1]]["text"] = rows[k[1]]["text"] + " Москва"

    def f1_finals(finals, rows):
        by_id = {r["id"]: r for r in rows}
        for f in finals[:2]:
            f["text"] = tidy(by_id[f["id"]]["text"])
        clean_out = {r["id"]: r["text"] for r in iter_jsonl(R / "clean/full-ko-fleurs_ko/fleurs_ko_supervisions_clean.jsonl.gz")}
        finals[2]["text"] = clean_out[finals[2]["id"]]  # the punctuation-free clean output

    def f1_labels(labels):
        del labels[3]
        labels[3]["text"] += " 다른 문장"

    build(out / "f1", "fleurs_ko", f1_rows, f1_finals, f1_labels)

    # f2: common_voice_ko, a PR #175 hit, an eval speaker and a Zeroth speaker
    zeroth = next(r["text"] for r in iter_jsonl(D / "zeroth_korean/versions/ko-eval-v1-20261203/manifests/zeroth-ko_supervisions_heldout.jsonl.gz")
                  if plain(r["text"]) not in eval_sentences("ko") and len(r["text"]) > 20)
    cv_speaker = next(s for s in (EVAL_SPEAKERS / "ko.txt").read_text().split() if not s.startswith("zeroth"))
    target = {}

    def f2_rows(rows):
        k = passing(rows)
        rows[k[0]]["text"] = zeroth
        rows[k[1]]["speaker"] = cv_speaker
        rows[k[2]]["speaker"] = "zeroth_korean:104"
        target["id"] = rows[k[0]]["id"]

    def f2_finals(finals, rows):
        for f in finals:
            if f["id"] == target["id"]:
                f["text"] = tidy(zeroth)

    build(out / "f2", "common_voice_ko", f2_rows, f2_finals, lambda labels: None)
    speakers = [s for s in (EVAL_SPEAKERS / "ko.txt").read_text().split() if not s.startswith("zeroth_korean:")]
    (out / "f3-speakers.txt").write_text("\n".join(speakers) + "\n")
    print(json.dumps({"f1 eval sentence": eval_sentence, "f2 zeroth sentence": zeroth, "f2 eval speaker": cv_speaker[:16]},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()

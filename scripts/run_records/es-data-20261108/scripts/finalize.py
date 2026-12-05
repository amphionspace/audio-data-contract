#!/usr/bin/env python3
"""Final supervisions of common_voice_es / mls_es @ es-train-v1-20261108, from the clean, punctuation and hotword runs.

- Clean: amphion-data clean manifests (custom.clean). MLS also drops (custom.clean.pass = false, reason
  "label_mismatch_consensus") a row whose two engines agree (WER <= 10 between them) while both are >= 20 WER from the
  label, and a row whose label holds the Google Books footer; see README "清洗".
- Text: Common Voice keeps its own words and marks, with spacing, the first letter and the final mark tidied (tidy_cv); MLS takes the es-v1 punctuated export, matched by id.
- Hotwords (custom.hotwords): Qwen3.8-27B labels kept when the word occurs in the row text as whole words
  (case-insensitive); custom.hotword_labeling keeps the labeller and raw extraction.
Only clean-pass rows are written, in source order; every file is read back for counts, bytes and sha256.

    python finalize.py   (paths fixed below)
"""

import gzip
import hashlib
import json
import re
import unicodedata
from collections import Counter

import jiwer

R = "/workspace/workspace/mingdong/data/amphiondata/es-data-20261108"
D = "/workspace/data/datasets"
VERSION = "es-train-v1-20261108"
SOURCES = {
    "common_voice_es": {"clean": f"{R}/clean/common_voice_es/cv-es_supervisions_train.jsonl.gz",
                        "results": f"{R}/clean/common_voice_es/workdir/cv-es_supervisions_train/results.jsonl",
                        "out": "cv-es_supervisions_train.jsonl.gz"},
    "mls_es": {"clean": f"{R}/clean/mls_es/mls-spanish_supervisions_train.jsonl.gz",
               "results": f"{R}/clean/mls_es/workdir/mls-spanish_supervisions_train/results.jsonl",
               "punc": f"{D}/mls_es/versions/{VERSION}/mls-spanish_supervisions_train_punc_written.jsonl.gz",
               "out": "mls-spanish_supervisions_train.jsonl.gz"},
}
FOOTER = re.compile(r"google book search|content from google|generated at", re.IGNORECASE)


def iter_jsonl(path):
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def wer_form(text):
    """Lowercase, no accents or marks; the old one-letter words á / ó count as a / o."""
    text = unicodedata.normalize("NFC", (text or "").lower())
    text = re.sub(r"\b([áó])\b", lambda m: {"á": "a", "ó": "o"}[m.group(1)], text)
    text = "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")
    return " ".join(re.sub(r"[^\w\s]", " ", text).split())


def consensus_mismatch(results_path):
    """Ids whose two engines agree with each other but not with the label (MLS rule)."""
    out = set()
    for row in iter_jsonl(results_path):
        hyps = [wer_form((v or {}).get("hypothesis")) for v in row["inference"].values()]
        ref = wer_form(row["text"])
        if len(hyps) == 2 and all(hyps) and ref:
            if min(jiwer.wer(ref, h) for h in hyps) >= 0.2 and jiwer.wer(hyps[0], hyps[1]) <= 0.1:
                out.add(row["id"])
    return out


def tidy_cv(text, counts):
    """Common Voice sentence in the es-v1 written form without changing a word: no space before , ; : . ? ! or after
    ¿ ¡, first letter capitalized, a final . when the sentence has no final . ? ! (about 1.5% of rows need one)."""
    out = re.sub(r"\s+([,;:.?!])", r"\1", " ".join(text.split()))
    out = re.sub(r"([¿¡])\s+", r"\1", out)
    if out[:1].islower() or (out[:1] in "¿¡" and out[1:2].islower()):
        i = 1 if out[:1] in "¿¡" else 0
        out = out[:i] + out[i].upper() + out[i + 1:]
    if not re.search(r"[.?!]$", out):
        out += "."
    counts["cv text tidied"] += out != text
    return out


def whole_word(word, text):
    return re.search(rf"(?<!\w){re.escape(word)}(?!\w)", text, re.IGNORECASE) is not None


def main():
    labels = {r["id"]: r for r in iter_jsonl(f"{R}/hotwords/labels.jsonl")}
    report = {}
    for name, src in SOURCES.items():
        counts = Counter()
        punc = {r["id"]: r["text"] for r in iter_jsonl(src["punc"])} if "punc" in src else None
        mismatch = consensus_mismatch(src["results"]) if name == "mls_es" else set()
        dst = f"{D}/{name}/versions/{VERSION}/{src['out']}"
        hours = 0.0
        with gzip.open(dst, "wt", encoding="utf-8") as out:
            for row in iter_jsonl(src["clean"]):
                counts["source rows"] += 1
                clean = row.setdefault("custom", {}).get("clean") or {}
                if name == "mls_es" and clean.get("pass") and (row["id"] in mismatch or FOOTER.search(row["text"])):
                    clean["pass"] = False
                    clean["reason"] = "label_mismatch_consensus" if row["id"] in mismatch else "label_footer"
                if not clean.get("pass"):
                    counts[f"dropped: {clean.get('reason')}"] += 1
                    continue
                if punc is not None:
                    row["text"] = punc[row["id"]]
                else:
                    row["text"] = tidy_cv(row["text"], counts)
                label = labels.get(f"{name}:{row['id']}")
                words = [w for w in (label or {}).get("hotwords") or [] if whole_word(w, row["text"])]
                counts["hotword dropped: not a whole word"] += len((label or {}).get("hotwords") or []) - len(words)
                row["custom"]["hotwords"] = words
                row["custom"]["hotword_labeling"] = {"labeler": "qwen3.8-27b", "text": (label or {}).get("text"),
                                                     "extracted": (label or {}).get("extracted")}
                counts["kept rows"] += 1
                counts["rows with hotwords"] += bool(words)
                hours += row["duration"] / 3600
                out.write(json.dumps(row, ensure_ascii=False) + "\n")
        n = sum(1 for _ in iter_jsonl(dst))
        with open(dst, "rb") as stream:
            data = stream.read()
        assert n == counts["kept rows"], (name, n, counts["kept rows"])
        report[name] = {"file": dst, "records": n, "hours": round(hours, 2), "bytes": len(data),
                        "sha256": hashlib.sha256(data).hexdigest(), "counts": dict(counts)}
        print(name, report[name], flush=True)
    with open(f"{R}/finalize.json", "w") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()

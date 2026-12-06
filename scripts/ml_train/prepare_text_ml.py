#!/usr/bin/env python3
"""Training text and hotword inputs of one cleaned source of ru/ja/ko/id/th (ml-train-20261203), as pt-train-20261129
prepare_text.py.

Kept rows = custom.clean.pass in the annotated clean input (clean/<name>/<stem>.jsonl.gz, every row with its clean verdict);
the text is that row's own text (the clean output drops punctuation and casing), NFC, whitespace collapsed. Then dropped:
- eval sentences (ml_eval_text.eval_sentences, compared with plain());
- rows with letters outside the language's scripts (SCRIPTS; engine output or subtitles in another script), as ar-5;
- LABEL_STYLE sources (GigaSpeech2 id/th, RuLibriSpeech): labels are lower case with no punctuation (GigaSpeech2 also writes
  numbers as words). Kept rows are those where Qwen3-ASR's output equals the label after the clean's normalisation
  (per_engine_cer 0), and the text is that Qwen output (written form), from workdir/*/results.jsonl. 12-03 share of rows:
  gigaspeech2_id 68%, rulibrispeech_ru 49%.
Clean dirs of a source: clean/full-<lang>-<source>/ or its queue pieces clean/full-<lang>-<source>-NN/.

Writes finals/<lang>/<source>.jsonl.gz {id, text}, finals/<lang>/<source>.report.json, hotword inputs
hotwords/in-<lang>-<source>-NN.jsonl {id: <source>:<id>, text, language} in pieces of PIECE rows, and queue entries
queue/hotwords/<prio>-<lang>-<source>-NN.args "IN OUT" (written last) for node_hotwords_ml.sh.

    python prepare_text_ml.py LANG SOURCE [PRIORITY=50]
"""

import glob
import gzip
import json
import os
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ml_eval_text import eval_sentences, plain

R = Path(__file__).resolve().parent.parent
PIECE = 300000
SCRIPTS = {  # first word of the Unicode name of a letter (after NFKC) allowed in the language's text
    "ru": {"CYRILLIC", "LATIN", "GREEK"},
    "ja": {"HIRAGANA", "KATAKANA", "KATAKANA-HIRAGANA", "CJK", "IDEOGRAPHIC", "LATIN"},  # IDEOGRAPHIC: 々 〆
    "ko": {"HANGUL", "CJK", "IDEOGRAPHIC", "LATIN"},
    "id": {"LATIN"},
    "th": {"THAI", "LATIN"},
}
QWEN = "Qwen3-ASR-1.7B"
LABEL_STYLE = {"gigaspeech2_id", "gigaspeech2_th", "rulibrispeech_ru"}


def other_script(text, lang):
    for ch in unicodedata.normalize("NFKC", text):
        if unicodedata.category(ch).startswith("L") and unicodedata.name(ch, "?").split()[0] not in SCRIPTS[lang]:
            return True
    return False


def tidy(text):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text)).strip()


# th (12-06): GigaSpeech2 th labels (and some OpenDataLab / Emilia2 text) write SARA AM as NIKHAHIT + SARA AA (the NFKC
# form), Qwen writes U+0E33; the clean CER counts them as different, so per_engine_cer 0 dropped nearly every row with
# the vowel (kept GS2 th rows held 0 U+0E33). Thai text is written with U+0E33 (a tone mark may sit between the two).
TH_DIGITS = str.maketrans("๐๑๒๓๔๕๖๗๘๙", "0123456789")


def th_canon(text):
    return re.sub("\u0e4d([\u0e48-\u0e4b]?)\u0e32", lambda m: m.group(1) + "\u0e33", text)


def th_same(label, hyp):
    """th label-style match: equal after NFKC, lower case, Thai digits as ASCII, without punctuation / spaces / format
    characters (vowel and tone marks are kept)."""
    def norm(t):
        t = unicodedata.normalize("NFKC", t or "").lower().translate(TH_DIGITS)
        return "".join(c for c in t if unicodedata.category(c)[0] not in "PZC")
    return bool(hyp) and norm(label) == norm(hyp)


def label_style_text(r, cl, qwen, lang):
    """Qwen output of a label-style row when it reads the label (per_engine_cer 0; th: also th_same), else None."""
    hyp = qwen.get(r["id"])
    if (cl.get("per_engine_cer") or {}).get(QWEN) == 0 or (lang == "th" and th_same(r["text"], hyp)):
        return hyp
    return None


def clean_dirs(lang, source):
    dirs = sorted(glob.glob(f"{R}/clean/full-{lang}-{source}")) + sorted(glob.glob(f"{R}/clean/full-{lang}-{source}-[0-9][0-9]"))
    assert dirs, f"no clean dirs for {lang} {source}"
    for d in dirs:
        assert (Path(d) / "run_manifest.json").exists(), f"{d} not finished"
    return dirs


def annotated(d):
    paths = [p for p in glob.glob(f"{d}/*.jsonl.gz") if not p.endswith("_clean.jsonl.gz")]
    assert len(paths) == 1, paths
    with gzip.open(paths[0], "rt", encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def qwen_text(d):
    out = {}
    for path in glob.glob(f"{d}/workdir/*/results.jsonl"):
        with open(path, encoding="utf-8") as stream:
            for line in stream:
                r = json.loads(line)
                out[r["id"]] = ((r.get("inference") or {}).get(QWEN) or {}).get("hypothesis")
    return out


def main():
    lang, source = sys.argv[1], sys.argv[2]
    prio = int(sys.argv[3]) if len(sys.argv) > 3 else 50
    sentences = eval_sentences(lang)
    counts, hours, kept = Counter(), Counter(), []
    for d in clean_dirs(lang, source):
        qwen = qwen_text(d) if source in LABEL_STYLE else None
        for r in annotated(d):
            cl = (r.get("custom") or {}).get("clean") or {}
            counts["rows"] += 1
            hours["rows"] += r["duration"] / 3600
            if not cl.get("pass"):
                reason = "dropped: clean reject"
            else:
                text = r["text"]
                if qwen is not None:
                    text = label_style_text(r, cl, qwen, lang)
                text = tidy(text or "")
                if lang == "th":
                    text = th_canon(text)
                if not text:
                    reason = "dropped: qwen differs from label" if qwen is not None else "dropped: empty"
                elif plain(text) in sentences:
                    reason = "dropped: eval sentence"
                elif other_script(text, lang):
                    reason = "dropped: other script"
                else:
                    reason = "kept"
                    kept.append({"id": r["id"], "text": text})
            counts[reason] += 1
            hours[reason] += r["duration"] / 3600
    out = R / f"finals/{lang}"
    out.mkdir(parents=True, exist_ok=True)
    with gzip.open(out / f"{source}.jsonl.gz.tmp", "wt", encoding="utf-8") as stream:
        for k in kept:
            stream.write(json.dumps(k, ensure_ascii=False) + "\n")
    os.replace(out / f"{source}.jsonl.gz.tmp", out / f"{source}.jsonl.gz")
    report = {"counts": dict(counts), "hours": {k: round(v, 2) for k, v in hours.items()}}
    (out / f"{source}.report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    print(lang, source, json.dumps(report, ensure_ascii=False), flush=True)
    if os.environ.get("NO_QUEUE") == "1":  # finals only: the hotword pieces of this source are labelled already (th 12-06)
        return
    (R / "hotwords").mkdir(exist_ok=True)
    (R / "queue/hotwords").mkdir(parents=True, exist_ok=True)
    for i in range(0, len(kept), PIECE):
        name = f"{lang}-{source}-{i // PIECE:02d}"
        path = R / f"hotwords/in-{name}.jsonl"
        with open(f"{path}.tmp", "w", encoding="utf-8") as stream:
            for k in kept[i:i + PIECE]:
                stream.write(json.dumps({"id": f"{source}:{k['id']}", "text": k["text"], "language": lang}, ensure_ascii=False) + "\n")
        os.replace(f"{path}.tmp", path)
        entry = R / f"queue/hotwords/{prio:02d}-{name}.args"
        Path(f"{entry}.tmp").write_text(f"{path} {R}/hotwords/labels-{name}.jsonl\n")
        os.replace(f"{entry}.tmp", entry)


if __name__ == "__main__":
    main()

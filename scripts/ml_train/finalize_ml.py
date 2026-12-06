#!/usr/bin/env python3
"""Final supervisions of the ru/ja/ko/id/th plain-ASR training versions @ <lang>-train-v1-20261203 (ml-train-20261203), as
../pt-train-20261129/scripts/finalize_pt.py.

Rows: every clean-pass row of the source's annotated clean input (clean/full-<lang>-<source>[-NN]/, consensus-v9), in source
order; the row keeps its fields (custom.clean included) with `text` = the final text and custom.hotwords /
custom.hotword_labeling added (LABEL_STYLE sources also keep the original label as custom.label_text).
- text: finals/<lang>/<source>.jsonl.gz (prepare_text_ml.py: the clean input's own text, or Qwen3-ASR's written output for
  LABEL_STYLE sources), put in written form without changing a word (written()): zero-width / BOM characters removed; ru/id:
  no space before , ; : . ? ! and the first letter upper case; ru/id/ko: a final "." when the text has no final . ? ! …,
  ja: a final "。" when it has no final 。 ？ ！ … (? ! . also count), trailing clause marks (, ; : 、) dropped first and
  closing quotes / brackets aside; th: no final mark (Thai ends sentences with a space; CV th 0.1% and FLEURS th 0.2% of
  texts end in "."). Data behind it (README "收尾"): Qwen3-ASR itself ends 98% of ja and 96-99% of ru/ko/id lines with a
  mark (Emilia2 / GS2 id pilots), but leaves 95% of Thai lines bare; CV ja 34%, yodas_ja 73% and Emilia2 ru 14% lack one.
- dropped (counted): clean reject (by reason); rows prepare_text_ml.py left out (Qwen differs from the label, eval sentence,
  other script); eval speakers (ml-benchmarks-20261203/eval-speakers/<lang>.txt: CV dev/test client_ids, ko also every
  Zeroth-Korean speaker); rows that fail a text rule again (eval sentence / other script; only if eval-text changed later).
- hotwords: Qwen3.8-27B labels hotwords/labels-<lang>-<source>-NN.jsonl (id "<source>:<id>", made on the finals text) kept when
  the word occurs in the final text the way AmphionEval scores it (contains(): NFKC, lower case, punctuation and symbols to
  spaces; ru/id whole words, ja/ko/th substrings without spaces, as adc hotword_bench common.CHARACTER_LANGUAGES).
QC (exit 1, report qc_passed false, nothing for register_ml.py when one fails): every input row has a clean verdict (row
count of the pre-clean manifest == annotated rows over all clean dirs, so a missing queue piece fails); finals == the
recomputed kept rows and agree with finals/<lang>/<source>.report.json; finals text == tidy(clean input text) (Qwen output for
LABEL_STYLE: guards against the punctuation-free clean output); read back == kept rows; on the read-back file: every text in
written form, no other-script text, no eval sentence, no eval speaker, every row has a label made on its own text, hotwords
found in the text; CV rows all have a speaker; every supervision's recording is in the recordings file; ko: no Zeroth-Korean
row; dropped share of rows and hours <= MAX_DROP[source] for clean rejects and for text rules separately.

Writes <root>/datasets/<dataset>/versions/<lang>-train-v1-20261203/<name>_supervisions_train.jsonl.gz, a recordings file
filtered to the kept rows next to it (Emilia family on the real root: the merged manifests/ file is used as it is), and
<run>/finalize/<lang>/<source>.json. Memory: about 1.5 GB per million rows (finals + labels in memory).

    python finalize_ml.py LANG SOURCE [SOURCE ...] [--dry-run DIR [--stub-labels]] [--run-dir R] [--eval-speakers FILE]
--dry-run DIR: root DIR/data, reports DIR/run (never the real version dirs); --stub-labels: in-memory CPU stub labels (never
written to hotwords/); --run-dir: read clean/, finals/, hotwords/, inputs/ from another run dir (fault injection).
"""

import argparse
import glob
import gzip
import hashlib
import json
import os
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

R = Path(os.environ.get("ML_TRAIN_RUN_DIR", "/workspace/workspace/mingdong/data/amphiondata/ml-train-20261203"))
sys.path.insert(0, str(R / "scripts"))
import prepare_text_ml as ptm
from ml_eval_text import eval_sentences, plain

D = Path("/workspace/data")
EVAL_SPEAKERS = Path("/workspace/workspace/mingdong/data/amphiondata/ml-benchmarks-20261203/eval-speakers")
SEED = 20261203
EMILIA = {"emilia2", "emilia", "emilia_yodas"}
# th sources whose input manifests build_gs2_th.py / build_odl_th.py wrote into the version dir (as queue_clean.py reads
# them), not into inputs/; their recordings are filtered to the kept rows like the inputs/ sources (12-06)
IN_VERSION_DIR = {"gigaspeech2_th", "opendatalab_multilingual"}
SOURCES = {  # source -> derived_from; Emilia family as build_emilia_ml.SOURCES, CV / FLEURS id and th as build_hf_ml.SOURCES,
    # gigaspeech2_th as build_gs2_th.py, the rest as build_manifests_ml.SOURCES
    "ru": {"emilia2": "emilia2@tts-unified-v0.1", "common_voice_ru": "common_voice_ru@legacy",
           "fleurs_ru": "fleurs_ru@legacy", "rulibrispeech_ru": "rulibrispeech_ru@legacy"},
    "ja": {"emilia2": "emilia2@tts-unified-v0.1", "emilia": "emilia@tts-unified-v0.1",
           "emilia_yodas": "emilia_yodas@tts-unified-v0.1", "common_voice_ja": "common_voice_ja@legacy",
           "fleurs_ja": "fleurs_ja@legacy", "yodas_ja": "yodas_ja@legacy"},
    "ko": {"emilia2": "emilia2@tts-unified-v0.1", "emilia_yodas": "emilia_yodas@tts-unified-v0.1",
           "emilia": "emilia@tts-unified-v0.1", "common_voice_ko": "common_voice_ko@legacy", "fleurs_ko": "fleurs_ko@legacy"},
    "id": {"gigaspeech2_id": "gigaspeech2_id@local-20260805", "common_voice_id": "common_voice_id@hf-8262c16bf297-train",
           "fleurs_id": "fleurs_id@hf-70bb2e84b976-train"},
    "th": {"emilia2": "emilia2@tts-unified-v0.1", "gigaspeech2_th": "gigaspeech2_th@hf-8dc0d0e502b7",
           "common_voice_th": "common_voice_th@hf-8262c16bf297", "fleurs_th": "fleurs_th@hf-70bb2e84b976",
           "opendatalab_multilingual": "opendatalab_multilingual@computer-2-20261009"},  # 12-04, build_odl_th.py
}
# Largest share of the source's rows (and hours) a rule family may drop; more means the cleaning, the text or the labels went
# wrong. "clean": clean rejects (pilot 12-03: Emilia2 0.1-0.3%, Emilia / Emilia-YODAS 1.5-4.3%, yodas_ja 25.6% (subtitles off the
# speech), others < 1%); "text": prepare_text_ml + finalize text rules and eval speakers (LABEL_STYLE keeps only Qwen == label:
# rulibrispeech_ru 50.5% dropped, GigaSpeech2 id about 32% in the pilot, GigaSpeech2 th not piloted).
DEFAULT_DROP = {"clean": 0.05, "text": 0.05}
MAX_DROP = {"emilia2": {"clean": 0.03, "text": 0.03}, "emilia": {"clean": 0.08, "text": 0.05},
            "emilia_yodas": {"clean": 0.08, "text": 0.05}, "yodas_ja": {"clean": 0.35, "text": 0.05},
            "rulibrispeech_ru": {"clean": 0.05, "text": 0.60}, "gigaspeech2_id": {"clean": 0.05, "text": 0.45},
            "gigaspeech2_th": {"clean": 0.10, "text": 0.70}}
# 12-04, open-audio-llm-23 (pt round 1: the model began to emit fillers and "Riso." on non-speech):
# - consensus-v9 passes reason too_short rows without an engine check (pt: Emilia2 4.35% / CORAA 3.09% of rows with both
#   engines at CER 100, mostly aham / eh / não). A too_short row is verified when a valid engine reads it exactly
#   (per_engine_cer 0). Unverified: CV / FLEURS (read prompts: the label is what was read; engines miss isolated rare words)
#   keep it with custom.short_unverified = true, every other source drops it. LABEL_STYLE rows already have Qwen == label.
# - event annotations are not speech: a bracketed span holding an event word is removed from the text, music symbols too,
#   and a text left with nothing but event words is dropped. yodas_ja (YouTube subtitles: [音楽], （笑）, ♪, speaker names
#   like （市川）, titles like 【4K】) drops every row with a bracket or music symbol. CV / FLEURS brackets are read text.
READ_PROMPTS = ("common_voice_", "fleurs_")
SHORT_DROP = 0.10  # largest share of rows / hours the too_short check may drop
EVENT_WORDS = {
    "ru": {"смех", "смеётся", "смеется", "смеются", "аплодисменты", "музыка", "кашель", "вздох", "неразборчиво"},
    "ja": {"笑", "笑い", "笑い声", "拍手", "拍手喝采", "音楽", "歓声", "効果音", "bgm"},
    "ko": {"웃음", "웃음소리", "박수", "박수소리", "음악", "기침", "환호"},
    "id": {"tertawa", "tawa", "tertawa kecil", "tepuk tangan", "musik", "batuk"},
    "th": {"หัวเราะ", "เสียงหัวเราะ", "ปรบมือ", "เสียงปรบมือ", "ดนตรี", "เสียงดนตรี", "เสียงเพลง"},
    "en": {"music", "applause", "laughter", "laughs", "laughing", "laugh", "noise", "silence", "inaudible", "cough", "coughs",
           "sigh", "cheering", "bgm", "unk", "sound", "sounds"},
}
BRACKET = re.compile(r"[(\[（【［〔{｛<〈]([^)\]）】］〕}｝>〉]{0,40}?)[)\]）】］〕}｝>〉]")
MUSIC = re.compile("[♪♫♬]")
# laughter written out without brackets (12-04 scan of the queued text: Emilia ko ㅋㅋ / ㅎㅎ, Emilia2 ru Ха-ха, GS2 id and
# Emilia-YODAS ko hahaha / hehehe; ~450 of 14.2 M rows): the row is dropped, as 23's empty-audio rule wants no laughter tags
LAUGH = re.compile(r"ㅋㅋ|ㅎㅎ|\b(?:ha){2,}h?\b|\b(?:he){2,}h?\b|\bха(?:-?ха)+\b|\bхи(?:-?хи)+\b", re.IGNORECASE)
EDGE = " .,!?…。、！？「」『』\"'“”«»-–—"
QWEN = ptm.QWEN

# written form: final marks per language (closing quotes / brackets may follow), the mark added, trailing clause marks dropped
CLOSERS = "[\"'”»’)\\]）」』】〕〉》]*"
FINAL = {"ru": "[.?!…]", "id": "[.?!…]", "ko": "[.?!…]", "ja": "[。．.？?！!…‥]"}
ADD = {"ru": ".", "id": ".", "ko": ".", "ja": "。"}
CLAUSE = {"ru": "[,;:]+", "id": "[,;:]+", "ko": "[,;:]+", "ja": "[、，,;；:：]+"}
CASED = {"ru", "id"}
SPACED = {"ru", "id", "ko"}
INVISIBLE = re.compile("[\u200b‌‍⁠﻿]")
CHARACTER_LANGUAGES = {"ja", "ko", "th"}  # adc scripts/hotword_bench/common.py (feat/ml-eval-sets): scored by character


def version(lang):
    return f"{lang}-train-v1-20261203"


def has_final(text, lang):
    return bool(re.search(FINAL[lang] + CLOSERS + "$", text))


def written(text, lang):
    """Written form of a final text without changing a word (module docstring); idempotent."""
    t = " ".join(INVISIBLE.sub("", text).split())
    if lang == "th" or not t:
        return t
    if lang in SPACED:
        t = re.sub(r"\s+([,;:.?!])", r"\1", t)
    if lang in CASED and t[:1].islower():
        t = t[0].upper() + t[1:]
    if not has_final(t, lang):
        t = re.sub(CLAUSE[lang] + "$", "", t).rstrip() + ADD[lang]
    return t


def events(text, lang, source):
    """(text without event annotations, annotations removed, drop reason or None); see EVENT_WORDS."""
    if source == "yodas_ja" and (BRACKET.search(text) or MUSIC.search(text)):
        return None, 0, "subtitle bracket or music symbol (yodas_ja)"
    if LAUGH.search(text):
        return None, 0, "laughter written out"
    words = EVENT_WORDS[lang] | EVENT_WORDS["en"]
    removed = 0

    def cut(m):
        nonlocal removed
        if " ".join(m.group(1).split()).strip(EDGE).lower() in words:
            removed += 1
            return " "
        return m.group(0)

    out = BRACKET.sub(cut, text)
    removed += len(MUSIC.findall(out))
    out = " ".join(MUSIC.sub(" ", out).split())
    if removed:
        out = re.sub(r"\s+([,;:.?!。、！？…])", r"\1", out).strip()
    if not out.strip(EDGE) or out.strip(EDGE).lower() in words:
        return None, removed, "event annotation only"
    return out, removed, None


def event_left(text, lang):
    words = EVENT_WORDS[lang] | EVENT_WORDS["en"]
    return bool(MUSIC.search(text) or LAUGH.search(text)) or any(" ".join(m.group(1).split()).strip(EDGE).lower() in words
                                           for m in BRACKET.finditer(text))


def _normalize(text):
    text = unicodedata.normalize("NFKC", text).lower()
    return " ".join("".join(" " if unicodedata.category(c)[0] in {"P", "S"} else c for c in text).split())


def contains(text, word, lang):
    """adc hotword_bench common.contains: whole words for ru/id, space-free substrings for ja/ko/th."""
    text, word = _normalize(text), _normalize(word)
    if lang in CHARACTER_LANGUAGES:
        text, word = text.replace(" ", ""), word.replace(" ", "")
        return bool(word) and word in text
    return bool(word) and f" {word} " in f" {text} "


def iter_jsonl(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def count_lines(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as stream:
        return sum(1 for line in stream if line.strip())


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1 << 22), b""):
            h.update(block)
    return h.hexdigest()


def paths(lang, source, root, run):
    """Input supervisions / recordings, output names of one source."""
    if source in EMILIA or source in IN_VERSION_DIR:
        base = D / f"datasets/{source}/versions/{version(lang)}"
        name = f"{source}-{lang}"
        sup_in = base / f"manifests/{name}_supervisions_train.jsonl.gz"
        rec_in = base / f"manifests/{name}_recordings_train.jsonl.gz"
        if source in IN_VERSION_DIR:
            name = source
    else:
        name = source
        sup_in, rec_in = run / f"inputs/{lang}/{source}_supervisions.jsonl.gz", run / f"inputs/{lang}/{source}_recordings.jsonl.gz"
    out = root / f"datasets/{source}/versions/{version(lang)}"
    reuse = source in EMILIA and root == D  # the merged Emilia recordings already sit in the version dir
    return {"name": name, "sup_in": sup_in, "rec_in": rec_in, "sup_out": out / f"{name}_supervisions_train.jsonl.gz",
            "rec_out": rec_in if reuse else out / f"{name}_recordings_train.jsonl.gz", "filter_recordings": not reuse}


def stub_words(text, lang):
    """Dry-run stand-in for the Qwen3.8-27B labels (CPU, deterministic); never written under hotwords/."""
    if lang in CASED:
        words = [w.strip(".,!?;:«»\"'()") for w in text.split()[1:]]
        return [w for w in words if len(w) >= 3 and w[:1].isupper()]
    if lang == "ja":
        return re.findall(r"[ァ-ヺー]{3,}", text)
    return re.findall(r"[A-Za-z][A-Za-z0-9]{2,}", text)


def load_labels(lang, source, run, finals, stub):
    """id -> (labelled text, hotwords, extracted, labeler); label files must cover the hotword inputs line for line."""
    if stub:
        return {i: (t, stub_words(t, lang), stub_words(t, lang), "stub (dry run)") for i, t in finals.items()}, {"stub": True}
    labels, files = {}, {}
    for path in sorted(glob.glob(str(run / f"hotwords/labels-{lang}-{source}-[0-9][0-9].jsonl"))):
        n = 0
        for r in iter_jsonl(path):
            n += 1
            canon = ptm.th_canon if lang == "th" else (lambda t: t)
            labels[r["id"].split(":", 1)[1]] = (canon(r["text"]), [canon(w) for w in r.get("hotwords") or []],
                                                 r.get("extracted"), "qwen3.8-27b")
        files[path] = n
    inputs = {p: count_lines(p) for p in sorted(glob.glob(str(run / f"hotwords/in-{lang}-{source}-[0-9][0-9].jsonl")))}
    return labels, {"label_files": files, "input_files": inputs}


def recompute(r, cl, qwen, sentences, lang, source):
    """(text, reason) as prepare_text_ml.main decides for one annotated row."""
    if not cl.get("pass"):
        return None, f"clean reject: {cl.get('reason')}"
    text = r["text"]
    if qwen is not None:
        text = ptm.label_style_text(r, cl, qwen, lang)
    text = ptm.tidy(text or "")
    if lang == "th":
        text = ptm.th_canon(text)
    if not text:
        return None, "qwen differs from label" if qwen is not None else "empty"
    if plain(text) in sentences:
        return None, "eval sentence"
    if ptm.other_script(text, lang):
        return None, "other script"
    return text, None


def finalize(lang, source, root, run, report_dir, speakers_path, stub):
    assert source in SOURCES[lang], f"{source} is not a {lang} source"
    assert not (lang == "ko" and "zeroth" in source), "Zeroth-Korean is held out as eval speakers"
    p = paths(lang, source, root, run)
    state = p["sup_out"].parent / "state.json"
    assert not (state.exists() and json.loads(state.read_text()).get("state") == "prepared"), \
        f"{state}: {source}@{version(lang)} is registered and immutable; a fix is a new version"
    ptm.R = run
    dirs = ptm.clean_dirs(lang, source)
    sentences = eval_sentences(lang)
    # written() drops zero-width characters, plain() keeps them (th: 3 eval sentences hold one)
    written_sentences = sentences | {INVISIBLE.sub("", t) for t in sentences}
    speakers = frozenset(Path(speakers_path).read_text(encoding="utf-8").split())
    assert speakers, f"empty eval speakers {speakers_path}"
    canon = ptm.th_canon if lang == "th" else (lambda t: t)  # finals / labels written before th_canon (12-06)
    finals = {r["id"]: canon(r["text"]) for r in iter_jsonl(run / f"finals/{lang}/{source}.jsonl.gz")}
    labels, label_files = load_labels(lang, source, run, finals, stub)
    prepared = json.loads((run / f"finals/{lang}/{source}.report.json").read_text())["counts"]
    counts, hours = Counter(), Counter()
    seen_final, rec_ids = set(), set()
    spk_rows, spk_short = Counter(), Counter()
    is_cv = source.startswith("common_voice_")
    p["sup_out"].parent.mkdir(parents=True, exist_ok=True)
    tmp = f"{p['sup_out']}.tmp"
    with gzip.open(tmp, "wt", encoding="utf-8") as out:
        for d in dirs:
            qwen = ptm.qwen_text(d) if source in ptm.LABEL_STYLE else None
            for r in ptm.annotated(d):
                h = r["duration"] / 3600
                counts["source rows"] += 1
                hours["source rows"] += h
                cl = (r.get("custom") or {}).get("clean") or {}
                text, reason = recompute(r, cl, qwen, sentences, lang, source)
                in_finals = r["id"] in finals
                if in_finals:
                    seen_final.add(r["id"])
                if reason is None and not in_finals:
                    counts["qc: kept row missing from finals"] += 1
                if reason is not None:
                    family = "clean" if reason.startswith("clean reject") else "text"
                    if in_finals and family == "clean":
                        counts["qc: finals row the clean rejected"] += 1
                    # a finals row that fails a text rule now: eval-text grew after prepare_text_ml (do not re-run it:
                    # it rewrites the hotword inputs and the queue); dropped here, counted apart from prepare_text_ml's
                    counts[f"dropped after finals: {reason}" if in_finals else f"dropped: {reason}"] += 1
                    hours[f"dropped: {family}"] += h
                    counts[f"dropped {family} rows"] += 1
                    continue
                if not in_finals:
                    continue
                final = finals[r["id"]]
                counts["qc: finals text differs from the source text"] += final != text
                short_unverified = False
                if cl.get("reason") == "too_short" and source not in ptm.LABEL_STYLE:
                    status = cl.get("engine_status") or {}
                    cers = [v for k, v in (cl.get("per_engine_cer") or {}).items() if v is not None and status.get(k, "valid") == "valid"]
                    counts["too_short rows"] += 1
                    if not cers or min(cers) > 0:
                        if not source.startswith(READ_PROMPTS):
                            counts["dropped: too short, no engine reads the label"] += 1
                            counts["dropped short rows"] += 1
                            hours["dropped: short"] += h
                            continue
                        short_unverified = True
                        counts["too_short rows kept unverified (read prompt)"] += 1
                if is_cv and not r.get("speaker"):
                    counts["qc: CV row without speaker"] += 1
                if r.get("speaker") in speakers:
                    counts["dropped: eval speaker"] += 1
                    counts["dropped text rows"] += 1
                    hours["dropped: text"] += h
                    continue
                stripped, n_events, drop = events(final, lang, source)
                if drop:
                    counts[f"dropped: {drop}"] += 1
                    counts["dropped text rows"] += 1
                    hours["dropped: text"] += h
                    continue
                counts["text: event annotations removed"] += bool(n_events)
                text_out = written(stripped, lang)
                # zero-width characters hide an eval sentence from plain() (yodas_ja: 4 rows end in U+FEFF / U+200B)
                late = "eval sentence" if plain(text_out) in written_sentences else "other script" if ptm.other_script(text_out, lang) else None
                if late:
                    counts[f"dropped after finals: {late} (written form)"] += 1
                    counts["dropped text rows"] += 1
                    hours["dropped: text"] += h
                    continue
                label = labels.get(r["id"])
                counts["qc: no hotword label"] += label is None
                counts["qc: hotword label on other text"] += label is not None and label[0] != final
                counts["text: written form changed"] += text_out != final
                counts["text: final mark added"] += lang != "th" and not has_final(" ".join(INVISIBLE.sub("", final).split()), lang)
                counts["text: first letter upper-cased"] += lang in CASED and final[:1].islower()
                counts["text: invisible characters removed"] += bool(INVISIBLE.search(final))
                words = [w for w in (label[1] if label else []) if contains(text_out, w, lang)]
                counts["hotwords dropped: not in the final text"] += len(label[1]) - len(words) if label else 0
                custom = dict(r.get("custom") or {})
                custom["hotwords"] = words
                custom["hotword_labeling"] = {"labeler": label[3] if label else None, "text": label[0] if label else None,
                                              "extracted": label[2] if label else None}
                if source in ptm.LABEL_STYLE:
                    custom["label_text"] = r["text"]
                if short_unverified:
                    custom["short_unverified"] = True
                r["text"], r["custom"] = text_out, custom
                out.write(json.dumps(r, ensure_ascii=False) + "\n")
                counts["kept rows"] += 1
                counts["rows with hotwords"] += bool(words)
                counts["hotwords"] += len(words)
                hours["kept rows"] += h
                rec_ids.add(r["recording_id"])
                if r.get("speaker"):
                    spk_rows[r["speaker"]] += 1
                    spk_short[r["speaker"]] += 1 <= r["duration"] <= 8
    os.replace(tmp, p["sup_out"])
    counts["qc: finals rows not in the clean dirs"] = len(set(finals) - seen_final)

    # every input row has a clean verdict (a missing queue piece shows here)
    input_rows = count_lines(p["sup_in"])
    # recordings: filtered copy (or check of the reused merged file) holding every kept row's recording
    found = 0
    zeroth_audio = 0
    if p["filter_recordings"]:
        tmp_rec = f"{p['rec_out']}.tmp"
        with gzip.open(tmp_rec, "wt", encoding="utf-8") as out:
            for rec in iter_jsonl(p["rec_in"]):
                if rec["id"] in rec_ids:
                    out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    found += 1
                    zeroth_audio += any("zeroth" in s.get("source", "") for s in rec.get("sources", []))
        os.replace(tmp_rec, p["rec_out"])
    else:
        for rec in iter_jsonl(p["rec_in"]):
            if rec["id"] in rec_ids:
                found += 1
                zeroth_audio += any("zeroth" in s.get("source", "") for s in rec.get("sources", []))

    # read-back QC on the written file
    back = Counter()
    for r in iter_jsonl(p["sup_out"]):
        back["rows"] += 1
        t = r["text"]
        back["not in written form"] += written(t, lang) != t
        back["other script"] += ptm.other_script(t, lang)
        back["event annotation left"] += event_left(t, lang) or (source == "yodas_ja" and bool(BRACKET.search(t)))
        back["unverified short row outside read prompts"] += bool(r["custom"].get("short_unverified")) and not source.startswith(READ_PROMPTS)
        back["eval sentence"] += plain(t) in written_sentences
        back["eval speaker"] += r.get("speaker") in speakers
        back["zeroth speaker"] += str(r.get("speaker") or "").startswith("zeroth_korean")
        lab = r["custom"].get("hotword_labeling") or {}
        back["label missing"] += lab.get("text") is None
        back["label on other text"] += lab.get("text") is not None and lab["text"] != finals.get(r["id"])
        back["hotword not in text"] += sum(not contains(t, w, lang) for w in r["custom"]["hotwords"])
    data_sha = sha256(p["sup_out"])
    kept, src = counts["kept rows"], counts["source rows"]
    limit = MAX_DROP.get(source, DEFAULT_DROP)
    share = {f: counts[f"dropped {f} rows"] / max(src, 1) for f in ("clean", "text", "short")}
    share_h = {f: hours[f"dropped: {f}"] / max(hours["source rows"], 1e-9) for f in ("clean", "text", "short")}
    agree = {k: (prepared.get(k, 0), counts.get(k, 0)) for k in ("dropped: eval sentence", "dropped: other script",
                                                                  "dropped: qwen differs from label")}
    agree["clean reject"] = (prepared.get("dropped: clean reject", 0),
                             sum(v for k, v in counts.items() if k.startswith("dropped: clean reject")))
    agree["kept"] = (prepared.get("kept", 0), len(finals))
    qc = {
        "kept rows > 0": kept > 0,
        "every input row has a clean verdict (input rows == annotated rows)": input_rows == src,
        "finals == recomputed kept rows": counts["qc: kept row missing from finals"] == 0
        and counts["qc: finals row the clean rejected"] == 0 and counts["qc: finals rows not in the clean dirs"] == 0,
        "finals report agrees": all(a == b for a, b in agree.values()),
        "finals text is the clean input text (or Qwen output for label-style sources)":
            counts["qc: finals text differs from the source text"] == 0,
        "read back == kept rows": back["rows"] == kept,
        "every text in written form": back["not in written form"] == 0,
        "no other-script text": back["other script"] == 0,
        "no event annotation left": back["event annotation left"] == 0,
        "unverified too_short rows only in read prompts": back["unverified short row outside read prompts"] == 0,
        "no eval sentence": back["eval sentence"] == 0,
        "no eval speaker": back["eval speaker"] == 0,
        "every row has a hotword label made on its own text": counts["qc: no hotword label"] == 0
        and counts["qc: hotword label on other text"] == 0 and back["label missing"] == 0 and back["label on other text"] == 0,
        "hotwords occur in the text": back["hotword not in text"] == 0,
        "label files cover the hotword inputs line for line": label_files.get("stub") or bool(label_files["input_files"])
        and {k.replace("/hotwords/in-", "/hotwords/labels-"): n for k, n in label_files["input_files"].items()}
        == label_files["label_files"],
        "every recording found": found == len(rec_ids),
        **({"CV rows all have a speaker": counts["qc: CV row without speaker"] == 0} if is_cv else {}),
        **({"no Zeroth-Korean row (speaker or audio)": back["zeroth speaker"] == 0 and zeroth_audio == 0} if lang == "ko" else {}),
        f"clean rejects <= {limit['clean']} of rows and hours": share["clean"] <= limit["clean"] and share_h["clean"] <= limit["clean"],
        f"text-rule drops <= {limit['text']} of rows and hours": share["text"] <= limit["text"] and share_h["text"] <= limit["text"],
        f"too_short drops <= {SHORT_DROP} of rows and hours": share["short"] <= SHORT_DROP and share_h["short"] <= SHORT_DROP,
    }
    report = {
        "language": lang, "source": source, "dataset": source, "version": version(lang), "derived_from": SOURCES[lang][source],
        "dry_run": root != D, "labels": "stub" if stub else "qwen3.8-27b", "run_dir": str(run),
        "files": {"supervisions": {"file": str(p["sup_out"]), "sha256": data_sha, "bytes": os.path.getsize(p["sup_out"])},
                  "recordings": {"file": str(p["rec_out"]), "sha256": sha256(p["rec_out"]), "bytes": os.path.getsize(p["rec_out"]),
                                 "records": count_lines(p["rec_out"]) if p["filter_recordings"] else None,
                                 "filtered": p["filter_recordings"]},
                  "input_supervisions": str(p["sup_in"]), "clean_dirs": dirs},
        "records": kept, "hours": round(hours["kept rows"], 2), "source_records": src, "source_hours": round(hours["source rows"], 2),
        "input_rows": input_rows, "dropped_share": {k: round(v, 4) for k, v in share.items()},
        "dropped_hours_share": {k: round(v, 4) for k, v in share_h.items()},
        "speakers": len(spk_rows), "speakers_with_6_rows_1_8s": sum(1 for c in spk_short.values() if c >= 6),
        "counts": dict(counts), "read_back": dict(back), "finals_report_agreement": agree, "labels_files": label_files,
        "qc": qc, "qc_passed": all(qc.values()),
    }
    out_dir = report_dir / f"finalize/{lang}"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{source}.json.tmp").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    os.replace(out_dir / f"{source}.json.tmp", out_dir / f"{source}.json")
    failed = [k for k, v in qc.items() if not v]
    print(lang, source, json.dumps({"records": kept, "hours": report["hours"], "source_records": src,
                                    "dropped": {k: v for k, v in counts.items() if k.startswith(("dropped:", "dropped after"))},
                                    "rows with hotwords": counts["rows with hotwords"], "qc failed": failed},
                                   ensure_ascii=False), flush=True)
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("lang", choices=sorted(SOURCES))
    ap.add_argument("sources", nargs="+")
    ap.add_argument("--dry-run", type=Path)
    ap.add_argument("--stub-labels", action="store_true")
    ap.add_argument("--run-dir", type=Path, default=R)
    ap.add_argument("--eval-speakers", type=Path)
    args = ap.parse_args()
    if args.stub_labels and not args.dry_run:
        ap.error("--stub-labels needs --dry-run")
    root = args.dry_run / "data" if args.dry_run else D
    report_dir = args.dry_run / "run" if args.dry_run else R
    speakers = args.eval_speakers or EVAL_SPEAKERS / f"{args.lang}.txt"
    failed = []
    for source in args.sources:
        report = finalize(args.lang, source, root, args.run_dir, report_dir, speakers, args.stub_labels)
        failed += [] if report["qc_passed"] else [source]
    if failed:
        sys.exit(f"QC failed: {failed} (see {report_dir}/finalize/{args.lang}/<source>.json)")


if __name__ == "__main__":
    main()

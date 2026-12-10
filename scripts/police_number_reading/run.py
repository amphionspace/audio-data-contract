#!/usr/bin/env python3
"""police_number_reading_train: phone and ID numbers read out, each record with 5-50 unrelated police hotwords.

Requested on 2026-12-10 by the open-audio-llm hotword line (user agreed to prepare it at once):
``/workspace/data/ts-overlap-20261119/task39-hotword-confusables/DATA-REQUEST-numbers.md``. The 12.05 model
misreads numbers even without hotwords: 「幺八」 at the start heard as 「中包 / 拥抱」, a run of six 1s loses one,
ID numbers break under background speech (tdtech_badcase@v4-20261210). The training text has numbers only inside
long sentences; nothing reads a number alone, with 幺, with long runs, in groups or under background speech.

Categories (quota; generated about 9 % more so QC rejections leave the quota):

* ``phone`` 8,000: 11-digit mobile numbers, prefix 「电话」「我的手机号是」「联系方式」 or none.
* ``id`` 8,000: 18-digit ID numbers (valid area province, birth date and check digit; about 20 % end in X),
  prefix 「我的身份证是」「身份证号」 or none.
* ``repeat`` 3,000: half phone, half ID, each with a run of 3-8 equal digits (1 drawn most often).
* ``id_background`` 3,000: ID numbers with longer pauses between groups and, in 90 %, one background talker
  (WenetSpeech train speech) covering 10 / 30 / 50 % of the clip at 0-6 dB below the reader; the target is
  only the reader's words.

Every category reads 1 as 幺 or 一 (half each, the whole number alike) and covers three rhythms: continuous,
grouped (phone 3-4-4; ID 6-8-4, 6-4-4-4, 3-3-4-4-4) and digit by digit. Voices: Qwen3-TTS-12Hz-1.7B-Base
cloning the 331 train-split accent speakers of the police term-reading set (KeSpeech, WenetSpeech-Chuan / Wu),
one voice per number. Targets follow the training text final rules (digits in Arabic, contiguous, ending in
「。」), checked against ``scripts/text_final/zh_numbers.py``. ``metadata.confusable_hotwords`` holds 5-50
words (uniform) from ``police-pool-train.txt`` (never ``police-pool-heldout.txt``) that do not occur in the
target; ``hotwords`` stays empty.

Stages (run directory ``--run``)::

    texts   numbers, prefixes and readings; eval numbers kept out                   (amphiondata venv: cn2an)
    jobs    one speaker per text
    extra   1,000 more texts per repeat category with runs of 6-8 (after the first check), least used speakers
    tts     Qwen3-TTS voice cloning, ``--shard i/n``                                 (conda qwen-tts)
    asr     Qwen3-ASR-1.7B through vLLM (``--asr-url``)
    qc      whole number equal digit by digit, prefix heard, no extra syllables, not cut at the token cap
    asr2    Paraformer-zh on the clips whose number Qwen3-ASR heard differently   (conda fun-asr-nano)
    qc      again: such a clip passes when Paraformer hears the number exactly
    mix     id_background: stretch pauses, add the background talker
    export  quota per category, copy audio, write records / audio index / qc.yaml, register  (adc-dev, PYTHONPATH=src)
"""

from __future__ import annotations

import argparse
import base64
import gzip
import hashlib
import json
import random
import re
import shutil
import sys
import unicodedata
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from itertools import pairwise
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DATASET_ID = "police_number_reading_train"
VERSION = "hwconf-v1-20261210"
SEED = 20261210
DATA_ROOT = Path("/workspace/data")
ROOT_ALIAS = "aidc_data"
OUT = DATA_ROOT / "datasets" / DATASET_ID / "versions" / VERSION
CATALOG = REPO / "catalog" / f"{DATASET_ID}.yaml"

REQUEST = Path("/workspace/data/ts-overlap-20261119/task39-hotword-confusables")
POOL = REQUEST / "police-pool-train.txt"
HELDOUT_POOL = REQUEST / "police-pool-heldout.txt"
EVAL_CASES = Path("/workspace/data/datasets/tdtech_badcase/source/v4-20261210/cases.jsonl")
EVAL_RECORDS = Path("/workspace/data/datasets/tdtech_badcase/versions/v4-20261210/records")
# The hotword sweep numbers (tdtech_badcase hotword-sweep); also labels in cases.jsonl, listed so the rule is explicit.
SCAN_NUMBERS = {"13906163454", "18627962404", "13535844504", "18992908203", "370203197505012513"}

# Same accent references as police_text_gaps_train (unstable speakers of the term-reading set removed).
TERMS_RUN = Path("/workspace/workspace/mingdong/data/amphiondata/police-terms-single-train-20261023")
REFERENCES = TERMS_RUN / "references/references.jsonl"
TTS_MODEL = "/workspace/model/Qwen3-TTS-12Hz-1.7B-Base"
PARAFORMER_MODEL = "/workspace/model/paraformer-zh"
CODES_PER_SECOND = 12.5

# Background talkers: spontaneous WenetSpeech train speech (rows of the zh hwconf version: podcasts, interviews,
# hotlines, film dialogue with fillers; at least 10 Han characters).
BACKGROUND = DATA_ROOT / "datasets/wenetspeech_clean/versions/train-punc-v1-20261102-final-v6-20261201-hwconf-v1-20261207"

CATEGORIES = {
    # name: (quota, generated, number type)
    "phone": (8000, 8700, "phone"),
    "id": (8000, 8700, "id"),
    "repeat_phone": (1500, 1650, "phone"),
    "repeat_id": (1500, 1650, "id"),
    "id_background": (3000, 3300, "id"),
}
PREFIXES = {"phone": ["电话", "我的手机号是", "联系方式", ""], "id": ["我的身份证是", "身份证号", ""]}
RHYTHMS = {
    "phone": {"cont": [11], "344": [3, 4, 4], "digit": [1] * 11},
    "id": {"cont": [18], "684": [6, 8, 4], "6444": [6, 4, 4, 4], "33444": [3, 3, 4, 4, 4], "digit": [1] * 18},
}
# Rhythm draw: a third continuous, a third grouped (split evenly), a third digit by digit.
RHYTHM_WEIGHTS = {
    "phone": {"cont": 1 / 3, "344": 1 / 3, "digit": 1 / 3},
    "id": {"cont": 1 / 3, "684": 1 / 9, "6444": 1 / 9, "33444": 1 / 9, "digit": 1 / 3},
}
ID_X_SHARE = 0.2
REPEAT_DIGIT_WEIGHTS = {"1": 0.30, "0": 0.14, **{d: 0.07 for d in "23456789"}}
REPEAT_LENGTHS = range(3, 9)
# Added after the first check (12-10): about 30 % of runs of 6 or more failed the number check (synthesis that
# drops or adds a digit, or a checker miscount), so each repeat category gets 1,000 more texts with runs of 6-8.
EXTRA = {"repeat_phone": (1000, range(6, 9)), "repeat_id": (1000, range(6, 9))}
# id_background: share of clips per background ratio (0 = pauses only), reader-to-background level in dB.
BACKGROUND_RATIOS = {0.0: 0.1, 0.1: 0.3, 0.3: 0.3, 0.5: 0.3}
BACKGROUND_SIR_DB = (0.0, 6.0)
HOTWORDS_PER_RECORD = (5, 50)
# Checker capability on the 59 number recordings of tdtech_badcase v4 (numtts, numfill, idpause): whole number heard.
CHECKERS = {"qwen3": "50", "paraformer": "48", "either": "56"}  # both miss 3 idpause clips at 50 % background

PHONE_HEADS = [
    *map(str, range(130, 140)), "145", "147", "149", *map(str, (150, 151, 152, 153, 155, 156, 157, 158, 159)),
    "162", "165", "166", "167", *map(str, (170, 171, 172, 173, 175, 176, 177, 178)), *map(str, range(180, 190)),
    *map(str, (190, 191, 192, 193, 195, 196, 197, 198, 199)),
]
PROVINCES = [11, 12, 13, 14, 15, 21, 22, 23, 31, 32, 33, 34, 35, 36, 37, 41, 42, 43, 44, 45, 46, 50, 51, 52, 53,
             54, 61, 62, 63, 64, 65]
MUNICIPALITIES = {11, 12, 31, 50}
DISTRICTS = [*range(1, 13), *range(21, 31), 81, 82, 83]
ID_WEIGHTS = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
ID_CHECK = "10X98765432"
ZH_DIGITS = "零一二三四五六七八九"


# ---------------------------------------------------------------- helpers

def read_jsonl(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(tmp, "wt", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    tmp.replace(path)


def longest_run(number):
    best, run, digit = 1, 1, number[0]
    for prev, cur in pairwise(number):
        run = run + 1 if cur == prev else 1
        if run > best:
            best, digit = run, cur
    return best, digit


def id_check_digit(body):
    return ID_CHECK[sum(int(d) * w for d, w in zip(body, ID_WEIGHTS)) % 11]


def valid_id_body(body):
    """Province, city and district non-zero, birth date 1940-2010, sequence not 000."""
    if int(body[:2]) not in PROVINCES or body[2:4] == "00" or body[4:6] == "00" or body[14:17] == "000":
        return False
    try:
        born = date(int(body[6:10]), int(body[10:12]), int(body[12:14]))
    except ValueError:
        return False
    return date(1940, 1, 1) <= born <= date(2010, 12, 31)


def random_phone(rng):
    return rng.choice(PHONE_HEADS) + "".join(rng.choice("0123456789") for _ in range(8))


def random_id_body(rng):
    province = rng.choice(PROVINCES)
    city = rng.choice([1, 2]) if province in MUNICIPALITIES else rng.randint(1, 13)
    born = date(1940, 1, 1) + timedelta(days=rng.randrange((date(2010, 12, 31) - date(1940, 1, 1)).days + 1))
    return f"{province:02d}{city:02d}{rng.choice(DISTRICTS):02d}{born:%Y%m%d}{rng.randint(1, 999):03d}"


def random_id(rng, want_x):
    while True:
        body = random_id_body(rng)
        check = id_check_digit(body)
        if (check == "X") == want_x:
            return body + check


def repeat_number(rng, kind, lengths=REPEAT_LENGTHS):
    """A number with a run of 3-8 equal digits (the run can grow by one where a neighbour matches)."""
    digit = rng.choices(list(REPEAT_DIGIT_WEIGHTS), weights=list(REPEAT_DIGIT_WEIGHTS.values()))[0]
    length = rng.choice(lengths)
    for _ in range(2000):
        if kind == "phone":
            base = list(random_phone(rng))
            start = rng.randint(3, 11 - length)
            base[start : start + length] = digit * length
            number = "".join(base)
        else:
            base = list(random_id_body(rng) + "0")
            start = rng.randint(0, 17 - length)
            base[start : start + length] = digit * length
            body = "".join(base[:17])
            if not valid_id_body(body):
                continue
            number = body + id_check_digit(body)
        run, run_digit = longest_run(number)
        if run_digit == digit and length <= run <= length + 1:
            return number, {"repeat_digit": digit, "repeat_length": run}
    return None, None  # this digit / length does not fit; the caller draws again


def say_digit(d, one, x_word):
    if d == "1":
        return "幺" if one == "yao" else "一"
    if d == "X":
        return x_word
    return ZH_DIGITS[int(d)]


def spoken_number(number, one, rhythm, kind, x_word):
    groups, i = [], 0
    for size in RHYTHMS[kind][rhythm]:
        groups.append("".join(say_digit(d, one, x_word) for d in number[i : i + size]))
        i += size
    return "，".join(groups)


def cjk_join(text):
    """Join a dedented multi-line string; no space between lines (Chinese prose)."""
    return "".join(line.strip() for line in text.strip().splitlines())


def eval_numbers():
    numbers = {r["label"] for r in read_jsonl(EVAL_CASES) if re.fullmatch(r"\d{10,17}[\dX]", r.get("label", ""))}
    for path in EVAL_RECORDS.glob("*.jsonl.gz"):
        for r in read_jsonl(path):
            number = (r.get("metadata") or {}).get("number")
            if number:
                numbers.add(number)
    return numbers | SCAN_NUMBERS


def load_pool():
    pool = [w.strip() for w in POOL.read_text(encoding="utf-8").splitlines() if w.strip()]
    heldout = {w.strip() for w in HELDOUT_POOL.read_text(encoding="utf-8").splitlines() if w.strip()}
    if heldout & set(pool):
        raise SystemExit("train and held-out police pools overlap")
    return pool, heldout


# ---------------------------------------------------------------- texts / jobs

def make_texts(run):
    sys.path.insert(0, str(REPO / "scripts/text_final"))
    from zh_numbers import convert

    rng = random.Random(SEED)
    blocked = eval_numbers()
    seen = set(blocked)
    pool, _ = load_pool()
    rows, misses, miss_examples = [], Counter(), []
    for category, (_quota, count, kind) in CATEGORIES.items():
        made = 0
        while made < count:
            row = make_row(rng, category, kind, made, seen, pool, convert, misses, miss_examples)
            if row:
                rows.append(row)
                made += 1
    write_jsonl(run / "texts.jsonl", rows)
    result = {"texts": len(rows), "by_category": dict(Counter(r["category"] for r in rows)),
              "eval_numbers_blocked": len(blocked), "zh_numbers_left_chinese": dict(misses),
              "zh_numbers_examples": miss_examples}
    (run / "texts-report.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return result


def make_row(rng, category, kind, made, seen, pool, convert, misses, miss_examples, lengths=REPEAT_LENGTHS):
    """One text of ``category`` with a number not in ``seen``; None when the draw collides."""
    extra = {}
    if category.startswith("repeat"):
        number, extra = repeat_number(rng, kind, lengths)
        if number is None:
            return None
    elif kind == "phone":
        number = random_phone(rng)
    else:
        number = random_id(rng, rng.random() < ID_X_SHARE)
    if number in seen:
        return None
    seen.add(number)
    prefix = rng.choice(PREFIXES[kind])
    one = rng.choice(["yao", "yi"])
    rhythm = rng.choices(list(RHYTHM_WEIGHTS[kind]), weights=list(RHYTHM_WEIGHTS[kind].values()))[0]
    x_word = rng.choice(["X", "X", "X", "叉", "叉"]) if number.endswith("X") else ""
    pause_after_prefix = bool(prefix) and rng.random() < 0.5
    tts_text = prefix + ("，" if pause_after_prefix else "") + spoken_number(number, one, rhythm, kind, x_word) + "。"
    target = prefix + number + "。"
    # Cross-check with the training text converter on the contiguous reading. It leaves some digit
    # strings in Chinese (runs holding fixed words such as 五四), so a miss is counted, not fatal.
    contiguous = prefix + "".join(say_digit(d, one, "X") for d in number) + "。"
    converted = convert(contiguous)[0]
    if converted != target:
        misses[category] += 1
        if re.sub(r"[零一二三四五六七八九幺]", "", converted) == re.sub(r"[\dX]", "", target) and len(miss_examples) < 20:
            miss_examples.append([contiguous, converted])
        elif re.sub(r"[零一二三四五六七八九幺]", "", converted) != re.sub(r"[\dX]", "", target):
            raise SystemExit(f"zh_numbers changed other text: {contiguous} -> {converted}")
    words = [w for w in pool if w.lower() not in target.lower()]
    hotwords = rng.sample(words, rng.randint(*HOTWORDS_PER_RECORD))
    tid = f"pnr-{category}-{made:05d}"
    row = {"id": tid, "category": category, "number_type": kind, "number": number, "prefix": prefix,
           "one_read_as": one, "rhythm": rhythm, "x_read_as": x_word or None, "tts_text": tts_text,
           "target": target, "confusable_hotwords": hotwords, **extra}
    if category == "id_background":
        row["background_ratio"] = rng.choices(list(BACKGROUND_RATIOS), weights=list(BACKGROUND_RATIOS.values()))[0]
        row["background_sir_db"] = round(rng.uniform(*BACKGROUND_SIR_DB), 2)
    return row


def make_extra(run):
    """Append EXTRA texts and jobs (ids continue each category's numbering), speakers least used first."""
    sys.path.insert(0, str(REPO / "scripts/text_final"))
    from zh_numbers import convert

    texts = read_jsonl(run / "texts.jsonl")
    if any(t.get("extra") for t in texts):
        raise SystemExit("extra texts already added")
    rng = random.Random(f"{SEED}:extra")
    seen = eval_numbers() | {t["number"] for t in texts}
    pool, _ = load_pool()
    misses, examples, added = Counter(), [], []
    for category, (count, lengths) in EXTRA.items():
        kind = CATEGORIES[category][2]
        made = CATEGORIES[category][1]
        while made < CATEGORIES[category][1] + count:
            row = make_row(rng, category, kind, made, seen, pool, convert, misses, examples, lengths)
            if row:
                added.append({**row, "extra": True})
                made += 1
    write_jsonl(run / "texts.jsonl", texts + added)
    jobs = read_jsonl(run / "jobs.jsonl")
    load = Counter(j["speaker_id"] for j in jobs)
    speakers = {s["speaker_id"]: s for s in speaker_pool()}
    order = sorted(speakers, key=lambda s: (load[s], s))
    for slot, text in enumerate(added):
        speaker = speakers[order[slot % len(order)]]
        jobs.append({**text, "speaker_id": speaker["speaker_id"], "accent": speaker["accent"],
                     "gender": speaker["gender"], "speaker_dataset": speaker["dataset"],
                     "reference": speaker["path"], "tts_path": str(run / "tts" / f"{text['id']}.wav")})
    write_jsonl(run / "jobs.jsonl", sorted(jobs, key=lambda j: j["id"]))
    return {"added": len(added), "by_category": dict(Counter(t["category"] for t in added)),
            "zh_numbers_left_chinese": dict(misses)}


def speaker_pool():
    jobs = read_jsonl(TERMS_RUN / "jobs.jsonl")
    qc = {r["id"]: r["pass"] for r in read_jsonl(TERMS_RUN / "qc.jsonl")}
    totals, passed = Counter(), Counter()
    for job in jobs:
        totals[job["speaker_id"]] += 1
        passed[job["speaker_id"]] += qc.get(job["id"], False)
    unstable = {s for s in totals if passed[s] / totals[s] < 0.5}
    return sorted((r for r in read_jsonl(REFERENCES) if r["speaker_id"] not in unstable), key=lambda r: r["speaker_id"])


def make_jobs(run):
    speakers = speaker_pool()
    texts = read_jsonl(run / "texts.jsonl")
    order = list(range(len(texts)))
    random.Random(f"{SEED}:speakers").shuffle(order)
    jobs = []
    for slot, i in enumerate(order):
        text, speaker = texts[i], speakers[slot % len(speakers)]
        jobs.append({**text, "speaker_id": speaker["speaker_id"], "accent": speaker["accent"],
                     "gender": speaker["gender"], "speaker_dataset": speaker["dataset"],
                     "reference": speaker["path"], "tts_path": str(run / "tts" / f"{text['id']}.wav")})
    jobs.sort(key=lambda j: j["id"])
    write_jsonl(run / "jobs.jsonl", jobs)
    return {"jobs": len(jobs), "speakers": len(speakers),
            "per_speaker": [min(Counter(j["speaker_id"] for j in jobs).values()),
                            max(Counter(j["speaker_id"] for j in jobs).values())]}


# ---------------------------------------------------------------- tts / asr

def token_cap(text):
    return min(400, max(64, len(text) * 6))


def synthesize(run, batch_size, limit, shard, reverse=False, only_extra=False):
    import numpy as np
    import soundfile as sf
    import torch
    from qwen_tts import Qwen3TTSModel
    from scipy.signal import resample_poly

    all_jobs = read_jsonl(run / "jobs.jsonl")
    index, count = map(int, shard.split("/"))
    speakers = sorted({j["speaker_id"] for j in all_jobs})
    mine = set(speakers[index::count])
    jobs = [j for j in all_jobs if j["speaker_id"] in mine and not Path(j["tts_path"]).exists()
            and (j.get("extra") or not only_extra)]
    jobs = jobs[:limit] if limit else jobs
    model = Qwen3TTSModel.from_pretrained(TTS_MODEL, device_map="cuda:0", dtype=torch.bfloat16)
    references = {r["speaker_id"]: r for r in read_jsonl(REFERENCES)}
    by_speaker = defaultdict(list)
    for job in jobs:
        by_speaker[job["speaker_id"]].append(job)
    done = 0
    # --reverse: a second process on the same shard starts from the other end; batches skip finished files.
    for speaker_id, items in sorted(by_speaker.items(), reverse=reverse):
        items = [j for j in items if not Path(j["tts_path"]).exists()]
        if not items:
            continue
        reference = references[speaker_id]
        prompt = model.create_voice_clone_prompt(ref_audio=reference["path"], ref_text=reference["prompt_text"])
        items.sort(key=lambda j: len(j["tts_text"]))
        for start in range(0, len(items), batch_size):
            batch = [j for j in items[start : start + batch_size] if not Path(j["tts_path"]).exists()]
            if not batch:
                continue
            texts = [j["tts_text"] for j in batch]
            waves, rate = model.generate_voice_clone(
                text=texts, language=["Chinese"] * len(batch), voice_clone_prompt=prompt * len(batch),
                max_new_tokens=max(map(token_cap, texts)),
            )
            for job, wave in zip(batch, waves):
                audio = resample_poly(np.asarray(wave, dtype=np.float32), 16000, rate)
                path = Path(job["tts_path"])
                path.parent.mkdir(parents=True, exist_ok=True)
                sf.write(path.with_suffix(".tmp.wav"), audio, 16000, subtype="PCM_16")
                path.with_suffix(".tmp.wav").rename(path)
            done += len(batch)
        print(json.dumps({"speaker": speaker_id, "done": done, "total": len(jobs)}), flush=True)
    return {"synthesized": done}


def transcribe_one(path, url):
    audio = base64.b64encode(Path(path).read_bytes()).decode()
    body = json.dumps({
        "model": "Qwen/Qwen3-ASR-1.7B", "temperature": 0, "max_tokens": 256, "repetition_penalty": 1.1,
        "messages": [{"role": "user", "content": [
            {"type": "audio_url", "audio_url": {"url": "data:audio/wav;base64," + audio}}]}],
    }).encode()
    request = urllib.request.Request(url, body, {"Content-Type": "application/json"})
    error = None
    for _ in range(3):
        try:
            text = json.load(urllib.request.urlopen(request, timeout=120))["choices"][0]["message"]["content"]
            return {"hypothesis": (text.split("<asr_text>", 1)[1] if "<asr_text>" in text else text).strip()}
        except Exception as exc:  # noqa: BLE001 - retried, then recorded
            error = repr(exc)[:200]
    return {"error": error}


def transcribe(run, workers, url):
    path = run / "asr.jsonl"
    rows = [r for r in read_jsonl(path) if "hypothesis" in r] if path.exists() else []
    done = {r["id"] for r in rows}
    jobs = [j for j in read_jsonl(run / "jobs.jsonl") if j["id"] not in done and Path(j["tts_path"]).exists()]
    with ThreadPoolExecutor(workers) as pool:
        rows.extend(pool.map(lambda j: {"id": j["id"], **transcribe_one(j["tts_path"], url)}, jobs))
    write_jsonl(path, rows)
    return {"transcribed": sum("hypothesis" in r for r in rows), "errors": sum("error" in r for r in rows)}


def transcribe_paraformer(run, batch_size):
    """Second checker for clips Qwen3-ASR heard with a different number. Qwen3-ASR drops one 1 of a run of six
    on the tdtech_badcase eval audio (id-132/133/136, 3 of 3) and hears 「幺八」 as 「零八」 (phone-093);
    Paraformer-zh gets all four right, so it can keep good clips Qwen3-ASR would reject."""
    from funasr import AutoModel

    qc = {r["id"]: r for r in read_jsonl(run / "qc.jsonl")}
    path = run / "asr2.jsonl"
    rows = read_jsonl(path) if path.exists() else []
    done = {r["id"] for r in rows}
    jobs = [j for j in read_jsonl(run / "jobs.jsonl")
            if qc.get(j["id"], {}).get("reason") == "number_mismatch" and j["id"] not in done]
    model = AutoModel(model=PARAFORMER_MODEL, disable_update=True, device="cuda:0")
    for start in range(0, len(jobs), batch_size):
        batch = jobs[start : start + batch_size]
        for job, out in zip(batch, model.generate(input=[j["tts_path"] for j in batch], batch_size=batch_size)):
            rows.append({"id": job["id"], "hypothesis": out["text"]})
    write_jsonl(path, rows)
    return {"checked": len(rows), "added": len(jobs)}


# ---------------------------------------------------------------- qc

HYP_DIGITS = {**{c: str(i) for i, c in enumerate(ZH_DIGITS)}, "〇": "0", "洞": "0", "幺": "1", "两": "2"}
X_WORDS = re.compile(r"艾克斯|埃克斯|爱克斯|叉|[xX×]")
# 叉 written as a homophone right after a digit (the ID tail).
X_HOMOPHONES = re.compile(r"(?<=[零〇一二三四五六七八九幺两0-9])[查差插茶察]")
PUNCT = re.compile(r"[\s，。？！、；：,.?!;:\"'“”‘’（）()《》<>\-—…·]")


def hypothesis_parts(text, t2s):
    """(digits and X in order, the rest) after simplification; Chinese digits count as digits."""
    text = PUNCT.sub("", t2s(unicodedata.normalize("NFKC", text)))
    text = X_HOMOPHONES.sub("X", X_WORDS.sub("X", text))
    digits = "".join(HYP_DIGITS.get(c, c) for c in text if c in HYP_DIGITS or c.isdigit() or c == "X")
    rest = "".join(c for c in text if not (c in HYP_DIGITS or c.isdigit() or c == "X"))
    return digits, rest


def syllables(text):
    from pypinyin import Style, lazy_pinyin

    return [s for s in lazy_pinyin(text, style=Style.NORMAL, errors="ignore") if s]


def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def check(job, hypothesis, duration, t2s):
    """Return the rejection reason, or None. The number must be heard exactly (a TTS slip would teach a wrong
    number); the words around it must be the prefix within one syllable (no reference speech carried over)."""
    if duration >= token_cap(job["tts_text"]) / CODES_PER_SECOND - 0.25:
        return "token_cap"
    digits, rest = hypothesis_parts(hypothesis, t2s)
    if digits != job["number"]:
        return "number_mismatch"
    if edit_distance(syllables(rest), syllables(job["prefix"])) > 1:
        return "extra_words"
    return None


def quality_check(run):
    import soundfile as sf
    from opencc import OpenCC

    t2s = OpenCC("t2s").convert
    hyps = {r["id"]: r for r in read_jsonl(run / "asr.jsonl")}
    second = {r["id"]: r["hypothesis"] for r in read_jsonl(run / "asr2.jsonl")} if (run / "asr2.jsonl").exists() else {}
    rows, reasons = [], Counter()
    for job in read_jsonl(run / "jobs.jsonl"):
        hyp = hyps.get(job["id"])
        if not hyp or "hypothesis" not in hyp:
            continue
        duration = sf.info(job["tts_path"]).duration
        reason = check(job, hyp["hypothesis"], duration, t2s)
        row = {"id": job["id"], "category": job["category"], "hypothesis": hyp["hypothesis"], "checker": "qwen3-asr"}
        if reason == "number_mismatch" and job["id"] in second:
            row["hypothesis_paraformer"] = second[job["id"]]
            if check(job, second[job["id"]], duration, t2s) is None:
                reason, row["checker"] = None, "paraformer"
        reasons[(reason or "pass") + ("" if row["checker"] == "qwen3-asr" else "_paraformer")] += 1
        rows.append({**row, "pass": reason is None, "reason": reason, "duration": round(duration, 3)})
    write_jsonl(run / "qc.jsonl", rows)
    by_cat = defaultdict(Counter)
    for r in rows:
        by_cat[r["category"]][(r["reason"] or "pass") + ("_paraformer" if r["checker"] == "paraformer" else "")] += 1
    return {"checked": len(rows), "reasons": dict(reasons), "by_category": {k: dict(v) for k, v in by_cat.items()}}


# ---------------------------------------------------------------- mix (id_background)

FRAME = 320  # 20 ms at 16 kHz


def frame_rms(x):
    import numpy as np

    n = len(x) // FRAME
    return np.sqrt(np.mean(x[: n * FRAME].reshape(n, FRAME) ** 2, axis=1) + 1e-12)


def active_rms(x):
    import numpy as np

    rms = frame_rms(x)
    active = rms > rms.max() * 0.05
    return float(np.sqrt(np.mean(rms[active] ** 2)))


def stretch_pauses(x, rng):
    """Lengthen up to three inner pauses (>= 120 ms below -26 dB of the peak frame) by 0.3-1.2 s each, add
    0.3-1.5 s of silence at both ends: the reader pauses between groups and the background can fall there."""
    import numpy as np

    rms = frame_rms(x)
    quiet = rms < rms.max() * 0.05
    voiced = np.flatnonzero(~quiet)
    pauses, start = [], None
    for i in range(voiced[0], voiced[-1] + 1):
        if quiet[i] and start is None:
            start = i
        elif not quiet[i] and start is not None:
            if i - start >= 6:
                pauses.append((start + i) // 2 * FRAME)
            start = None
    chosen = sorted(rng.sample(pauses, min(3, len(pauses))))
    pieces, last, inserted = [], 0, []
    for cut in chosen:
        gap = int(rng.uniform(0.3, 1.2) * 16000)
        pieces += [x[last:cut], np.zeros(gap, dtype=x.dtype)]
        inserted.append(round(gap / 16000, 2))
        last = cut
    pieces.append(x[last:])
    lead, tail = (int(rng.uniform(0.3, 1.5) * 16000) for _ in range(2))
    out = np.concatenate([np.zeros(lead, dtype=x.dtype), *pieces, np.zeros(tail, dtype=x.dtype)])
    return out, {"lead_s": round(lead / 16000, 2), "tail_s": round(tail / 16000, 2), "pauses_added_s": inserted}


def background_sources():
    """Recordings of the zh hwconf version with their rows (start, duration) and source file."""
    index = {r["cut_id"]: r for r in read_jsonl(BACKGROUND / "audio_index/audio-index.jsonl.gz")}
    by_recording = defaultdict(list)
    for r in read_jsonl(BACKGROUND / "records/train.jsonl.gz"):
        ref = r["audio_slots"][0]["ref"]
        entry = index[ref["cut_id"]]
        by_recording[entry["relative_path"]].append((ref["start"], ref["duration"], ref["cut_id"]))
    return {k: sorted(v) for k, v in by_recording.items() if len(v) >= 3}


def take_background(sources, rng, seconds):
    """Consecutive rows of one random recording (one talker most of the time) adding up to ``seconds``."""
    import numpy as np
    import soundfile as sf

    keys = sorted(sources)
    while True:
        path = rng.choice(keys)
        rows = sources[path]
        first = rng.randrange(len(rows))
        pieces, used, have = [], [], 0.0
        with sf.SoundFile(DATA_ROOT / path) as f:
            assert f.samplerate == 16000 and f.channels == 1, path
            for start, duration, cut_id in rows[first:]:
                f.seek(int(start * f.samplerate))
                pieces.append(f.read(int(duration * f.samplerate), dtype="float32"))
                used.append(cut_id)
                have += duration
                if have >= seconds:
                    break
        if have >= seconds:
            audio = np.concatenate(pieces)[: int(seconds * 16000)]
            return audio, used


def mix_one(job, sources, out_dir):
    import numpy as np
    import soundfile as sf

    rng = random.Random(f"{SEED}:mix:{job['id']}")
    fg, rate = sf.read(job["tts_path"], dtype="float32")
    assert rate == 16000
    fg, layout = stretch_pauses(fg, rng)
    total = len(fg) / 16000
    mixed, meta = fg.copy(), {"ratio": job["background_ratio"], "sir_db": job["background_sir_db"], **layout}
    if job["background_ratio"] > 0:
        need = job["background_ratio"] * total
        chunks = rng.choice([1, 2, 3])
        length = need / chunks
        bg, used = take_background(sources, rng, need)
        gain = active_rms(fg) / max(active_rms(bg), 1e-6) / (10 ** (job["background_sir_db"] / 20))
        # 1-3 equal chunks at random places that do not overlap: random gaps share the time left over.
        gaps = sorted(rng.uniform(0, total - need) for _ in range(chunks))
        placed = []
        for k, gap in enumerate(gaps):
            begin, n = gap + k * length, int(length * 16000)
            a = int(begin * 16000)
            piece = bg[k * n : (k + 1) * n] * gain
            mixed[a : a + len(piece)] += piece[: len(mixed) - a]
            placed.append([round(begin, 2), round(length, 2)])
        meta |= {"background_cut_ids": used, "background_spans_s": placed}
    peak = float(np.max(np.abs(mixed)))
    if peak > 0.95:
        mixed *= 0.95 / peak
    path = out_dir / f"{job['id']}.wav"
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(path, mixed, 16000, subtype="PCM_16")
    return {"id": job["id"], "mix_path": str(path), "duration": round(total, 3), "background": meta}


def mix(run):
    qc = {r["id"]: r for r in read_jsonl(run / "qc.jsonl")}
    jobs = [j for j in read_jsonl(run / "jobs.jsonl") if j["category"] == "id_background" and qc.get(j["id"], {}).get("pass")]
    sources = background_sources()
    with ThreadPoolExecutor(16) as pool:  # opus decoding dominates; each clip has its own seeded rng
        rows = list(pool.map(lambda j: mix_one(j, sources, run / "mix"), jobs))
    write_jsonl(run / "mix.jsonl", rows)
    return {"mixed": len(rows), "background_recordings": len(sources),
            "ratios": dict(Counter(r["background"]["ratio"] for r in rows))}


# ---------------------------------------------------------------- export

def checked_text(row):
    """The transcript that passed the number check."""
    return row["hypothesis_paraformer"] if row["checker"] == "paraformer" else row["hypothesis"]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def export(run, register):
    import soundfile as sf
    import yaml

    from audio_data_contract import AudioRecord

    jobs = {j["id"]: j for j in read_jsonl(run / "jobs.jsonl")}
    qc = {r["id"]: r for r in read_jsonl(run / "qc.jsonl")}
    mixed = {m["id"]: m for m in read_jsonl(run / "mix.jsonl")} if (run / "mix.jsonl").exists() else {}
    records, index, report_rows = [], [], []
    for category, (quota, _count, _kind) in CATEGORIES.items():
        ok = [j for j in jobs.values() if j["category"] == category and qc.get(j["id"], {}).get("pass")
              and (category != "id_background" or j["id"] in mixed)]
        ok.sort(key=lambda j: j["id"])
        # Seeded random pick, so the extra long-run texts mix in instead of only topping up the tail.
        random.Random(f"{SEED}:select:{category}").shuffle(ok)
        if len(ok) < quota:
            raise SystemExit(f"{category}: {len(ok)} passed < quota {quota}")
        for job in sorted(ok[:quota], key=lambda j: j["id"]):
            source = Path(mixed[job["id"]]["mix_path"] if category == "id_background" else job["tts_path"])
            dest = OUT / "audio" / category / f"{job['id']}.wav"
            dest.parent.mkdir(parents=True, exist_ok=True)
            if not dest.exists():
                shutil.copyfile(source, dest)
            info = sf.info(dest)
            index.append({"cut_id": job["id"], "root_alias": ROOT_ALIAS, "relative_path": str(dest.relative_to(DATA_ROOT)),
                          "sample_rate": info.samplerate, "channels": info.channels, "num_frames": info.frames,
                          "duration": round(info.frames / info.samplerate, 4)})
            metadata = {
                "confusable_hotwords": job["confusable_hotwords"],
                "category": category, "number_type": job["number_type"], "number": job["number"],
                "spoken_prefix": job["prefix"], "one_read_as": job["one_read_as"], "rhythm": job["rhythm"],
                "tts_text": job["tts_text"], "speaker": job["speaker_id"], "accent": job["accent"],
                "gender": job["gender"], "asr_checker": qc[job["id"]]["checker"], "asr_check": checked_text(qc[job["id"]]),
            }
            if job.get("x_read_as"):
                metadata["x_read_as"] = job["x_read_as"]
            if job.get("repeat_digit"):
                metadata |= {"repeat_digit": job["repeat_digit"], "repeat_length": job["repeat_length"]}
            if category == "id_background":
                metadata["background"] = mixed[job["id"]]["background"]
            records.append(AudioRecord.from_dict({
                "schema_version": "audio-record/1.0", "id": job["id"], "task": "asr_hotwords",
                "audio_slots": [{"name": "primary", "purpose": "primary", "ref": {
                    "dataset_id": DATASET_ID, "version": VERSION, "split": "train", "cut_id": job["id"],
                    "start": 0.0, "duration": round(info.frames / info.samplerate, 4)}}],
                "target": job["target"], "language": "zh", "hotwords": [], "labels": {}, "metadata": metadata,
            }).to_dict())
            report_rows.append(job)
    report = summarize(records, report_rows, qc, mixed)
    write_jsonl(OUT / "records" / "train.jsonl.gz", records)
    write_jsonl(OUT / "audio_index" / "audio-index.jsonl.gz", sorted(index, key=lambda e: e["cut_id"]))
    (OUT / "qc.yaml").write_text(yaml.safe_dump({"passed": not report["failures"], **report}, allow_unicode=True,
                                                 sort_keys=False), encoding="utf-8")
    (OUT / "state.json").write_text(json.dumps({
        "schema_version": "dataset-state/1.0", "dataset_id": DATASET_ID, "version": VERSION, "state": "prepared",
        "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "error": None,
        "metadata": {"owner": "mingdong", "records": len(records)},
    }, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    if report["failures"]:
        raise SystemExit("QC failed, not registered:\n  " + "\n  ".join(report["failures"]))
    if register:
        write_catalog(declaration(report, run))
    return {k: v for k, v in report.items() if k != "samples"}


def summarize(records, jobs, qc, mixed):
    pool, heldout = load_pool()
    pool = set(pool)
    blocked = eval_numbers()
    numbers = [j["number"] for j in jobs]
    counts = [len(r["metadata"]["confusable_hotwords"]) for r in records]
    forbidden = Counter({k: 0 for k in ("eval_number", "duplicate_number", "heldout_word", "outside_pool",
                                        "word_in_target", "duplicate_word")})
    for r in records:
        words = r["metadata"]["confusable_hotwords"]
        forbidden["heldout_word"] += sum(w in heldout for w in words)
        forbidden["outside_pool"] += sum(w not in pool for w in words)
        forbidden["word_in_target"] += sum(w.lower() in r["target"].lower() for w in words)
        forbidden["duplicate_word"] += len(words) - len(set(words))
    forbidden["eval_number"] = sum(n in blocked for n in numbers)
    forbidden["duplicate_number"] = len(numbers) - len(set(numbers))
    bad_id = sum(1 for j in jobs if j["number_type"] == "id"
                 and not (valid_id_body(j["number"][:17]) and id_check_digit(j["number"][:17]) == j["number"][17]))
    by_cat = defaultdict(lambda: {"records": 0, "duration_hours": 0.0})
    for r, j in zip(records, jobs):
        by_cat[j["category"]]["records"] += 1
        by_cat[j["category"]]["duration_hours"] += r["audio_slots"][0]["ref"]["duration"] / 3600
    for v in by_cat.values():
        v["duration_hours"] = round(v["duration_hours"], 2)
    failures = [f"{v} {k}" for k, v in forbidden.items() if v] + ([f"{bad_id} invalid ID numbers"] if bad_id else [])
    if min(counts) < HOTWORDS_PER_RECORD[0] or max(counts) > HOTWORDS_PER_RECORD[1]:
        failures.append(f"hotwords per record outside {HOTWORDS_PER_RECORD}: {min(counts)}-{max(counts)}")
    ids = [j for j in jobs if j["number_type"] == "id"]
    rng = random.Random(f"{SEED}:samples")
    samples = []
    for category in CATEGORIES:
        rows = [(r, j) for r, j in zip(records, jobs) if j["category"] == category]
        samples += rng.sample(rows, 4)
    return {
        "records": len(records),
        "duration_hours": round(sum(r["audio_slots"][0]["ref"]["duration"] for r in records) / 3600, 2),
        "by_category": dict(by_cat),
        "speakers": len({j["speaker_id"] for j in jobs}),
        "speaker_dataset": dict(Counter(j["speaker_dataset"] for j in jobs)),
        "prefix": {k: dict(Counter(j["prefix"] or "（无）" for j in jobs if j["number_type"] == k)) for k in ("phone", "id")},
        "one_read_as": dict(Counter(j["one_read_as"] for j in jobs)),
        "rhythm": {k: dict(Counter(j["rhythm"] for j in jobs if j["number_type"] == k)) for k in ("phone", "id")},
        "id_ending_x": sum(j["number"].endswith("X") for j in ids),
        "x_read_as": dict(Counter(j["x_read_as"] for j in ids if j.get("x_read_as"))),
        "repeat": {"digit": dict(Counter(j["repeat_digit"] for j in jobs if j.get("repeat_digit"))),
                   "length": dict(Counter(j["repeat_length"] for j in jobs if j.get("repeat_length")))},
        "background": {"ratio": dict(Counter(str(mixed[j["id"]]["background"]["ratio"]) for j in jobs
                                             if j["category"] == "id_background"))},
        "hotwords_per_record": {"min": min(counts), "max": max(counts), "mean": round(sum(counts) / len(counts), 2)},
        "forbidden": dict(forbidden),
        "failures": failures,
        "samples": [{"id": r["id"], "audio": str(DATA_ROOT / "datasets" / DATASET_ID / "versions" / VERSION / "audio"
                                                 / j["category"] / f"{r['id']}.wav"),
                     "target": r["target"], "tts_text": j["tts_text"], "speaker": j["speaker_id"],
                     "asr_check": checked_text(qc[r["id"]]),
                     **({"background": mixed[r["id"]]["background"]["ratio"]} if j["category"] == "id_background" else {}),
                     "confusable_hotwords": r["metadata"]["confusable_hotwords"]} for r, j in samples],
    }


def declaration(report, run):
    def artifact(name, kind, path, metadata=None):
        row = {"name": name, "kind": kind, "root_alias": ROOT_ALIAS, "relative_path": str(path.relative_to(DATA_ROOT)),
               "expected_bytes": path.stat().st_size, "sha256": sha256_file(path)}
        return {**row, "metadata": metadata} if metadata else row

    stats = {k: report[k] for k in ("records", "duration_hours", "by_category", "speakers", "speaker_dataset",
                                     "prefix", "one_read_as", "rhythm", "id_ending_x", "x_read_as", "repeat",
                                     "background", "hotwords_per_record")}
    stats["duration_basis"] = "sum of recording durations"
    return {
        "schema_version": "dataset-catalog/2.0", "dataset_id": DATASET_ID, "version": VERSION,
        "languages": ["zh"], "tasks": ["asr_hotwords"], "aliases": [],
        "artifacts": [
            artifact("preparation_state", "dataset-state", OUT / "state.json"),
            artifact("train", "audio-records", OUT / "records" / "train.jsonl.gz", {"record_count": report["records"]}),
            artifact("audio_index", "audio-index", OUT / "audio_index" / "audio-index.jsonl.gz",
                     {"record_count": report["records"], "audio": "16 kHz mono PCM wav under audio/<category>/"}),
            artifact("qc", "quality-report", OUT / "qc.yaml", {"passed": True}),
        ],
        "splits": {"train": {"artifacts": {"records": ["train"], "audio_index": ["audio_index"],
                                           "preparation_state": ["preparation_state"]},
                             "statistics": stats, "provenance": {"preparation_status": "prepared"}}},
        "recipe_parameters": {
            "seed": SEED,
            "categories": {k: {"quota": q, "generated": n, "number_type": t} for k, (q, n, t) in CATEGORIES.items()},
            "prefixes": PREFIXES,
            "rhythms": {k: {r: rhythm_name(g) for r, g in v.items()} for k, v in RHYTHMS.items()},
            "rhythm_weights": {k: {r: round(w, 4) for r, w in v.items()} for k, v in RHYTHM_WEIGHTS.items()},
            "id_x_share": ID_X_SHARE,
            "repeat_digit_weights": REPEAT_DIGIT_WEIGHTS,
            "repeat_lengths": [REPEAT_LENGTHS.start, REPEAT_LENGTHS.stop - 1],
            "repeat_extra": {k: {"texts": n, "run_lengths": [r.start, r.stop - 1]} for k, (n, r) in EXTRA.items()},
            "background_ratios": {str(k): v for k, v in BACKGROUND_RATIOS.items()},
            "background_sir_db": list(BACKGROUND_SIR_DB),
            "background_source": f"{DATASET_ID} id_background: wenetspeech_clean@train-punc-v1-20261102-final-v6-20261201-hwconf-v1-20261207 rows",
            "hotwords_per_record": list(HOTWORDS_PER_RECORD),
            "hotword_pool": str(POOL),
            "tts_model": "Qwen3-TTS-12Hz-1.7B-Base",
            "tts_max_new_tokens": "min(400, max(64, 6 × len(tts_text)))",
            "asr_check": "Qwen3-ASR-1.7B; clips with a different number rechecked with Paraformer-zh (either hearing it exactly passes)",
        },
        "provenance": {
            "preparation_status": "prepared", "owner": "mingdong", "synthetic": True,
            "summary": "警务号码报读训练数据（手机号、身份证），每条配无关警务热词",
            "description": cjk_join(f"""
                单独报读的手机号和身份证号，task asr_hotwords，修 12.05 模型不带热词也读错号码的问题（tdtech_badcase@v4-20261210：
                「幺八」开头听错、连续 6 个 1 少一位、身份证加背景人声出错）。{report['records']:,} 条，{report['duration_hours']} h：
                手机号 8,000、身份证 8,000、连续相同数字 3,000（手机号、身份证各半，3–8 个相同数字，1 最多）、身份证加背景人声 3,000。
                号码随机生成（手机号用在用号段；身份证省份代码、出生日期、顺序码和校验位都合规，约两成以 X 结尾），
                与 tdtech_badcase v4 的 cases.jsonl 标签和热词扫描号码不重复，全部号码互不相同。
                「1」读幺或一各半（整串一致）；节奏连读、分组（手机号 3-4-4，身份证 6-8-4、6-4-4-4、3-3-4-4-4）、逐位停顿各约三分之一；
                X 读作 X 或叉。目标文本是前缀加阿拉伯数字号码加「。」（训练文本终版写法）：交付规范检查 zh_norms.py
                （ts-overlap-20261119/task32-stage2/report-r6，按 scripts/text_final 的规则 5、7、9）查全部 26,000 条目标文本，0 处违例。
                背景人声类：组间停顿再加长、首尾加静音，九成混入一位 WenetSpeech 训练集口语说话人，时长占 10/30/50%，
                报读人比背景高 0–6 dB（鼎桥 idpause 实测约 0–2 dB），一成只加长停顿；目标文本只含报读人的话。
                Qwen3-TTS-12Hz-1.7B-Base 克隆警务术语单说训练集的 train 口音说话人（{report['speakers']} 人），每个号码一人。
                核对：Qwen3-ASR-1.7B 转写，号码逐位一致（幺/一、叉/X 归一）、前缀之外最多差一个音节、没有生成到上限，否则丢弃；
                Qwen3-ASR 自己也会把连续六个 1 少听一个（鼎桥评测音频 id-132/133/136 三条全错），所以号码不一致的再用 Paraformer-zh 转写，
                它听对整串就保留（评测号码音频 59 段上 Qwen3-ASR 听对 {CHECKERS['qwen3']}、Paraformer {CHECKERS['paraformer']}、任一听对 {CHECKERS['either']}）。
                metadata.confusable_hotwords 是从鼎桥内置热词表拆出的 police-pool-train.txt（1,000 词）里随机抽的 5–50 个词（个数均匀），
                不含目标文本里出现的词；hotwords 为空（号码本身不是热词）。police-pool-heldout.txt 留给评测，不用。
                open-audio-llm 热词优化支线 2026-12-10 请求（task39-hotword-confusables/DATA-REQUEST-numbers.md）。质检与样例见 qc.yaml。"""),
            "sources": [
                "Qwen3-TTS-12Hz-1.7B-Base voice cloning (police_terms_single_train train accent references)",
                "wenetspeech_clean@train-punc-v1-20261102-final-v6-20261201-hwconf-v1-20261207 (background speech)",
                str(POOL),
            ],
            "run_dir": str(run),
            "build": {
                "repo": "https://github.com/amphionspace/audio-data-contract",
                "commit": build_commit(),
                "script": "scripts/police_number_reading/run.py",
                "command": " && ".join(f"python scripts/police_number_reading/run.py {stage}" for stage in (
                    "texts", "jobs", "extra", "tts --shard i/n", "asr", "qc", "asr2", "qc", "mix", "export")),
                "seed": SEED,
                "determinism": "statistical",
                "qc": str((OUT / "qc.yaml").relative_to(DATA_ROOT)),
                "note": cjk_join("""texts、qc 用 amphiondata venv（cn2an、opencc、pypinyin），tts 用 conda qwen-tts（6 个分片，GPU 不够时同一分片加
                    --reverse 从另一头做），asr 连本机 vLLM Qwen3-ASR-1.7B，asr2 用 conda fun-asr-nano（Paraformer-zh），export 用 adc-dev 加 PYTHONPATH=src。号码和读法按种子完全复现；合成与混音的音频不保证逐字节一致。"""),
            },
            "known_issues": [
                "全部为合成语音，没有人工听审；号码只按 Qwen3-ASR 核对",
                "背景人声的文字不进目标文本，背景说话人与报读人音量接近时，模型要学会只写报读人",
                "背景人声取自 WenetSpeech 训练集，同一段音频可能也在别的训练数据里带着自己的转写出现",
            ],
        },
    }


def rhythm_name(groups):
    if len(groups) == 1:
        return "continuous"
    return "digit by digit" if set(groups) == {1} else "-".join(map(str, groups))


def build_commit():
    import subprocess

    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    pushed = subprocess.run(["git", "-C", str(REPO), "branch", "-r", "--contains", commit], capture_output=True,
                            text=True, check=False).stdout
    if not pushed.strip():
        raise SystemExit(f"commit {commit} is not on the remote; push it before registering")
    return commit


def write_catalog(spec):
    import yaml

    from audio_data_contract import load_catalog
    from audio_data_contract.catalog import validate_catalog
    from audio_data_contract.types import DatasetSpec

    if CATALOG.exists():
        raise FileExistsError(CATALOG)
    validate_catalog([*load_catalog(REPO / "catalog"), DatasetSpec.from_dict(spec)])
    CATALOG.write_text(yaml.safe_dump([spec], allow_unicode=True, sort_keys=False, width=512), encoding="utf-8")
    print("registered", DATASET_ID, VERSION, file=sys.stderr)


# ---------------------------------------------------------------- main

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=["texts", "jobs", "extra", "tts", "asr", "qc", "asr2", "mix", "export"])
    parser.add_argument("--run", type=Path, default=Path("/workspace/workspace/mingdong/data/amphiondata/police-number-reading-20261210"))
    parser.add_argument("--shard", default="0/1")
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--reverse", action="store_true", help="tts: take the shard's speakers from the last one")
    parser.add_argument("--only-extra", action="store_true", help="tts: only the texts added by the extra stage")
    parser.add_argument("--workers", type=int, default=32)
    parser.add_argument("--asr-url", default="http://127.0.0.1:8014/v1/chat/completions")
    parser.add_argument("--no-register", action="store_true")
    args = parser.parse_args()
    args.run.mkdir(parents=True, exist_ok=True)
    result = {
        "texts": lambda: make_texts(args.run),
        "jobs": lambda: make_jobs(args.run),
        "extra": lambda: make_extra(args.run),
        "tts": lambda: synthesize(args.run, args.batch_size, args.limit, args.shard, args.reverse, args.only_extra),
        "asr": lambda: transcribe(args.run, args.workers, args.asr_url),
        "qc": lambda: quality_check(args.run),
        "asr2": lambda: transcribe_paraformer(args.run, args.batch_size),
        "mix": lambda: mix(args.run),
        "export": lambda: export(args.run, not args.no_register),
    }[args.stage]()
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

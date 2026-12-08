"""LLM pass over hotword distractor candidates (rule (e) of open-audio-llm-b2's request, plus what the rules miss).

For each hotword and its candidates (build_ml_train_confusables.py --dump-pairs), the model says per candidate:
  keep         - a different real word / name that could be confused with it (a valid distractor)
  same_entity  - synonym, alias, translation, abbreviation or expansion, or another name for the same thing
  variant      - the same word in another spelling, inflection, case, number, gender, derivation or diminutive
  garbled      - not a real term: truncated fragment, typo-like garbage, mixed scripts, doubled article
Calls DashScope's OpenAI-compatible endpoint (ALI_API_KEY), WORDS words per request; rows are appended and reruns
skip words already judged. A word whose reply cannot be parsed is retried once, then all its candidates are
written as verdict null (kept by the builder).

usage: python scripts/hotword_bench/judge_confusables.py LANG CANDIDATES.jsonl.gz OUT.jsonl [--model qwen-plus] [--workers 32] [--limit N]
"""
import argparse
import gzip
import json
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

from openai import OpenAI

URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
WORDS = 10
LANGS = {"ar": "Arabic", "pt": "Portuguese", "zh": "Chinese"}
VERDICTS = {"keep", "same_entity", "variant", "garbled"}

SYSTEM = """You review distractor hotwords for {lang} speech-recognition training. Each item has a TARGET hotword
(a rare word or a name that is really spoken in a recording) and CANDIDATES that will be shown to the model next to it
as wrong options. A good candidate is a DIFFERENT real {lang} word or name (or a real foreign name used in {lang}
text) that looks or sounds similar or is related, but would be a wrong transcription. Classify every candidate:
- "keep": a different real word or name; related entities are fine (another city, another person, another party).
- "same_entity": refers to the same thing as the target: synonym, alias, other name or title for the same entity,
  translation or transliteration of the target, abbreviation or acronym of it, or the target with extra words that
  still name the same thing (e.g. "jornal X" for "X").
- "variant": the same word written differently: spelling or transliteration variant, plural / singular, gender,
  case or clitic form, derivation or diminutive of the same word.
- "garbled": not a real term: a truncated fragment, a misspelling that is no word, mixed scripts, duplicated letters
  or articles.
Answer with JSON only: {{"items": [{{"target": "...", "verdicts": {{"<candidate>": "<label>", ...}}}}, ...]}}, one entry per
item, every candidate copied exactly."""

# Chinese: the pilot (zh-hotword-20261207) had qwen-plus call homophone names with other characters (张明 / 章明)
# "variant" and real rare words or names (英子 / 影子, 东北 / 冬梅) "garbled"; those are the distractors wanted.
ZH_NOTE = """
For Chinese: the target may also be an ordinary word of the sentence; candidates are judged the same way.
A candidate written with DIFFERENT characters that sound the same or similar is a different word or name: "keep"
(张明 / 章明, 杨东 / 杨冬, 腾讯 / 腾信, 故事 / 股市). "variant" is only the same characters in traditional / simplified
form, with 儿 / 子 / 们 added or removed, or a written variant of the very same name. Rare personal names, place names,
brands and classical terms are real terms; "garbled" is only for strings no Chinese reader would take as a word or
name (truncated pieces, random character mixes)."""


def ask(client, model, lang, batch):
    items = [{"target": r["word"], "candidates": r["candidates"]} for r in batch]
    msg = client.chat.completions.create(
        model=model, temperature=0, response_format={"type": "json_object"},
        messages=[{"role": "system", "content": SYSTEM.format(lang=LANGS[lang]) + (ZH_NOTE if lang == "zh" else "")},
                  {"role": "user", "content": json.dumps({"items": items}, ensure_ascii=False)}],
        extra_body={"enable_thinking": False})
    data = json.loads(msg.choices[0].message.content)
    out = {}
    for it in data.get("items", []):
        out[it.get("target")] = it.get("verdicts") or {}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lang")
    ap.add_argument("candidates")
    ap.add_argument("out")
    ap.add_argument("--model", default="qwen-plus")
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    with gzip.open(a.candidates, "rt") as stream:
        rows = [json.loads(line) for line in stream]
    if a.limit:
        rows = rows[: a.limit]
    done = set()
    if os.path.exists(a.out):
        with open(a.out) as stream:
            done = {json.loads(line)["word"] for line in stream}
    rows = [r for r in rows if r["word"] not in done]
    client = OpenAI(api_key=os.environ["ALI_API_KEY"], base_url=URL, max_retries=4, timeout=120)
    lock = threading.Lock()
    f = open(a.out, "a")  # noqa: SIM115 - appended to by the worker threads until the end of main
    stats = {"ok": 0, "null": 0}

    def run(batch):
        result = {}
        for attempt in range(2):
            try:
                result = ask(client, a.model, a.lang, batch)
                break
            except Exception as e:  # noqa: BLE001 - logged, retried once, then left unjudged
                print("error", type(e).__name__, str(e)[:200], file=sys.stderr, flush=True)
        lines = []
        for r in batch:
            got = result.get(r["word"], {})
            for c in r["candidates"]:
                v = got.get(c)
                v = v if v in VERDICTS else None
                stats["ok" if v else "null"] += 1
                lines.append(json.dumps({"word": r["word"], "candidate": c, "verdict": v, "model": a.model}, ensure_ascii=False))
        with lock:
            f.write("\n".join(lines) + "\n")
            f.flush()

    batches = [rows[i:i + WORDS] for i in range(0, len(rows), WORDS)]
    with ThreadPoolExecutor(a.workers) as ex:
        for k, _ in enumerate(ex.map(run, batches)):
            if k % 200 == 0:
                print(k, len(batches), stats, flush=True)
    print("done", stats, flush=True)


if __name__ == "__main__":
    main()

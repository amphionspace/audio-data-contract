"""Per-recording decision for each Latin parenthetical in fleurs_zh train (content has Latin letters and no Han): read
(keep the content, drop the brackets) or not read (drop the whole parenthetical). Evidence, in order:
  1. manual overrides from the review of every span either ASR wrote (README 2026-11-24)
  2. whisper-large-v3 (language zh, no FLEURS training, never writes "中文（English）") writes the letters: read
  3. whisper and Qwen3-ASR both insert >= 2 Han characters at the bracket (English read, written as a transliteration,
     e.g. 费卢杰（Fallujah）-> 费卢杰费卢贾): read
  4. otherwise not read. Qwen3-ASR alone is not evidence: it reproduces FLEURS-style annotations it was not told.
Writes decisions.json {id: [{"span", "start", "read", "reason"}]}. Usage: python decide.py"""
import difflib
import gzip
import json
import re
from collections import Counter

R = "/workspace/workspace/mingdong/data/amphiondata/text-final-20261120/v3"
SUP = "/workspace/data/datasets/fleurs_zh/versions/legacy-20260804-final-v2-20261123/text/train_sup_0.jsonl.gz"
SPAN = re.compile(r"\s*[（(]([^（）()㐀-鿿]*[A-Za-z][^（）()㐀-鿿]*)[）)]")
HAN = re.compile(r"[㐀-鿿]")
# span text -> (read, why); every recording of these was listened to through both transcripts
MANUAL = {
    "(Ephesus)": (False, "whisper 写“以弗所 的”，字母匹配来自同句的 Hero Status"),
    "（Sirena）": (False, "whisper 只写一遍 Sanina，没有中文名，分不出读的是中文还是英文"),
    "(Henry Louis Gates)": (False, "whisper 只写一遍英文、Qwen 只写一遍中文，读一遍"),
    "（Cinque Terre）": (False, "字母匹配来自同句后面的五个村名"),
    "(Merenid)": (True, "whisper 写“马里尼德人Marinette”、Qwen 写“马里尼德人 Marinit”，读了两遍"),
    "（Chiao）": (True, "whisper、Qwen 都写“焦立中、齐奥”，英文读成齐奥"),
}


def letters(s):
    return "".join(re.findall(r"[a-z0-9]", s.lower()))


def found(span, hyp):
    a, b = letters(span), letters(hyp or "")
    if not a:
        return 0.0
    return sum(x.size for x in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()) / len(a)


def inserted(label, start, end, hyp):
    lab = label[:start] + label[end:]
    lh, p = "".join(HAN.findall(lab)), len(HAN.findall(lab[:start]))
    hh = "".join(HAN.findall(hyp or ""))
    best = 0
    for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, lh, hh, autojunk=False).get_opcodes():
        if op in ("insert", "replace") and a1 - 1 <= p <= a2 + 1:
            best = max(best, (b2 - b1) - (a2 - a1))
    return best


qwen = {r["id"]: r["asr"] for r in map(json.loads, open(f"{R}/asr/fleurs_zh_train.asr.jsonl"))}
wh = {r["id"]: r["whisper"] for r in map(json.loads, open(f"{R}/whisper/fleurs_zh_train.whisper.jsonl"))}
out, c = {}, Counter()
for row in map(json.loads, gzip.open(SUP, "rt")):
    t = row["text"]
    for m in SPAN.finditer(t):
        span = m.group(0).strip()
        if span in MANUAL:
            read, why = MANUAL[span]
            reason = ("manual: " + why)
        elif found(m.group(1), wh[row["id"]]) >= 0.6:
            read, reason = True, "whisper heard the letters"
        elif inserted(t, m.start(), m.end(), qwen[row["id"]]) >= 2 and inserted(t, m.start(), m.end(), wh[row["id"]]) >= 2:
            read, reason = True, "both ASR insert a transliteration at the bracket"
        else:
            read, reason = False, "not heard"
        out.setdefault(row["id"], []).append({"span": m.group(0), "start": m.start(), "read": read, "reason": reason})
        c[(read, reason.split(":")[0])] += 1
json.dump(out, open(f"{R}/decisions.json", "w"), ensure_ascii=False, indent=1)
print("rows", len(out), "spans", sum(c.values()), {f"{'read' if k[0] else 'drop'} / {k[1]}": v for k, v in sorted(c.items())})

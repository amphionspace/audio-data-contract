"""Decide per Latin parenthetical in fleurs_zh train whether it was read, from the language-auto Qwen3-ASR transcript.
A span counts as read when most of its letters show up, in order, among the Latin letters of the transcript (difflib on
lowercased letters). Control: Latin outside parentheses in the label (always read) should mostly be found too.
Writes judge.json (per span) and prints the counts. Usage: python judge.py"""
import difflib
import gzip
import json
import re
from collections import Counter

R = "/workspace/workspace/mingdong/data/amphiondata/text-final-20261120/v3"
SUP = "/workspace/data/datasets/fleurs_zh/versions/legacy-20260804-final-v2-20261123/text/train_sup_0.jsonl.gz"
LAT = re.compile(r"[（(]\s*([A-Za-z][^（）()㐀-鿿]*?)\s*[）)]")
LETTERS = re.compile(r"[a-z0-9]")
asr = {r["id"]: r for r in map(json.loads, open(f"{R}/asr/fleurs_zh_train.asr.jsonl"))}
rows = [json.loads(l) for l in gzip.open(SUP, "rt")]


def letters(s):
    return "".join(LETTERS.findall(s.lower()))


def found(span, hyp):
    a, b = letters(span), letters(hyp)
    if not a:
        return 0.0
    m = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return sum(x.size for x in m.get_matching_blocks()) / len(a)


out, c = [], Counter()
for r in rows:
    h = asr.get(r["id"], {})
    if "asr" not in h:
        c["no asr"] += 1
        continue
    hyp = h["asr"]
    spans = list(LAT.finditer(r["text"]))
    for m in spans:
        score = found(m.group(1), hyp)
        out.append({"id": r["id"], "span": m.group(0), "score": round(score, 3), "text": r["text"], "asr": hyp})
        c["span read" if score >= 0.6 else "span not read"] += 1
    outside = LAT.sub("", r["text"])
    words = re.findall(r"[A-Za-z][A-Za-z0-9.'\-]*(?: [A-Za-z][A-Za-z0-9.'\-]*)*", outside)
    for w in words:
        if len(letters(w)) >= 3:
            c["control found" if found(w, hyp) >= 0.6 else "control missed"] += 1
json.dump(out, open(f"{R}/judge.json", "w"), ensure_ascii=False, indent=1)
print(dict(c))

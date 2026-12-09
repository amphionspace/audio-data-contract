"""Eval-isolation text check. python check.py RECORDS.jsonl[.gz] ... --refs refs.jsonl --out hits.jsonl
Input rows: {"id", "texts": [str], "lang"}. Output rows: {"id","rule","ref","ref_sources","match"}.
Normalisation as adc check_text.py: NFKC, lower case, non-word characters removed.
Mode per text: zh (any CJK char -> chars, spaces dropped) or en (word tokens).
(a) same-sentence: whole text element or one sentence (split on 。？！.?!) equals a ref; refs need >=5 chars (zh)
    / >=3 words (en); hits on shorter refs are only counted ("short_ref_hits").
(b) containment: zh >=20 shared consecutive chars with a ref of >=20 chars; en >=13 words with a ref of >=13 words."""
import argparse, gzip, json, re, sys, unicodedata
from collections import Counter

CJK = re.compile(r"[぀-ヿ㐀-鿿豈-﫿]")
NONWORD = re.compile(r"[\W_]+")
WORD = re.compile(r"[^\W_]+")
SPLIT = re.compile(r"[。？！.?!]")
ZMIN, EMIN, ZLONG, ELONG = 5, 3, 20, 13


def toks(text):
    t = unicodedata.normalize("NFKC", text or "").lower()
    if CJK.search(t):
        return "zh", NONWORD.sub("", t)
    return "en", tuple(WORD.findall(t))


def length(mode, n):
    return len(n)


def sentences(text):
    yield text
    for s in SPLIT.split(text):
        if s.strip() and s != text:
            yield s


def opn(p):
    return gzip.open(p, "rt", encoding="utf-8") if p.endswith(".gz") else open(p, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--refs", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    exact = {}   # (mode, norm) -> (text, sources); long enough
    short = set()
    zgram, egram = {}, {}
    for line in opn(a.refs):
        if not line.strip():
            continue
        r = json.loads(line)
        mode, n = toks(r["text"])
        if not n:
            continue
        info = (r["text"], r["sources"])
        if length(mode, n) >= (ZMIN if mode == "zh" else EMIN):
            exact.setdefault((mode, n), info)
        else:
            short.add((mode, n))
        if mode == "zh" and len(n) >= ZLONG:
            for i in range(len(n) - ZLONG + 1):
                zgram.setdefault(n[i:i + ZLONG], info)
        elif mode == "en" and len(n) >= ELONG:
            for i in range(len(n) - ELONG + 1):
                egram.setdefault(n[i:i + ELONG], info)
    print(f"refs: {len(exact)} same-sentence-eligible, {len(short)} short, {len(zgram)} zh 20-grams, {len(egram)} en 13-grams", file=sys.stderr)
    rows = hits_n = 0
    cnt, short_hits, flagged = Counter(), 0, set()
    with open(a.out, "w", encoding="utf-8") as out:
        for p in a.inputs:
            with opn(p) as f:
                for line in f:
                    if not line.strip():
                        continue
                    row = json.loads(line)
                    rows += 1
                    seen = set()
                    def emit(rule, info, match):
                        key = (rule, info[0])
                        if key in seen:
                            return
                        seen.add(key)
                        out.write(json.dumps({"id": row["id"], "rule": rule, "ref": info[0], "ref_sources": info[1],
                                              "match": match}, ensure_ascii=False) + "\n")
                        cnt[rule] += 1
                        flagged.add(row["id"])
                    for text in row.get("texts") or []:
                        if not text:
                            continue
                        for s in sentences(text):
                            mode, n = toks(s)
                            if not n:
                                continue
                            if (mode, n) in exact:
                                emit("same-sentence", exact[(mode, n)], s.strip())
                            elif (mode, n) in short:
                                short_hits += 1
                        mode, n = toks(text)
                        if mode == "zh" and len(n) >= ZLONG:
                            for i in range(len(n) - ZLONG + 1):
                                info = zgram.get(n[i:i + ZLONG])
                                if info:
                                    emit("containment", info, n[i:i + ZLONG])
                        elif mode == "en" and len(n) >= ELONG:
                            for i in range(len(n) - ELONG + 1):
                                info = egram.get(n[i:i + ELONG])
                                if info:
                                    emit("containment", info, " ".join(n[i:i + ELONG]))
    print(f"rows {rows}; flagged ids {len(flagged)}; same-sentence hits {cnt['same-sentence']}; "
          f"containment hits {cnt['containment']}; short-ref same-sentence matches (not hits) {short_hits}")


main()

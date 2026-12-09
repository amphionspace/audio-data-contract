"""Candidate real-overlap TS windows from per-speaker-track conversation data (duplexconv zh, seamless_interaction en).

For every kept source window: per-speaker enrollment candidates (single-speaker spans of 3-10 s inside the
recording's verified windows, earliest first) and the busy blocks of the window. The mixture interval is chosen
later (select.py) once the enrollment spans pass the audio check.

    python plan.py --out work/candidates.jsonl.gz
Output rows (one per source window): {corpus, lang, record_id, recording, window_start, window_end, mix_cut,
  turns: [[abs_start, abs_end, spk, text]], spans: {spk: [[start, end, first_turn_start], ...]}, first_turn: {spk: t}}
"""
import argparse
import gzip
import json
import re
from collections import defaultdict

DC = "/workspace/data/datasets/duplexconv/versions/train-label-v1-20261201-ctxclean-20261202-nolyrics-20261203"
SI = "/workspace/data/datasets/seamless_interaction/versions/train-label-v1-20261203"
CORPORA = {
    "duplexconv": {"lang": "zh", "records": f"{DC}/records/train.jsonl.gz",
                   "exclude": [f"{DC}/exclude-records-label-loops.txt"], "skip_lyrics": True},
    "seamless_interaction": {"lang": "en", "records": f"{SI}/records/train.jsonl.gz", "exclude": [], "skip_lyrics": False},
}
PAD = 0.3        # no other-speaker turn within this margin of an enrollment span
JOIN_GAP = 0.8   # own turns closer than this extend one enrollment span
MIN_ENR, MAX_ENR = 3.0, 10.0
# duplexconv upstream junk: an isolated "the" run (CJK, full-width punctuation or the text edge on both sides). On the
# 55 such turns of the first trial pick Qwen3-ASR (no language given) wrote "the" 0 times; whole-"the" turns were silence.
CJK = "\u4e00-\u9fff，。？！、：；“”"
STRAY_THE = re.compile(rf"(?:^|(?<=[{CJK}]))\s*(?:the\s*)+(?=[{CJK}]|$)", re.I)
PUNCT_ONLY = re.compile(rf"^[\s，。？！、：；“”]*$")


def clean_zh(text):
    t = STRAY_THE.sub("", text)
    if t == text:
        return text
    t = t.lstrip("，、：；").strip()
    return "" if PUNCT_ONLY.match(t) else t


def spans_for(turns, spk, w0, w1):
    """Single-speaker spans of `spk` inside one window [w0, w1] (absolute times), in time order."""
    own = [t for t in turns if t[2] == spk]
    other = [t for t in turns if t[2] != spk]
    out = []
    for i, t in enumerate(own):
        s = t[0]
        if any(o[0] < s + 0.05 and o[1] > s - PAD for o in other):  # someone else active at / just before the start
            continue
        end = t[1]
        for u in own[i + 1:]:
            if u[0] - end >= JOIN_GAP:
                break
            end = max(end, u[1])
        nxt = min([o[0] for o in other if o[0] >= s] + [w1 + PAD])
        e = min(end, s + MAX_ENR, nxt - PAD, w1)
        if e - s >= MIN_ENR:
            out.append([round(s, 3), round(e, 3), round(t[0], 3)])
    # drop spans that start inside an earlier kept span (same speech, later start)
    kept = []
    for sp in out:
        if kept and sp[0] < kept[-1][1]:
            continue
        kept.append(sp)
    return kept


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    n = defaultdict(int)
    with gzip.open(args.out, "wt") as fo:
        for corpus, c in CORPORA.items():
            excl = set()
            for p in c["exclude"]:
                excl |= {l.strip() for l in open(p) if l.strip()}
            recs = defaultdict(list)
            for line in gzip.open(c["records"], "rt"):
                r = json.loads(line)
                m = r["metadata"]
                if r["id"] in excl:
                    n[f"{corpus}:skip_loop"] += 1
                    continue
                if c["skip_lyrics"] and "lyrics_removal" in m:
                    n[f"{corpus}:skip_lyrics"] += 1
                    continue
                ref = r["audio_slots"][0]["ref"]
                w0 = ref["start"]
                turns = []
                for t in m["turns"]:
                    text = clean_zh(t["text"]) if c["lang"] == "zh" else t["text"]
                    if text != t["text"]:
                        n[f"{corpus}:stray_the_turns"] += 1
                        if not text:
                            n[f"{corpus}:stray_the_turns_dropped"] += 1
                            continue
                    turns.append([round(w0 + t["start"], 3), round(w0 + t["end"], 3), t["source_speaker"], text])
                recs[m["recording_id"]].append({"record_id": r["id"], "w0": w0, "w1": round(w0 + ref["duration"], 3),
                                                "mix_cut": ref["cut_id"], "mix_version": ref["version"],
                                                "turns": sorted(turns)})
            for rec, wins in recs.items():
                spans, first = defaultdict(list), {}
                for w in sorted(wins, key=lambda x: x["w0"]):
                    for spk in sorted({t[2] for t in w["turns"]}):
                        first.setdefault(spk, min(t[0] for t in w["turns"] if t[2] == spk))
                        spans[spk] += spans_for(w["turns"], spk, w["w0"], w["w1"])
                for w in wins:
                    n[f"{corpus}:windows"] += 1
                    fo.write(json.dumps({"corpus": corpus, "lang": c["lang"], "record_id": w["record_id"], "recording": rec,
                                         "window_start": w["w0"], "window_end": w["w1"], "mix_cut": w["mix_cut"],
                                         "mix_version": w["mix_version"], "turns": w["turns"],
                                         "spans": spans, "first_turn": first}, ensure_ascii=False) + "\n")
    print(json.dumps(n, indent=1))


if __name__ == "__main__":
    main()

"""Pick the real-recording part of the TSE benchmark from the zh v18 / en v1 TS-ASR records.

Rules (README "筛选与配平规则"):
* category by venue: near = RAMC phone calls, AliMeeting headset sum, ICSI headset mix; small = far-field meeting rooms
  (AliMeeting, AISHELL-4, AMI, NOTSOFAR); medium = homes (CHiME-6, DiPCo). Emilia2 (web, unknown venue) is left out.
* only base variants: enrollment from the same view as the mixture and free of other talkers; no added-noise,
  degraded-enrollment, other-recording-enrollment, enrollment-similarity-band, filler-only or paired copies.
* pos: target speech >= 2 s and at most 2 talkers at any moment; neg: at most 2 talkers at any moment.
* one record per window; selected windows of one recording never overlap in time, across all categories;
  at most CAP records per target speaker per category (zh only; the en real corpora are too small to cap).
Usage: python select_real.py OUT_JSONL
"""
import gzip
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
SEED = 20261209
CAP = {"zh": 8, "en": 1000}  # en real corpora have only 8-16 test speakers each, so take every eligible window
# (language, category) -> {corpus: (pos quota, neg quota)}
QUOTA = {
    ("zh", "near"): {"ramc": (150, 38), "alimeeting": (50, 12)},
    ("zh", "small"): {"alimeeting": (100, 25), "aishell4": (100, 25)},
    ("en", "near"): {"icsi": (124, 31)},
    ("en", "small"): {"ami": (100, 25), "notsofar": (100, 25)},
    ("en", "medium"): {"chime6": (72, 18), "dipco": (44, 11)},
}
EXCLUDE = ("-enrollmix", "-ed-", "-xrec", "-snr", "sim-", "pair-", "crowded-lowsim", "filler-", "emilia2")


def category(corpus, view):
    if corpus in ("ramc", "icsi") or view in ("near", "headset", "headset_sum"):
        return "near"
    if corpus in ("chime6", "dipco"):
        return "medium"
    if corpus in ("alimeeting", "alimeeting_eval", "aishell4", "ami", "notsofar"):
        return "small"
    return None


def enroll_view(split):
    if "-en-" in split or split.endswith("-near") or split.endswith("-enear"):
        return "near"
    return "far"


def main(out):
    rows = [json.loads(line) for line in gzip.open(RUN / "inventory/candidates.jsonl.gz", "rt")]
    cand = defaultdict(list)
    for c in rows:
        if c["source"] != "real" or c["kind"] not in ("pos", "neg") or any(x in c["split"] for x in EXCLUDE):
            continue
        if c["enroll_condition"] != "clean" or c["max_concurrent"] > 2:
            continue
        if c["kind"] == "pos" and c["target_s"] < 2.0:
            continue
        _, corpus, recording, view, start, dur = json.loads(c["sig"])
        corpus = "alimeeting" if corpus == "alimeeting_eval" else corpus
        cat = category(corpus, view)
        mix_view = "near" if cat == "near" else "far"
        if cat is None or (corpus != "ramc" and corpus != "icsi" and enroll_view(c["split"]) != mix_view):
            continue
        cand[(c["set"], cat, corpus, c["kind"])].append({**c, "corpus": corpus, "category": cat,
                                                         "recording": recording, "start": start,
                                                         "end": start + dur})
    rng = random.Random(SEED)
    taken = defaultdict(list)  # (corpus, recording) -> [(start, end)]
    chosen = []
    for (lang, cat), corpora in sorted(QUOTA.items()):
        for corpus, (npos, nneg) in sorted(corpora.items()):
            for kind, need in (("pos", npos), ("neg", nneg)):
                pool = sorted(cand[(lang, cat, corpus, kind)], key=lambda c: (c["dataset"], c["version"], c["split"], c["id"]))
                rng.shuffle(pool)
                per_spk, seen, got = Counter(), set(), 0
                for c in pool:
                    if got >= need:
                        break
                    key = (c["corpus"], c["recording"])
                    if c["sig"] in seen or per_spk[c["target_speaker"]] >= CAP[lang]:
                        continue
                    if any(c["start"] < e and s < c["end"] for s, e in taken[key]):
                        continue
                    seen.add(c["sig"])
                    taken[key].append((c["start"], c["end"]))
                    per_spk[c["target_speaker"]] += 1
                    chosen.append(c)
                    got += 1
                print(f"{lang} {cat:6s} {corpus:10s} {kind}: {got}/{need} (pool {len(pool)})", file=sys.stderr)
    with open(out, "w") as f:
        for c in chosen:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    print(len(chosen), "records")


if __name__ == "__main__":
    main(sys.argv[1])

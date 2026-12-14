#!/usr/bin/env python3
"""Automatic follow-up of what the model listener reported (gen/codex_listen.py), on all 1,200 synthetic base samples.

1. Second voice: DiariZen (real/scripts/diarize.py) on the clean-condition reference and enrollment
   (inputs listen/diar/in-<lang>.jsonl, outputs listen/diar/out-<lang>.jsonl). A base sample is flagged when the
   speakers other than the main one add up to >= 0.5 s in its reference or its enrollment.
2. Abrupt end: level of the 50 ms before the 30 ms end fade, relative to the clip's speech level (95th percentile of
   20 ms frame RMS); > -15 dB counts as ending in speech. Reference only where the mixture ends with a target utterance.
Writes <out>/second-voice.jsonl (flagged base samples) and <out>/summary.json (rates per corpus).

    source ../tools/env/bin/activate; python listen_verify.py                       # v3: release/syn-<lang>
    python listen_verify.py --suffix=-r2 --diar listen/diar-r2/final --out listen/verify-r2   # v3.1
(listen/diar-r2/final-<lang>.jsonl = the v3 DiariZen rows with the rows of the replaced base samples overridden.)
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf

V = Path(__file__).resolve().parents[1]
SR = 16000


def tail_db(path):
    w, _ = sf.read(path, dtype="float32")
    fr = w[:len(w) // 320 * 320].reshape(-1, 320)
    rms = np.sqrt((fr ** 2).mean(1) + 1e-12)
    lvl = np.percentile(rms[rms > 1e-5], 95) if (rms > 1e-5).any() else 1e-6
    t = w[-int(0.08 * SR):-int(0.03 * SR)]
    return float(20 * np.log10(np.sqrt((t ** 2).mean() + 1e-12) / lvl))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--suffix", default="")
    ap.add_argument("--diar", default="listen/diar/out", help="DiariZen output prefix, relative to the run dir")
    ap.add_argument("--out", default="listen/verify")
    args = ap.parse_args()
    OUT = V / args.out
    OUT.mkdir(parents=True, exist_ok=True)
    flagged, voice, tail = [], defaultdict(Counter), defaultdict(list)
    for lang in ("zh", "en"):
        root = V / "release" / f"syn-{lang}{args.suffix}"
        man = {}
        for line in open(root / "manifest.jsonl"):
            r = json.loads(line)
            if r["condition"] == "clean":
                man[r["id"]] = r
        diar = defaultdict(dict)
        for line in open(V / f"{args.diar}-{lang}.jsonl"):
            d = json.loads(line)
            assert "error" not in d, d
            rid, kind = d["id"].split("|")
            dur = Counter()
            for s, e, lab in d["segments"]:
                dur[lab] += e - s
            diar[rid][kind] = round(sum(sorted(dur.values())[:-1]), 2)
        for rid, r in sorted(man.items()):
            tc = "+".join(sorted({u["corpus"] for u in r["utterances"] if u["role"] == "target"}))
            for kind, corpus in (("ref", tc), ("enroll", r["enroll_corpus"])):
                c = voice[f"{lang}/{kind}/{corpus}"]
                c["n"] += 1
                c["second_voice"] += diar[rid][kind] >= 0.5
            sec = {k: v for k, v in diar[rid].items() if v >= 0.5}
            if sec:
                flagged.append({"base_id": r["base_id"], "clean_id": rid, "lang": lang, "class": r["class"],
                                "second_voice_s": sec, "target_corpora": tc, "enroll_corpus": r["enroll_corpus"]})
            last = max(r["utterances"], key=lambda u: u["offset"] + u["seconds"])
            if last["role"] == "target":
                tail[f"{lang}/ref/{last['corpus']}"].append(tail_db(root / r["reference"]))
            tail[f"{lang}/enroll/{r['enroll_corpus']}"].append(tail_db(root / r["enrollment"]))
    with open(OUT / "second-voice.jsonl", "w") as f:
        for x in flagged:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    summary = {"second_voice": {k: dict(v) for k, v in sorted(voice.items())},
               "flagged_by_cell": dict(Counter(f"{x['lang']}/{x['class']}" for x in flagged)),
               "flagged": len(flagged),
               "abrupt_end": {k: {"n": len(v), "ends_in_speech": int(sum(x > -15 for x in v))} for k, v in sorted(tail.items())}}
    (OUT / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    print(json.dumps({"flagged": len(flagged), "by_cell": summary["flagged_by_cell"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Language check of the ru/ja/ko/id/th training versions before registration, as ../pt-train-20261129/scripts/pt_lid_probe.py
(itself after open-audio-llm-71's ar_train_lid_probe.py): every source was cleaned by Qwen3-ASR + whisper forced to the
language, which can turn speech of another language into a translation that agrees with a translated subtitle (yodas_ar: 46%
English speech; mTEDx pt: 3 English talks). For each source this takes N rows (2-30 s) of the finalize_ml.py supervisions
(the version is not registered yet), the same rows every run (smallest sha1(SEED:id)), sends the audio whole to a served
original Qwen3-ASR-1.7B with automatic language (ae model cache ar-lid-swap-origall-on1117) and records its language tag and
text next to the row's text. N = 0 takes every eligible row (the follow-up on a suspicious source, as mTEDx pt).

    python ml_lid_probe.py probe URL MODEL N OUT_JSONL LANG [SOURCE ...] [--dry-run DIR] [--no-post]
    python ml_lid_probe.py summary OUT_JSONL [OUT_JSONL ...]
--no-post reads, cuts and encodes the audio but sends nothing (CPU check of the sampling and audio path). summary prints,
per source, the share tagged as the language (id: Malay counts as ambiguous, not as wrong; pt: Brazilian_Portuguese was a
variant) and the most common other tags; rows tagged otherwise are listed in <OUT>.other.jsonl to read by hand.
"""

import argparse
import base64
import hashlib
import heapq
import io
import json
import os
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finalize_ml import SOURCES, R, iter_jsonl

SEED = 20261204
TAG = {"ru": {"Russian"}, "ja": {"Japanese"}, "ko": {"Korean"}, "id": {"Indonesian"}, "th": {"Thai"}}
AMBIGUOUS = {"id": {"Malay"}}


def sample(path, n):
    """n eligible rows (2-30 s) with the smallest sha1(SEED:id); every eligible row when n == 0."""
    heap, rows = [], []
    for r in iter_jsonl(path):
        if not 2.0 <= r["duration"] <= 30.0:
            continue
        if n == 0:
            rows.append(r)
            continue
        key = -int(hashlib.sha1(f"{SEED}:{r['id']}".encode()).hexdigest()[:15], 16)
        if len(heap) < n:
            heapq.heappush(heap, (key, r["id"], r))
        elif key > heap[0][0]:
            heapq.heapreplace(heap, (key, r["id"], r))
    return rows if n == 0 else [r for _, _, r in sorted(heap, reverse=True)]


def wav(s, rec):
    import soundfile as sf

    src = rec["sources"][0]["source"]
    sr = rec["sampling_rate"]
    x, file_sr = sf.read(src, dtype="float32", start=int(s["start"] * sr), frames=int(s["duration"] * sr))
    if x.ndim > 1:
        x = x[:, 0]
    buf = io.BytesIO()
    sf.write(buf, x, file_sr, format="WAV", subtype="PCM_16")
    return base64.b64encode(buf.getvalue()).decode("ascii")


def probe(args):
    report_dir = args.dry_run / "run" if args.dry_run else R
    jobs = []
    for source in args.sources or [s for s in SOURCES[args.lang] if (report_dir / f"finalize/{args.lang}/{s}.json").exists()]:
        fin = json.loads((report_dir / f"finalize/{args.lang}/{source}.json").read_text())
        rows = sample(fin["files"]["supervisions"]["file"], args.n)
        want = {r["recording_id"] for r in rows}
        recs = {rec["id"]: rec for rec in iter_jsonl(fin["files"]["recordings"]["file"]) if rec["id"] in want}
        assert len(recs) == len(want), f"{source}: {len(want) - len(recs)} recordings missing"
        jobs += [(source, s, recs[s["recording_id"]]) for s in rows]
        print(source, len(rows), "rows", flush=True)
    session = None
    if not args.no_post:
        import requests

        session = requests.Session()

    def one(job):
        source, s, rec = job
        audio = wav(s, rec)
        out = {"language": args.lang, "source": source, "id": s["id"], "duration": s["duration"], "ref": s.get("text")}
        if session is None:
            return {**out, "lang": None, "text": None, "audio_bytes": len(audio)}
        body = {"model": args.model, "temperature": 0.0, "max_tokens": 512, "seed": 42,
                "messages": [{"role": "system", "content": ""},
                             {"role": "user", "content": [{"type": "input_audio", "input_audio": {"data": audio, "format": "wav"}}]}]}
        raw = session.post(args.url.rstrip("/") + "/v1/chat/completions", json=body, timeout=300).json()["choices"][0]["message"]["content"] or ""
        lang = raw.split("<asr_text>", 1)[0].replace("language", "").strip() if "<asr_text>" in raw else ""
        return {**out, "lang": lang, "text": raw.split("<asr_text>", 1)[-1].strip()}

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(16) as pool, open(args.out, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(row, ensure_ascii=False) + "\n" for row in pool.map(one, jobs))
    print("rows", len(jobs), "->", args.out, flush=True)


def summary(args):
    for out in args.outs:
        by, other = defaultdict(Counter), []
        for r in iter_jsonl(out):
            lang = r["lang"]
            verdict = "lang" if lang in TAG[r["language"]] else "ambiguous" if lang in AMBIGUOUS.get(r["language"], ()) else lang
            by[(r["language"], r["source"])][verdict] += 1
            if verdict not in ("lang", "ambiguous"):
                other.append(r)
        for (lang, source), c in sorted(by.items()):
            n = sum(c.values())
            tags = "/".join(sorted(TAG[lang]))
            ambiguous = f", {c['ambiguous'] / n:.1%} ambiguous" if c["ambiguous"] else ""
            others = [(k, v) for k, v in c.most_common() if k not in ("lang", "ambiguous")][:6]
            print(f"{lang} {source}: {n} rows, {c['lang'] / n:.1%} {tags}{ambiguous}; others {others}")
        with open(f"{out.removesuffix('.jsonl')}.other.jsonl", "w", encoding="utf-8") as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in other)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("probe")
    p.add_argument("url")
    p.add_argument("model")
    p.add_argument("n", type=int)
    p.add_argument("out")
    p.add_argument("lang", choices=sorted(SOURCES))
    p.add_argument("sources", nargs="*")
    p.add_argument("--dry-run", type=Path)
    p.add_argument("--no-post", action="store_true")
    s = sub.add_parser("summary")
    s.add_argument("outs", nargs="+")
    args = ap.parse_args()
    probe(args) if args.cmd == "probe" else summary(args)


if __name__ == "__main__":
    main()

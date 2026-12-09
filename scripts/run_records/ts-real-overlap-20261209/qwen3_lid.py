"""Automatic-language transcripts from the original Qwen3-ASR-1.7B (served as in open-audio-llm-71's probe,
oal-clean-teacher runs/ts-overlap-20261119/scripts/ar_train_lid_probe.sh: cache ar-lid-swap-origall-on1117) for the
rows of a version, or for the rows listed in --ids. Same request as ar_train_lid_probe.py (no language given, whole clip,
temperature 0, seed 42), so a row's tag here equals the probe's tag for that row.

    python qwen3_lid.py URL MODEL --dataset yodas_ar --version ar-train-v1.1-20261128 --prefix yodas-ar --out OUT.jsonl
        [--ids IDS.txt] [--threads 32] [--shard K --shards N]
Output rows: {"id", "duration", "lang", "text"}; resumes by id.
"""
import argparse
import base64
import io
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from whisper_lid import rows  # noqa: E402


def wav(path, sr, start, dur):
    x, rate = sf.read(path, dtype="float32", start=int(round(start * sr)), frames=int(round(dur * sr)))
    buf = io.BytesIO()
    sf.write(buf, x, rate, format="WAV", subtype="PCM_16")
    return base64.b64encode(buf.getvalue()).decode("ascii")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("url")
    p.add_argument("model")
    p.add_argument("--dataset", default="")
    p.add_argument("--version", default="")
    p.add_argument("--prefix", default="")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--ids", type=Path)
    p.add_argument("--items", type=Path, help="JSONL rows instead of a lhotse version (then --dataset/--version/--prefix unused)")
    p.add_argument("--threads", type=int, default=32)
    p.add_argument("--shard", type=int, default=0)
    p.add_argument("--shards", type=int, default=1)
    args = p.parse_args()
    ids = {l.strip() for l in open(args.ids) if l.strip()} if args.ids else None
    if args.items:  # pre-built rows: {"id", "path", "sr", "start", "duration"} per line (audio-record datasets)
        items = [tuple(r[k] for k in ("id", "path", "sr", "start", "duration")) for r in map(json.loads, open(args.items))
                 if ids is None or r["id"] in ids][args.shard::args.shards]
    else:
        items = rows(args.dataset, args.version, args.prefix, ids)[args.shard::args.shards]
    if args.out.exists():
        done = {json.loads(l)["id"] for l in open(args.out) if l.strip()}
        items = [x for x in items if x[0] not in done]
    print(json.dumps({"todo": len(items)}), file=sys.stderr, flush=True)
    session = requests.Session()

    def one(item):
        sid, path, sr, start, dur = item
        try:
            body = {"model": args.model, "temperature": 0.0, "max_tokens": 512, "seed": 42,
                    "messages": [{"role": "system", "content": ""},
                                 {"role": "user", "content": [{"type": "input_audio", "input_audio": {
                                     "data": wav(path, sr, start, dur), "format": "wav"}}]}]}
            raw = session.post(args.url.rstrip("/") + "/v1/chat/completions", json=body, timeout=600).json()[
                "choices"][0]["message"]["content"] or ""
        except Exception as exc:
            return {"id": sid, "duration": dur, "error": repr(exc)[:200]}
        lang = raw.split("<asr_text>", 1)[0].replace("language", "").strip() if "<asr_text>" in raw else ""
        return {"id": sid, "duration": dur, "lang": lang, "text": raw.split("<asr_text>", 1)[-1].strip()}

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(args.threads) as pool, open(args.out, "a", encoding="utf-8") as f:
        for n, row in enumerate(pool.map(one, items)):
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            if n % 2000 == 0:
                f.flush()
                print(json.dumps({"rows": n}), file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()

"""20-record spot check: render mixture and enrollment clips (16 kHz WAV) of 4 zh + 4 en windows (both positives)
and 2 zh + 2 en negatives, transcribe each enrollment clip and each target's own-track turns with Qwen3-ASR
(no language given), and write spot/spot.jsonl + spot/README.md.

    python spot.py BUILD_DIR --url http://127.0.0.1:18321 --out spot
"""
import argparse
import base64
import gzip
import io
import json
import random
import sys
from pathlib import Path

import numpy as np
import requests
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pick import SR, tracks  # noqa: E402

AUDIO = {
    "duplexconv": "/workspace/data/datasets/duplexconv/versions/train-label-v1-20261201/audio16k_mix",
    "seamless_interaction": "/workspace/data/datasets/seamless_interaction/versions/train-label-v1-20261203/audio16k_mix",
}


def mix_path(ds, cut):
    if ds == "duplexconv":
        return f"{AUDIO[ds]}/{cut.split('--')[0]}/{cut}.flac"
    return f"{AUDIO[ds]}/{cut}.flac"


def crop(ref):
    x, _ = sf.read(mix_path(ref["dataset_id"], ref["cut_id"]), start=int(round(ref["start"] * SR)),
                   frames=int(round(ref["duration"] * SR)), dtype="float32")
    return x


def asr(url, y):
    buf = io.BytesIO()
    sf.write(buf, y, SR, format="WAV", subtype="PCM_16")
    body = {"model": "Qwen3-ASR-1.7B", "temperature": 0.0, "max_tokens": 1024, "seed": 42,
            "messages": [{"role": "system", "content": ""}, {"role": "user", "content": [
                {"type": "input_audio", "input_audio": {"data": base64.b64encode(buf.getvalue()).decode(), "format": "wav"}}]}]}
    raw = requests.post(url + "/v1/chat/completions", json=body, timeout=600).json()["choices"][0]["message"]["content"] or ""
    lang = raw.split("<asr_text>", 1)[0].replace("language", "").strip() if "<asr_text>" in raw else ""
    return lang, raw.split("<asr_text>", 1)[-1].strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build", type=Path)
    ap.add_argument("--url", required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    rng = random.Random(2026)
    pick = []
    for split in ("zh", "en"):
        rows = [json.loads(l) for l in gzip.open(args.build / f"records_{split}.jsonl.gz", "rt")]
        by = {}
        for r in rows:
            by.setdefault(r["labels"]["pair_window"], []).append(r)
        wins = sorted(by)
        rng.shuffle(wins)
        pos_w = [w for w in wins if len(by[w]) == 2 and all(r["labels"]["kind"] == "pos" for r in by[w])][:4]
        neg_w = [w for w in wins if any(r["labels"]["kind"] == "neg" for r in by[w]) and w not in pos_w][:2]
        pick += [r for w in pos_w for r in by[w]] + [r for w in neg_w for r in by[w] if r["labels"]["kind"] == "neg"]
    (args.out / "audio").mkdir(parents=True, exist_ok=True)
    need = {r["metadata"]["enrollment"]["recording"] for r in pick}
    turns = {}
    for line in gzip.open(args.build.parent / "candidates.jsonl.gz", "rt"):
        c = json.loads(line)
        if c["recording"] in need:
            turns.setdefault(c["recording"], []).extend(c["turns"])
    rows = []
    for r in pick:
        enr, mix = (s["ref"] for s in r["audio_slots"])
        tag = r["id"].replace(":", "_")
        mpath = args.out / "audio" / f"{r['labels']['pair_window'].replace(':', '_')}-mix.wav"
        if not mpath.exists():
            sf.write(mpath, crop(mix), SR, subtype="PCM_16")
        epath = args.out / "audio" / f"{tag}-enroll.wav"
        ey = crop(enr)
        sf.write(epath, ey, SR, subtype="PCM_16")
        e_lang, e_text = asr(args.url, ey)
        m = r["metadata"]
        row = {"id": r["id"], "kind": r["labels"]["kind"], "pair_role": r["labels"]["pair_role"], "lang": r["language"],
               "mixture_wav": str(mpath), "enroll_wav": str(epath), "mixture_ref": mix, "enroll_ref": enr,
               "duration_s": r["labels"]["duration_s"], "overlap_s": r["labels"]["overlap_s"],
               "enroll_first_utt": r["labels"]["enroll_first_utt"], "target": r["target"],
               "enroll_asr_lang": e_lang, "enroll_asr": e_text}
        if r["labels"]["kind"] == "pos":
            s = m["target_speaker"]
            w = {"corpus": m["source_dataset"], "recording": m["recording"]}
            path, ch = tracks(w, [s])[s]
            a0 = m["mixture_start"]
            parts = []
            for u in m["window_utts"]:
                if u["speaker"] == s:
                    x, _ = sf.read(path, start=int(max(0, a0 + u["start"] - 0.1) * SR),
                                   frames=int((u["end"] - u["start"] + 0.2) * SR), dtype="float32", always_2d=True)
                    parts += [x[:, ch or 0], np.zeros(int(0.3 * SR), np.float32)]
            row["own_track_asr_lang"], row["own_track_asr"] = asr(args.url, np.concatenate(parts))
        else:
            row["neg_voice_cos"] = m["neg_voice_cos"]
        e = m["enrollment"]
        row["enroll_label_text"] = " ".join(f"[{k}] {t}" for a, b, k, t in sorted(turns.get(e["recording"], []))
                                            if a < e["end"] and b > e["start"])
        rows.append(row)
    with open(args.out / "spot.jsonl", "w") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(len(rows))


if __name__ == "__main__":
    main()

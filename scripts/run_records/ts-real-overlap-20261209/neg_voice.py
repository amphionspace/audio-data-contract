"""Voice check of negative enrollments (ERes2NetV2, zh model as in opensource-label speaker_check.py).

A negative enrollment comes from another recording; duplexconv has no speaker ids, so the same person (a teacher or
streamer in several recordings) could appear in both. Cosine between the negative enrollment (own track, its span)
and every present speaker (own track, own turns in the interval, <= 30 s); >= MAX_COS -> draw another candidate.

    python neg_voice.py work/selected.jsonl --out work/selected_neg.jsonl
"""
import argparse
import json
import random
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from modelscope.pipelines import pipeline

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pick import SR, tracks  # noqa: E402

MODEL = "/workspace/model/modelscope/models/iic--speech_eres2netv2_sv_zh-cn_16k-common/snapshots/master"
MAX_COS = 0.5
TRIES = 20


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("selected")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    sel = [json.loads(l) for l in open(args.selected)]
    model = pipeline(task="speaker-verification", model=MODEL, device="cuda:0")
    cache = {}

    def emb(w, spk, spans):
        key = (w["recording"], spk, tuple(map(tuple, spans)))
        if key not in cache:
            path, ch = tracks(w, [spk])[spk]
            parts, total = [], 0.0
            for a, b in spans:
                b = min(b, a + 30 - total)
                if b <= a:
                    break
                x, _ = sf.read(path, start=int(a * SR), frames=int((b - a) * SR), dtype="float32", always_2d=True)
                parts.append(x[:, ch or 0])
                total += b - a
            e = np.asarray(model([np.concatenate(parts)], output_emb=True)["embs"])[0]
            cache[key] = e / (np.linalg.norm(e) + 1e-9)
        return cache[key]

    key = lambda w: w.get("chunk_id") or w["record_id"]  # noqa: E731  (full run: several chunks per source record)
    by_rec = {key(w): w for w in sel}
    pool = {lang: [(key(w), s) for w in sel if w["lang"] == lang for s in w["present"]] for lang in ("zh", "en")}
    rng = random.Random(11)
    stats = {"neg": 0, "redrawn": 0, "dropped": 0}
    for w in sel:
        if "neg" not in w:
            continue
        own = {s: emb(w, s, [[a, b] for a, b, k, _ in w["turns"] if k == s]) for s in w["present"]}
        cand = (w["neg"]["from_record"], w["neg"]["speaker"])
        for t in range(TRIES):
            src = by_rec[cand[0]]
            ok_id = not (w["corpus"] == "seamless_interaction" and cand[1] in w["present"]) and src["recording"] != w["recording"]
            if ok_id:
                e = emb(src, cand[1], [src["enroll"][cand[1]][:2]])
                cos = {s: round(float(e @ v), 4) for s, v in own.items()}
                if max(cos.values()) < MAX_COS:
                    w["neg"] = {"from_record": src["record_id"], "from_chunk": key(src), "recording": src["recording"], "speaker": cand[1],
                                "span": src["enroll"][cand[1]], "mix_cut": src["mix_cut"], "mix_version": src["mix_version"],
                                "corpus": src["corpus"], "cos": cos, "draws": t + 1}
                    stats["redrawn"] += t > 0
                    stats["neg"] += 1
                    break
            cand = rng.choice(pool[w["lang"]])
        else:
            del w["neg"]
            stats["dropped"] += 1
    with open(args.out, "w") as f:
        for w in sel:
            f.write(json.dumps(w, ensure_ascii=False) + "\n")
    cs = sorted(max(w["neg"]["cos"].values()) for w in sel if "neg" in w)
    print(json.dumps({**stats, "max_cos_p50": cs[len(cs) // 2], "max_cos_p90": cs[9 * len(cs) // 10], "max_cos_max": cs[-1]}))


if __name__ == "__main__":
    main()

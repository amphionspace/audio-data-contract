#!/usr/bin/env python3
"""Automatic checks on the listening sample (listen/<lang>/records.csv, 20 per cell) before any listening,
and the pick of 1 item per cell for the model listener (gen/codex_listen.py).

Per item:
- synthetic: ref_err = ASR(reference) vs text (from eval/runs/syn-<lang>-mixture/per_item.jsonl, LTR normalisation);
  cos_enroll_ref = WeSpeaker ResNet221 cosine(enrollment, reference cut to target_activity)
- real: cos_enroll_mix = WeSpeaker cosine(enrollment, mixture cut to target_activity)
  (embeddings only on the target's speaking segments: digital silence / other talkers pull the cosine down)
- flags: ref_err > 0.2, cos_enroll_ref < 0.5, cos_enroll_mix < 0.3
Pick per cell: the item with the highest suspicion (synthetic: (0.6 - cos_enroll_ref) + ref_err; real: -cos_enroll_mix).
Writes listen/auto/auto.jsonl and listen/auto/pick.jsonl.

    source ../tools/env/bin/activate; python listen_auto.py
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

V = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(V / "tools"))
import screen  # noqa: E402

MODELS = V / "tools" / "models"
OUT = V / "listen" / "auto"


def active(w, act):
    import numpy as np
    return np.concatenate([w[int(a * 16000):int(b * 16000)] for a, b in act])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    screen.cpu_init(str(MODELS / "sig_bak_ovr.onnx"),
                    str(MODELS / "hf" / "wespeaker-voxceleb-resnet221-LM" / "voxceleb_resnet221_LM.onnx"), 8)
    from whisper_normalizer.english import EnglishTextNormalizer
    en_norm = EnglishTextNormalizer()
    rows = []
    for lang in ("zh", "en"):
        ids = [r["id"] for r in csv.DictReader(open(V / "listen" / lang / "records.csv", encoding="utf-8-sig"))]
        man, item = {}, {}
        for s in (f"syn-{lang}", f"real-{lang}"):
            for line in open(V / "release" / s / "manifest.jsonl"):
                r = json.loads(line)
                man[r["id"]] = (s, r)
            for line in open(V / "eval" / "runs" / f"{s}-mixture" / "per_item.jsonl"):
                r = json.loads(line)
                item[r["id"]] = r
        for i in ids:
            s, r = man[i]
            root = V / "release" / s
            out = {"id": i, "set": s, "lang": lang, "cell": f"{r['class']}/{r['condition']}", "flags": []}
            if r["reference"]:
                hyp = item[i]["asr_hyp_ref"]
                if lang == "zh":
                    ref_t, hyp_t = list(screen.zh_norm(r["text"])), list(screen.zh_norm(hyp))
                else:
                    ref_t, hyp_t = en_norm(r["text"]).split(), en_norm(hyp).split()
                err, n = screen.edit_counts_tokens(ref_t, hyp_t)
                e = screen.wesp_emb(screen.load(root / r["enrollment"]))
                g = screen.wesp_emb(active(screen.load(root / r["reference"]), r["target_activity"]))
                out.update({"ref_err": round(err / max(n, 1), 3), "ref_hyp": hyp, "cos_enroll_ref": round(float(e @ g), 3)})
                out["suspicion"] = round((0.6 - out["cos_enroll_ref"]) + out["ref_err"], 3)
                if out["ref_err"] > 0.2:
                    out["flags"].append("ref_err")
                if out["cos_enroll_ref"] < 0.5:
                    out["flags"].append("enroll_ref_cos")
            else:
                e = screen.wesp_emb(screen.load(root / r["enrollment"]))
                g = screen.wesp_emb(active(screen.load(root / r["mixture"]), r["target_activity"]))
                out["cos_enroll_mix"] = round(float(e @ g), 3)
                out["suspicion"] = -out["cos_enroll_mix"]
                if out["cos_enroll_mix"] < 0.3:
                    out["flags"].append("enroll_mix_cos")
            rows.append(out)
            print(json.dumps(out, ensure_ascii=False)[:200], flush=True)
    with open(OUT / "auto.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    best = {}
    for r in rows:
        k = (r["lang"], r["cell"])
        if k not in best or r["suspicion"] > best[k]["suspicion"]:
            best[k] = r
    with open(OUT / "pick.jsonl", "w") as f:
        for k in sorted(best):
            f.write(json.dumps(best[k], ensure_ascii=False) + "\n")
    print(f"items {len(rows)}, flagged {sum(bool(r['flags']) for r in rows)}, picked {len(best)}")


if __name__ == "__main__":
    main()

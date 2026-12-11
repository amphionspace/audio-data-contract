#!/usr/bin/env python3
"""Apply the section-6 screening thresholds to screen.py scores, merge Emilia2 speaker identities, report pass rates.

Items by tier (scheme section 5):
  direct     DNSMOS, NISQA, CER/WER                       (no SIM items)
  screen     + SIM vs the same speaker's other kept utterances (no before/after items)
  screen_se  + SIM processed vs original, CER/WER worsening after SE
Same-speaker SIM = cosine (WeSpeaker ResNet221) to the centroid of the speaker's other utterances that pass the
non-SIM items. Emilia2 identities: speakers (per-episode labels) whose centroids reach --merge cosine are joined
(average linkage); the merged id is written to speaker-map.json.

    python apply_screen.py --scores ../screen/full-out --inputs ../screen/inputs --out ../screen/keep [thresholds]
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np


def load_rows(path):
    return [json.loads(line) for line in open(path) if line.strip()]


def load_emb(out_dir, name):
    path = out_dir / f"{name}.emb.npz"
    if not path.exists():
        return {}
    z = np.load(path)
    return {k: z[k] for k in z.files}


def sim_value(cos, scale):
    return cos if scale == "cos" else (cos + 1) / 2


def merge_identities(centroids, threshold):
    """Average-linkage agglomeration on cosine; returns {speaker: merged id}."""
    names = sorted(centroids)
    groups = [[n] for n in names]
    vec = {n: centroids[n] / np.linalg.norm(centroids[n]) for n in names}
    while True:
        best, pair = threshold, None
        for i in range(len(groups)):
            for j in range(i + 1, len(groups)):
                s = np.mean([vec[a] @ vec[b] for a in groups[i] for b in groups[j]])
                if s >= best:
                    best, pair = s, (i, j)
        if not pair:
            break
        i, j = pair
        groups[i] += groups.pop(j)
    out = {}
    for g in groups:
        merged = sorted(g)[0] if len(g) == 1 else "emilia2-merged:" + sorted(g)[0].split(":", 1)[1]
        for n in g:
            out[n] = merged
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scores", required=True, help="dir with <name>.scores.jsonl / .emb.npz / .in.jsonl")
    ap.add_argument("--out", required=True)
    ap.add_argument("--ovl", type=float, default=3.0)
    ap.add_argument("--sig", type=float, default=3.3)
    ap.add_argument("--nisqa", type=float, default=3.5)
    ap.add_argument("--nisqa-zh", type=float, default=None,
                    help="NISQA floor for Chinese (NISQA rates clean Chinese read speech ~1 MOS lower than English)")
    ap.add_argument("--err", type=float, default=0.10, help="CER (zh) / WER (en) ceiling")
    ap.add_argument("--sim-pre", type=float, default=0.90)
    ap.add_argument("--sim-same", type=float, default=0.60)
    ap.add_argument("--sim-scale", choices=["cos", "cos01"], default="cos")
    ap.add_argument("--err-worsen", type=float, default=0.02)
    ap.add_argument("--merge", type=float, default=0.70, help="Emilia2 identity merge cosine")
    ap.add_argument("--min-pass", type=float, default=0.30, help="sources below this pass rate are dropped")
    args = ap.parse_args()
    src, out = Path(args.scores), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    report, speaker_map = {}, {}
    names = sorted(p.name[:-len(".scores.jsonl")] for p in src.glob("*.scores.jsonl"))
    emilia_centroids = defaultdict(dict)
    decided = {}
    for name in names:
        rows = {r["id"]: r for r in load_rows(src / f"{name}.in.jsonl")}
        scores = {r["id"]: r for r in load_rows(src / f"{name}.scores.jsonl")}
        emb = load_emb(src, name)
        tier = next(iter(rows.values()))["tier"]
        reasons = {}
        for i, r in rows.items():
            s = scores.get(i)
            why = []
            if s is None or s.get("error"):
                why.append("no_score")
            else:
                if s["ovl"] < args.ovl:
                    why.append("ovl")
                if s["sig"] < args.sig:
                    why.append("sig")
                floor = args.nisqa_zh if (r["lang"] == "zh" and args.nisqa_zh is not None) else args.nisqa
                if s.get("nisqa") is not None and s["nisqa"] < floor:
                    why.append("nisqa")
                err = s.get("cer", s.get("wer"))
                if err is None or err > args.err:
                    why.append("err")
                if tier == "screen_se":
                    if sim_value(s["sim_pre"], args.sim_scale) < args.sim_pre:
                        why.append("sim_pre")
                    pre = s.get("cer_pre", s.get("wer_pre"))
                    if pre is not None and err is not None and err - pre > args.err_worsen:
                        why.append("err_worsen")
            reasons[i] = why
        # same-speaker SIM among utterances that pass everything else
        if tier in ("screen", "screen_se") and emb:
            by_spk = defaultdict(list)
            for i, r in rows.items():
                if not reasons[i] and i in emb:
                    by_spk[r["speaker"]].append(i)
            for spk, ids in by_spk.items():
                if len(ids) < 2:
                    for i in ids:
                        reasons[i].append("sim_same_alone")
                    continue
                m = np.stack([emb[i] for i in ids])
                total = m.sum(0)
                for k, i in enumerate(ids):
                    c = total - m[k]
                    cos = float(m[k] @ c / (np.linalg.norm(c) * np.linalg.norm(m[k])))
                    if sim_value(cos, args.sim_scale) < args.sim_same:
                        reasons[i].append("sim_same")
            if name.split("-", 1)[1].startswith("emilia2"):
                lang = name.split("-", 1)[0]
                for spk, ids in by_spk.items():
                    kept = [i for i in ids if not reasons[i]]
                    if kept:
                        emilia_centroids[lang][spk] = np.mean([emb[i] for i in kept], 0)
        passed = [i for i in rows if not reasons[i]]
        rate = len(passed) / max(len(rows), 1)
        report[name] = {"tier": tier, "rows": len(rows), "pass": len(passed), "pass_rate": round(rate, 3),
                        "dropped_source": rate < args.min_pass,
                        "speakers_kept": len({rows[i]["speaker"] for i in passed}),
                        "fail_reasons": dict(Counter(w for v in reasons.values() for w in v).most_common())}
        decided[name] = (rows, reasons, rate < args.min_pass)
    for lang, cents in emilia_centroids.items():
        speaker_map.update(merge_identities(cents, args.merge))
    merged = Counter(v for v in speaker_map.values())
    for name, (rows, reasons, dropped) in decided.items():
        with open(out / f"{name}.keep.jsonl", "w") as w:
            for i, r in rows.items():
                w.write(json.dumps({"id": i, "keep": not reasons[i] and not dropped, "reasons": reasons[i]}) + "\n")
    (out / "speaker-map.json").write_text(json.dumps(speaker_map, ensure_ascii=False, indent=0))
    summary = {"thresholds": vars(args), "sources": report,
               "emilia2_identities": {"speakers": len(speaker_map), "merged_groups": sum(1 for c in merged.values() if c > 1),
                                      "largest_group": max(merged.values()) if merged else 0}}
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    for k, v in report.items():
        print(f"{k:32s} {v['tier']:10s} pass {v['pass']:5d}/{v['rows']:5d} = {v['pass_rate']:.2f}  spk {v['speakers_kept']:4d}  "
              f"{'DROP ' if v['dropped_source'] else ''}{v['fail_reasons']}")
    print(json.dumps(summary["emilia2_identities"]))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""TSE benchmark v3, real part (AF-630; scheme section 4, option A: no reference).

Final pick of the turn-taking windows from ../real/windows-<lang>.jsonl and rendering of the two conditions:
  original         mixture as recorded, enrollment = denoised (SE) single-speaker cut, silences trimmed to <= 0.5 s
  enroll_degraded  same mixture, enrollment through its own simulated room + noise (same protocol as the synthetic part)

An enrollment is usable when it passes the section-6 thresholds (SE tier) and the leakage check (DiariZen finds one
speaker; cosine to every other speaker of the same recording < 0.60). A window is usable when it is in the main
pool, the diarization recheck found no stretch with > 2 talkers, its transcript is usable (Emilia2: both ASR agree)
and at least one of its enrollments is usable. Windows are taken per source up to the quota, at most 3 per target,
AMI test before dev; a source's shortfall is spread over the sources that still have windows.

    python real_build.py --lang en --quota ami:30,chime6:30,dipco:30,notsofar:30,emilia2_dialog:30 \
        --noise noise-pool.json --out ../release/real-en
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402
import prep_pool  # noqa: E402

V = Path(__file__).resolve().parents[1]
SR = build.SR


def load(path):
    return [json.loads(line) for line in open(path) if line.strip()]


def err_of(r, suffix=""):
    e = r.get("cer" + suffix)
    return r.get("wer" + suffix) if e is None else e


def enrollment_pass(lang, scores, leak, args):
    ok, why = {}, {}
    for i, s in scores.items():
        w = []
        if s.get("error"):
            w.append("error")
        else:
            if s["ovl"] < args.ovl:
                w.append("ovl")
            if s["sig"] < args.sig:
                w.append("sig")
            if s.get("nisqa") is not None and s["nisqa"] < (args.nisqa_zh if lang == "zh" else args.nisqa):
                w.append("nisqa")
            e, p = err_of(s), err_of(s, "_pre")
            if e is None or e > args.err:
                w.append("err")
            if s.get("sim_pre") is None or s["sim_pre"] < args.sim_pre:
                w.append("sim_pre")
            if e is not None and p is not None and e - p > args.err_worsen:
                w.append("err_worsen")
        lk = leak.get(i)
        if lk is None:
            w.append("no_leak_check")
        else:
            if not lk["diar_ok"]:
                w.append("leak_diar")
            if not lk["other_ok"]:
                w.append("leak_other")
        ok[i], why[i] = not w, w
    return ok, why


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", required=True, choices=["zh", "en"])
    ap.add_argument("--quota", required=True, help="source:n,...")
    ap.add_argument("--noise", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--screen-dirs", nargs="+", default=[str(V / "screen/real-out"), str(V / "screen/real-out-fix")],
                    help="later dirs override earlier ones per id")
    ap.add_argument("--seed", default="20261211")
    ap.add_argument("--backend", default="gpurir", choices=["gpurir", "pra"])
    ap.add_argument("--ovl", type=float, default=3.0)
    ap.add_argument("--sig", type=float, default=3.3)
    ap.add_argument("--nisqa", type=float, default=3.5)
    ap.add_argument("--nisqa-zh", type=float, default=2.6)
    ap.add_argument("--err", type=float, default=0.10)
    ap.add_argument("--sim-pre", type=float, default=0.90)
    ap.add_argument("--err-worsen", type=float, default=0.02)
    ap.add_argument("--max-per-target", type=int, default=3)
    ap.add_argument("--refill", help="sources allowed to take a shortfall (comma list; default: all)")
    args = ap.parse_args()
    lang, out = args.lang, Path(args.out)
    rng = random.Random(f"{args.seed}:real:{lang}")

    # enrollment candidates: SE'd audio + scores (later screen dirs override)
    se_rows, scores = {}, {}
    for d in args.screen_dirs:
        d = Path(d)
        for f in sorted(d.glob(f"{lang}-*.in.jsonl")):
            se_rows.update({r["id"]: r for r in load(f)})
        for f in sorted(d.glob(f"{lang}-*.scores.jsonl")):
            scores.update({r["id"]: r for r in load(f)})
    leak = {r["id"]: r for r in load(V / "real" / f"leak-{lang}.jsonl")}
    ok, why = enrollment_pass(lang, scores, leak, args)
    cands = {r["id"]: r for r in load(V / "real" / f"enroll-cands-{lang}.jsonl")}

    windows = [w for w in load(V / "real" / f"windows-{lang}.jsonl") if w.get("pool") == "main"]
    usable, drop = [], Counter()
    for w in windows:
        if w.get("diar_flag_over2"):
            drop["diar_over2"] += 1
            continue
        if w["source"] == "emilia2_dialog" and not w.get("asr_consensus_all"):
            drop["asr_disagree"] += 1
            continue
        good = [c for c in w["enroll_cands"] if ok.get(c)]
        if not good:
            drop["no_enrollment"] += 1
            continue
        w["enroll_pick"] = max(good, key=lambda c: (scores[c]["ovl"], c))
        usable.append(w)

    quota = {k: int(v) for k, v in (x.split(":") for x in args.quota.split(","))}
    by_src = defaultdict(list)
    for w in usable:
        by_src[w["source"]].append(w)
    for s in by_src:
        rng.shuffle(by_src[s])
        by_src[s].sort(key=lambda w: w["source"] == "ami" and w.get("split") != "test")  # AMI test first (stable)
    picked, per_target = defaultdict(list), Counter()

    def take(source, n):
        got = 0
        for w in by_src[source]:
            if got >= n:
                break
            if w in picked[source] or per_target[w["target_global"]] >= args.max_per_target:
                continue
            picked[source].append(w)
            per_target[w["target_global"]] += 1
            got += 1
        return got

    short = 0
    for s, n in quota.items():
        short += n - take(s, n)
    refill = args.refill.split(",") if args.refill else list(quota)
    while short > 0:  # spread the shortfall evenly over the refill sources that still have windows
        moved = 0
        for s in sorted(refill, key=lambda s: len(picked[s])):
            if short and take(s, 1):
                short -= 1
                moved += 1
        if not moved:
            break

    noise = json.loads(Path(args.noise).read_text())["pool"]
    kinds = ["musan_noise", "musan_music", "dns5", f"babble_{lang}"]
    prep_pool.init()
    records = []
    for s in quota:
        for w in picked[s]:
            e = se_rows[w["enroll_pick"]]
            feat = prep_pool.features({"path": e["path"], "start": e.get("start"), "end": e.get("end")})
            enroll = build.read_segment(e["path"], e.get("start"), e.get("end"))
            a, b = int(feat["trim"][0] * SR), int(feat["trim"][1] * SR)
            enroll = enroll[a:b]
            enroll *= min(1.0, build.PEAK / max(float(np.abs(enroll).max()), 1e-9))
            room = build.sample_room(rng, 1)
            nspec = build.sample_noise(rng, noise, kinds, len(enroll) / SR)
            f, _, meta = build.room_rirs(room, args.backend)
            deg, _ = build.add_noise(build.conv(enroll, f[0], len(enroll)), nspec)
            deg = build.fade_out(deg.astype(np.float32))
            deg *= min(1.0, build.PEAK / max(float(np.abs(deg).max()), 1e-9))
            mix = build.read_segment(w["audio"])
            rel = Path("audio") / lang
            mix_path = rel / "mixture" / f"{w['id']}.wav"
            build.write_wav(out / mix_path, mix)
            cand = cands[w["enroll_pick"]]
            activity = [[round(u["rel_start"], 3), round(u["rel_end"], 3)] for u in w["target_utts"]]
            common = {
                "lang": lang, "class": "real_turns", "source": w["source"], "split": w.get("split"),
                "rec": w["rec"], "window_id": w["id"], "window_in_source": [w["start"], w["end"]],
                "mixture": str(mix_path), "reference": None, "reference_type": "无",
                "text": w["text"], "text_source": w["text_source"], "target": w["target_global"],
                "speakers": w["speakers"], "n_speakers": w["n_speakers"], "target_activity": activity,
                "overlap_ratio": w["overlap_ratio"], "target_share": w["target_ratio"], "turns": w["turns"],
                "speaker_changes": w["speaker_changes"], "mixture_seconds": round(len(mix) / SR, 3),
                "diar_recheck": {k: w["diar_recheck"].get(k) for k in ("model", "n_speakers", "max_concurrent", "over2_s")},
                "enroll_id": w["enroll_pick"], "enroll_channel": cand.get("channel_kind"),
                "enroll_text": cand.get("text"), "enroll_processing": "DeepFilterNet3 SE, silences trimmed to <= 0.5 s",
                "enroll_scores": {k: scores[w["enroll_pick"]].get(k) for k in ("ovl", "sig", "nisqa", "cer", "wer", "sim_pre")},
            }
            for cond, wav in (("original", enroll), ("enroll_degraded", deg)):
                ep = rel / cond / f"{w['id']}-{cond}.enroll.wav"
                build.write_wav(out / ep, wav)
                records.append({"id": f"{w['id']}-{cond}", "condition": cond, **common, "enrollment": str(ep),
                                "enroll_seconds": round(len(wav) / SR, 3),
                                "enroll_degraded": cond == "enroll_degraded",
                                "enroll_snr_db": nspec["snr_db"] if cond == "enroll_degraded" else None,
                                "enroll_noise": nspec["kind"] if cond == "enroll_degraded" else None,
                                "enroll_room": ({**{k: room[k] for k in ("dims", "rt60", "distances")},
                                                 "rt60_measured": meta[0]["rt60_measured"]}
                                                if cond == "enroll_degraded" else None)})
    build.write_jsonl(out / "manifest.jsonl", records)
    report = {"windows_main": len(windows), "dropped": dict(drop), "usable": len(usable),
              "usable_by_source": {s: len(v) for s, v in by_src.items()},
              "picked_by_source": {s: len(picked[s]) for s in quota}, "quota": quota, "refill": refill,
              "ami_splits": dict(Counter(w.get("split") for w in picked.get("ami", []))),
              "max_per_target": max(per_target.values()) if per_target else 0,
              "enrollment_pass": dict(Counter(why_i for i, w_ in why.items() if i in cands for why_i in (w_ or ["pass"]))),
              "records": len(records)}
    (out / "select-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()

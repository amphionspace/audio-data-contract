"""Pick trial windows, check enrollment spans on the per-speaker audio, fix mixture intervals, add negatives.

    python pick.py --cands work/candidates.jsonl.gz --zh 700 --en 300 --out work/selected.jsonl
Per speaker the enrollment is the earliest single-speaker span (3-10 s, from the verified turns) whose audio passes:
own track active (25 ms frames above max(-65 dBFS, own p95 - 25 dB)) >= OWN_MIN of the span, and every other track
loud (> -50 dBFS and no more than 10 dB below the own track) in <= OTHER_MAX of the frames.
"""
import argparse
import gzip
import json
import random
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from intervals import choose_interval, overlap_seconds  # noqa: E402

DC_AUDIO = "/workspace/data/datasets/duplexconv/versions/train-label-v1-20261201/audio16k"
SI_AUDIO = "/workspace/data/datasets/seamless_interaction/versions/train-label-v1-20261203/audio16k"
SR, FR = 16000, 400
FLOOR, REL = -65.0, 25.0   # own activity: above max(FLOOR, p95 - REL)
OTHER_DB, OTHER_REL = -50.0, 10.0
OWN_MIN, OTHER_MAX = 0.4, 0.10
MAX_SPANS = 3
SEED = 20261209
NEG_P = 0.30
MIN_EOV = 1.0    # seconds with both tracks active inside their turns
MIN_TOR = 6.0    # median dB of the speaker over the loudest other track while it speaks (trial: ~2% below 3 dB)


def tracks(c, spks):
    """(path, channel or None) per speaker."""
    if c["corpus"] == "duplexconv":
        folder = c["recording"].split("--")[0]
        return {s: (f"{DC_AUDIO}/{folder}/{c['recording']}.flac", int(s[2:])) for s in spks}
    return {s: (f"{SI_AUDIO}/{c['recording']}_{s}.flac", None) for s in spks}


def levels(path, ch, a, b):
    x, _ = sf.read(path, start=int(round(a * SR)), frames=int(round((b - a) * SR)), dtype="float32", always_2d=True)
    x = x[:, ch or 0]
    n = len(x) // FR
    if n == 0:
        return np.zeros(0)
    f = x[: n * FR].reshape(n, FR)
    return 10 * np.log10(np.mean(f * f, axis=1) + 1e-12)


def active_db(lv):
    return max(FLOOR, float(np.percentile(lv, 95)) - REL) if len(lv) else 0.0


def check_spans(job):
    """job: (key, trk, spk, spans) -> list of (span, own_ratio, other_ratio)"""
    key, trk, spk, spans = job
    out = []
    for sp in spans:
        own = levels(*trk[spk], sp[0], sp[1])
        oth = [levels(*trk[o], sp[0], sp[1]) for o in trk if o != spk]
        n = min([len(own)] + [len(v) for v in oth])
        if n == 0:
            continue
        own_r = float(np.mean(own[:n] > active_db(own)))
        oth_r = float(max(np.mean((v[:n] > OTHER_DB) & (v[:n] > own[:n] - OTHER_REL)) for v in oth)) if oth else 0.0
        out.append((sp, round(own_r, 3), round(oth_r, 3)))
    return key, spk, out


def energy_overlap(job):
    """Seconds where >= 2 tracks are active (see active_db) inside their own labelled turns, within [a, b];
    per speaker: median level over its active in-turn frames (dBFS) and median target-over-others ratio there
    (own level minus the loudest other track, dB; low = the speaker is buried in the mixture)."""
    key, trk, turns, a, b = job
    raws, act, lvl, tor = {}, {}, {}, {}
    for spk, (p, ch) in trk.items():
        raw = levels(p, ch, a, b)
        lv = raw > active_db(raw)
        mask = np.zeros(len(lv), bool)
        for s, e, k, _ in turns:
            if k == spk:
                mask[max(0, int((s - a) * SR / FR)): int(np.ceil((e - a) * SR / FR))] = True
        raws[spk], act[spk] = raw, lv & mask
    n = min(len(v) for v in raws.values())
    for spk in trk:
        m = act[spk][:n]
        lvl[spk] = round(float(np.median(raws[spk][:n][m])), 1) if m.any() else None
        others = [raws[o][:n] for o in trk if o != spk]
        tor[spk] = round(float(np.median(raws[spk][:n][m] - np.max(others, axis=0)[m])), 1) if m.any() and others else None
    both = np.sum(np.sum([act[s][:n] for s in trk], axis=0) >= 2)
    return key, (round(float(both) * FR / SR, 3), lvl, tor)


def stratum(c):
    return c["recording"].split("--")[0] if c["corpus"] == "duplexconv" else "seamless"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cands", required=True)
    ap.add_argument("--zh", type=int, default=700)
    ap.add_argument("--en", type=int, default=300)
    ap.add_argument("--oversample", type=float, default=1.5)
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    rng = random.Random(SEED)

    # 1. eligible windows with the earliest spans (no audio check yet), one window per recording
    pool = defaultdict(list)
    for line in gzip.open(args.cands, "rt"):
        c = json.loads(line)
        if len({t[2] for t in c["turns"]}) < 2:
            continue
        enroll = {s: (v or [None])[0] for s, v in c["spans"].items()}
        iv = choose_interval(c, enroll)
        if iv is None:
            continue
        inside = [t for t in c["turns"] if t[0] >= iv[0] - 1e-6 and t[1] <= iv[1] + 1e-6]
        present = {t[2] for t in inside}
        if len(present) < 2 or any(not enroll.get(s) for s in present):
            continue
        if overlap_seconds(inside, *iv)[0] < 1.0:
            continue
        pool[stratum(c)].append(c)
    for k in pool:
        rng.shuffle(pool[k])
    sizes = {k: len(v) for k, v in pool.items()}
    zh_total = sum(v for k, v in sizes.items() if k != "seamless")
    want = {k: (round(args.zh * v / zh_total) if k != "seamless" else args.en) for k, v in sizes.items()}
    print(json.dumps({"pool": sizes, "want": want}), flush=True)
    picked = {}
    for k, cs in pool.items():
        seen, lst = set(), []
        for c in cs:
            if c["recording"] in seen:
                continue
            seen.add(c["recording"])
            lst.append(c)
            if len(lst) >= int(want[k] * args.oversample) + 10:
                break
        picked[k] = lst

    # 2. audio check of the first MAX_SPANS spans of every speaker in the picked recordings
    jobs, trks = [], {}
    for k, cs in picked.items():
        for c in cs:
            spks = sorted(c["spans"])
            trk = tracks(c, spks)
            trks[c["record_id"]] = trk
            for s in spks:
                if c["spans"][s]:
                    jobs.append((c["record_id"], trk, s, c["spans"][s][:MAX_SPANS]))
    checked = defaultdict(dict)
    with ProcessPoolExecutor(args.workers) as ex:
        for key, spk, out in ex.map(check_spans, jobs, chunksize=4):
            checked[key][spk] = out
    print(json.dumps({"span_jobs": len(jobs)}), flush=True)

    # 3. final enrollment = earliest passing span; recompute interval
    st = Counter()
    ok_all = defaultdict(list)
    for k, cs in picked.items():
        for c in cs:
            ch = checked[c["record_id"]]
            enroll, info = {}, {}
            for s in c["spans"]:
                ok = [x for x in ch.get(s, []) if x[1] >= OWN_MIN and x[2] <= OTHER_MAX]
                enroll[s] = ok[0][0] if ok else None
                info[s] = {"checked": ch.get(s, []), "chosen": ok[0] if ok else None}
            iv = choose_interval(c, enroll)
            if iv is None:
                st[f"{k}:no_interval"] += 1
                continue
            inside = [t for t in c["turns"] if t[0] >= iv[0] - 1e-6 and t[1] <= iv[1] + 1e-6]
            present = sorted({t[2] for t in inside})
            if len(present) < 2:
                st[f"{k}:iv_1spk"] += 1
                continue
            if any(not enroll.get(s) for s in present):
                st[f"{k}:enroll_audio_fail"] += 1
                continue
            ov, own, own_ov = overlap_seconds(inside, *iv)
            if ov < 1.0:
                st[f"{k}:ov_lt1"] += 1
                continue
            ok_all[k].append({**{x: c[x] for x in ("corpus", "lang", "record_id", "recording", "mix_cut", "mix_version",
                                                    "window_start", "window_end", "first_turn")},
                              "stratum": k, "interval": iv, "turns": inside, "present": present,
                              "enroll": {s: enroll[s] for s in present}, "enroll_check": {s: info[s] for s in present},
                              "overlap_utt_s": round(ov, 3), "speech_s": {s: round(v, 3) for s, v in own.items()},
                              "overlap_own_s": {s: round(v, 3) for s, v in own_ov.items()}})

    # 4. energy-based overlap and audibility; keep the first `want` per stratum that pass
    flat = [w for v in ok_all.values() for w in v]
    with ProcessPoolExecutor(args.workers) as ex:
        eo = dict(ex.map(energy_overlap, [(w["record_id"], {s: trks[w["record_id"]][s] for s in w["present"]},
                                           w["turns"], *w["interval"]) for w in flat], chunksize=2))
    sel = []
    for k, ws in ok_all.items():
        n = 0
        for w in ws:
            if n >= want[k]:
                break
            w["overlap_energy_s"], w["speech_db"], w["tor_db"] = eo[w["record_id"]]
            if w["overlap_energy_s"] < MIN_EOV:
                st[f"{k}:energy_ov_lt{MIN_EOV}"] += 1
                continue
            if any(w["tor_db"].get(s) is None or w["tor_db"][s] < MIN_TOR for s in w["present"]):
                st[f"{k}:buried_target"] += 1
                continue
            n += 1
            sel.append(w)
        st[f"{k}:selected"] = n
    print(json.dumps(st), flush=True)

    # 5. negatives: enrollment of a speaker from another selected window of the same language
    #    (seamless: participant id must not be in the window; duplexconv: voice check later in neg_voice.py)
    by_lang = defaultdict(list)
    for w in sel:
        for s in w["present"]:
            by_lang[w["lang"]].append((w["record_id"], w["recording"], s, w["enroll"][s], w["mix_cut"], w["mix_version"]))
    for w in sel:
        if rng.random() >= NEG_P:
            continue
        for _ in range(50):
            cand = rng.choice(by_lang[w["lang"]])
            if cand[1] == w["recording"]:
                continue
            if w["corpus"] == "seamless_interaction" and cand[2] in w["present"]:
                continue
            w["neg"] = {"from_record": cand[0], "recording": cand[1], "speaker": cand[2], "span": cand[3],
                        "mix_cut": cand[4], "mix_version": cand[5]}
            break
    rng.shuffle(sel)
    with open(args.out, "w") as f:
        for w in sel:
            f.write(json.dumps(w, ensure_ascii=False) + "\n")
    print(json.dumps({"windows": len(sel), "neg": sum("neg" in w for w in sel)}))


if __name__ == "__main__":
    main()

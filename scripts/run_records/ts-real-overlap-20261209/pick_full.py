"""Full run: every eligible source window, tiled into mixtures of at most --max-mix seconds (open-audio-llm-55, 12-09:
<= 45 s, same as the firstother windows). Rules otherwise as the trial (pick.py), except that a recording may give
several mixtures and nothing is sampled.

    python pick_full.py --cands work/candidates.jsonl.gz --max-mix 45 --out work/full/selected.jsonl
Per recording and speaker the enrollment is the earliest of the first MAX_SPANS single-speaker spans that passes the
audio check (pick.check_spans); every mixture of the recording avoids all those spans.
"""
import argparse
import gzip
import json
import random
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from intervals import chunk_intervals, overlap_seconds  # noqa: E402
from pick import MIN_EOV, MIN_TOR, NEG_P, OTHER_MAX, OWN_MIN, check_spans, energy_overlap, stratum, tracks  # noqa: E402

MAX_SPANS = 4
SEED = 20261209


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cands", required=True)
    ap.add_argument("--max-mix", type=float, default=45.0)
    ap.add_argument("--workers", type=int, default=48)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    st = Counter()

    # 1. windows with >= 2 speakers and >= 1 s turn overlap somewhere; their recordings' speakers need span checks
    wins = []
    for line in gzip.open(args.cands, "rt"):
        c = json.loads(line)
        if len({t[2] for t in c["turns"]}) < 2:
            st[f"{stratum(c)}:1spk"] += 1
            continue
        if overlap_seconds(c["turns"], c["window_start"], c["window_end"])[0] < 1.0:
            st[f"{stratum(c)}:no_turn_overlap"] += 1
            continue
        wins.append(c)
    jobs, seen = [], set()
    for c in wins:
        trk = tracks(c, sorted(c["spans"]))
        for s, spans in c["spans"].items():
            if spans and (c["recording"], s) not in seen:
                seen.add((c["recording"], s))
                jobs.append((c["recording"], trk, s, spans[:MAX_SPANS]))
    print(json.dumps({"windows": len(wins), "span_jobs": len(jobs)}), flush=True)
    enroll_of = defaultdict(dict)
    with ProcessPoolExecutor(args.workers) as ex:
        for rec, spk, out in ex.map(check_spans, jobs, chunksize=16):
            ok = [x for x in out if x[1] >= OWN_MIN and x[2] <= OTHER_MAX]
            enroll_of[rec][spk] = ({"span": ok[0][0], "own_active": ok[0][1], "other_loud": ok[0][2]} if ok else None)

    # 2. chunks
    chunks = []
    for c in wins:
        k = stratum(c)
        enroll = {s: (v["span"] if v else None) for s, v in enroll_of[c["recording"]].items()}
        ivs = chunk_intervals(c, enroll, args.max_mix)
        if not ivs:
            st[f"{k}:no_chunk"] += 1
        for iv in ivs:
            inside = [t for t in c["turns"] if t[0] >= iv[0] - 1e-6 and t[1] <= iv[1] + 1e-6]
            present = sorted({t[2] for t in inside})
            if len(present) < 2:
                st[f"{k}:chunk_1spk"] += 1
                continue
            if any(not enroll.get(s) for s in present):
                st[f"{k}:chunk_no_enroll"] += 1
                continue
            ov, own, own_ov = overlap_seconds(inside, *iv)
            if ov < 1.0:
                st[f"{k}:chunk_turn_ov_lt1"] += 1
                continue
            e = enroll_of[c["recording"]]
            chunks.append({"chunk_id": f"{c['record_id']}@{iv[0]:.3f}", **{x: c[x] for x in ("corpus", "lang", "record_id", "recording", "mix_cut", "mix_version",
                                                 "window_start", "window_end", "first_turn")},
                           "stratum": k, "interval": list(iv), "turns": inside, "present": present,
                           "enroll": {s: enroll[s] for s in present},
                           "enroll_check": {s: {"chosen": [e[s]["span"], e[s]["own_active"], e[s]["other_loud"]]} for s in present},
                           "overlap_utt_s": round(ov, 3), "speech_s": {s: round(v, 3) for s, v in own.items()},
                           "overlap_own_s": {s: round(v, 3) for s, v in own_ov.items()}})
    print(json.dumps({"chunks": len(chunks)}), flush=True)

    # 3. energy overlap and audibility
    with ProcessPoolExecutor(args.workers) as ex:
        res = list(ex.map(energy_overlap, [(i, tracks(w, w["present"]), w["turns"], *w["interval"])
                                           for i, w in enumerate(chunks)], chunksize=8))
    sel = []
    for i, (eov, lvl, tor) in res:
        w = chunks[i]
        w["overlap_energy_s"], w["speech_db"], w["tor_db"] = eov, lvl, tor
        if eov < MIN_EOV:
            st[f"{w['stratum']}:energy_ov_lt{MIN_EOV}"] += 1
            continue
        if any(tor.get(s) is None or tor[s] < MIN_TOR for s in w["present"]):
            st[f"{w['stratum']}:buried_target"] += 1
            continue
        st[f"{w['stratum']}:selected"] += 1
        sel.append(w)

    # 4. negatives: a speaker of another recording, same language (voice check: neg_voice.py)
    rng = random.Random(SEED)
    pool = defaultdict(list)
    for w in sel:
        for s in w["present"]:
            pool[w["lang"]].append((w["chunk_id"], w["recording"], s, w["enroll"][s], w["mix_cut"], w["mix_version"]))
    for w in sel:
        if rng.random() >= NEG_P:
            continue
        for _ in range(50):
            cand = rng.choice(pool[w["lang"]])
            if cand[1] == w["recording"] or (w["corpus"] == "seamless_interaction" and cand[2] in w["present"]):
                continue
            w["neg"] = {"from_record": cand[0], "recording": cand[1], "speaker": cand[2], "span": cand[3],
                        "mix_cut": cand[4], "mix_version": cand[5]}
            break
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w") as f:
        for w in sel:
            f.write(json.dumps(w, ensure_ascii=False) + "\n")
    print(json.dumps(dict(sorted(st.items()))), flush=True)
    print(json.dumps({"selected": len(sel), "neg": sum("neg" in w for w in sel)}))


if __name__ == "__main__":
    main()

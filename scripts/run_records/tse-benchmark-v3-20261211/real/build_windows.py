"""Window + enrollment candidates for the real-recording part (scheme §2, §4, §8; option A, no reference).

Window rules (by annotation):
  * 10-30 s; >=2 speakers; >=3 turns and >=2 speaker changes (consecutive same-speaker segments are one turn);
  * every annotated segment padded by MARGIN=0.3 s on both sides -> never >2 speakers at once inside the window;
  * target speech >= 30 % of the window;
  * every target utterance fully inside the window, and no target speech within MARGIN outside it;
  * windows of one recording never overlap; <= CAND_CAP windows per target speaker in the candidate pool
    (the final pick enforces <= 3); a target needs >= 1 enrollment candidate outside the window.
Enrollment candidates: continuous target-only stretches (target segments joined over gaps <= 1 s, span <= 20 s),
  nobody else active within +-MARGIN, >= 5 s annotated speech, sliced with 0.25 s padding (<= 0.5 s silence each side);
  near-talk channel when the source has one (AMI: single IHM segments, never spliced), else the mixture channel.
Usage: python build_windows.py WORK_DIR OUT_DIR SOURCE [SOURCE ...]
  -> OUT_DIR/cands/windows-<source>.jsonl, OUT_DIR/cands/enroll-<source>.jsonl (audio written by write_audio.py)
"""
import gzip
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict

import numpy as np

FPS = 100
MARGIN = 0.3
MIN_WIN, MAX_WIN = 10.0, 30.0
MIN_TGT_RATIO = 0.3
CAND_CAP = 8
ENR_MIN_SPEECH, ENR_MAX_SPAN, ENR_GAP, ENR_PAD = 5.0, 20.0, 1.0, 0.25
SEED = 20261211
BUDGET = {"alimeeting": 400, "aishell4": 150, "emilia2_dialog_zh": 400,
          "ami": 150, "chime6": 150, "dipco": 150, "notsofar": 150, "icsi": 150, "emilia2_dialog_en": 200}
TEXT_SOURCE = {"alimeeting": "human:AliMeeting TextGrid", "aishell4": "human:AISHELL-4 TextGrid (lhotse)",
               "ami": "human:AMI manual words (edinburghcstr/ami segments)", "chime6": "human:CHiME-6 transcriptions (repaired)",
               "dipco": "human:DiPCo transcriptions", "notsofar": "human:NOTSOFAR gt_transcription",
               "icsi": "human:ICSI original transcripts (mrt)",
               "emilia2_dialog": "pending-asr-consensus (Emilia2 pipeline text as placeholder)"}


BAD_TEXT = re.compile(r"\[(unintelligible|inaudible|redacted)[^\]]*\]|@@|<unk>|\*|\?\?|<%>|<\$>|<#>|\[\s*\]", re.I)


def safe(s):
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", s)


def cum0(x):
    return np.concatenate([[0], np.cumsum(x, dtype=np.int64)])


def union_len(iv):
    tot, cur_s, cur_e = 0.0, None, None
    for s, e in sorted(iv):
        if cur_e is None or s > cur_e:
            if cur_e is not None:
                tot += cur_e - cur_s
            cur_s, cur_e = s, e
        else:
            cur_e = max(cur_e, e)
    return tot + (cur_e - cur_s if cur_e is not None else 0.0)


class Rec:
    def __init__(self, r):
        self.r = r
        self.segs = [s for s in r["segs"] if s[2] - s[1] > 0.01]
        self.spks = sorted({s[0] for s in self.segs})
        self.k = {s: i for i, s in enumerate(self.spks)}
        dur = max(r["duration"], max(s[2] for s in self.segs))
        self.N = int(math.ceil(dur * FPS)) + 1
        K, m = len(self.spks), int(round(MARGIN * FPS))
        self.act = np.zeros((K, self.N), bool)
        self.actx = np.zeros((K, self.N), bool)
        for s in self.segs:
            a, b = int(round(s[1] * FPS)), int(round(s[2] * FPS))
            self.act[self.k[s[0]], a:b] = True
            self.actx[self.k[s[0]], max(0, a - m):b + m] = True
        self.dur_frames = int(r["duration"] * FPS)
        self.C_over2 = cum0(self.actx.sum(0) > 2)


def turns_in(segs, ws, we):
    inwin = sorted((s for s in segs if s[2] > ws and s[1] < we), key=lambda s: (s[1], s[2]))
    runs = []
    for s in inwin:
        if not runs or runs[-1] != s[0]:
            runs.append(s[0])
    return len(runs), len(runs) - 1, inwin


def window_cands(rec, k):
    """All (a, b) frame pairs valid for target k by the cheap frame-level rules."""
    R, N = rec, rec.N
    m = int(round(MARGIN * FPS))
    bnd = set()
    for s in R.segs:
        bnd.add(int(round(s[1] * FPS)) - m)
        bnd.add(int(round(s[2] * FPS)) + m)
    B = np.array(sorted(x for x in bnd if 0 <= x < min(N, R.dur_frames)))
    B = B[~R.actx[k, B]]
    if len(B) < 2:
        return []
    others = np.delete(R.act, k, axis=0).any(0)
    Ct, Co, Cov = cum0(R.act[k]), cum0(others), cum0(R.act[k] & others)
    out = []
    lo = np.searchsorted(B, B + int(MIN_WIN * FPS), "left")
    hi = np.searchsorted(B, B + int(MAX_WIN * FPS), "right")
    for i, a in enumerate(B):
        if lo[i] >= hi[i]:
            continue
        b = B[lo[i]:hi[i]]
        L = b - a
        tg = Ct[b] - Ct[a]
        ok = (tg >= MIN_TGT_RATIO * L) & (R.C_over2[b] - R.C_over2[a] == 0) & (Co[b] - Co[a] > 0)
        for j in np.nonzero(ok)[0]:
            out.append((int(a), int(b[j]), float(tg[j] / L[j]), float((Co[b[j]] - Co[a]) / L[j]),
                        float((Cov[b[j]] - Cov[a]) / max(1, tg[j]))))
    return out


def enroll_cands(rec, spk, near_kind):
    R, k = rec, rec.k[spk]
    m = int(round(MARGIN * FPS))
    others = np.delete(R.act, k, axis=0).any(0)
    Co = cum0(others)
    tsegs = sorted([s for s in R.segs if s[0] == spk], key=lambda s: s[1])
    single = near_kind == "ihm_segments"  # AMI: near audio only exists per segment, never splice
    found = []
    for i in range(len(tsegs)):
        j = i
        while not single and j + 1 < len(tsegs) and tsegs[j + 1][1] - tsegs[j][2] <= ENR_GAP \
                and tsegs[j + 1][2] - tsegs[i][1] <= ENR_MAX_SPAN:
            j += 1
        # shrink from the right until exclusive
        while j >= i:
            s, e = tsegs[i][1], max(x[2] for x in tsegs[i:j + 1])
            a, b = max(0, int(round(s * FPS)) - m), min(R.N, int(round(e * FPS)) + m)
            if Co[b] - Co[a] == 0:
                break
            j -= 1
        if j < i:
            continue
        s, e = tsegs[i][1], max(x[2] for x in tsegs[i:j + 1])
        if e - s > ENR_MAX_SPAN + 1e-6:
            continue
        speech = union_len([(x[1], x[2]) for x in tsegs[i:j + 1]])
        if speech >= ENR_MIN_SPEECH:
            found.append((s, e, speech, tsegs[i:j + 1]))
    # greedy non-overlapping, prefer ~6-15 s of speech
    found.sort(key=lambda x: (abs(x[2] - 10.0), x[0]))
    taken = []
    for c in found:
        if all(c[1] <= t[0] or c[0] >= t[1] for t in taken):
            taken.append(c)
    return sorted(taken, key=lambda x: x[0])


def run_source(work, outdir, name):
    lang = "zh" if name in ("alimeeting", "aishell4", "emilia2_dialog_zh") else "en"
    src = "emilia2_dialog" if name.startswith("emilia2") else name
    recs = [json.loads(l) for l in gzip.open(f"{work}/annot-{name}.jsonl.gz", "rt")]
    if src == "emilia2_dialog":
        recs = [r for r in recs if r["coverage"] >= 0.90 and len({s[0] for s in r["segs"]}) >= 2]
    rng = random.Random(f"{SEED}-{name}")
    # enrollment pools: meetings per recording, Emilia per episode (speaker ids are episode-level)
    enr_pool = defaultdict(list)
    objs = {}
    for r in recs:
        if len({s[0] for s in r["segs"]}) < 2:
            continue
        R = Rec(r)
        objs[r["rec"]] = R
        group = r.get("episode", r["rec"])
        for spk in R.spks:
            nk = r["near"].get(spk, {}).get("kind") if r["near"].get(spk) else None
            for s, e, speech, segs in enroll_cands(R, spk, nk):
                enr_pool[(group, spk)].append(dict(rec=r["rec"], spk=spk, s=s, e=e, speech=speech, segs=segs,
                                                   near=r["near"].get(spk)))
    # window candidates
    cands = []
    for rid, R in objs.items():
        group = R.r.get("episode", rid)
        for spk in R.spks:
            if not enr_pool.get((group, spk)):
                continue
            badm = np.zeros(R.N, bool)
            for x in R.segs:
                if x[0] == spk and (BAD_TEXT.search(x[3]) or not x[3].strip()):
                    badm[int(round(x[1] * FPS)):int(round(x[2] * FPS)) + 1] = True
            Cb = cum0(badm)
            for a, b, tr, orat, ovr in window_cands(R, R.k[spk]):
                bad = Cb[b] - Cb[a] > 0
                tier = (1 if bad else 0) * 2 + (0 if orat >= 0.2 else 1) + (4 if R.r.get("coverage", 1.0) < 0.95 else 0)
                cands.append((tier, rng.random(), rid, spk, a, b, tr, orat, ovr))
    cands.sort()
    budget = BUDGET[name]
    n_recs = len({c[2] for c in cands}) or 1
    cap_rec = max(2, math.ceil(3 * budget / n_recs))
    taken = defaultdict(list)
    per_spk, per_rec = Counter(), Counter()
    chosen = []
    for tier, _, rid, spk, a, b, tr, orat, ovr in cands:
        if len(chosen) >= budget:
            break
        R = objs[rid]
        gspk = R.r["spk_global"][spk]
        if per_spk[gspk] >= CAND_CAP or per_rec[rid] >= cap_rec:
            continue
        if any(a < tb and ta < b for ta, tb in taken[rid]):
            continue
        ws, we = a / FPS, b / FPS
        nt, nch, inwin = turns_in(R.segs, ws, we)
        if nt < 3 or nch < 2:
            continue
        group = R.r.get("episode", rid)
        enr = [e for e in enr_pool[(group, spk)] if e["rec"] != rid or e["e"] + ENR_PAD <= ws or e["s"] - ENR_PAD >= we]
        if not enr:
            continue
        taken[rid].append((a, b))
        per_spk[gspk] += 1
        per_rec[rid] += 1
        chosen.append((R, spk, ws, we, tr, orat, ovr, nt, nch, inwin, enr))
    # write
    wins, enrs = [], {}
    for R, spk, ws, we, tr, orat, ovr, nt, nch, inwin, enr in chosen:
        r = R.r
        wid = safe(f"{lang}-{src}-{r['rec']}-{int(round(ws * 1000)):08d}-{spk}")
        k = R.k[spk]
        a, b = int(round(ws * FPS)), int(round(we * FPS))
        cnt = R.act[:, a:b].sum(0)
        cntx = R.actx[:, a:b].sum(0)
        sp_s = {s: round(float(R.act[R.k[s], a:b].sum()) / FPS, 2) for s in R.spks if R.act[R.k[s], a:b].any()}
        others = np.delete(R.act[:, a:b], k, axis=0).any(0)
        cut = sum(max(0.0, min(s[2], we) - max(s[1], ws)) < (s[2] - s[1]) - 1e-6 for s in inwin)
        tutts = [dict(start=round(s[1], 3), end=round(s[2], 3), rel_start=round(s[1] - ws, 3), rel_end=round(s[2] - ws, 3),
                      text=s[3], **({"utt": s[4].get("utt")} if len(s) > 4 and isinstance(s[4], dict) and "utt" in s[4] else {}))
                 for s in inwin if s[0] == spk]
        # enrollment candidates: up to 3, prefer speech near 10 s, then spread over the recording
        enr = sorted(enr, key=lambda e: (abs(e["speech"] - 10.0), e["s"]))[:3]
        eids = []
        for e in enr:
            eid = safe(f"enr-{src}-{e['rec']}-{spk}-{int(round(e['s'] * 1000)):08d}")
            eids.append(eid)
            if eid not in enrs:
                near = e["near"]
                if near and near.get("kind") == "ihm_segments":
                    kind = "near:ami_ihm_segment"
                elif near:
                    kind = "near:headset" if src != "chime6" else "near:binaural"
                elif src == "icsi":
                    kind = "mixture:icsi_headset_mix"
                else:
                    kind = "mixture:same_channel"
                meta = [x[4] for x in e["segs"] if len(x) > 4]
                enrs[eid] = dict(id=eid, lang=lang, text=" ".join(x[3] for x in e["segs"]).strip() if lang == "en"
                                 else "".join(x[3] for x in e["segs"]),
                                 source=src, split=r["split"], rec=e["rec"], speaker=spk, speaker_global=r["spk_global"][spk],
                                 ann_start=round(e["s"], 3), ann_end=round(e["e"], 3), speech_s=round(e["speech"], 2),
                                 n_segments=len(e["segs"]), channel_kind=kind, near=near, seg_meta=meta,
                                 text_source=TEXT_SOURCE[src], windows=[])
            enrs[eid]["windows"].append(wid)
        w = dict(id=wid, lang=lang, source=src, split=r["split"], rec=r["rec"], episode=r.get("episode"),
                 mix_src=r["mix"], start=round(ws, 3), end=round(we, 3), duration=round(we - ws, 3),
                 target=spk, target_global=r["spk_global"][spk], speakers=sorted(sp_s), speaker_speech_s=sp_s,
                 n_speakers=len(sp_s), target_utts=tutts,
                 text=(" " if lang == "en" else "").join(u["text"] for u in tutts).strip(),
                 text_source=TEXT_SOURCE[src],
                 target_s=round(tr * (we - ws), 2), target_ratio=round(tr, 3), interferer_ratio=round(orat, 3),
                 overlap_ratio=round(ovr, 3), overlap_s=round(float((R.act[k, a:b] & others).sum()) / FPS, 2),
                 max_concurrent=int(cnt.max()), max_concurrent_margin=int(cntx.max()),
                 text_flag=bool(any(BAD_TEXT.search(u["text"]) or not u["text"].strip() for u in tutts)),
                 turns=nt, speaker_changes=nch, segments_cut_at_edges=int(cut), enroll_cands=eids,
                 reference_type="无", **({"dialog_text_coverage": r["coverage"]} if "coverage" in r else {}))
        wins.append(w)
    with open(f"{outdir}/windows-{name}.jsonl", "w") as f:
        for w in wins:
            f.write(json.dumps(w, ensure_ascii=False) + "\n")
    with open(f"{outdir}/enroll-{name}.jsonl", "w") as f:
        for e in enrs.values():
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    spk_n = len({w["target_global"] for w in wins})
    cap3 = sum(min(3, v) for v in Counter(w["target_global"] for w in wins).values())
    print(f"{name}: recs {len(objs)} raw_cands {len(cands)} windows {len(wins)} targets {spk_n} "
          f"max_at_cap3 {cap3} enroll {len(enrs)}", flush=True)


if __name__ == "__main__":
    import os
    work, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for name in sys.argv[3:]:
        run_source(work, out, name)

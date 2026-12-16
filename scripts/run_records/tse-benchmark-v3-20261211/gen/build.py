#!/usr/bin/env python3
"""TSE benchmark v3, synthetic part (AF-630; scheme-lixu-20261211.md sections 1-3, 8).

Classes (one per base sample): overlap_high (target speech covered 0.7-1.0 by the other talker), overlap_mid
(0.3-0.7), overlap_low (0-0.3), turns (>= 3 turns, >= 2 speaker changes, at most 2 talkers at once). Every base
sample is rendered under 4 paired conditions: clean, enroll_degraded (mixture clean), mixture_degraded (enrollment
clean), both_degraded; a degradation is reverberation (geometric image-source room) plus additive noise.

Stages, each resumable and deterministic given the inputs:
    build.py plan   --pool pool-zh.jsonl.gz --noise noise-pool.json --lang zh --out OUT [--n 150]
    build.py regrade --base-dir OLD --out OUT   (v4: OLD's base samples, lighter degradation)
    build.py rir    --out OUT [--backend pra|gpurir] [--workers 64]
    build.py render --out OUT [--workers 64]
    build.py check  --out OUT
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 16000
FRAME = 0.01
CLASSES = {"overlap_high": (0.7, 1.0), "overlap_mid": (0.3, 0.7), "overlap_low": (0.0, 0.3), "turns": None}
CONDITIONS = ("clean", "enroll_degraded", "mixture_degraded", "both_degraded")
LUFS = (-33.0, -25.0)
SNR = (-5.0, 15.0)
ROOM = {"length": (3.0, 10.0), "width": (3.0, 8.0), "height": (2.5, 4.0), "rt60": (0.2, 0.9), "distance": (0.5, 3.0)}
MIX_SECONDS = {"pair": (3.0, 30.0), "turns": (10.0, 30.0)}
TARGET_SHARE = 0.3
TURN_GAP = (-0.5, 0.8)
FADE = 0.03
PEAK = 0.9
MAX_TARGET_PER_CELL = 3
GENERATOR_VERSION = "v3-1"
# v4 (AF-630, 李煦 12-14): lighter degradation, other parameters unchanged
DISTANCE_V4 = (0.5, 2.0)  # source-to-microphone distance <= 2 m (was ROOM["distance"])
SNR_SHIFT_V4 = 5.0  # noise SNR U(0, 20) dB (was SNR): the v3.1 SNR + 5 dB, same noise clips


# --- io -------------------------------------------------------------------------------------------------------------

def rows(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def write_jsonl(path, items):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "wt", encoding="utf-8") as stream:
        for r in items:
            stream.write(json.dumps(r, ensure_ascii=False) + "\n")


def read_segment(path, start=None, end=None):
    info = sf.info(path)
    a = int(round((start or 0.0) * info.samplerate))
    b = None if end is None else int(round(end * info.samplerate))
    w, sr = sf.read(path, start=a, stop=b, dtype="float32", always_2d=False)
    if w.ndim > 1:
        w = w.mean(axis=1)
    if sr != SR:
        from scipy.signal import resample_poly

        g = math.gcd(sr, SR)
        w = resample_poly(w, SR // g, sr // g).astype(np.float32)
    return w


def write_wav(path, w):
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(path, w.astype(np.float32), SR, subtype="PCM_16")


# --- text -----------------------------------------------------------------------------------------------------------

def plain(text, lang):
    if lang == "zh":
        return re.sub(r"[\W_]", "", text)
    return re.findall(r"[^\W_]+(?:'[^\W_]+)*", text.lower())


def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def distinct(a, b, lang):
    """Different content: normalized edit distance >= 0.5 (VCTK and AISHELL-3 speakers read shared prompts)."""
    a, b = plain(a, lang), plain(b, lang)
    if not a or not b:
        return True
    return edit_distance(a, b) >= 0.5 * max(len(a), len(b))


def join_text(texts, lang):
    return "".join(texts) if lang == "zh" else " ".join(texts)


# --- activity -------------------------------------------------------------------------------------------------------

def activity(u, frames=None):
    n = frames if frames is not None else int(math.ceil(u["seconds"] / FRAME))
    a = np.zeros(n, bool)
    for s, e in u["vad"]:
        a[int(s / FRAME):int(math.ceil(e / FRAME))] = True
    return a


def timeline_activity(placed, total):
    """{speaker: bool frames} over the mixture for placed = [(utt, offset_seconds)]."""
    n = int(math.ceil(total / FRAME)) + 1
    act = defaultdict(lambda: np.zeros(n, bool))
    for u, off in placed:
        for s, e in u["vad"]:
            act[u["speaker"]][int((off + s) / FRAME):int(math.ceil((off + e) / FRAME))] = True
    return act


def scene_stats(placed, target, total):
    act = timeline_activity(placed, total)
    t = act[target]
    others = np.zeros_like(t)
    for s, a in act.items():
        if s != target:
            others |= a
    count = sum(a.astype(int) for a in act.values())
    speech = t.sum() * FRAME
    return {"overlap_ratio": round(float((t & others).sum() / max(t.sum(), 1)), 4),
            "target_speech": round(float(speech), 3), "target_share": round(float(speech / total), 4),
            "max_talkers": int(count.max()), "mixture_seconds": round(total, 3)}


# --- planning -------------------------------------------------------------------------------------------------------

class Pool:
    def __init__(self, path, lang, exclude=()):
        self.lang = lang
        self.utts = [r for r in rows(path) if "error" not in r and r["id"] not in exclude]
        self.by_speaker = defaultdict(list)
        for u in self.utts:
            self.by_speaker[u["speaker"]].append(u)
        self.speakers = sorted(self.by_speaker)
        self.targets = defaultdict(list)  # corpus -> eligible target speakers
        for s in self.speakers:
            us = self.by_speaker[s]
            if any(u["enroll_ok"] for u in us) and len(us) >= 3:
                self.targets[us[0]["corpus"]].append(s)


def place_sources(rng, dims, mic, sources, distance):
    """Source positions around the microphone (each >= 0.5 m apart, >= 0.3 m from the walls); may return fewer."""
    pos = []
    for _ in range(sources):
        for _ in range(200):
            d = rng.uniform(*distance)
            z = rng.uniform(1.1, 1.8)
            dz = z - mic[2]
            if abs(dz) >= d:
                continue
            h, az = math.sqrt(d * d - dz * dz), rng.uniform(0, 2 * math.pi)
            p = [mic[0] + h * math.cos(az), mic[1] + h * math.sin(az), z]
            if not (0.3 <= p[0] <= dims[0] - 0.3 and 0.3 <= p[1] <= dims[1] - 0.3):
                continue
            if any(math.dist(p, q) < 0.5 for q in pos):
                continue
            pos.append(p)
            break
    return pos


def sample_room(rng, sources):
    for _ in range(1000):
        dims = [rng.uniform(*ROOM["length"]), rng.uniform(*ROOM["width"]), rng.uniform(*ROOM["height"])]
        mic = [rng.uniform(0.5, dims[0] - 0.5), rng.uniform(0.5, dims[1] - 0.5), rng.uniform(0.8, 1.5)]
        pos = place_sources(rng, dims, mic, sources, ROOM["distance"])
        if len(pos) == sources:
            return {"dims": [round(x, 3) for x in dims], "rt60": round(rng.uniform(*ROOM["rt60"]), 3),
                    "mic": [round(x, 3) for x in mic], "sources": [[round(x, 3) for x in p] for p in pos],
                    "distances": [round(math.dist(p, mic), 3) for p in pos]}
    raise RuntimeError("no room layout")


def regrade_room(rng, room, sources):
    """v4: the same room (size, RT60, microphone) with its sources re-placed at DISTANCE_V4 from the microphone."""
    for _ in range(1000):
        pos = place_sources(rng, room["dims"], room["mic"], sources, DISTANCE_V4)
        if len(pos) == sources:
            return {**room, "sources": [[round(x, 3) for x in p] for p in pos],
                    "distances": [round(math.dist(p, room["mic"]), 3) for p in pos]}
    raise RuntimeError("no source layout")


def sample_noise(rng, noise_pool, kinds, seconds):
    kind = rng.choice(kinds)
    items, parts, have = noise_pool[kind], [], 0.0
    while have < seconds + 0.05:
        it = rng.choice(items)
        length = it["end"] - it["start"]
        start = it["start"] + (rng.uniform(0, length - (seconds - have)) if length > seconds - have else 0.0)
        take = min(length - (start - it["start"]), seconds - have + 0.05)
        parts.append({"path": it["path"], "start": round(start, 3), "end": round(start + take, 3)})
        have += take
    return {"kind": kind, "parts": parts, "snr_db": round(rng.uniform(*SNR), 2)}


class Planner:
    def __init__(self, pool, noise_pool, seed, n):
        self.pool, self.noise_pool, self.seed, self.n = pool, noise_pool, seed, n
        self.used_target_utts = set()
        self.interferer_uses = Counter()
        lang = pool.lang
        self.noise_kinds = ["musan_noise", "musan_music", "dns5", f"babble_{lang}"]

    def pick_target(self, rng, corpus, counts):
        cands = [s for s in self.pool.targets[corpus] if counts[s] < MAX_TARGET_PER_CELL]
        rng.shuffle(cands)
        return cands

    def enrollment(self, rng, speaker, mixture_texts, exclude=()):
        lang = self.pool.lang
        opts = [u for u in self.pool.by_speaker[speaker] if u["enroll_ok"] and u["id"] not in exclude
                and all(distinct(u["text"], t, lang) for t in mixture_texts)]
        return rng.choice(opts) if opts else None

    def interferer_utts(self, rng, exclude_speakers, texts, need=1, min_speech=0.0):
        lang = self.pool.lang
        for _ in range(60):
            s = rng.choice(self.pool.speakers)
            if s in exclude_speakers:
                continue
            us = [u for u in self.pool.by_speaker[s] if self.interferer_uses[u["id"]] < 2
                  and u["speech"] >= min_speech and all(distinct(u["text"], t, lang) for t in texts)]
            if len(us) >= need:
                return s, rng.sample(us, need)
        return None, None

    def plan_pair(self, rng, cls, speaker):
        lo, hi = CLASSES[cls]
        lang = self.pool.lang
        utts = [u for u in self.pool.by_speaker[speaker] if u["id"] not in self.used_target_utts]
        rng.shuffle(utts)
        for T in utts[:8]:
            for _ in range(12):
                min_speech = 0.7 * T["speech"] if cls == "overlap_high" else 0.0
                other, picked = self.interferer_utts(rng, {speaker}, [T["text"]], 1, min_speech)
                if not other:
                    continue
                I = picked[0]
                aT, aI = activity(T), activity(I)
                cov = np.convolve(aT.astype(float), aI[::-1].astype(float))  # index m -> lag k = m - (len(aI) - 1)
                k = np.arange(len(cov)) - (len(aI) - 1)
                start = np.minimum(0, k)
                end = np.maximum(len(aT), k + len(aI))
                total = (end - start) * FRAME
                ratio = cov / max(aT.sum(), 1)
                share = aT.sum() * FRAME / total
                ok = ((ratio >= lo) & ((ratio < hi) | (hi >= 1.0)) & (total >= MIX_SECONDS["pair"][0])
                      & (total <= MIX_SECONDS["pair"][1]) & (share >= TARGET_SHARE))
                if not ok.any():
                    continue
                goal = rng.uniform(lo, hi)
                gap = np.where(ok, np.abs(ratio - goal), np.inf)
                best = np.nonzero(gap <= gap.min() + 0.01)[0]
                m = int(rng.choice(list(best)))
                off_t, off_i = -start[m] * FRAME, (k[m] - start[m]) * FRAME
                placed = [(T, off_t), (I, off_i)]
                st = scene_stats(placed, speaker, float(total[m]))  # re-check on the timeline grid
                if not (lo <= st["overlap_ratio"] and (st["overlap_ratio"] < hi or hi >= 1.0)
                        and st["target_share"] >= TARGET_SHARE):
                    continue
                enroll = self.enrollment(rng, speaker, [T["text"], I["text"]], exclude={T["id"]})
                if not enroll:
                    continue
                return placed, enroll, float(total[m]), 2, 1
        return None

    def plan_turns(self, rng, speaker):
        lang = self.pool.lang
        own = [u for u in self.pool.by_speaker[speaker] if u["id"] not in self.used_target_utts]
        for _ in range(30):
            k = 2 if rng.random() < 0.6 else 3
            goal = rng.uniform(12.0, 24.0)
            enroll_first = self.enrollment(rng, speaker, [])
            if not enroll_first:
                return None
            pool_t = [u for u in own if u["id"] != enroll_first["id"]]
            rng.shuffle(pool_t)
            others, texts = [], [enroll_first["text"]]
            exclude = {speaker}
            other_utts = {}
            for _ in range(k - 1):
                s, us = self.interferer_utts(rng, exclude, texts, need=3)
                if not s:
                    break
                others.append(s)
                exclude.add(s)
                other_utts[s] = list(us)
            if len(others) != k - 1:
                continue
            first = speaker if rng.random() < 0.5 else rng.choice(others)
            seq, placed, t_end_prev, t_end_prev2, cursor = [], [], None, None, 0.0
            texts_used = []
            ok = True
            while True:
                who = first if not seq else (rng.choice(others) if seq[-1] == speaker else speaker)
                src = pool_t if who == speaker else other_utts[who]
                cand = [u for u in src if all(distinct(u["text"], t, lang) for t in texts_used + [enroll_first["text"]])
                        and u not in [p for p, _ in placed]]
                if not cand:
                    break
                u = cand[0]
                if not placed:
                    off = 0.0
                else:
                    prev, prev_off = placed[-1]
                    onset = prev_off + prev["vad"][-1][1] + rng.uniform(*TURN_GAP)
                    off = onset - u["vad"][0][0]
                    if t_end_prev2 is not None and off + u["vad"][0][0] < t_end_prev2:
                        off = t_end_prev2 - u["vad"][0][0]  # never three talkers at once
                    off = max(off, prev_off)
                placed.append((u, off))
                seq.append(who)
                texts_used.append(u["text"])
                t_end_prev2 = t_end_prev
                t_end_prev = off + u["vad"][-1][1]
                begin = min(o for _, o in placed)
                total = max(o + p["seconds"] for p, o in placed) - begin
                if total >= goal or len(placed) >= 10:
                    break
            if len(placed) < 3:
                continue
            begin = min(o for _, o in placed)
            placed = [(u, o - begin) for u, o in placed]
            total = max(o + u["seconds"] for u, o in placed)
            changes = sum(a != b for a, b in zip(seq, seq[1:]))
            if not (MIX_SECONDS["turns"][0] <= total <= MIX_SECONDS["turns"][1]) or changes < 2:
                continue
            st = scene_stats(placed, speaker, total)
            if st["target_share"] < TARGET_SHARE or st["max_talkers"] > 2 or speaker not in seq:
                continue
            enroll = self.enrollment(rng, speaker, [u["text"] for u, _ in placed], exclude={u["id"] for u, _ in placed})
            if not enroll:
                continue
            return placed, enroll, total, len(seq), changes
        return None

    def make_plan(self, rng, lang, cls, base, speaker, got):
        """Plan record of one base sample from a planned scene; marks its utterances as used."""
        placed, enroll, total, n_turns, changes = got
        st = scene_stats(placed, speaker, total)
        speakers = sorted({u["speaker"] for u, _ in placed}, key=lambda s: (s != speaker, s))
        levels = {s: round(rng.uniform(*LUFS), 2) for s in speakers}
        mix_room = sample_room(rng, len(speakers))
        enr_room = sample_room(rng, 1)
        enr_seconds = enroll["trim"][1] - enroll["trim"][0]
        plan = {
            "base_id": base, "lang": lang, "class": cls, "target": speaker, "speakers": speakers,
            "levels_lufs": levels, "mixture_seconds": round(total, 3),
            "utterances": [{"id": u["id"], "corpus": u["corpus"], "speaker": u["speaker"],
                            "role": "target" if u["speaker"] == speaker else "interferer",
                            "path": u["path"], "start": u.get("start"), "end": u.get("end"),
                            "seconds": u["seconds"], "offset": round(o, 3), "text": u["text"],
                            "lufs": u["lufs"], "gain_db": round(levels[u["speaker"]] - u["lufs"], 2),
                            "vad": u["vad"]} for u, o in sorted(placed, key=lambda p: p[1])],
            "enrollment": {"id": enroll["id"], "corpus": enroll["corpus"], "path": enroll["path"],
                           "start": enroll.get("start"), "trim": enroll["trim"],
                           "seconds": round(enr_seconds, 3), "text": enroll["text"],
                           "gain_db": round(levels[speaker] - enroll["lufs"], 2)},
            "turns": n_turns, "speaker_changes": changes, **st,
            "mixture_room": {**mix_room, "order": speakers},
            "mixture_noise": sample_noise(rng, self.noise_pool, self.noise_kinds, total),
            "enroll_room": enr_room,
            "enroll_noise": sample_noise(rng, self.noise_pool, self.noise_kinds, enr_seconds),
        }
        for u, _ in placed:
            if u["speaker"] == speaker:
                self.used_target_utts.add(u["id"])
            else:
                self.interferer_uses[u["id"]] += 1
        return plan

    def run(self, lang):
        plans = []
        corpora = sorted(self.pool.targets)
        for ci, cls in enumerate(CLASSES):
            rng = random.Random(f"{self.seed}:{lang}:{cls}")
            counts = Counter()
            per_corpus = Counter()
            i = 0
            misses = Counter()
            while i < self.n:
                # source balance: the i-th sample takes the next corpus in rotation; a corpus that cannot give a
                # sample is skipped for this slot (and counted)
                got = None
                for step in range(len(corpora)):
                    corpus = corpora[(i + ci + step) % len(corpora)]
                    for speaker in self.pick_target(rng, corpus, counts)[:20]:
                        got = self.plan_pair(rng, cls, speaker) if cls != "turns" else self.plan_turns(rng, speaker)
                        if got:
                            break
                    if got:
                        break
                    misses[corpus] += 1
                if not got:
                    break
                plans.append(self.make_plan(rng, lang, cls, f"{lang}-{cls}-{i:03d}", speaker, got))
                counts[speaker] += 1
                per_corpus[corpus] += 1
                i += 1
            print(json.dumps({"class": cls, "planned": i, "skipped_corpus_slots": misses,
                              "target_corpora": per_corpus}), flush=True)
        return plans


def cmd_plan(args):
    pool = Pool(args.pool, args.lang)
    noise = json.loads(Path(args.noise).read_text())["pool"]
    planner = Planner(pool, noise, args.seed, args.n)
    plans = planner.run(args.lang)
    out = Path(args.out)
    write_jsonl(out / "plan.jsonl.gz", plans)
    (out / "plan-args.json").write_text(json.dumps({**vars(args), "generator": GENERATOR_VERSION,
                                                     "target_corpora": {c: len(s) for c, s in pool.targets.items()}},
                                                    ensure_ascii=False, indent=1))


def cmd_replan(args):
    """Re-plan only the listed base samples (same base ids), without the excluded utterances.

    Unchanged base samples keep their plan, room responses, manifest part and audio: these are symlinked from
    --base-dir into --out. Target utterances of unchanged samples are not reused; the new target speaker is taken
    from the same corpus as the replaced one when possible. Re-running on an existing --out replaces further base
    samples in it (files of replaced samples in --out are removed first).
    """
    base_dir, out = Path(args.base_dir).resolve(), Path(args.out)
    src = out if (out / "plan.jsonl.gz").exists() else base_dir
    plans = list(rows(src / "plan.jsonl.gz"))
    replace = {x.strip() for x in open(args.replace) if x.strip()}
    exclude = {x.strip() for x in open(args.exclude) if x.strip()}
    assert replace <= {p["base_id"] for p in plans}, sorted(replace - {p["base_id"] for p in plans})[:5]
    pool = Pool(args.pool, args.lang, exclude)
    noise = json.loads(Path(args.noise).read_text())["pool"]
    planner = Planner(pool, noise, args.seed, 0)
    kept = [p for p in plans if p["base_id"] not in replace]
    for p in kept:
        for u in p["utterances"]:
            if u["role"] == "target":
                planner.used_target_utts.add(u["id"])
            else:
                planner.interferer_uses[u["id"]] += 1
    corpus_of = {s: c for c, ss in pool.targets.items() for s in ss}
    new, log = {}, []
    for p in plans:
        if p["base_id"] not in replace:
            continue
        cls, i = p["class"], int(p["base_id"].rsplit("-", 1)[1])
        rng = random.Random(f"{args.seed}:{args.lang}:{cls}:{i}")
        counts = Counter(q["target"] for q in kept + list(new.values()) if q["class"] == cls)
        want = corpus_of.get(p["target"]) or next(u["corpus"] for u in p["utterances"] if u["role"] == "target")
        got = None
        for corpus in [want] + [c for c in sorted(pool.targets) if c != want]:
            for speaker in planner.pick_target(rng, corpus, counts)[:20]:
                got = planner.plan_pair(rng, cls, speaker) if cls != "turns" else planner.plan_turns(rng, speaker)
                if got:
                    break
            if got:
                break
        if not got:
            raise RuntimeError(f"no replacement for {p['base_id']}")
        new[p["base_id"]] = planner.make_plan(rng, args.lang, cls, p["base_id"], speaker, got)
        log.append({"base_id": p["base_id"], "seed": args.seed, "old_target": p["target"], "new_target": speaker,
                    "old_corpus": want, "new_corpus": corpus,
                    "old_utterances": [u["id"] for u in p["utterances"]] + [p["enrollment"]["id"]],
                    "new_utterances": [u["id"] for u in new[p["base_id"]]["utterances"]]
                    + [new[p["base_id"]]["enrollment"]["id"]]})
    merged = [new.get(p["base_id"], p) for p in plans]
    out.mkdir(parents=True, exist_ok=True)
    for p in plans:  # stage files: symlink unchanged samples from base-dir, remove replaced ones from out
        b = p["base_id"]
        rels = [f"rir/{b}.npz", f"manifest-parts/{b}.jsonl"] + [
            f"audio/{p['lang']}/{p['class']}/{c}/{b}-{c}.{k}.wav" for c in CONDITIONS for k in ("mix", "enroll", "ref")]
        for rel in rels:
            dst = out / rel
            if b in replace:
                if dst.is_symlink() or dst.exists():
                    dst.unlink()
            elif not (dst.is_symlink() or dst.exists()):
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.symlink_to(base_dir / rel)
    write_jsonl(out / "plan.jsonl.gz", merged)
    with open(out / "replan-log.jsonl", "a") as f:
        for x in log:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    print(json.dumps({"replaced": len(new), "corpora": Counter(x["new_corpus"] for x in log)}))


def cmd_regrade(args):
    """v4: the base samples of --base-dir (plan, utterances, levels unchanged) with lighter degradation.

    Every room keeps its size, RT60 and microphone; its sources are re-placed at DISTANCE_V4 from the microphone
    (rng seeded per base sample). Noise keeps its clips; its SNR becomes the old one + SNR_SHIFT_V4 (U(-5, 15) ->
    U(0, 20) dB). Clean-condition audio does not depend on either, so it renders byte-identical to --base-dir.
    Then run rir (new room responses) and render on --out.
    """
    base_dir, out = Path(args.base_dir).resolve(), Path(args.out)
    plans = []
    for p in rows(base_dir / "plan.jsonl.gz"):
        rng = random.Random(f"{args.seed}:{p['base_id']}")
        plans.append({**p, "mixture_room": regrade_room(rng, p["mixture_room"], len(p["speakers"])),
                      "enroll_room": regrade_room(rng, p["enroll_room"], 1),
                      **{k: {**p[k], "snr_db": round(p[k]["snr_db"] + SNR_SHIFT_V4, 2)}
                         for k in ("mixture_noise", "enroll_noise")}})
    write_jsonl(out / "plan.jsonl.gz", plans)
    (out / "plan-args.json").write_text(json.dumps({**vars(args), "base_dir": str(base_dir), "generator": "v4",
                                                     "distance_m": DISTANCE_V4, "snr_shift_db": SNR_SHIFT_V4},
                                                    ensure_ascii=False, indent=1))
    print(json.dumps({"plans": len(plans), "distance_max": max(d for p in plans for r in ("mixture_room", "enroll_room")
                                                                for d in p[r]["distances"])}))


# --- room responses -------------------------------------------------------------------------------------------------

def schroeder_rt60(h):
    e = np.cumsum(h[::-1] ** 2)[::-1]
    e = 10 * np.log10(e / e[0] + 1e-20)
    i5, i25 = np.argmax(e <= -5), np.argmax(e <= -25)
    if i25 <= i5:
        return float("nan")
    return float(3 * (i25 - i5) / SR)  # T20 extrapolated to 60 dB


def rirs_pra(room):
    import pyroomacoustics as pra

    e_abs, order = pra.inverse_sabine(room["rt60"], room["dims"])
    out = []
    for max_order in (min(order, 80), 0):
        r = pra.ShoeBox(room["dims"], fs=SR, materials=pra.Material(e_abs), max_order=max_order)
        for p in room["sources"]:
            r.add_source(p)
        r.add_microphone(room["mic"])
        r.compute_rir()
        out.append([np.asarray(r.rir[0][i], np.float32) for i in range(len(room["sources"]))])
    return out


def rirs_gpurir(room):
    import gpuRIR

    dims, rt60 = np.array(room["dims"]), room["rt60"]
    beta = gpuRIR.beta_SabineEstimation(dims, rt60)
    t_diff = gpuRIR.att2t_SabineEstimator(12.0, rt60)  # same as tools/rir.py (validated)
    t_max = gpuRIR.att2t_SabineEstimator(40.0, rt60)
    nb = gpuRIR.t2n(t_diff, dims)
    src, mic = np.array(room["sources"]), np.array([room["mic"]])
    full = gpuRIR.simulateRIR(dims, beta, src, mic, nb, t_max, SR, Tdiff=t_diff, mic_pattern="omni")
    direct = gpuRIR.simulateRIR(dims, beta, src, mic, [1, 1, 1], 0.05, SR, mic_pattern="omni")
    return [[np.asarray(full[i, 0], np.float32) for i in range(len(src))],
            [np.asarray(direct[i, 0], np.float32) for i in range(len(src))]]


def normalize(full, direct):
    """Scale so the direct path has unit gain: the reference is then the dry signal at the direct-path delay."""
    out_f, out_d, meta = [], [], []
    for f, d in zip(full, direct):
        g = float(d.sum())
        n = max(len(f), len(d))
        f = np.pad(f, (0, n - len(f))) / g
        d = np.pad(d, (0, len(f) - len(d)))[:n] / g
        out_f.append(f.astype(np.float32))
        out_d.append(d.astype(np.float32))
        meta.append({"direct_delay": int(np.argmax(np.abs(d))), "rt60_measured": round(schroeder_rt60(f), 3)})
    return out_f, out_d, meta


def room_rirs(room, backend):
    """Direct-path-normalized full and direct room responses of every source, RT60-calibrated."""
    sim = rirs_gpurir if backend == "gpurir" else rirs_pra
    f, d, m = normalize(*sim(room))
    measured = float(np.nanmean([x["rt60_measured"] for x in m]))
    if abs(measured - room["rt60"]) > 0.1 * room["rt60"]:
        # Sabine inversion misses the measured decay (pyroomacoustics overshoots long RT60): one proportional
        # correction of the simulation input, keep whichever lands closer to the planned RT60
        f2, d2, m2 = normalize(*sim({**room, "rt60": room["rt60"] ** 2 / measured}))
        measured2 = float(np.nanmean([x["rt60_measured"] for x in m2]))
        if abs(measured2 - room["rt60"]) < abs(measured - room["rt60"]):
            f, d, m = f2, d2, m2
            for x in m:
                x["rt60_input"] = round(room["rt60"] ** 2 / measured, 3)
    return f, d, m


def rir_job(job):
    plan, out, backend = job
    path = Path(out) / "rir" / f"{plan['base_id']}.npz"
    if path.exists():
        return plan["base_id"]
    arrays, meta = {}, {}
    for role in ("mixture", "enroll"):
        f, d, m = room_rirs(plan[f"{role}_room"], backend)
        for i in range(len(f)):
            arrays[f"{role}_full_{i}"], arrays[f"{role}_direct_{i}"] = f[i], d[i]
        meta[role] = m
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.npz")
    np.savez(tmp, meta=json.dumps(meta), **arrays)
    tmp.rename(path)
    return plan["base_id"]


def cmd_rir(args):
    plans = list(rows(Path(args.out) / "plan.jsonl.gz"))
    jobs = [(p, args.out, args.backend) for p in plans]
    if args.backend == "gpurir":
        for j in jobs:
            rir_job(j)
    else:
        with ProcessPoolExecutor(args.workers) as pool:
            for n, _ in enumerate(pool.map(rir_job, jobs, chunksize=1), 1):
                if n % 200 == 0:
                    print(f"rir {n}/{len(jobs)}", flush=True)
    print(f"rir done {len(jobs)}")


# --- rendering ------------------------------------------------------------------------------------------------------

def power(x):
    return float(np.mean(np.square(x, dtype=np.float64))) + 1e-20


def fade_out(x):
    n = int(FADE * SR)
    x[-n:] *= np.linspace(1.0, 0.0, n, dtype=np.float32)
    return x


def noise_signal(spec, n):
    parts = []
    for p in spec["parts"]:
        w = read_segment(p["path"], p["start"], p["end"])
        k = min(160, len(parts[-1]), len(w)) if parts else 0  # 10 ms crossfade between clips (shorter clips: less)
        if k > 1:
            ramp = np.linspace(0, 1, k, dtype=np.float32)
            parts[-1][-k:] = parts[-1][-k:] * (1 - ramp) + w[:k] * ramp
            w = w[k:]
        parts.append(w.copy())
    x = np.concatenate(parts) if parts else np.zeros(n, np.float32)
    if len(x) < n:
        x = np.pad(x, (0, n - len(x)), mode="wrap")
    return x[:n]


def add_noise(speech, spec):
    noise = noise_signal(spec, len(speech))
    scale = math.sqrt(power(speech) / (power(noise) * 10 ** (spec["snr_db"] / 10)))
    noise = noise * scale
    return speech + noise, noise


def conv(x, h, n):
    from scipy.signal import fftconvolve

    return fftconvolve(x, h)[:n].astype(np.float32)


def render_job(job):
    plan, out = job
    out = Path(out)
    done = out / "manifest-parts" / f"{plan['base_id']}.jsonl"
    if done.exists():
        return plan["base_id"]
    n = int(math.ceil(plan["mixture_seconds"] * SR))
    speakers = plan["mixture_room"]["order"]
    dry = {s: np.zeros(n, np.float32) for s in speakers}
    for u in plan["utterances"]:
        w = read_segment(u["path"], u["start"], u["end"]) * 10 ** (u["gain_db"] / 20)
        a = int(round(u["offset"] * SR))
        w = w[:n - a]
        dry[u["speaker"]][a:a + len(w)] += w
    target = plan["target"]
    e = plan["enrollment"]
    base = e["start"] or 0.0
    enroll_dry = read_segment(e["path"], base + e["trim"][0], base + e["trim"][1]) * 10 ** (e["gain_db"] / 20)
    z = np.load(out / "rir" / f"{plan['base_id']}.npz")
    meta = json.loads(str(z["meta"]))
    rev = {s: conv(dry[s], z[f"mixture_full_{i}"], n) for i, s in enumerate(speakers)}
    ref_rev = conv(dry[target], z[f"mixture_direct_{speakers.index(target)}"], n)
    mix_rev, _ = add_noise(sum(rev.values()), plan["mixture_noise"])
    m = len(enroll_dry)
    enroll_rev, _ = add_noise(conv(enroll_dry, z["enroll_full_0"], m), plan["enroll_noise"])
    variants = {
        "mixture": {"clean": (sum(dry.values()), dry[target], dry), "degraded": (mix_rev, ref_rev, rev)},
        "enroll": {"clean": enroll_dry, "degraded": enroll_rev},
    }
    records = []
    for cond in CONDITIONS:
        mk = "degraded" if cond in ("mixture_degraded", "both_degraded") else "clean"
        ek = "degraded" if cond in ("enroll_degraded", "both_degraded") else "clean"
        mix, ref, comps = (x if isinstance(x, dict) else x.copy() for x in variants["mixture"][mk])
        enr = variants["enroll"][ek].copy()
        mix, ref, enr = fade_out(mix), fade_out(ref), fade_out(enr)
        scale = min(1.0, PEAK / max(float(np.abs(mix).max()), 1e-9))
        mix, ref = mix * scale, ref * scale
        enr = enr * min(1.0, PEAK / max(float(np.abs(enr).max()), 1e-9))
        tgt = comps[target]
        itf = sum(c for s, c in comps.items() if s != target)
        sid = f"{plan['base_id']}-{cond}"
        rel = Path("audio") / plan["lang"] / plan["class"] / cond
        paths = {k: rel / f"{sid}.{k}.wav" for k in ("mix", "enroll", "ref")}
        for k, x in (("mix", mix), ("enroll", enr), ("ref", ref)):
            write_wav(out / paths[k], x)
        # alignment self-check. Clean: the reference must sit at lag 0 against the target in the mixture. Degraded:
        # the correlation peak may land on a strong early reflection (4-10 ms later), so the check is that the
        # target's room response starts at the direct-path tap the reference is aligned to.
        tidx = speakers.index(target)
        lag = xcorr_lag(ref, tgt * scale)
        onset_ok = None
        if mk == "degraded":
            full = z[f"mixture_full_{tidx}"]
            dd = meta["mixture"][tidx]["direct_delay"]
            onset = int(np.argmax(np.abs(full) >= 0.5 * abs(full[dd])))
            onset_ok = abs(onset - dd) <= 1
        records.append({
            "id": sid, "base_id": plan["base_id"], "lang": plan["lang"], "class": plan["class"], "condition": cond,
            "mixture": str(paths["mix"]), "enrollment": str(paths["enroll"]), "reference": str(paths["ref"]),
            "reference_type": "dry target, aligned to the direct path, same scale as the mixture",
            "text": join_text([u["text"] for u in plan["utterances"] if u["role"] == "target"], plan["lang"]),
            "text_source": "corpus transcript",
            "target": target, "speakers": speakers, "n_speakers": len(speakers),
            # target speech on the mixture timeline (silero VAD of the source utterances), for silence-insertion scoring
            "target_activity": [[round(u["offset"] + s, 3), round(u["offset"] + e, 3)]
                                for u in plan["utterances"] if u["role"] == "target" for s, e in u["vad"]],
            "utterances": [{k: u[k] for k in ("id", "corpus", "speaker", "role", "offset", "seconds", "gain_db", "text")}
                           for u in plan["utterances"]],
            "levels_lufs": plan["levels_lufs"],
            "overlap_ratio": plan["overlap_ratio"], "target_share": plan["target_share"],
            "target_speech": plan["target_speech"], "max_talkers": plan["max_talkers"],
            "turns": plan["turns"], "speaker_changes": plan["speaker_changes"],
            "mixture_seconds": round(n / SR, 3),
            "sir_db": round(10 * math.log10(power(tgt) / power(itf)), 2),
            "mixture_degraded": mk == "degraded", "enroll_degraded": ek == "degraded",
            "snr_db": plan["mixture_noise"]["snr_db"] if mk == "degraded" else None,
            "noise": plan["mixture_noise"]["kind"] if mk == "degraded" else None,
            "room": ({**{k: plan["mixture_room"][k] for k in ("dims", "rt60", "distances")},
                      "rt60_measured": meta["mixture"][tidx]["rt60_measured"]} if mk == "degraded" else None),
            "enroll_id": e["id"], "enroll_corpus": e["corpus"], "enroll_text": e["text"],
            "enroll_seconds": round(len(enr) / SR, 3),
            "enroll_snr_db": plan["enroll_noise"]["snr_db"] if ek == "degraded" else None,
            "enroll_noise": plan["enroll_noise"]["kind"] if ek == "degraded" else None,
            "enroll_room": ({**{k: plan["enroll_room"][k] for k in ("dims", "rt60", "distances")},
                             "rt60_measured": meta["enroll"][0]["rt60_measured"]} if ek == "degraded" else None),
            "peak_scale": round(scale, 4),
            "check": {"ref_lag_samples": lag, "rir_onset_ok": onset_ok, "peak": round(float(np.abs(mix).max()), 4),
                      "finite": bool(np.isfinite(mix).all() and np.isfinite(ref).all() and np.isfinite(enr).all())},
        })
    done.parent.mkdir(parents=True, exist_ok=True)
    write_jsonl(done, records)
    return plan["base_id"]


def xcorr_lag(a, b, max_lag=160):
    """Lag (samples) maximizing the correlation of a and b within +-max_lag; 0 when they are aligned."""
    from scipy.signal import fftconvolve

    c = fftconvolve(a, b[::-1])
    mid = len(b) - 1
    win = c[mid - max_lag:mid + max_lag + 1]
    return int(np.argmax(win) - max_lag)


def cmd_render(args):
    plans = list(rows(Path(args.out) / "plan.jsonl.gz"))
    jobs = [(p, args.out) for p in plans]
    with ProcessPoolExecutor(args.workers) as pool:
        for n, _ in enumerate(pool.map(render_job, jobs, chunksize=1), 1):
            if n % 200 == 0:
                print(f"render {n}/{len(jobs)}", flush=True)
    parts = sorted((Path(args.out) / "manifest-parts").glob("*.jsonl"))
    records = [r for p in parts for r in rows(p)]
    write_jsonl(Path(args.out) / "manifest.jsonl", records)
    print(f"render done {len(records)} records")


# --- check ----------------------------------------------------------------------------------------------------------

def cmd_check(args):
    out = Path(args.out)
    recs = list(rows(out / "manifest.jsonl"))
    plans = {p["base_id"]: p for p in rows(out / "plan.jsonl.gz")}
    fails = []
    for r in recs:
        p = plans[r["base_id"]]
        cls = r["class"]
        bad = []
        if cls != "turns":
            lo, hi = CLASSES[cls]
            if not (lo <= r["overlap_ratio"] and (r["overlap_ratio"] < hi or hi >= 1.0)):
                bad.append("overlap")
            if r["n_speakers"] != 2:
                bad.append("speakers")
            lo_s, hi_s = MIX_SECONDS["pair"]
        else:
            if r["turns"] < 3 or r["speaker_changes"] < 2:
                bad.append("turns")
            lo_s, hi_s = MIX_SECONDS["turns"]
        if not (lo_s - 0.01 <= r["mixture_seconds"] <= hi_s + 0.01):
            bad.append("duration")
        if r["target_share"] < TARGET_SHARE:
            bad.append("target_share")
        if r["max_talkers"] > 2:
            bad.append("talkers")
        if r["enroll_seconds"] < 5.0:
            bad.append("enroll_short")
        if r["enroll_id"] in {u["id"] for u in p["utterances"]}:
            bad.append("enroll_in_mixture")
        if not r["mixture_degraded"] and r["check"]["ref_lag_samples"] != 0:
            bad.append("ref_lag")
        if r["mixture_degraded"] and not r["check"]["rir_onset_ok"]:
            bad.append("rir_onset")
        if r["check"]["peak"] > PEAK + 1e-3 or not r["check"]["finite"]:
            bad.append("level")
        if bad:
            fails.append({"id": r["id"], "fail": bad})
    by = defaultdict(list)
    for r in recs:
        by[(r["class"], r["condition"])].append(r)
    cells = {}
    for (cls, cond), rs in sorted(by.items()):
        q = lambda k: [round(float(x), 3) for x in np.quantile([r[k] for r in rs if r[k] is not None] or [0], [0.1, 0.5, 0.9])]
        cells[f"{cls}/{cond}"] = {"n": len(rs), "overlap_ratio": q("overlap_ratio"), "target_share": q("target_share"),
                                  "mixture_seconds": q("mixture_seconds"), "sir_db": q("sir_db"),
                                  "snr_db": q("snr_db"), "enroll_seconds": q("enroll_seconds"),
                                  "speakers": dict(Counter(r["n_speakers"] for r in rs)),
                                  "target_corpora": dict(Counter(r["utterances"][[u["role"] for u in r["utterances"]].index("target")]["corpus"] for r in rs)),
                                  "max_target_per_speaker": max(Counter(r["target"] for r in rs).values())}
    target_utts = Counter(u["id"] for p in plans.values() for u in p["utterances"] if u["role"] == "target")
    report = {"records": len(recs), "fails": len(fails), "fail_examples": fails[:20],
              "reused_target_utterances": sum(1 for c in target_utts.values() if c > 1), "cells": cells}
    (out / "check.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    print(json.dumps({k: report[k] for k in ("records", "fails", "reused_target_utterances")}))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--pool", required=True)
    p.add_argument("--noise", required=True)
    p.add_argument("--lang", required=True, choices=["zh", "en"])
    p.add_argument("--out", required=True)
    p.add_argument("--n", type=int, default=150)
    p.add_argument("--seed", default="20261211")
    q = sub.add_parser("replan")
    q.add_argument("--base-dir", required=True)
    q.add_argument("--out", required=True)
    q.add_argument("--replace", required=True, help="file with base ids to re-plan, one per line")
    q.add_argument("--exclude", required=True, help="file with utterance ids to drop from the pool, one per line")
    q.add_argument("--pool", required=True)
    q.add_argument("--noise", required=True)
    q.add_argument("--lang", required=True, choices=["zh", "en"])
    q.add_argument("--seed", required=True)
    g = sub.add_parser("regrade")
    g.add_argument("--base-dir", required=True)
    g.add_argument("--out", required=True)
    g.add_argument("--seed", default="20261215")
    r = sub.add_parser("rir")
    r.add_argument("--out", required=True)
    r.add_argument("--backend", default="pra", choices=["pra", "gpurir"])
    r.add_argument("--workers", type=int, default=64)
    d = sub.add_parser("render")
    d.add_argument("--out", required=True)
    d.add_argument("--workers", type=int, default=64)
    c = sub.add_parser("check")
    c.add_argument("--out", required=True)
    args = ap.parse_args()
    {"plan": cmd_plan, "replan": cmd_replan, "regrade": cmd_regrade, "rir": cmd_rir, "render": cmd_render, "check": cmd_check}[args.cmd](args)


if __name__ == "__main__":
    main()

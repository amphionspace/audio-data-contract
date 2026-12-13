#!/usr/bin/env python3
"""ownerprobe-v1 with the other people's solo speech replaced by people reading scripts aloud (交付线任务 42，请求 3).

The customer's recording has people in the room reading meeting lines from a script while the owner keeps saying one
template sentence. Two arms on the windows, enrollments and record indexes of ``ts_asr_real@ownerprobe-v1-20261212``,
spliced the way ``owner_probe_tts.py`` splices its ``refill`` arm (same bed, removal pads, small-room RIR per person
and window, level matching), so a model's leaks can be compared window by window:

* ``read``: the target's speech stays sample for sample. Each stretch of another person's solo speech (their replaced
  utterances in ``owner_probe_tts.status`` with nobody else's utterance starting in between) becomes whole sentences
  of one reader of ``office_group_reading`` (colleagues reading work-report style scripts in an office, recorded all at
  once, so each microphone also carries the others' reading ~12 dB down). Sentences start where the stretch started,
  ``PAUSE`` s apart, about as long as the stretch and within its slot (until the next utterance, less ``SLOT_GAP`` s,
  or less ``MARGIN`` + 0.05 s when it is the target's); no speed change and no cut sentences. A stretch no sentence fits
  keeps its recorded speech. One reader per person and window: of the person's gender, ECAPA similarity to the
  target's enrollment below ``op.STRANGER_MAX_SIM``, two people of a window get two readers. Sentences whose platform
  transcript Qwen3-ASR does not confirm (token error rate above ``TER_MAX``) or of fewer than ``READ_MIN_CHARS``
  characters (the scripts' short commands) are not used; among sentences that fit about as well (``FIT_TOL``), the one
  used least so far, each in at most ``MAX_USES`` windows;
* ``readtpl``: as ``read``, and the target's speech is a template sentence repeated: one utterance of the target in the
  same recording, outside the window and the enrollment pieces (1 s margin), nobody else within ``MARGIN`` s, of
  ``TEMPLATE`` s and ``TEMPLATE_MIN_CHARS`` characters, the one closest to ``TEMPLATE_GOAL`` s (else the target's
  longest utterance in the window that nobody overlaps), cut from the recording like the window and brought to the
  target's level in the window (less the floor, as replaced speech is matched). Every target turn
  (``op.turns``) with at least ``TURN_MIN`` s of speech becomes one copy at the turn's start; shorter turns are dropped.
  Recorded speech near the target cannot stay (one channel): every other utterance within ``MARGIN`` s of the target's
  speech, and every one overlapping those, goes; per person, runs of them become read sentences like the stretches
  (dropped when none fits). Where a copy would run into what follows, everything after is pushed back (bed inserted),
  so no overlap is added; the shift is labelled. The answer is the template's text once per copy.

  pool:      office_group_reading sentences -> RUN/pool/ (16 kHz, leading and trailing pauses trimmed), readers' F0 and ECAPA
  plan:      stretches, readers, sentences, templates, RIRs -> RUN/plan.json, RUN/templates/
  assemble:  mixtures, records and the catalog entry of the given arms

    owner_probe_read.py pool --roots ROOTS --run RUN --embed-python PY
    (Qwen3-ASR over RUN/pool/clips -> RUN/pool/asr.jsonl: id, hyp, ter)
    owner_probe_read.py plan --roots ROOTS --run RUN --embed-python PY --extract-dir V1_EXTRACT
    owner_probe_read.py assemble --roots ROOTS --run RUN --arms read readtpl
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import random
import re
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml
from scipy.signal import fftconvolve, resample_poly

from audio_data_contract import AudioRecord, load_catalog, resolve_split
from audio_data_contract.catalog import validate_catalog
from audio_data_contract.types import DatasetSpec

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ot = _load("ts_real_owner_probe_tts", "owner_probe_tts.py")
op, voice, synth = ot.op, ot.voice, ot.synth
span, rms = ot.span, ot.rms

DATASET_ID = op.DATASET_ID
SOURCE = op.VERSION
VERSION = "ownerprobe-read-v1-20261213"
SR = ot.SR
SEED = 20261213
MARGIN = op.MARGIN
READ = ("office_group_reading", "ts-20261103", "target_present")
TRIM_PAD = (0.1, 0.15)  # s of a sentence kept before its first and after its last loud frame
PAUSE = (0.25, 0.6)  # s between two sentences of one reader
FIRST_MAX = (1.3, 0.5)  # a stretch's first sentence lasts at most 1.3 x the stretch + 0.5 s
FIT_TOL = 0.4  # s; sentences this close to the best fit count as fitting as well
MAX_USES = 10  # windows one sentence may be used in (the few short sentences would otherwise be everywhere)
TER_MAX = 0.1
READ_MIN_CHARS = 10
TEMPLATE = (2.0, 6.0)
TEMPLATE_MIN_CHARS = 6
TEMPLATE_GOAL = 4.0
TURN_MIN = 1.0
TPL_GAP = 0.3  # s between two copies of the template
KEPT = [f"others_kept_{k}" for k in ("overlap", "short", "excluded", "adjacent", "short_stretch")]
ARMS = {
    "read": "别人单独说的话按段换成办公室多人朗读里真人念的工作汇报式整句，机主的话不变",
    "readtpl": "别人单独说的话按段换成真人念稿；机主每次说话换成机主在同一录音里窗口外说的同一句话，和机主重叠的别人的话也换成念稿",
}


def trim(w):
    """``w`` from ``TRIM_PAD`` s before its first to after its last frame louder than 40 % of the way (in dB) from its
    floor (20th percentile frame) to its speech (95th percentile frame)."""
    frame = SR // 50
    db = 10 * np.log10(np.array([np.mean(w[a:a + frame] ** 2) for a in range(0, len(w) - frame + 1, frame)]) + 1e-12)
    lo, hi = np.percentile(db, 20), np.percentile(db, 95)
    loud = np.flatnonzero(db > lo + 0.4 * (hi - lo))
    a = max(0, loud[0] * frame - round(TRIM_PAD[0] * SR))
    b = min(len(w), (loud[-1] + 1) * frame + round(TRIM_PAD[1] * SR))
    return w[a:b]


def fade(w):
    w = w.copy()
    n = min(round(ot.RAMP * SR), len(w) // 2)
    w[:n] *= np.linspace(0, 1, n, dtype=np.float32)
    w[len(w) - n:] *= np.linspace(1, 0, n, dtype=np.float32)
    return w


# --- pool ------------------------------------------------------------------------


def pool(args, roots):
    catalog = load_catalog(args.catalog)
    index_path, = resolve_split(catalog, *READ, "audio_index", roots)
    records_path, = resolve_split(catalog, *READ, "records", roots)
    index = {r["cut_id"]: r for r in ot.read_jsonl_gz(index_path)}
    root = Path(roots[READ[0]])
    out = args.run / "pool"
    (out / "clips").mkdir(parents=True, exist_ok=True)
    clips, by_reader = [], defaultdict(list)
    for r in ot.read_jsonl_gz(records_path):
        cut = ot.slot_cut(r, "mixture")
        w, sr = sf.read(root / index[cut]["relative_path"], dtype="float32")
        if w.ndim > 1:
            w = w.mean(axis=1)
        g = np.gcd(SR, sr)
        w = trim(resample_poly(w, SR // g, sr // g).astype(np.float32))
        cid = r["metadata"]["source_sample_id"]
        path = out / "clips" / f"{cid}.wav"
        sf.write(path, w, SR, subtype="PCM_16")
        row = {"id": cid, "reader": r["metadata"]["speaker"], "text": r["target"], "seconds": round(len(w) / SR, 3),
               "record": r["id"], "path": str(path)}
        clips.append(row)
        by_reader[row["reader"]].append(w)
    embed = voice.Embedder(args.embed_python, args.speaker_model)
    readers = {}
    for name, ws in sorted(by_reader.items()):
        audio = np.concatenate(ws[:6])
        f0 = ot.pitch(audio, [{"speaker": name, "start": 0.0, "duration": len(audio) / SR, "text": ""}], name)
        vector = np.mean([ot.unit(embed(w)) for w in ws[:12]], axis=0)
        readers[name] = {"f0": f0, "gender": None if f0 is None else ("male" if f0 < ot.MALE_F0 else "female"),
                         "sentences": len(ws), "seconds": round(sum(map(len, ws)) / SR, 1),
                         "ecapa": [round(float(x), 5) for x in vector / np.linalg.norm(vector)]}
        print(name, {k: v for k, v in readers[name].items() if k != "ecapa"}, flush=True)
    embed.close()
    (out / "pool.json").write_text(json.dumps({"source": "@".join(READ[:2]) + ":" + READ[2], "clips": clips,
                                               "readers": readers}, ensure_ascii=False, indent=1))
    print("clips", len(clips), "hours", round(sum(c["seconds"] for c in clips) / 3600, 2), flush=True)


def load_pool(run):
    pool_ = json.loads((run / "pool" / "pool.json").read_text())
    ter = {r["id"]: r for r in map(json.loads, (run / "pool" / "asr.jsonl").read_text().splitlines())}
    clips = [{**c, "text": text(c["text"])} for c in pool_["clips"] if c["id"] in ter and ter[c["id"]]["ter"] <= TER_MAX
             and len(ot.norm(c["text"])) >= READ_MIN_CHARS]  # whole sentences, not the scripts' short commands
    return clips, pool_["readers"], ter


def text(t):
    """A platform transcript on one line: a line break after sentence punctuation goes, any other becomes a comma."""
    return re.sub(r"\s*\n\s*", "，", re.sub(r"(?<=[。！？；，：])\s*\n\s*", "", t.strip()))


# --- plan ------------------------------------------------------------------------


def stretches(utts, members):
    """Runs of ``members`` (indexes into ``utts``) of one speaker with no other utterance starting in between:
    [[index, ...]]."""
    order = sorted(range(len(utts)), key=lambda i: (utts[i]["start"], i))
    out, run = [], None
    for i in order:
        if i in members and run and utts[run[-1]]["speaker"] == utts[i]["speaker"]:
            run.append(i)
            continue
        if run:
            out.append(run)
        run = [i] if i in members else None
    if run:
        out.append(run)
    return out


def room(utts, run, target, ignore=(), default=None):
    """Seconds from the run's start until the next utterance that is not in it (and not of an ``ignore`` speaker)
    starts, less ``SLOT_GAP`` (``MARGIN`` + 0.05 before the target's)."""
    s = min(utts[i]["start"] for i in run)
    e = max(span(utts[i])[1] for i in run)
    later = [u["start"] - (MARGIN + 0.05 if u["speaker"] == target else ot.SLOT_GAP)
             for j, u in enumerate(utts) if j not in run and u["speaker"] not in ignore and u["start"] >= e - 0.05]
    return round(max(e - s, min(later, default=default) - s), 3)


def choose(clips, used, goal, slot, rng, uses):
    """Sentences of one reader filling about ``goal`` s within ``slot`` s: [(clip id, offset s)], seconds. Of the
    sentences within ``FIT_TOL`` s of the best fit, the one used least so far (``uses``, over all windows)."""
    first_max = FIRST_MAX[0] * goal + FIRST_MAX[1]
    out, t = [], 0.0
    while True:
        gap = round(rng.uniform(*PAUSE), 3) if out else 0.0
        fits = [c for c in clips if c["id"] not in used and uses[c["id"]] < MAX_USES and t + gap + c["seconds"] <= slot
                and (out or c["seconds"] <= first_max)]
        if not fits:
            break
        err = {c["id"]: abs(t + gap + c["seconds"] - goal) for c in fits}
        low = min(err.values())
        best = min((c for c in fits if err[c["id"]] <= low + FIT_TOL), key=lambda c: (uses[c["id"]], rng.random()))
        if out and err[best["id"]] >= abs(t - goal):
            break
        out.append((best["id"], round(t + gap, 3)))
        used.add(best["id"])
        uses[best["id"]] += 1
        t += gap + best["seconds"]
    return out, round(t, 3)


def fill(utts, run, target, ignore, end, chosen, by_reader, used, rng, uses, slot=None):
    """A run's sentences, of the reader chosen for its speaker."""
    s = min(utts[i]["start"] for i in run)
    goal = round(max(span(utts[i])[1] for i in run) - s, 3)
    slot = room(utts, run, target, ignore, default=end) if slot is None else slot
    reader = chosen[utts[run[0]]["speaker"]]
    got, seconds = choose(by_reader[reader], used, goal, slot, rng, uses)
    return {"utts": run, "start": s, "goal": goal, "slot": slot, "reader": reader, "sentences": got, "seconds": seconds}


def settle(utts, runs, base, keep_unfilled, target, ignore, args):
    """Refill (with less room) every run whose sentences would run into recorded speech that stays (``base``, and the
    utterances of runs no sentence fits when ``keep_unfilled``) starting inside them: one that overlapped the run and
    could not be replaced itself. ``args``: ``fill``'s (end, chosen, by_reader, used, rng, uses)."""
    used, uses = args[3], args[5]
    while True:
        stay = set(base) | ({i for x in runs if not x["sentences"] for i in x["utts"]} if keep_unfilled else set())
        for k, x in enumerate(runs):
            inside = [utts[i] for i in stay if i not in x["utts"] and x["start"] < utts[i]["start"] - ot.KEEP_PAD
                      and utts[i]["start"] - ot.KEEP_PAD < x["start"] + x["seconds"]] if x["sentences"] else []
            if inside:
                break
        else:
            return runs
        for cid, _ in x["sentences"]:
            used.discard(cid)
            uses[cid] -= 1
        limit = min(u["start"] - (MARGIN + 0.05 if u["speaker"] == target else ot.SLOT_GAP) for u in inside) - x["start"]
        runs[k] = fill(utts, x["utts"], target, ignore, *args, slot=round(min(x["slot"], limit), 3))


def touched(utts, target):
    """Indexes of the other utterances within ``MARGIN`` s of the target's speech, and of those overlapping them."""
    own = [span(u) for u in utts if u["speaker"] == target]
    out = {i for i, u in enumerate(utts) if u["speaker"] != target
           and any(span(u)[0] < b + MARGIN and span(u)[1] > a - MARGIN for a, b in own)}
    changed = True
    while changed:
        changed = False
        for i, u in enumerate(utts):
            s, e = span(u)
            if u["speaker"] != target and i not in out and any(s < span(utts[j])[1] and e > span(utts[j])[0] for j in out):
                out.add(i)
                changed = True
    return out


def template(entry, rid, target, avoid, window_utts, wlo):
    """(start, end, text, source) of the target's template sentence in recording time."""
    raw = target.split(":", 1)[1]
    cands = []
    for s, e, spk, text in entry["sups"]:
        if spk != raw or (s, e, spk) in entry["excluded"] or any(s < b + 1.0 and e > a - 1.0 for a, b in avoid):
            continue
        if any(o[2] != raw and o[0] < e + MARGIN and o[1] > s - MARGIN for o in entry["sups"]):
            continue
        if TEMPLATE[0] <= e - s <= TEMPLATE[1] and len(op.squeeze(text)) >= TEMPLATE_MIN_CHARS:
            cands.append((abs(e - s - TEMPLATE_GOAL), s, e, text))
    if cands:
        _, s, e, text = min(cands)
        return s, e, text, "recording"
    alone = [u for u in window_utts if u["speaker"] == target and not u.get("excluded")
             and not any(o["speaker"] != target and o["start"] < span(u)[1] + MARGIN and span(o)[1] > u["start"] - MARGIN
                         for o in window_utts)]
    u = max(alone or [u for u in window_utts if u["speaker"] == target], key=lambda u: u["duration"])
    return wlo + u["start"], wlo + span(u)[1], u["text"], "window"


def plan(args, roots):
    data_root = Path(roots[DATASET_ID])
    catalog = load_catalog(args.catalog)
    index, records = ot.read_v1(data_root)
    rooms = ot.rir_pool(catalog, roots)
    clips, readers, _ = load_pool(args.run)
    by_reader = defaultdict(list)
    for c in clips:
        by_reader[c["reader"]].append(c)
    vectors = {name: np.array(r["ecapa"]) for name, r in readers.items()}
    embed = voice.Embedder(args.embed_python, args.speaker_model)
    f0s = defaultdict(list)  # a speaker's windows are pooled, so they get one gender
    for r in records["owner-pos"]:
        utts, target = r["metadata"]["window_utts"], r["metadata"]["target_speaker"]
        mix = ot.audio(data_root, index, ot.slot_cut(r, "mixture"))
        for spk in {u["speaker"] for u in utts if u["speaker"] != target}:
            if (f0 := ot.pitch(mix, utts, spk)) is not None:
                f0s[spk].append(f0)
    sources = {}
    tdir = args.run / "templates"
    tdir.mkdir(parents=True, exist_ok=True)
    out, counts, uses = {}, Counter(), Counter()
    for r in records["owner-pos"]:
        md, labels = r["metadata"], r["labels"]
        wid, target, utts = ot.slot_cut(r, "mixture"), md["target_speaker"], md["window_utts"]
        corpus = labels["corpus"]
        mix = ot.audio(data_root, index, wid)
        owner = ot.unit(embed(ot.audio(data_root, index, ot.slot_cut(r, "enrollment"))))
        sims = {name: round(float(owner @ v), 3) for name, v in vectors.items()}
        st = ot.status(utts, target)
        others = sorted({u["speaker"] for u in utts if u["speaker"] != target},
                        key=lambda spk: -sum(u["duration"] for u in utts if u["speaker"] == spk))
        rng = random.Random(f"{SEED}:{wid}")
        genders, chosen, rir = {}, {}, {}
        for spk in others:
            f0 = float(np.median(f0s[spk])) if f0s[spk] else None
            genders[spk] = (None if f0 is None else ("male" if f0 < ot.MALE_F0 else "female"), f0)
            eligible = [n for n in sorted(by_reader) if sims[n] < op.STRANGER_MAX_SIM and n not in chosen.values()]
            eligible = eligible or sorted((n for n in by_reader if n not in chosen.values()), key=sims.get)[:1]
            same = [n for n in eligible if readers[n]["gender"] == genders[spk][0]]
            chosen[spk] = rng.choice(same or eligible)
            room_kind = "mediumroom" if corpus in ot.FAR else "smallroom"
            rir[spk] = random.Random(f"{ot.SEED}:{wid}:{spk}").choice(sorted(rooms[room_kind]))  # the refill arm's
        used, end = set(), len(mix) / SR + 0.5 - ot.SLOT_GAP
        replace = {i for i, k in st.items() if k == "replace"}
        fill_args = (end, chosen, by_reader, used, rng, uses)
        read_runs = [fill(utts, run, target, (), *fill_args) for run in stretches(utts, replace)]
        read_runs = settle(utts, read_runs, set(range(len(utts))) - replace, True, target, (), fill_args)
        near = touched(utts, target)
        tpl_runs = [fill(utts, run, target, (target,), *fill_args) for run in stretches(utts, near)]
        gone = {j for x in read_runs if x["sentences"] for j in x["utts"]} | near
        stay = {i for i, u in enumerate(utts) if i not in gone and u["speaker"] != target}
        tpl_runs = settle(utts, tpl_runs, stay, False, target, (target,), fill_args)
        rid = labels["recording"]
        if corpus not in sources:
            sources[corpus] = op.load_source(corpus, catalog, roots, args.extract_dir,
                                             {"train_split_speaker": [], "mdt_alignment": {}, "mdt_dropped": []})
        lo = labels["window_start_s"]
        avoid = [(lo, lo + len(mix) / SR)] + [tuple(p) for p in md["enrollment_pieces"]]
        ts, te, ttext, tsource = template(sources[corpus][rid], rid, target, avoid, utts, lo)
        w = op.real.cut(sources[corpus], rid, ts, te)
        sf.write(tdir / f"{wid}.wav", w, SR, subtype="PCM_16")
        tuples = sorted((u["start"], span(u)[1], u["speaker"], u["text"]) for u in utts)
        turns = [list(t) for t in op.turns(tuples, target)]
        out[wid] = {"record": r["id"], "corpus": corpus, "target": target, "status": st, "genders": genders,
                    "readers": chosen, "reader_owner_sims": sims, "rir": rir, "read": read_runs, "touched": sorted(near),
                    "touched_runs": tpl_runs,
                    "template": {"recording": rid, "start": round(ts, 3), "end": round(te, 3), "text": ttext,
                                 "source": tsource, "path": str(tdir / f"{wid}.wav")},
                    "turns": turns}
        counts["read_runs"] += len(read_runs)
        counts["read_runs_filled"] += sum(bool(x["sentences"]) for x in read_runs)
        counts["touched_runs"] += len(tpl_runs)
        counts["touched_runs_filled"] += sum(bool(x["sentences"]) for x in tpl_runs)
        counts[f"template_{tsource}"] += 1
        print(len(out), wid, dict(Counter(st.values())), chosen, tsource, flush=True)
    embed.close()
    (args.run / "plan.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print("windows", len(out), dict(counts), flush=True)


# --- assemble --------------------------------------------------------------------


class Takes:
    """Read sentences (16 kHz) and RIRs, cached."""

    def __init__(self, clips):
        self.clips = {c["id"]: c for c in clips}
        self.cache, self.rirs = {}, {}

    def __call__(self, cid):
        if cid not in self.cache:
            w, sr = sf.read(self.clips[cid]["path"], dtype="float32")
            assert sr == SR
            self.cache[cid] = fade(w)
        return self.cache[cid]

    def rir(self, path):
        if path not in self.rirs:
            h, _ = sf.read(path, dtype="float32")
            self.rirs[path] = h / np.max(np.abs(h))
        return self.rirs[path]


def render(run, takes, rir_path):
    """A run's sentences laid out from 0, reverberated: (wet, speech mask over ``wet``)."""
    n = round(run["seconds"] * SR)
    dry, mask = np.zeros(n, dtype=np.float32), np.zeros(n, dtype=bool)
    for cid, offset in run["sentences"]:
        w = takes(cid)
        a = round(offset * SR)
        dry[a:a + len(w)] += w[: n - a]
        mask[a:a + len(w)] = True
    wet = fftconvolve(dry, takes.rir(rir_path))[: n + round(ot.TAIL * SR)].astype(np.float32)
    return wet, np.concatenate([mask, np.zeros(len(wet) - n, dtype=bool)])


def level(mix, utts, idx):
    return rms(np.concatenate([mix[round(span(utts[i])[0] * SR):round(span(utts[i])[1] * SR)] for i in idx]))


def scale(wet, mask, original, floor):
    goal = np.sqrt(max(original ** 2 - floor ** 2, (0.3 * original) ** 2))
    return wet * (goal / max(rms(wet[mask]), 1e-6))


def carve(y, quiet, spans, keep, length):
    """``y`` with ``spans`` (outside ``keep``) crossfaded to ``quiet``; no ramp at the edges of the ``length`` samples."""
    n = round(ot.RAMP * SR)
    for s, e in ot.outside(spans, keep):
        a, b = round(s * SR), round(e * SR)
        g, r = np.ones(b - a, dtype=np.float32), min(n, (b - a) // 2)
        if a > 0 and r:
            g[:r] = np.linspace(0, 1, r, dtype=np.float32)
        if b < length and r:
            g[-r:] = np.minimum(g[-r:], np.linspace(1, 0, r, dtype=np.float32))
        y[a:b] = y[a:b] * (1 - g) + quiet[a:b] * g


def read_rows(run, takes, start, kind_v1=None):
    """``window_utts`` rows of a run's sentences; the last carries ``cut_s`` when the run was cut where kept speech starts."""
    rows = []
    for k, (cid, offset) in enumerate(run["sentences"]):
        c = takes.clips[cid]
        rows.append({"speaker": None, "start": round(start + offset, 3), "duration": c["seconds"], "text": c["text"],
                     "audio": "read", "read_sentence": cid, "reader": f"{READ[0]}:{c['reader']}"})
        if kind_v1:
            rows[-1]["kind_v1"] = kind_v1
    if "cut_s" in run:
        rows[-1]["cut_s"] = run["cut_s"]
    return rows


def build_read(wid, w, r, mix, takes):
    utts, target = r["metadata"]["window_utts"], w["target"]
    st = {int(k): v for k, v in w["status"].items()}
    filled = [x for x in w["read"] if x["sentences"]]
    replaced = {i for x in filled for i in x["utts"]}
    length = len(mix)
    keep = op.union([(max(0.0, s - ot.KEEP_PAD), min(length / SR, e + ot.KEEP_PAD))
                     for i, u in enumerate(utts) if i not in replaced for s, e in [span(u)]])
    floor = rms(ot.bed(mix, utts, SR * 2, random.Random(f"{ot.SEED}:{wid}:floor")))
    placed, stats = [], Counter()
    for x in filled:
        spk = utts[x["utts"][0]]["speaker"]
        wet, mask = render(x, takes, w["rir"][spk][1])
        wet = scale(wet, mask, level(mix, utts, x["utts"]), floor)
        s = x["start"]
        room_ = min((a for a, _ in keep if a > s), default=None)
        if room_ is not None and s + len(wet) / SR > room_:
            cut = max(round((room_ - s) * SR), round(ot.RAMP * SR))
            if cut < round(x["seconds"] * SR):  # speech, not only reverberation, is cut
                stats["cut_at_kept"] += 1
                x = {**x, "cut_s": round(x["seconds"] - cut / SR, 3)}
            wet = fade(wet[:cut])
        placed.append((round(s * SR), wet, x))
    n = max([length, *(a + round(x["seconds"] * SR) for a, _, x in placed)])
    quiet = ot.bed(mix, utts, n, random.Random(f"{ot.SEED}:{wid}:bed"))
    y = np.concatenate([mix, quiet[length:]])
    carve(y, quiet, [(max(0.0, x["start"] - ot.REMOVE_PAD), min(length / SR, max(span(utts[i])[1] for i in x["utts"]) + ot.REMOVE_PAD))
                     for _, _, x in placed], keep, length)
    for a, wet, _ in placed:
        wet = wet[: n - a]
        y[a:a + len(wet)] += wet
        peak = float(np.max(np.abs(y[a:a + len(wet)])))
        if peak > 0.99:
            y[a:a + len(wet)] -= wet * (1 - 0.99 / peak)
            stats["limited"] += 1
    own = [span(u) for u in utts if u["speaker"] == target]
    stats["owner_samples_changed"] = sum(int(np.sum(y[round(s * SR):round(e * SR)] != mix[round(s * SR):round(e * SR)]))
                                         for s, e in own)
    v1_kinds = ot.kinds(utts, target)
    new_utts = []
    for i, u in enumerate(utts):
        if i in replaced:
            continue
        row = {**u, "audio": "original"}
        if u["speaker"] != target:
            row["kept"] = "short_stretch" if st[i] == "replace" else st[i].removeprefix("kept_")
            row["kind_v1"] = v1_kinds[i]
        new_utts.append(row)
    for k, (_, _, x) in enumerate(placed):
        rows = read_rows(x, takes, x["start"], v1_kinds[x["utts"][0]])
        for row in rows:
            row["speaker"], row["stretch"] = utts[x["utts"][0]]["speaker"], k
        new_utts += rows
    new_utts.sort(key=lambda u: (u["start"], u["speaker"]))
    finish(new_utts, target, stats)
    stretches_meta = [{"speaker": utts[x["utts"][0]]["speaker"], "start": x["start"], "goal_s": x["goal"],
                       "slot_s": x["slot"], "read_s": x["seconds"], "reader": f"{READ[0]}:{x['reader']}",
                       "original": [{k: utts[i][k] for k in ("start", "duration", "text")} for i in x["utts"]]}
                      for _, _, x in placed]
    stats.update({"stretches_replaced": len(placed), "stretches_kept": len(w["read"]) - len(filled),
                  "others_replaced": len(replaced), "read_sentences": sum(len(x["sentences"]) for x in filled),
                  "read_seconds": round(sum(x["seconds"] for x in filled), 2),
                  "replaced_seconds_original": round(sum(x["goal"] for x in filled), 2)})
    return y, new_utts, stats, {"stretches": stretches_meta}


def finish(new_utts, target, stats):
    kinds = ot.kinds(new_utts, target)
    for i, row in enumerate(new_utts):
        if i in kinds:
            row["kind"] = kinds[i]
    stats["kind_changed"] = sum(1 for row in new_utts if row.get("audio") == "read" and not row.get("near_target_v1")
                                and row.get("kind_v1") != row.get("kind"))
    for kept, count in Counter(row["kept"] for row in new_utts if "kept" in row).items():
        stats[f"others_kept_{kept}"] = count


def build_readtpl(wid, w, r, mix, takes):
    """The ``readtpl`` mixture on a new time line: v1 time ``t`` maps to ``t + shift(t)``."""
    utts, target = r["metadata"]["window_utts"], w["target"]
    st = {int(k): v for k, v in w["status"].items()}
    length = len(mix)
    tpl, sr = sf.read(w["template"]["path"], dtype="float32")
    assert sr == SR
    tpl_s = len(tpl) / SR
    turns = [t for t in w["turns"] if t[2] >= TURN_MIN]
    read_runs = [x for x in w["read"] if x["sentences"]]
    near_runs = [x for x in w["touched_runs"] if x["sentences"]]
    near = set(w["touched"])
    gone = {i for x in read_runs for i in x["utts"]} | near | {i for i, u in enumerate(utts) if u["speaker"] == target}
    kept = [i for i in range(len(utts)) if i not in gone]
    # what follows each copy: kept speech and read runs start where they did, pushed back past the copy if needed
    starts = sorted([(utts[i]["start"], "kept", i) for i in kept] + [(x["start"], "read", k) for k, x in enumerate(read_runs)]
                    + [(x["start"], "near", k) for k, x in enumerate(near_runs)] + [(t[0], "tpl", k) for k, t in enumerate(turns)])
    shifts = []  # (v1 time, seconds inserted there)

    def shift(t):
        return sum(d for p, d in shifts if p <= t)

    for k, t in enumerate(turns):
        end = t[0] + shift(t[0]) + tpl_s
        for s, kind, j in starts:
            if s <= t[0] or (kind == "near" and near_runs[j]["start"] < t[1]):
                continue  # earlier, or overlapping speech that belongs to this turn
            gap = TPL_GAP if kind == "tpl" else MARGIN + 0.05
            need = end + gap - (s + shift(s))
            if need > 0:
                shifts.append((s - 0.05, round(need, 3)))
            break
    total = sum(d for _, d in shifts)
    n0 = length + round(total * SR)
    keep = op.union([(max(0.0, s - ot.KEEP_PAD), min(length / SR, e + ot.KEEP_PAD)) for i in kept for s, e in [span(utts[i])]])
    floor = rms(ot.bed(mix, utts, SR * 2, random.Random(f"{ot.SEED}:{wid}:floor")))
    rng = random.Random(f"{SEED}:{wid}:bed")
    quiet0 = ot.bed(mix, utts, length, rng)
    base = mix.copy()
    remove = [(max(0.0, utts[i]["start"] - ot.REMOVE_PAD), min(length / SR, span(utts[i])[1] + ot.REMOVE_PAD)) for i in gone]
    remove += [(max(0.0, x["start"] - ot.REMOVE_PAD), min(length / SR, max(span(utts[i])[1] for i in x["utts"]) + ot.REMOVE_PAD))
               for x in read_runs + near_runs]
    carve(base, quiet0, remove, keep, length)
    # the new time line: v1 pieces between insertion points, with bed inserted (crossfaded) at each point
    placed, stats = [], Counter()
    for x, runs_kind in [(x, "read") for x in read_runs] + [(x, "near") for x in near_runs]:
        spk = utts[x["utts"][0]]["speaker"]
        wet, mask = render(x, takes, w["rir"][spk][1])
        same = [y for y in read_runs if utts[y["utts"][0]]["speaker"] == spk]
        original = level(mix, utts, [i for y in same for i in y["utts"]]) if same else level(mix, utts, x["utts"])
        placed.append((x["start"] + shift(x["start"]), scale(wet, mask, original, floor), x, runs_kind))
    # the template's speech at the owner's level in this window (as replaced speech is matched to what it replaces)
    owner = level(mix, utts, [i for i, u in enumerate(utts) if u["speaker"] == target])
    tpl_speech = np.sqrt(max(rms(tpl) ** 2 - floor ** 2, (0.3 * rms(tpl)) ** 2))
    tpl_wet = fade(tpl) * (np.sqrt(max(owner ** 2 - floor ** 2, (0.3 * owner) ** 2)) / max(tpl_speech, 1e-6))
    copies = [t[0] + shift(t[0]) for t in turns]
    n = max([n0, *(round(s * SR) + round(x["seconds"] * SR) for s, _, x, _ in placed), *(round(s * SR) + len(tpl) for s in copies)])
    quiet = ot.bed(mix, utts, n, random.Random(f"{SEED}:{wid}:bed2"))
    y = quiet.copy()
    cuts = sorted(p for p, _ in shifts)
    bounds = [0.0, *cuts, length / SR]
    ramp = round(ot.RAMP * SR)
    for a, b in pairwise(bounds):
        src = base[round(a * SR):round(b * SR)]
        dst = round((a + shift(a)) * SR)
        g = np.ones(len(src), dtype=np.float32)
        r_ = min(ramp, len(src) // 2)
        if a > 0 and r_:
            g[:r_] = np.linspace(0, 1, r_, dtype=np.float32)
        if b < length / SR and r_:
            g[-r_:] = np.minimum(g[-r_:], np.linspace(1, 0, r_, dtype=np.float32))
        seg = y[dst:dst + len(src)]
        y[dst:dst + len(src)] = seg * (1 - g[: len(seg)]) + src[: len(seg)] * g[: len(seg)]
    new_keep = [(a + shift(a), b + shift(a)) for a, b in keep]
    for k, (s, wet, x, runs_kind) in enumerate(placed):
        room_ = min((a for a, _ in new_keep if a > s), default=None)
        if room_ is not None and s + len(wet) / SR > room_:
            cut = max(round((room_ - s) * SR), ramp)
            if cut < round(x["seconds"] * SR):  # speech, not only reverberation, is cut
                stats["cut_at_kept"] += 1
                placed[k] = (s, wet, {**x, "cut_s": round(x["seconds"] - cut / SR, 3)}, runs_kind)
            wet = fade(wet[:cut])
        a = round(s * SR)
        wet = wet[: n - a]
        y[a:a + len(wet)] += wet
    for s in copies:
        a = round(s * SR)
        y[a:a + len(tpl_wet)] += tpl_wet[: n - a]
    peak = float(np.max(np.abs(y)))
    if peak > 0.99:
        y *= 0.99 / peak
        stats["limited"] += 1
    v1_kinds = ot.kinds(utts, target)
    new_utts = [{**utts[i], "start": round(utts[i]["start"] + shift(utts[i]["start"]), 3), "audio": "original",
                 "kept": st[i].removeprefix("kept_") if st[i] != "replace" else "short_stretch", "kind_v1": v1_kinds[i]}
                for i in kept]
    for k, s in enumerate(copies):
        new_utts.append({"speaker": target, "start": round(s, 3), "duration": round(tpl_s, 3), "text": w["template"]["text"],
                         "audio": "template", "copy": k})
    for k, (s, _, x, runs_kind) in enumerate(placed):
        rows = read_rows(x, takes, s, v1_kinds.get(x["utts"][0]))
        for row in rows:
            row["speaker"], row["stretch"] = utts[x["utts"][0]]["speaker"], k
            if runs_kind == "near":
                row["near_target_v1"] = True
        new_utts += rows
    new_utts.sort(key=lambda u: (u["start"], u["speaker"]))
    finish(new_utts, target, stats)
    near_dropped = [x for x in w["touched_runs"] if not x["sentences"]]
    stats.update({
        "template_copies": len(copies), "owner_turns_dropped": len(w["turns"]) - len(turns),
        "owner_utts_v1": sum(u["speaker"] == target for u in utts), "shift_s": round(total, 3), "shift_points": len(shifts),
        "stretches_replaced": len(read_runs), "stretches_kept": len(w["read"]) - len(read_runs),
        "others_replaced": sum(len(x["utts"]) for x in read_runs + near_runs),
        "near_runs_replaced": len(near_runs), "near_runs_dropped": len(near_dropped),
        "near_utts_dropped": sum(len(x["utts"]) for x in near_dropped),
        "read_sentences": sum(len(x["sentences"]) for x in read_runs + near_runs),
        "read_seconds": round(sum(x["seconds"] for x in read_runs + near_runs), 2)})
    meta = {"template": {k: w["template"][k] for k in ("recording", "start", "end", "text", "source")},
            "shifts": [[round(p + shift(p) - d, 3), d] for p, d in sorted(shifts)],
            "dropped": [{k: utts[i][k] for k in ("speaker", "start", "duration", "text")}
                        for x in near_dropped for i in x["utts"]]}
    return y, new_utts, stats, meta, op.join([w["template"]["text"]] * len(copies))


def target_labels(new_utts, target):
    own = [u for u in new_utts if u["speaker"] == target]
    return {"target_utts": len(own), "target_turns": len(own), "target_backchannels": 0,
            "target_seconds": round(sum(u["duration"] for u in own), 2),
            "target_turn_max_s": round(max(u["duration"] for u in own), 2)}


def assemble(args, roots):
    data_root = Path(roots[DATASET_ID])
    index, records = ot.read_v1(data_root)
    windows = json.loads((args.run / "plan.json").read_text())
    clips, _, _ = load_pool(args.run)
    takes = Takes(clips)
    by_wid = defaultdict(list)
    for split in ("owner-pos", "owner-neg"):
        for r in records[split]:
            by_wid[ot.slot_cut(r, "mixture")].append((split, r))
    report = {}
    for arm in args.arms:
        out_dir = data_root / "source" / VERSION / "audio" / arm
        if out_dir.exists() or (data_root / "versions" / VERSION / f"audio-index-{arm}.jsonl.gz").exists():
            raise FileExistsError(f"{VERSION} already has the {arm} arm")
        rows, index_rows, totals = [], {}, Counter()
        for wid, w in windows.items():
            pos = next(r for s, r in by_wid[wid] if s == "owner-pos")
            mix = ot.audio(data_root, index, wid)
            if arm == "read":
                y, new_utts, stats, meta = build_read(wid, w, pos, mix, takes)
                answer = pos["target"]
            else:
                y, new_utts, stats, meta, answer = build_readtpl(wid, w, pos, mix, takes)
            cut_id = f"{arm}-{wid}"
            rel = f"source/{VERSION}/audio/{arm}/{w['corpus']}-mix/{cut_id}.wav"
            (data_root / rel).parent.mkdir(parents=True, exist_ok=True)
            sf.write(data_root / rel, y, SR, subtype="PCM_16")  # as v1; vLLM readers mishear float WAV
            index_rows[cut_id] = {"cut_id": cut_id, "duration": round(len(y) / SR, 3), "num_frames": len(y),
                                  "relative_path": rel, "root_alias": DATASET_ID, "sample_rate": SR, "channels": 1,
                                  "sha256": synth.sha256_file(data_root / rel)}
            added = {"interferer_voice": "human_read", "interferer_source": "@".join(READ[:2]),
                     "interferer_text": "工作汇报式书面稿（念稿）", "read_arm": arm,
                     "v1_duration_s": round(len(mix) / SR, 3), "duration_s": round(len(y) / SR, 3),
                     "rir_room": "mediumroom" if w["corpus"] in ot.FAR else "smallroom",
                     "readers": len(set(w["readers"].values())),
                     "reader_owner_sim_max": max(w["reader_owner_sims"][n] for n in w["readers"].values()),
                     **{k: 0 for k in KEPT},
                     **{(f"replaced_{k}" if k in ("cut_at_kept", "limited", "kind_changed") else k): v
                        for k, v in stats.items() if k != "owner_samples_changed"}}
            if arm == "read" and stats["owner_samples_changed"]:
                totals["owner_touched_windows"] += 1
            if arm == "readtpl":
                added["template_source"] = w["template"]["source"]
                added["template_seconds"] = round(sf.info(w["template"]["path"]).duration, 3)
            totals.update({k: v for k, v in stats.items() if k != "owner_samples_changed"})
            for split, r in by_wid[wid]:
                labels = {**r["labels"], **added}
                if split == "owner-pos":
                    labels.update(ot.other_labels(new_utts, w["target"], len(y) / SR))
                    if arm == "readtpl":
                        labels.update(target_labels(new_utts, w["target"]))
                metadata = {**r["metadata"], "window_utts": new_utts,
                            "read": {"readers": {spk: f"{READ[0]}:{n}" for spk, n in w["readers"].items()},
                                     "genders": w["genders"], "rir": {spk: rid for spk, (rid, _) in w["rir"].items()}, **meta}}
                new_split = f"{arm}-{split.removeprefix('owner-')}"
                enroll = ot.slot_cut(r, "enrollment")
                index_rows.setdefault(enroll, {**index[enroll]})

                def ref(cut, dur, new_split=new_split):
                    return {"dataset_id": DATASET_ID, "version": VERSION, "split": new_split, "cut_id": cut, "duration": dur}

                rows.append((new_split, AudioRecord.from_dict({
                    "schema_version": "audio-record/1.0", "id": r["id"], "task": "ts_asr",
                    "audio_slots": [{"name": "enrollment", "purpose": "enrollment", "ref": ref(enroll, index[enroll]["duration"])},
                                    {"name": "mixture", "purpose": "mixture", "ref": ref(cut_id, index_rows[cut_id]["duration"])}],
                    "target": answer if split == "owner-pos" else r["target"], "language": "zh", "labels": labels,
                    "metadata": metadata,
                }).to_dict()))
            print(arm, len(index_rows), wid, {k: v for k, v in stats.items() if v}, flush=True)
        report[arm] = dict(totals)
        register(arm, rows, index_rows, data_root, args)
    (args.run / f"assemble-{'-'.join(args.arms)}.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


def register(arm, rows, index_rows, data_root, args):
    def rel(*parts):
        return "/".join(("versions", VERSION, *parts))

    artifacts, splits = [], {}
    for name in sorted({s for s, _ in rows}, reverse=True):
        records = [r for s, r in rows if s == name]
        path = rel("records", f"{name}.jsonl.gz")
        synth.write_jsonl_gz(data_root / path, records)
        artifacts.append({"name": f"{name}-records", "kind": "audio-records", "root_alias": DATASET_ID, "relative_path": path,
                          "sha256": synth.sha256_file(data_root / path), "metadata": {"record_count": len(records)}})
        seconds = sum(r["audio_slots"][1]["ref"]["duration"] for r in records)
        corpora = Counter(r["labels"]["corpus"] for r in records)
        kind = "目标在场" if name.endswith("pos") else "目标缺席"
        splits[name] = {
            "artifacts": {"records": [f"{name}-records"], "audio_index": [f"audio-index-{arm}"]}, "task": "ts_asr",
            "statistics": {"records": len(records), "duration_hours": round(seconds / 3600, 4), "duration_basis": "Mixture duration",
                           "recordings": len({(r["labels"]["corpus"], r["labels"]["recording"]) for r in records}),
                           "by_corpus": dict(sorted(corpora.items()))},
            "provenance": {"description": f"机主探针{kind}，{ARMS[arm]}；记录 id 与 v1 的 owner-{name.split('-')[1]} 一一对应"}}
    path = rel(f"audio-index-{arm}.jsonl.gz")
    synth.write_jsonl_gz(data_root / path, sorted(index_rows.values(), key=lambda e: e["cut_id"]))
    artifacts.insert(0, {"name": f"audio-index-{arm}", "kind": "audio-index", "root_alias": DATASET_ID, "relative_path": path,
                         "sha256": synth.sha256_file(data_root / path), "metadata": {"record_count": len(index_rows)}})
    catalog_path = REPO / "catalog" / f"{DATASET_ID}.yaml"
    entries = list(yaml.safe_load(catalog_path.read_text()))
    at = next((k for k, e in enumerate(entries) if e["version"] == VERSION), None)
    if at is None or entries[at]["provenance"].get("preparation_status") == "building":  # the placeholder goes
        entry = {"schema_version": "dataset-catalog/2.0", "dataset_id": DATASET_ID, "version": VERSION, "languages": ["zh"],
                 "tasks": ["ts_asr"], "artifacts": [], "splits": {},
                 "provenance": {"summary": "目标说话人评测：机主模式串人探针的念稿插话对照", "status": "complete",
                                "synthetic": "partial", "description": DESCRIPTION,
                                "sources": [f"{DATASET_ID}@{SOURCE}:owner-pos", f"{DATASET_ID}@{SOURCE}:owner-neg",
                                            "@".join(READ[:2]) + ":" + READ[2], "@".join(ot.RIR[:2]) + ":" + ot.RIR[2]]}}
        if at is None:
            entries.append(entry)
        else:
            entries[at] = entry
    else:
        entry = entries[at]
    entry["artifacts"] += artifacts
    entry["splits"].update(splits)
    validate_catalog([*(s for s in load_catalog(REPO / "catalog") if not (s.dataset_id == DATASET_ID and s.version == VERSION)),
                      DatasetSpec.from_dict(entry)])
    if not args.no_register:
        catalog_path.write_text(yaml.safe_dump(entries, allow_unicode=True, sort_keys=False, width=512), encoding="utf-8")
        print("registered", VERSION, arm, len(rows), "records", flush=True)


DESCRIPTION = (
    "ownerprobe-v1-20261212 的念稿插话对照（任务 42 请求 3）：窗口、注册音和记录 id 与 v1 一一对应，拼接流程与 ownerprobe-tts-v1-20261212 的"
    "原声拼接组（refill）相同（同样的挖除范围、底噪、每人每窗的小房间混响和电平对齐），只换插话内容。每组两份划分（<组>-pos 目标在场、<组>-neg "
    "目标缺席，后者与前者共用同一混音）。read 组：机主的话逐样本不变；别人连续单独说的一段话换成 office_group_reading（同事在办公室当面念的工作汇报式"
    "稿件，录音时多人同时念，每支麦克风里都串着别人的念稿声）里同一朗读人的整句，从原起点放入，总长接近原段、不超过到下一句话前的空隙，不变速、"
    "不截半句；放不下一整句的短段保留原声。朗读人按原说话人的性别选，与机主注册音的 ECAPA 相似度 <0.5，同窗两人不同。句子的平台转写经 Qwen3-ASR "
    "回读核对（字词错误率 ≤0.1）。readtpl 组：在 read 组基础上，机主每次说话（≥1 s）换成机主在同一录音里窗口外单独说过的同一句话（电平对齐到机主在本窗口的原话），不到 1 s 的应答删除，"
    "答案为该句重复相应次数；与机主 0.2 s 内的别人的话（单声道里分不开）也换成念稿，放不下的删除；模板句放不下时其后内容整体后移（labels.shift_s）。"
    "window_utts 写实际起止和 audio（original / read / template）、kind_v1 / kind（leak_segments.py 的分类）。"
)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["pool", "plan", "assemble"])
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, default=Path("/workspace/data/registry/catalog"))
    parser.add_argument("--run", type=Path, required=True, help="run directory: pool/, plan.json, templates/")
    parser.add_argument("--embed-python", type=Path, help="pool, plan: Python with onnxruntime and torchaudio")
    parser.add_argument("--speaker-model", type=Path, default=Path(op.real.SPEAKER_MODEL))
    parser.add_argument("--extract-dir", type=Path, help="plan: where ownerprobe-v1 unpacked the MagicHub archives")
    parser.add_argument("--arms", nargs="+", choices=sorted(ARMS), default=sorted(ARMS))
    parser.add_argument("--no-register", action="store_true")
    args = parser.parse_args()
    roots = json.loads(args.roots.read_text())
    {"pool": pool, "plan": plan, "assemble": assemble}[args.command](args, roots)


if __name__ == "__main__":
    main()

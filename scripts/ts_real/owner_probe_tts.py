#!/usr/bin/env python3
"""ownerprobe-v1 with the other people's solo speech synthesized (交付线任务 42，请求 2).

Same windows, enrollments, targets and record indexes as ``ts_asr_real@ownerprobe-v1-20261212``; only the other
people's speech changes, so a model's leaks can be compared window by window. One mixture per window and arm:

* kept as recorded: the target's utterances and the other utterances that cannot be replaced cleanly in a
  one-channel mixture: those within ``MARGIN`` s of the target's speech (``leak_segments.py``'s "overlap"),
  shorter than 2 characters, marked ``excluded`` in v1, or overlapping one of these. These stretches (``KEEP_PAD``
  s wider) stay sample for sample as in the v1 mixture;
* replaced: every other utterance, starting where the original started. Its original span (``REMOVE_PAD`` s wider,
  short of kept stretches) is filled with the window's own background (the quieter half of its stretches with nobody
  annotated, looped); the rest of the window stays as in v1. Arms:
  - ``stock``: Qwen3-TTS CustomVoice built-in voices (``tts_qwen_worker.py``), one voice per person and window,
    of the person's gender (median F0 over all their windows < ``MALE_F0`` Hz is male) and, of the two such
    voices, the one less like the target's enrollment (ECAPA); of up to three takes (``--seed``), the one Qwen3-ASR
    reads back best; a take longer than its slot (until the next utterance after it, less
    ``SLOT_GAP`` s, or less ``MARGIN`` + 0.05 s when that is the target's) is sped up by at most ``MAX_TEMPO``;
    what still does not fit is cut (with a fade) where the next kept stretch starts;
  - ``refill``: the original utterance itself, cut from the v1 mixture and processed like a take: the control
    that separates what the splicing does from what synthesis does;
  - ``clone``: Fun-CosyVoice3-0.5B-2512 cloning the person's own voice (``tts_cosyvoice_worker.py``); the reference is
    their longest replaced utterance in the window that overlaps nobody, of ``PROMPT`` s and ``PROMPT_MIN_CHARS``
    characters if they have one, cut from the v1 mixture; fitted and picked like ``stock``'s takes;
* both arms put every replaced utterance through one small-room RIR per person and window (``sim_rir_slr26``,
  medium rooms for the far-field meeting sources) and scale it to the original utterance's level over the bed.

``window_utts`` keeps every utterance with ``audio`` (tts / original / refill), its v1 kind and its new kind
(``leak_segments.py`` typing), actual start and duration; the replaced ones also carry ``original_duration`` and,
when it applies, ``tempo`` (speed-up), ``cut_s`` (seconds cut where kept speech starts) and ``tts_asr_ter``.

  plan:        windows, kept / replaced utterances, slots, voices, RIRs -> <run>/plan.json, <run>/jobs-stock.jsonl
  clone-plan:  clone references -> <run>/clone-prompts/, <run>/clone-references.json, <run>/jobs-clone.jsonl
  assemble:    mixtures, records and the catalog entry of the given arms

    tts_qwen_worker.py calibrate --out RUN/calibrate
    owner_probe_tts.py plan --roots ROOTS --run RUN --embed-python PY --calibration RUN/calibrate
    tts_qwen_worker.py jobs --jobs RUN/jobs-stock.jsonl --out RUN/tts-stock [--seed N --out RUN/tts-stock-seedN]
    owner_probe_tts.py assemble --roots ROOTS --run RUN --arms refill stock --tts RUN/tts-stock ... --asr SCORES ...
    owner_probe_tts.py clone-plan --roots ROOTS --run RUN
    tts_cosyvoice_worker.py --repo COSYVOICE --jobs RUN/jobs-clone.jsonl --out RUN/tts-clone [--seed N ...]
    owner_probe_tts.py assemble --roots ROOTS --run RUN --arms clone --tts RUN/tts-clone ... --asr SCORES ...
"""

from __future__ import annotations

import argparse
import gzip
import importlib.util
import json
import random
import re
import subprocess
from collections import Counter, defaultdict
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


op = _load("ts_real_owner_probe", "owner_probe.py")
scores, voice, synth = op.scores, op.voice, op.synth

DATASET_ID = op.DATASET_ID
SOURCE = op.VERSION
VERSION = "ownerprobe-tts-v1-20261212"
SR = 16000
SEED = 20261212
MARGIN = op.MARGIN
KEEP_PAD = 0.05
RAMP = 0.02
GAP_PAD = 0.15
REMOVE_PAD = 0.1
SLOT_GAP = 0.1
MAX_TEMPO = 1.5  # the take back to about the original speaker's pace
TAIL = 0.3  # seconds of reverberation kept after a replaced utterance
MALE_F0 = 165.0
VOICES = {"female": ["vivian", "serena"], "male": ["uncle_fu", "dylan"]}
ALL_VOICES = [v for group in VOICES.values() for v in group]
RIR = ("sim_rir_slr26", "legacy-20260804", "all")
FAR = {"alimeeting", "alimeeting_eval", "aishell4"}
ARMS = {
    "stock": {"model": "Qwen3-TTS-12Hz-1.7B-CustomVoice", "voice": "tts",
              "text": "别人独说的话换成 Qwen3-TTS 自带音色的合成音"},
    "refill": {"model": None, "voice": "human",
               "text": "别人独说的话放回原句真人录音，处理（拼接、底噪、混响、音量）与合成版相同，是拼接本身的对照"},
    "clone": {"model": "Fun-CosyVoice3-0.5B-2512", "voice": "tts",
              "text": "别人独说的话换成 CosyVoice3 克隆这个人自己声音的合成音（参考音是他在本窗口里单独说的一句原声）"},
}
PROMPT = (3.0, 10.0)  # seconds of a clone reference
PROMPT_MIN_CHARS = 8


def norm(text):
    return re.sub(r"[^\w]", "", text.lower())


def span(u):
    return u["start"], u["start"] + u["duration"]


def kinds(utts, target):
    """leak_segments.py's typing of the non-target utterances: {index: kind}."""
    spans = [span(u) for u in utts if u["speaker"] == target]
    first, last = min(s for s, _ in spans), max(e for _, e in spans)
    out = {}
    for i, u in enumerate(utts):
        if u["speaker"] == target:
            continue
        s, e = span(u)
        if any(s < te + MARGIN and e > ts - MARGIN for ts, te in spans):
            out[i] = "overlap"
        elif e <= first:
            out[i] = "before"
        elif s >= last:
            out[i] = "after"
        else:
            out[i] = "between"
    return out


def status(utts, target):
    """{index: replace | kept_overlap | kept_short | kept_excluded | kept_adjacent} of the non-target utterances."""
    typed, out = kinds(utts, target), {}
    for i, kind in typed.items():
        u = utts[i]
        out[i] = ("kept_excluded" if u.get("excluded") else "kept_short" if len(norm(u["text"])) < 2
                  else "kept_overlap" if kind == "overlap" else "replace")
    changed = True
    while changed:
        changed = False
        kept = [span(utts[i]) for i, k in out.items() if k != "replace"]
        for i, k in out.items():
            s, e = span(utts[i])
            if k == "replace" and any(s < b and e > a for a, b in kept):
                out[i], changed = "kept_adjacent", True
    return out


def slot(utts, i, duration, target):
    """Seconds the replacement may last: until the next utterance (the target's: ``MARGIN`` earlier, so its kind stays)."""
    s, e = span(utts[i])
    later = [u["start"] - (MARGIN + 0.05 if u["speaker"] == target else SLOT_GAP)
             for j, u in enumerate(utts) if j != i and u["start"] >= e - 0.05]
    return round(max(e - s, min(later, default=duration + 0.5 - SLOT_GAP) - s), 3)


def pitch(mix, utts, speaker):
    """Median F0 (Hz) of the speaker's solo speech in the window, or None."""
    pieces = scores.solo_pieces(utts, speaker, len(mix) / SR)
    if not pieces:
        return None
    audio = np.concatenate([mix[round(s * SR):round(e * SR)] for s, e in pieces])[: 20 * SR]
    if len(audio) < SR:
        return None
    frames = np.lib.stride_tricks.sliding_window_view(audio, 640)[::160]
    frames = frames[np.sqrt(np.mean(frames ** 2, axis=1)) > np.median(np.sqrt(np.mean(frames ** 2, axis=1)))]
    frames = frames - frames.mean(axis=1, keepdims=True)
    ac = np.fft.irfft(np.abs(np.fft.rfft(frames, 1280, axis=1)) ** 2, axis=1)[:, :640]
    lo, hi = SR // 350, SR // 70
    lag = lo + np.argmax(ac[:, lo:hi], axis=1)
    voiced = ac[np.arange(len(ac)), lag] > 0.5 * ac[:, 0]
    if voiced.sum() < 20:
        return None
    return round(float(np.median(SR / lag[voiced])), 1)


def unit(v):
    return v / np.linalg.norm(v)


def trim(w, top_db=35):
    """``w`` without the leading and trailing 20 ms frames more than ``top_db`` below its loudest frame."""
    frame = SR // 50
    levels = np.array([rms(w[a:a + frame]) for a in range(0, len(w), frame)])
    loud = np.flatnonzero(levels > levels.max() * 10 ** (-top_db / 20))
    return w[loud[0] * frame:(loud[-1] + 1) * frame] if len(loud) else w


def tempo(w, rate):
    """``w`` played ``rate`` times faster at the same pitch (sox tempo -s)."""
    raw = ["-t", "f32", "-r", str(SR), "-c", "1"]
    out = subprocess.run(["sox", *raw, "-", *raw, "-", "tempo", "-s", f"{rate:.4f}"], input=w.astype("<f4").tobytes(),
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, dtype="<f4").copy()


def rms(x):
    return float(np.sqrt(np.mean(np.square(x, dtype=np.float64)))) if len(x) else 0.0


def outside(spans, cut):
    """[(start, end)] of the union of ``spans`` outside the union of ``cut``."""
    out, cut = [], op.union(cut)
    for a, b in op.union(spans):
        for c, d in cut:
            if d <= a or c >= b:
                continue
            if c > a:
                out.append((a, c))
            a = max(a, d)
        if a < b:
            out.append((a, b))
    return out


def bed(mix, utts, n, rng):
    """``n`` samples of the window's background: the quieter half of its unannotated stretches (unannotated laughs
    and words are in the louder ones), or its quietest frames, looped."""
    busy = op.union([(max(0.0, s - GAP_PAD), e + GAP_PAD) for s, e in map(span, utts)])
    gaps, t = [], 0.0
    for s, e in [*busy, (len(mix) / SR, len(mix) / SR)]:
        if s - t >= 0.2:
            gaps.append(mix[round(t * SR):round(s * SR)])
        t = max(t, e)
    if sum(map(len, gaps)) >= 0.6 * SR:
        gaps = sorted(gaps, key=rms)[: (len(gaps) + 1) // 2]
    else:
        frame = SR // 50
        frames = sorted(range(0, len(mix) - frame, frame), key=lambda a: rms(mix[a:a + frame]))[:30]
        gaps = [mix[a:a + frame] for a in sorted(frames)]
    fade = round(RAMP * SR)
    out = np.zeros(0, dtype=np.float32)
    while len(out) < n:
        piece = gaps[rng.randrange(len(gaps))].astype(np.float32)
        if len(out) >= fade and len(piece) > 2 * fade:
            ramp = np.linspace(0, 1, fade, dtype=np.float32)
            out[-fade:] = out[-fade:] * (1 - ramp) + piece[:fade] * ramp
            piece = piece[fade:]
        out = np.concatenate([out, piece])
    return out[:n]


def rir_pool(catalog, roots):
    pool = defaultdict(list)
    for path in resolve_split(catalog, *RIR, "recordings", roots):
        with gzip.open(path, "rt") as stream:
            for line in stream:
                row = json.loads(line)
                source = row["sources"][0]["source"]
                for room in ("smallroom", "mediumroom"):
                    if f"/{room}/" in source:
                        pool[room].append((row["id"], source))
    return pool


def read_jsonl_gz(path):
    with gzip.open(path, "rt") as stream:
        return [json.loads(line) for line in stream]


def read_v1(data_root):
    base = data_root / "versions" / SOURCE
    index = {r["cut_id"]: r for r in read_jsonl_gz(base / "audio-index.jsonl.gz")}
    return index, {s: read_jsonl_gz(base / "records" / f"{s}.jsonl.gz") for s in ("owner-pos", "owner-neg")}


def audio(data_root, index, cut_id):
    w, sr = sf.read(data_root / index[cut_id]["relative_path"], dtype="float32")
    assert sr == SR
    return w


def slot_cut(record, name):
    return next(s["ref"]["cut_id"] for s in record["audio_slots"] if s["name"] == name)


def plan(args, roots):
    data_root = Path(roots[DATASET_ID])
    catalog = load_catalog(args.catalog)
    index, records = read_v1(data_root)
    rooms = rir_pool(catalog, roots)
    embed = voice.Embedder(args.embed_python, args.speaker_model)
    calibration = defaultdict(list)
    for path in sorted(args.calibration.glob("*.wav")):
        w, sr = sf.read(path, dtype="float32")
        calibration[path.stem.rsplit("-", 1)[0]].append(unit(embed(resample_poly(w, SR, sr).astype(np.float32))))
    voices = {v: np.mean(e, axis=0) / np.linalg.norm(np.mean(e, axis=0)) for v, e in calibration.items()}
    f0s = defaultdict(list)  # a speaker's windows are pooled, so they get one gender
    for r in records["owner-pos"]:
        utts, target = r["metadata"]["window_utts"], r["metadata"]["target_speaker"]
        mix = audio(data_root, index, slot_cut(r, "mixture"))
        for spk in {u["speaker"] for u in utts if u["speaker"] != target}:
            if (f0 := pitch(mix, utts, spk)) is not None:
                f0s[spk].append(f0)
    out, jobs = {}, []
    for r in records["owner-pos"]:
        md, labels = r["metadata"], r["labels"]
        wid, target, utts = slot_cut(r, "mixture"), md["target_speaker"], md["window_utts"]
        mix = audio(data_root, index, wid)
        owner = unit(embed(audio(data_root, index, slot_cut(r, "enrollment"))))
        owner_sims = {v: round(float(owner @ e), 3) for v, e in voices.items()}
        st = status(utts, target)
        others = sorted({u["speaker"] for u in utts if u["speaker"] != target},
                        key=lambda spk: -sum(u["duration"] for u in utts if u["speaker"] == spk))
        genders, chosen, rir = {}, {}, {}
        for spk in others:
            f0 = float(np.median(f0s[spk])) if f0s[spk] else None
            genders[spk] = None if f0 is None else ("male" if f0 < MALE_F0 else "female"), f0
            pool = [v for v in VOICES.get(genders[spk][0], ALL_VOICES) if v not in chosen.values()]
            pool = pool or [v for v in ALL_VOICES if v not in chosen.values()]
            chosen[spk] = min(pool, key=owner_sims.get)
            room = "mediumroom" if labels["corpus"] in FAR else "smallroom"
            rir[spk] = random.Random(f"{SEED}:{wid}:{spk}").choice(sorted(rooms[room]))
        slots = {i: slot(utts, i, len(mix) / SR, target) for i, k in st.items() if k == "replace"}
        for i, room in slots.items():
            jobs.append({"id": f"{wid}-{i:03d}", "text": utts[i]["text"], "voice": chosen[utts[i]["speaker"]],
                         "language": "Auto" if labels["corpus"] == "codemix" else "Chinese", "slot": room})
        out[wid] = {"record": r["id"], "corpus": labels["corpus"], "target": target, "status": st, "slots": slots,
                    "genders": genders, "voices": chosen, "voice_owner_sims": owner_sims, "rir": rir}
        print(len(out), wid, Counter(st.values()), chosen, flush=True)
    embed.close()
    args.run.mkdir(parents=True, exist_ok=True)
    (args.run / "plan.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (args.run / "jobs-stock.jsonl").write_text("".join(json.dumps(j, ensure_ascii=False) + "\n" for j in jobs))
    summary = Counter(k for w in out.values() for k in w["status"].values())
    print("windows", len(out), "utterances", dict(summary), "jobs", len(jobs), flush=True)


def reference(utts, st, speaker):
    """Index of the speaker's clone reference: their longest replaced utterance that overlaps nobody, of ``PROMPT`` s
    and ``PROMPT_MIN_CHARS`` characters; else their longest replaced one that overlaps nobody; else their longest."""
    def alone(i):
        s, e = span(utts[i])
        return not any(j != i and s < b and e > a for j, (a, b) in enumerate(map(span, utts)))

    mine = [i for i, k in st.items() if k == "replace" and utts[i]["speaker"] == speaker]
    tiers = [[i for i in mine if alone(i) and PROMPT[0] <= utts[i]["duration"] <= PROMPT[1]
              and len(norm(utts[i]["text"])) >= PROMPT_MIN_CHARS], [i for i in mine if alone(i)], mine]
    return max(next(t for t in tiers if t), key=lambda i: utts[i]["duration"])


def clone_plan(args, roots):
    """Each replaced person's reference utterance (cut from the v1 mixture) and the clone arm's jobs."""
    data_root = Path(roots[DATASET_ID])
    index, records = read_v1(data_root)
    windows = json.loads((args.run / "plan.json").read_text())
    prompts = args.run / "clone-prompts"
    prompts.mkdir(parents=True, exist_ok=True)
    refs, jobs = {}, []
    for r in records["owner-pos"]:
        wid, utts = slot_cut(r, "mixture"), r["metadata"]["window_utts"]
        w = windows[wid]
        st, slots = {int(k): v for k, v in w["status"].items()}, {int(k): v for k, v in w["slots"].items()}
        mix = audio(data_root, index, wid)
        refs[wid] = {}
        for spk in sorted({utts[i]["speaker"] for i, k in st.items() if k == "replace"}):
            ref = reference(utts, st, spk)
            s, e = span(utts[ref])
            sf.write(prompts / f"{wid}-{ref:03d}.wav", mix[round(s * SR):round(e * SR)], SR, subtype="PCM_16")
            refs[wid][spk] = ref
        for i in sorted(slots):
            ref = refs[wid][utts[i]["speaker"]]
            jobs.append({"id": f"{wid}-{i:03d}", "text": utts[i]["text"], "prompt_wav": str(prompts / f"{wid}-{ref:03d}.wav"),
                         "prompt_text": utts[ref]["text"], "slot": slots[i],
                         "language": "Auto" if w["corpus"] == "codemix" else "Chinese"})
    (args.run / "clone-references.json").write_text(json.dumps(refs, ensure_ascii=False, indent=1))
    (args.run / "jobs-clone.jsonl").write_text("".join(json.dumps(j, ensure_ascii=False) + "\n" for j in jobs))
    print("windows", len(refs), "references", sum(map(len, refs.values())), "jobs", len(jobs), flush=True)


def take(arm, wid, i, mix, u, results):
    """The replacement's speech (before reverberation) and how it was fitted."""
    if arm == "refill":
        s, e = span(u)
        return mix[round(s * SR):round(e * SR)].copy(), {}
    got = results[f"{wid}-{i:03d}"]
    w, sr = sf.read(got["path"], dtype="float32")
    w = resample_poly(w, SR, sr).astype(np.float32)
    w = trim(w)
    return w, {"retried": got["retried"], "take": got["take"], "asr_ter": got["asr_ter"]}


def build_window(arm, wid, w, r, mix, results, rir_cache):
    utts, target, st = r["metadata"]["window_utts"], w["target"], {int(k): v for k, v in w["status"].items()}
    slots = {int(k): v for k, v in w["slots"].items()}
    rng = random.Random(f"{SEED}:{wid}:bed")
    keep = op.union([(max(0.0, s - KEEP_PAD), min(len(mix) / SR, e + KEEP_PAD))
                     for i, u in enumerate(utts) if u["speaker"] == target or st.get(i, "replace") != "replace"
                     for s, e in [span(u)]])
    floor = rms(bed(mix, utts, SR * 2, random.Random(f"{SEED}:{wid}:floor")))
    fade = round(RAMP * SR)
    placed, fits, stats = {}, {}, Counter()
    for i, k in sorted(st.items()):
        if k != "replace":
            continue
        u = utts[i]
        speech, fit = take(arm, wid, i, mix, u, results)
        fits[i] = fit
        seconds = len(speech) / SR
        if arm != "refill" and seconds > slots[i]:
            rate = min(seconds / slots[i], MAX_TEMPO)
            speech = tempo(speech, rate)
            fit["tempo"] = round(rate, 3)
            stats["tempo_changed"] += 1
        stats["retried"] += bool(fit.get("retried"))
        stats["overrun"] += len(speech) / SR > slots[i] + 1e-3
        _, path = w["rir"][u["speaker"]]
        if path not in rir_cache:
            h, _ = sf.read(path, dtype="float32")
            rir_cache[path] = h / np.max(np.abs(h))
        wet = fftconvolve(speech, rir_cache[path])[: len(speech) + round(TAIL * SR)].astype(np.float32)
        s, e = span(u)
        level = rms(mix[round(s * SR):round(e * SR)])
        goal = np.sqrt(max(level ** 2 - floor ** 2, (0.3 * level) ** 2))
        wet *= goal / max(rms(wet[: len(speech)]), 1e-6)
        room = min((a for a, _ in keep if a > s), default=None)  # kept audio (the target's above all) stays as recorded
        if room is not None and s + len(wet) / SR > room:
            wet = wet[: max(round((room - s) * SR), fade)]
            wet[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
            if len(wet) < len(speech):
                stats["cut_at_kept"] += 1
                fit["cut_s"] = round((len(speech) - len(wet)) / SR, 3)
        placed[i] = (round(s * SR), wet, min(len(speech), len(wet)))
    n = max([len(mix), *(a + length for a, _, length in placed.values())])  # reverberation tails stop at the end
    for i, (a, x, length) in placed.items():
        if a + len(x) > n:
            x = x[: n - a]
            x[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
            placed[i] = (a, x, length)
    quiet = bed(mix, utts, n, rng)
    y = np.concatenate([mix, quiet[len(mix):]])
    remove = outside([(max(0.0, s - REMOVE_PAD), min(len(mix) / SR, e + REMOVE_PAD)) for i in placed
                      for s, e in [span(utts[i])]], keep)
    for s, e in remove:  # the replaced speech goes; everything else stays as in v1
        a, b = round(s * SR), round(e * SR)
        g, r = np.ones(b - a, dtype=np.float32), min(fade, (b - a) // 2)
        if a > 0 and r:  # no ramp at the window's edges
            g[:r] = np.linspace(0, 1, r, dtype=np.float32)
        if b < len(mix) and r:
            g[-r:] = np.minimum(g[-r:], np.linspace(1, 0, r, dtype=np.float32))
        y[a:b] = y[a:b] * (1 - g) + quiet[a:b] * g
    for i, (a, x, _) in placed.items():
        y[a:a + len(x)] += x
        peak = float(np.max(np.abs(y[a:a + len(x)])))
        if peak > 0.99:
            y[a:a + len(x)] -= x * (1 - 0.99 / peak)
            stats["limited"] += 1
    own = [span(u) for u in utts if u["speaker"] == target]
    touched = sum(int(np.sum(y[round(s * SR):round(e * SR)] != mix[round(s * SR):round(e * SR)])) for s, e in own)
    new_utts, v1_kinds = [], kinds(utts, target)
    for i, u in enumerate(utts):
        row = dict(u)
        if i in placed:
            row["duration"] = round(placed[i][2] / SR, 3)
            row["original_duration"] = u["duration"]
            row["audio"] = "refill" if arm == "refill" else "tts"
            row.update({k: fits[i][k] for k in ("tempo", "cut_s") if k in fits[i]})
            if fits[i].get("asr_ter") is not None:
                row["tts_asr_ter"] = fits[i]["asr_ter"]  # Qwen3-ASR reading the take back, token error rate
        else:
            row["audio"] = "original"
            if u["speaker"] != target:
                row["kept"] = st[i].removeprefix("kept_")
        new_utts.append(row)
    new_kinds = kinds(new_utts, target)
    for i, row in enumerate(new_utts):
        if i in v1_kinds:
            row["kind_v1"], row["kind"] = v1_kinds[i], new_kinds[i]
    stats["kind_changed"] = sum(v1_kinds[i] != new_kinds[i] for i in placed)
    stats["owner_samples_changed"] = touched
    return y, new_utts, stats, placed


def other_labels(utts, target, duration):
    """window_item's labels that depend on the other people, from the new times."""
    tuples = [(u["start"], u["start"] + u["duration"], u["speaker"], u["text"]) for u in utts]
    typed = op.leak_types(tuples, target)
    solo = [(u, k) for u, k in typed if k != "overlap"]
    stretches = []
    for s, e, *_ in sorted(u for u, k in solo if k == "after"):
        if stretches and s - stretches[-1][1] <= op.STRETCH_GAP:
            stretches[-1][1] = max(stretches[-1][1], e)
        else:
            stretches.append([s, e])
    target_spans = [(s, e) for s, e, spk, _ in tuples if spk == target]
    other_spans = [(s, e) for s, e, spk, _ in tuples if spk != target]
    last = max(e for _, e in target_spans)
    solo_s = op.minus(other_spans, target_spans)
    leak = Counter(k for u, k in typed if len(u[3]) >= op.LEAK_MIN_CHARS)
    return {"other_solo_utts": len(solo), "other_solo_s": round(solo_s, 2), "other_solo_share": round(solo_s / duration, 3),
            "other_after_s": round(op.minus([(max(s, last), e) for s, e in other_spans if e > last], target_spans), 2),
            "after_stretch_s": round(max((e - s for s, e in stretches), default=0.0), 2),
            **{f"leak_{k}": leak[k] for k in ("before", "between", "after", "overlap")}}


def assemble(args, roots):
    data_root = Path(roots[DATASET_ID])
    index, records = read_v1(data_root)
    windows = json.loads((args.run / "plan.json").read_text())
    by_wid = defaultdict(list)
    for split in ("owner-pos", "owner-neg"):
        for r in records[split]:
            by_wid[slot_cut(r, "mixture")].append((split, r))
    ter = {row["path"]: row["ter"] for path in args.asr for row in map(json.loads, path.read_text().splitlines())}
    results = {}  # per job, the take Qwen3-ASR reads back best (the first take on a tie)
    for take_no, take_dir in enumerate(args.tts):
        for path in sorted(take_dir.glob("results-*.jsonl")):
            for row in map(json.loads, path.read_text().splitlines()):
                row = {**row, "take": take_no, "asr_ter": ter.get(row["path"])}
                best = results.get(row["id"])
                if best is None or (row["asr_ter"] is not None and row["asr_ter"] < best["asr_ter"]):
                    results[row["id"]] = row
    rir_cache, report = {}, {}
    refs = json.loads((args.run / "clone-references.json").read_text()) if "clone" in args.arms else {}
    for arm in args.arms:
        out_dir = data_root / "source" / VERSION / "audio" / arm
        if out_dir.exists() or (data_root / "versions" / VERSION / f"audio-index-{arm}.jsonl.gz").exists():
            raise FileExistsError(f"{VERSION} already has the {arm} arm")
        rows, index_rows, totals = [], {}, Counter()
        for wid, w in windows.items():
            pos = next(r for s, r in by_wid[wid] if s == "owner-pos")
            mix = audio(data_root, index, wid)
            y, new_utts, stats, placed = build_window(arm, wid, w, pos, mix, results, rir_cache)
            cut_id = f"{arm}-{wid}"
            rel = f"source/{VERSION}/audio/{arm}/{w['corpus']}-mix/{cut_id}.wav"
            (data_root / rel).parent.mkdir(parents=True, exist_ok=True)
            sf.write(data_root / rel, y, SR, subtype="PCM_16")  # as v1; vLLM readers mishear float WAV
            index_rows[cut_id] = {"cut_id": cut_id, "duration": round(len(y) / SR, 3), "num_frames": len(y),
                                  "relative_path": rel, "root_alias": DATASET_ID, "sample_rate": SR, "channels": 1,
                                  "sha256": synth.sha256_file(data_root / rel)}
            st = Counter(w["status"].values())
            added = {"interferer_voice": ARMS[arm]["voice"], "tts_model": ARMS[arm]["model"], "tts_arm": arm,
                     "v1_duration_s": round(len(mix) / SR, 3), "duration_s": round(len(y) / SR, 3),
                     "others_replaced": st["replace"], "others_kept_overlap": st["kept_overlap"],
                     "others_kept_short": st["kept_short"], "others_kept_excluded": st["kept_excluded"],
                     "others_kept_adjacent": st["kept_adjacent"],
                     "replaced_seconds": round(sum(len(x) for _, x, _ in placed.values()) / SR, 2),
                     "tts_tempo_changed": stats["tempo_changed"], "tts_retried": stats["retried"],
                     "replaced_overrun": stats["overrun"], "replaced_cut_at_kept": stats["cut_at_kept"],
                     "replaced_kind_changed": stats["kind_changed"],
                     "replaced_limited": stats["limited"], "rir_room": "mediumroom" if w["corpus"] in FAR else "smallroom"}
            if arm == "stock":
                added["tts_voice_owner_sim_max"] = max((w["voice_owner_sims"][v] for v in w["voices"].values()), default=None)
            if stats["owner_samples_changed"]:
                totals["owner_touched_windows"] += 1
            totals.update({k: v for k, v in stats.items() if k != "owner_samples_changed"})
            for split, r in by_wid[wid]:
                labels = {**r["labels"], **added}
                if split == "owner-pos":
                    labels.update(other_labels(new_utts, w["target"], len(y) / SR))
                metadata = {**r["metadata"], "window_utts": new_utts,
                            "tts": {"voices": w["voices"] if arm == "stock" else None, "genders": w["genders"],
                                    "rir": {spk: rid for spk, (rid, _) in w["rir"].items()},
                                    **({"references": refs[wid]} if arm == "clone" else {})}}
                new_split = f"{arm}-{split.removeprefix('owner-')}"
                enroll = slot_cut(r, "enrollment")
                index_rows.setdefault(enroll, {**index[enroll]})

                def ref(cut, dur, new_split=new_split):
                    return {"dataset_id": DATASET_ID, "version": VERSION, "split": new_split, "cut_id": cut, "duration": dur}

                rows.append((new_split, AudioRecord.from_dict({
                    "schema_version": "audio-record/1.0", "id": r["id"], "task": "ts_asr",
                    "audio_slots": [{"name": "enrollment", "purpose": "enrollment", "ref": ref(enroll, index[enroll]["duration"])},
                                    {"name": "mixture", "purpose": "mixture", "ref": ref(cut_id, index_rows[cut_id]["duration"])}],
                    "target": r["target"], "language": "zh", "labels": labels, "metadata": metadata,
                }).to_dict()))
            print(arm, len(index_rows), wid, dict(stats), flush=True)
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
            "provenance": {"description": f"机主探针{kind}，{ARMS[arm]['text']}；记录 id 与 v1 的 owner-{name.split('-')[1]} 一一对应"}}
    path = rel(f"audio-index-{arm}.jsonl.gz")
    synth.write_jsonl_gz(data_root / path, sorted(index_rows.values(), key=lambda e: e["cut_id"]))
    artifacts.insert(0, {"name": f"audio-index-{arm}", "kind": "audio-index", "root_alias": DATASET_ID, "relative_path": path,
                         "sha256": synth.sha256_file(data_root / path), "metadata": {"record_count": len(index_rows)}})
    catalog_path = REPO / "catalog" / f"{DATASET_ID}.yaml"
    entries = list(yaml.safe_load(catalog_path.read_text()))
    entry = next((e for e in entries if e["version"] == VERSION), None)
    if entry is None:
        entry = {"schema_version": "dataset-catalog/2.0", "dataset_id": DATASET_ID, "version": VERSION, "languages": ["zh"],
                 "tasks": ["ts_asr"], "artifacts": [], "splits": {},
                 "provenance": {"summary": "目标说话人评测：机主模式串人探针的合成插话对照", "status": "complete",
                                "synthetic": "partial", "description": DESCRIPTION,
                                "sources": [f"{DATASET_ID}@{SOURCE}:owner-pos", f"{DATASET_ID}@{SOURCE}:owner-neg",
                                            "@".join(RIR[:2]) + ":" + RIR[2]]}}
        entries.append(entry)
    entry["artifacts"] += artifacts
    entry["splits"].update(splits)
    validate_catalog([*(s for s in load_catalog(REPO / "catalog") if not (s.dataset_id == DATASET_ID and s.version == VERSION)),
                      DatasetSpec.from_dict(entry)])
    if not args.no_register:
        catalog_path.write_text(yaml.safe_dump(entries, allow_unicode=True, sort_keys=False, width=512), encoding="utf-8")
        print("registered", VERSION, arm, len(rows), "records", flush=True)


DESCRIPTION = (
    "ownerprobe-v1-20261212 的合成插话对照（任务 42 请求 2）：窗口、注册音、目标和记录 id 与 v1 一一对应，机主的话逐样本不变，"
    "只把别人单独说的话换掉。每组两份划分（<组>-pos 目标在场、<组>-neg 目标缺席，后者与前者共用同一混音）。"
    "stock 组：换成同文本的 Qwen3-TTS-12Hz-1.7B-CustomVoice 自带音色（每窗每人一种，按性别选，取与机主注册音 ECAPA 较远者），"
    "从原句起点放入，长于可用时长时最多加速 1.25 倍；refill 组：放回原句真人录音，处理相同，用来区分拼接本身和合成的影响。"
    "两组都加同一套小房间混响（sim_rir_slr26，会议远场来源用中房间），按原句电平对齐，其余部分用本窗口自身无人说话段的底噪填充。"
    "与机主重叠（0.2 s 内）、不到 2 个字、v1 标 excluded 的句子，以及与它们重叠的句子保留原声，数量见 labels.others_kept_*。"
    "window_utts 写实际起止和 audio（tts/refill/original）、kind_v1/kind（leak_segments.py 的分类）。"
)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["plan", "clone-plan", "assemble"])
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, default=Path("/workspace/data/registry/catalog"))
    parser.add_argument("--run", type=Path, required=True, help="run directory: plan.json, jobs")
    parser.add_argument("--embed-python", type=Path, help="plan: Python with onnxruntime and torchaudio")
    parser.add_argument("--speaker-model", type=Path, default=Path(op.real.SPEAKER_MODEL))
    parser.add_argument("--calibration", type=Path, help="plan: tts_qwen_worker.py calibrate output")
    parser.add_argument("--tts", type=Path, nargs="*", default=[], help="assemble: synthesis outputs (takes) of one TTS arm")
    parser.add_argument("--asr", type=Path, nargs="*", default=[], help="assemble: Qwen3-ASR scores of the takes (path, ter)")
    parser.add_argument("--arms", nargs="+", choices=sorted(ARMS), default=["stock", "refill"])
    parser.add_argument("--no-register", action="store_true")
    args = parser.parse_args()
    roots = json.loads(args.roots.read_text())
    if args.command == "plan":
        plan(args, roots)
    elif args.command == "clone-plan":
        clone_plan(args, roots)
    else:
        assemble(args, roots)


if __name__ == "__main__":
    main()

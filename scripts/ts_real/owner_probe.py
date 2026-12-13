#!/usr/bin/env python3
"""Owner-mode leak probe: real two-person conversations in which the target says a few short things and the other
person talks alone between and after them (ts_asr_real ownerprobe-v1).

Downstream (open-audio-llm task 42, cross-talk root cause): the customer's only real recording of the owner-mode leak,
``tdtech_badcase@v4-20261210:owner``, is 65 s where the device owner says five short things (3-5 s each) and another
person talks at length (> 10 s) between and after them; its 17 records are one recording under 17 enrollments, so
adjacent checkpoints of one training swing from 14/17 to 5/17 to 10/17. The first-other windows (meetings, crowded)
and the handover set (two short clips) have another structure. This version cuts that structure from real
conversations held out of training, so the share of the other person's solo utterances that a model transcribes can
be measured on several hundred independent windows (``leak_segments.py`` of the delivery line types every
non-target utterance of a window as before / between / after / overlap against the target's utterances):

* sources (``SOURCES``, ``labels.corpus``), human-annotated Mandarin conversations that no training set uses:
  MagicData-RAMC dev and test (phone, face to face; recordings where a person also talks in the train split are kept
  and flagged ``labels.train_split_speaker``); MagicHub ASR-CCSC face-to-face conversations (30 files, 2017-2018, not
  RAMC); MagicHub ASR-MultiDeviCCSC (the Android phone's recording, whose time base is checked against the summed
  close-talk tracks, ``MDT_MAX_LAG``); MagicHub heavy-accent and zh-en code-mixed conversations, each person on their
  own phone with no crosstalk, the mixture being the sum of the two tracks; AliMeeting Test / Eval and AISHELL-4
  test far-field channel 0 (windows with 2-3 people talking). RAMC alone has 62 recordings, too few for 300 windows
  at 3 per recording;
* window: whole utterances, ``WINDOW`` s; the target's turns (runs of their utterances with no one else's in
  between): no turn spans more than ``TURN[1]`` s and at least ``MIN_TURNS`` hold
  ``TURN[0]`` s of speech (shorter ones, mostly backchannels such as 嗯 or 对, are allowed and counted in ``labels.target_backchannels``,
  their text is part of the reference); between two turns of the target and after their last one the
  other person says something that does not touch the target's speech (``MARGIN`` s, the rule of
  ``leak_segments.py``); the other person's speech outside the target's covers >= ``OTHER_SHARE`` of the window;
  after the target's last utterance there is a stretch of the other person (utterances <= ``STRETCH_GAP`` s apart)
  of >= ``AFTER_STRETCH`` s. No utterance of the target is unintelligible or holds words missing from the
  transcript; the target's solo speech in the window is closer (ECAPA) to their own profile from the rest of the
  recording than to any other window speaker's (``label_check``: on the one-phone RAMC and ASR-CCSC recordings
  some stretches carry the wrong speaker, or the two voices cannot be told apart); a window that fails gives way
  to the next candidate;
* enrollment: the deployment rule (``meeting_segments.enroll``, as ``pos_first`` of the training plan and the
  speaker-enroll service): the target's earliest utterance in the recording that may enroll (>= 3 s, others overlap
  <= 20% and < 0.3 s of the first 5 s), with their next clean utterances up to 10 s stored (the client sends 5 s),
  which passes the voice check, else the next one. Windows that touch the pieces (1 s margin) are not used;
* per recording at most ``PER_RECORDING`` windows, disjoint, alternating the two people as target;
* negatives (``NEG_SHARE`` of the records): a positive window drawn at random with the deployment enrollment of a
  person of another recording of the same source instead (not the same person: another speaker id and an ECAPA
  cosine < ``STRANGER_MAX_SIM`` with every person in the window); the reference is empty.

Every record carries ``labels``: ``target_utts`` / ``target_turns`` / ``target_seconds`` / ``target_turn_max_s``,
``other_solo_utts`` / ``other_solo_s`` (the other person's speech outside the target's), ``other_after_s`` (the
other person's speech after the target's last utterance) and ``after_stretch_s``, ``leak_before`` /
``leak_between`` / ``leak_after`` / ``leak_overlap`` (non-target utterances of >= 4 characters by
``leak_segments.py``'s typing, the denominators of a leak rate), ``enroll_header`` (the 5 s crop holds the
collector's spoken header, 爱数智慧语音采集), ``enroll_first_start_s``, and ``target_sim`` / ``impostor_sim`` /
``sim_margin`` (ECAPA of the 5 s crop against the people's speech in the mixture, as ``first_speaker_near.py``).

    python scripts/ts_real/owner_probe.py --roots /workspace/data/registry/roots.json \\
        --embed-python /workspace/workspace/mingdong/miniconda3/envs/k2/bin/python --extract-dir DIR
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import random
import re
import shutil
import statistics
import zipfile
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml

from audio_data_contract import AudioRecord, load_catalog
from audio_data_contract.catalog import validate_catalog
from audio_data_contract.types import DatasetSpec

HERE = Path(__file__).resolve().parent


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ms = _load("ts_real_meeting_segments", "meeting_segments.py")
scores = _load("ts_real_first_speaker_near", "first_speaker_near.py")
real, voice, synth = ms.real, ms.voice, ms.synth
REPO = HERE.parents[1]
SR = real.SR
DATASET_ID = real.DATASET_ID
VERSION = "ownerprobe-v1-20261212"
SEED = 20261212

WINDOW = (40.0, 70.0)
MIN_TURNS = 3
TURN = (1.0, 8.0)
MARGIN = 0.2  # leak_segments.py: a non-target utterance within this of a target utterance counts as overlap
OTHER_SHARE = 0.4
AFTER_STRETCH = 5.0
STRETCH_GAP = 0.5
ENROLL_MARGIN = 1.0  # a window keeps this far from the enrollment pieces
PER_RECORDING = 3
NEG_SHARE = 0.15
STRANGER_MAX_SIM = 0.5
LEAK_MIN_CHARS = 4
MDT_MAX_LAG = 0.03  # s; the Android recording against the close-talk tracks
MDT_MIN_PEAK = 0.7
HEADER = re.compile("爱数智慧|爱数据智慧|语音采集")

RAMC = real.RECIPE["corpora"]["ramc"]
MHCONV = ("magichub_zh_conversation", "magichub-20211213", "source")
MDT = ("magichub_zh_conversation_multidevice", "magichub-20210813", "source")
# Per-speaker phone tracks (each person on their own phone, no crosstalk): the mixture is the sum of the tracks.
TRACKS = {
    "mstream": [("magicdata_multistream_zh", "hf-156a68949f65", "source")],
    "accent": [("magichub_zh_heavy_accent_conversation", "magichub-20220801", "source")],
    "codemix": [("magichub_zh_en_codemix_conversation", "magichub-20220926", "dev"),
                ("magichub_zh_en_codemix_conversation", "magichub-20220926", "test")],
}
ALI = Path("/workspace/data/datasets/alimeeting/source/openslr-119-local-20260826")
MEETINGS = {  # name: (corpus spec, headset directory or None)
    "alimeeting": (real.RECIPE["corpora"]["alimeeting"], ALI / "Test_Ali/Test_Ali_near/audio_dir"),
    "alimeeting_eval": ({**real.RECIPE["corpora"]["alimeeting"], "split": "dev"}, ALI / "Eval_Ali/Eval_Ali_near/audio_dir"),
    "aishell4": (real.RECIPE["corpora"]["aishell4"], None),
}
SOURCES = {
    "ramc": "MagicData-RAMC dev/test 手机面对面对话",
    "mhconv": "MagicHub ASR-CCSC 普通话面对面对话（手机，2017–2018）",
    "mdt": "MagicHub ASR-MultiDeviCCSC 普通话话题对话（安卓手机那一路）",
    "mstream": "MagicData 双人自然对话分轨样本（两人各自手机，两轨相加）",
    "accent": "MagicHub ASR-CStrMAcstCSC 重口音普通话对话（两人各自手机，两轨相加）",
    "codemix": "MagicHub ASR-SECoMiCSC 中英混说对话 dev/test（两人各自手机，两轨相加）",
    "alimeeting": "AliMeeting Test 远场通道 0",
    "alimeeting_eval": "AliMeeting Eval 远场通道 0",
    "aishell4": "AISHELL-4 test 远场通道 0",
}
# MagicHub markers: events that are not speech, and marks of speech whose words the transcript lacks.
EVENTS = re.compile(r"\[(LAUGH|LAUGHTER|SONANT|ENS|MUSIC|SYSTEM|SIL|NPS)\]")
UNSCORABLE = re.compile(r"\[\*\]|\[UNK\]|\[PII\]")


# --- sources -------------------------------------------------------------------


def clean(text):
    """(text, excluded reason or None, is speech) of a MagicHub transcription."""
    rest = EVENTS.sub("", text).replace("[+]", "+").strip()  # [+] marks overlap like a bare +
    if not rest:
        return "", None, False
    reason = "unintelligible" if UNSCORABLE.search(rest) or rest.strip("+ ") == "" else None
    return squeeze(UNSCORABLE.sub("", rest).replace("+", "")), reason, True


def squeeze(text):
    """Whitespace removed except one space between two Latin words (code-mixed text keeps "good idea")."""
    return re.sub(r"(?<![A-Za-z0-9'])\s+|\s+(?![A-Za-z0-9'])", "", re.sub(r"\s+", " ", text).strip())


def join(texts):
    out = ""
    for t in texts:
        out += (" " if out and t and out[-1].isascii() and out[-1].isalnum() and t[0].isascii() and t[0].isalnum() else "") + t
    return out


def add_sup(entry, start, end, speaker, raw):
    text, reason, speech = clean(raw)
    if not speech or end - start <= 0:
        return
    entry["sups"].append((start, end, speaker, text))
    if reason:
        entry["excluded"][(start, end, speaker)] = reason


def extract(archive, members, dest):
    """The listed members of a registered zip, extracted once under ``dest``."""
    missing = [m for m in members if not (dest / m).exists()]
    if missing:
        with zipfile.ZipFile(archive) as z:
            for m in missing:
                z.extract(m, dest)
    return dest


def archive_path(catalog, roots, ref):
    dataset, version, name = ref
    spec = next(s for s in catalog if s.dataset_id == dataset and s.version == version)
    art = next(a for a in spec.artifacts if a.name == name)
    return Path(roots[art.root_alias]) / art.relative_path


def load_ramc(catalog, roots, report):
    trained = real.train_speakers(RAMC, catalog, roots)
    out = {}
    for split in ("dev", "test"):
        for rid, entry in real.load_corpus(RAMC, catalog, roots, split=split).items():
            speakers = {u[2] for u in entry["sups"]}
            if speakers & trained:
                report["train_split_speaker"].append(rid)
            entry.update(split=split, excluded={}, train_split_speaker=sorted(speakers & trained))
            out[rid] = entry
    return out


def load_mhconv(catalog, roots, extract_dir):
    archive = archive_path(catalog, roots, MHCONV)
    with zipfile.ZipFile(archive) as z:
        names = [n for n in z.namelist() if n.startswith(("TXT/", "WAV/")) and n[-4:] in (".txt", ".wav")]
    dest = extract(archive, names, extract_dir / "mhconv")
    out = {}
    for txt in sorted((dest / "TXT").glob("*.txt")):
        rid = txt.stem
        wav = dest / "WAV" / f"{rid}.wav"
        info = sf.info(wav)
        entry = {"path": str(wav), "sups": [], "duration": info.duration, "channels": info.channels, "excluded": {}}
        for line in txt.read_text(encoding="utf-8-sig").splitlines():
            parts = line.rstrip("\r").split("\t")
            if len(parts) < 4:
                continue
            start, end = (float(x) for x in parts[0].strip("[]").split(","))
            add_sup(entry, start, end, f"{rid}_S{parts[1]}", parts[3])
        real.finish_entry(entry)
        out[rid] = entry
    return out


def textgrid(path):
    text = path.read_bytes().decode("utf-16")
    return [(float(m[1]), float(m[2]), m[3].strip()) for m in re.finditer(
        r'xmin = ([\d.]+)\s*\n\s*xmax = ([\d.]+)\s*\n\s*text = "(.*?)"', text, re.DOTALL) if m[3].strip()]


def envelope(x, hop=160):
    n = len(x) // hop
    return np.log(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-8)


def device_lag(device, near):
    """(lag in s, normalized peak) of a device recording against the summed close-talk tracks (10 ms envelopes)."""
    n = min(len(x) for x in near)
    a = envelope(sum(x[:n] for x in near))
    b = envelope(device)
    m = min(len(a), len(b))
    a, b = a[:m] - a[:m].mean(), b[:m] - b[:m].mean()
    lags = range(-300, 301)
    cc = [float(np.dot(a[max(0, -k):m - max(0, k)], b[max(0, k):m - max(0, -k)])) for k in lags]
    best = int(np.argmax(cc))
    return lags[best] / 100, cc[best] / float(np.linalg.norm(a) * np.linalg.norm(b))


def load_mdt(catalog, roots, extract_dir, report):
    archive = archive_path(catalog, roots, MDT)
    with zipfile.ZipFile(archive) as z:
        names = [n for n in z.namelist() if n.endswith(".TextGrid") or re.search(r"_(Android|SPK\d+)\.wav$", n)]
    dest = extract(archive, names, extract_dir / "mdt")
    out = {}
    for folder in sorted((dest / "WAV").iterdir()):
        rid = folder.name
        device = folder / f"{rid}_Android.wav"
        tracks = sorted(folder.glob(f"{rid}_SPK*.wav"))
        lag, peak = device_lag(sf.read(device, dtype="float32")[0], [sf.read(p, dtype="float32")[0] for p in tracks])
        report["mdt_alignment"][rid] = {"lag_s": lag, "peak": round(peak, 3)}
        if abs(lag) > MDT_MAX_LAG or peak < MDT_MIN_PEAK:
            report["mdt_dropped"].append(rid)
            continue
        info = sf.info(device)
        entry = {"path": str(device), "sups": [], "duration": info.duration, "channels": info.channels, "excluded": {},
                 "close_talk": [str(p) for p in tracks]}
        for track in tracks:
            speaker = track.stem.rsplit("_", 1)[1]
            for start, end, raw in textgrid(dest / "TXT" / f"{rid}_{speaker}.TextGrid"):
                add_sup(entry, start, end, speaker, raw)
        real.finish_entry(entry)
        out[rid] = entry
    return out


def load_tracks(name, catalog, roots, extract_dir, ramc_style=True):
    """Conversations of per-speaker tracks (``<conversation>_<speaker>.wav`` with a ``.txt`` of the same stem); the
    mixture is the sum of the tracks, written once under ``extract_dir``."""
    out = {}
    for ref in TRACKS[name]:
        source = archive_path(catalog, roots, ref)
        if source.is_dir():
            base = source
        else:
            with zipfile.ZipFile(source) as z:
                members = [n for n in z.namelist() if re.match(r"(TXT/.*\.txt|WAV/.*\.wav)$", n)]
            base = extract(source, members, extract_dir / name / ref[2])
        groups = defaultdict(list)
        for wav in sorted((base / "WAV").glob("*.wav")):
            if (base / "TXT" / f"{wav.stem}.txt").exists():
                groups[wav.stem.rsplit("_", 1)[0]].append(wav)
        for rid, tracks in sorted(groups.items()):
            if len(tracks) < 2:
                continue
            mix_path = extract_dir / name / "mix" / f"{rid}.wav"
            if not mix_path.exists():
                waves = [sf.read(t, dtype="float32")[0] for t in tracks]
                mix = np.zeros(max(len(w) for w in waves), dtype=np.float32)
                for w in waves:
                    mix[: len(w)] += w
                peak = float(np.abs(mix).max())
                mix_path.parent.mkdir(parents=True, exist_ok=True)
                sf.write(mix_path, mix * (0.99 / peak) if peak > 0.99 else mix, SR, subtype="PCM_16")
            info = sf.info(mix_path)
            entry = {"path": str(mix_path), "sups": [], "duration": info.duration, "channels": 1, "excluded": {},
                     "close_talk": [str(t) for t in tracks], "split": ref[2]}
            for track in tracks:
                speaker = track.stem.rsplit("_", 1)[1]
                for line in (base / "TXT" / f"{track.stem}.txt").read_text(encoding="utf-8-sig").splitlines():
                    parts = line.rstrip("\r").split("\t")
                    if len(parts) >= 4:
                        start, end = (float(x) for x in parts[0].strip("[]").split(","))
                        add_sup(entry, start, end, speaker, parts[3])
            real.finish_entry(entry)
            out[rid] = entry
    return out


def load_meetings(name, catalog, roots):
    spec, near_dir = MEETINGS[name]
    recs = real.load_corpus(spec, catalog, roots)
    for rid, entry in recs.items():
        entry["excluded"] = {}
        if near_dir is not None:
            entry["close_talk"] = [str(p) for p in sorted(near_dir.glob(f"{rid}_N_SPK*.wav"))]
            if not entry["close_talk"]:
                raise FileNotFoundError(f"{rid}: no headset recordings in {near_dir}")
    return recs


def load_source(name, catalog, roots, extract_dir, report):
    if name == "ramc":
        return load_ramc(catalog, roots, report)
    if name == "mhconv":
        return load_mhconv(catalog, roots, extract_dir)
    if name == "mdt":
        return load_mdt(catalog, roots, extract_dir, report)
    if name in TRACKS:
        return load_tracks(name, catalog, roots, extract_dir)
    return load_meetings(name, catalog, roots)


# --- windows -------------------------------------------------------------------


def union(spans):
    merged = []
    for a, b in sorted(spans):
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    return merged


def minus(spans, cut):
    """Seconds of the union of ``spans`` outside the union of ``cut``."""
    total = 0.0
    cut = union(cut)
    for a, b in union(spans):
        inside = sum(max(0.0, min(b, d) - max(a, c)) for c, d in cut)
        total += (b - a) - inside
    return total


def closed_windows(entry, window=WINDOW):
    """[(lo, hi, utterances)] of every stretch of whole utterances, from an utterance start, lasting ``window`` s."""
    sups, out = entry["sups"], []
    reach = [0.0]  # latest end among the utterances before i
    for u in sups:
        reach.append(max(reach[-1], u[1]))
    for i, first in enumerate(sups):
        lo = first[0]
        if reach[i] > lo:  # an earlier utterance is still running
            continue
        hi = lo
        for j in range(i, len(sups)):
            hi = max(hi, sups[j][1])
            if hi - lo > window[1]:
                break
            if j + 1 < len(sups) and sups[j + 1][0] < hi:
                continue
            if hi - lo >= window[0]:
                out.append((lo, hi, sups[i:j + 1]))
    return out


def leak_types(utts, target):
    """leak_segments.py's typing of the non-target utterances: [(utterance, kind)]."""
    spans = [(s, e) for s, e, spk, _ in utts if spk == target]
    first, last = min(s for s, _ in spans), max(e for _, e in spans)
    out = []
    for u in utts:
        s, e, spk, _ = u
        if spk == target:
            continue
        if any(s < te + MARGIN and e > ts - MARGIN for ts, te in spans):
            kind = "overlap"
        elif e <= first:
            kind = "before"
        elif s >= last:
            kind = "after"
        else:
            kind = "between"
        out.append((u, kind))
    return out


def turns(utts, target):
    """Runs of the target's utterances with no one else's utterance starting in between: [(start, end, speech s)]."""
    out, run = [], None
    for s, e, spk, _ in utts:
        if spk == target:
            run = [min(run[0], s), max(run[1], e), run[2] + e - s] if run else [s, e, e - s]
        elif run:
            out.append(tuple(run))
            run = None
    if run:
        out.append(tuple(run))
    return out


def window_item(entry, lo, hi, utts, target):
    """The window's labels with ``target`` as the target, or None when it does not have the structure."""
    own = [u for u in utts if u[2] == target]
    if not own or not real.scorable(entry, utts, target) or not 2 <= len({u[2] for u in utts}) <= 3:
        return None
    runs = turns(utts, target)
    if any(e - s > TURN[1] for s, e, _ in runs):
        return None
    backchannels = [r for r in runs if r[2] < TURN[0]]  # under 1 s of speech: 嗯, 对
    runs = [r for r in runs if r[2] >= TURN[0]]
    if len(runs) < MIN_TURNS:
        return None
    typed = leak_types(utts, target)
    solo = [(u, k) for u, k in typed if k != "overlap"]
    for (_, a, _), (b, _, _) in pairwise(runs):  # someone else alone between every two turns
        if not any(k == "between" and a <= u[0] and u[1] <= b for u, k in solo):
            return None
    after = [u for u, k in solo if k == "after"]
    stretches = []
    for s, e, *_ in sorted(after):
        if stretches and s - stretches[-1][1] <= STRETCH_GAP:
            stretches[-1][1] = max(stretches[-1][1], e)
        else:
            stretches.append([s, e])
    after_stretch = max((e - s for s, e in stretches), default=0.0)
    if after_stretch < AFTER_STRETCH:
        return None
    target_spans = [(s, e) for s, e, *_ in own]
    other_spans = [(s, e) for s, e, spk, _ in utts if spk != target]
    other_solo_s = minus(other_spans, target_spans)
    if other_solo_s < OTHER_SHARE * (hi - lo):
        return None
    last = max(e for _, e in target_spans)
    leak = Counter(k for u, k in typed if len(u[3]) >= LEAK_MIN_CHARS)
    return {
        "target_utts": len(own), "target_turns": len(runs), "target_seconds": round(sum(e - s for s, e in target_spans), 2),
        "target_turn_max_s": round(max(e - s for s, e, _ in runs), 2), "target_backchannels": len(backchannels),
        "other_solo_utts": len(solo), "other_solo_s": round(other_solo_s, 2),
        "other_solo_share": round(other_solo_s / (hi - lo), 3),
        "other_after_s": round(minus([(max(s, last), e) for s, e in other_spans if e > last], target_spans), 2),
        "after_stretch_s": round(after_stretch, 2),
        **{f"leak_{k}": leak[k] for k in ("before", "between", "after", "overlap")},
    }


def candidates(entry, firsts):
    """[(lo, hi, utts, target, labels)] of one recording; ``firsts``: {speaker: enrollment pieces}."""
    out = []
    for lo, hi, utts in closed_windows(entry):
        for target in sorted({u[2] for u in utts}):
            pieces = firsts.get(target)
            if pieces is None or any(e > lo - ENROLL_MARGIN and s < hi + ENROLL_MARGIN for s, e in pieces):
                continue
            labels = window_item(entry, lo, hi, utts, target)
            if labels is not None:
                out.append((lo, hi, utts, target, labels))
    return out


def pick(items, rng, accept, limit=PER_RECORDING):
    """Up to ``limit`` disjoint items ``accept`` passes, each time from the target picked least so far (ties at random)."""
    items = list(items)
    rng.shuffle(items)
    chosen, counts = [], Counter()
    while len(chosen) < limit:
        free = [i for i in items if all(i[1] <= c[0] or i[0] >= c[1] for c in chosen)]
        if not free:
            break
        fewest = min(counts[i[3]] for i in free)
        choice = next(i for i in free if counts[i[3]] == fewest)
        items.remove(choice)
        if not accept(choice):
            continue
        chosen.append(choice)
        counts[choice[3]] += 1
    return sorted(chosen, key=lambda i: i[0])


def label_check(checker, recs, rid, item):
    """Whether the target's solo speech in the window sounds like the target: cosine with the profile of each
    window speaker built from the rest of the recording (``VoiceCheck.profile``, the window excluded).

    Writes ``target_profile_own`` and ``target_profile_other`` (best other speaker) into the item's labels and
    fails the window when another speaker's profile is closer: a mislabelled stretch, or two voices ECAPA cannot
    tell apart, would count the target's own words as leaks. Windows that cannot be checked (target under
    ``SOLO_MIN`` s of solo speech, or no profile) pass with ``None``."""
    lo, hi, utts, target, labels = item
    mix = real.cut(recs, rid, lo, hi)
    vector = scores.speaker_vectors(checker.embed, mix, [{"speaker": spk, "start": s - lo, "duration": e - s}
                                                          for s, e, spk, _ in utts]).get(target)
    sims = {}
    for spk in sorted({u[2] for u in utts}) if vector is not None else ():
        profile, _ = checker.profile(recs, rid, spk, [(lo, hi)])
        if profile is not None:
            sims[spk] = round(float(vector @ profile), 3)
    own = sims.pop(target, None)
    labels["target_profile_own"] = own
    labels["target_profile_other"] = max(sims.values()) if own is not None and sims else None
    return labels["target_profile_other"] is None or own > labels["target_profile_other"]


# --- build ---------------------------------------------------------------------


def window_utts(name, lo, utts, excluded):
    return [{"speaker": f"{name}:{spk}", "start": round(s - lo, 3), "duration": round(e - s, 3), "text": text,
             **({"excluded": excluded[(s, e, spk)]} if (s, e, spk) in excluded else {})}
            for s, e, spk, text in sorted(utts)]


def header_in_crop(entry, speaker, pieces):
    """The 5 s client crop of the enrollment holds the collector's spoken header (RAMC, MagicHub)."""
    have, text = 0.0, []
    for s, e in pieces:
        if have >= real.ENROLL_CROP:
            break
        hi = min(e, s + real.ENROLL_CROP - have)
        text += [t for us, ue, spk, t in entry["sups"] if spk == speaker and us < hi and ue > s]
        have += hi - s
    return bool(HEADER.search("".join(text)))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, default=Path("/workspace/data/registry/catalog"))
    parser.add_argument("--embed-python", type=Path, required=True, help="Python with onnxruntime and torchaudio")
    parser.add_argument("--speaker-model", type=Path, default=Path(real.SPEAKER_MODEL))
    parser.add_argument("--extract-dir", type=Path, required=True, help="where the MagicHub archives are unpacked")
    parser.add_argument("--sources", nargs="*", default=list(SOURCES))
    parser.add_argument("--plan-only", action="store_true", help="enroll and pick windows, write nothing")
    parser.add_argument("--no-register", action="store_true")
    args = parser.parse_args()
    roots = json.loads(args.roots.read_text())
    data_root = Path(roots[DATASET_ID])
    final = data_root / "source" / VERSION
    if (data_root / "versions" / VERSION).exists() or final.exists():
        raise FileExistsError(f"refusing to replace registered version {VERSION}")
    partial = data_root / "source" / (VERSION + ".partial")
    catalog = load_catalog(args.catalog)
    report = {"train_split_speaker": [], "mdt_alignment": {}, "mdt_dropped": [], "recordings": {}, "candidates": {},
              "no_enrollment": Counter(), "enroll_tried": Counter(), "windows_per_recording": {},
              "label_check_rejected": defaultdict(list)}
    checker = voice.VoiceCheck(voice.Embedder(args.embed_python, args.speaker_model), real.check_cut, real.ENROLL_CROP,
                               real.ENROLL_STORE, real.check_view)
    sources, enrolls, picked = {}, {}, {}
    for name in args.sources:
        recs = sources[name] = load_source(name, catalog, roots, args.extract_dir, report)
        report["recordings"][name] = len(recs)
        picked[name], ncand, per = [], 0, Counter()
        for rid, entry in sorted(recs.items()):
            for speaker in sorted({u[2] for u in entry["sups"]}):
                got = ms.enroll(checker, recs, rid, speaker)
                if got is None:
                    report["no_enrollment"][name] += 1
                    continue
                enrolls[(name, rid, speaker)] = got
                report["enroll_tried"][f"{name}/{min(got[3], 3)}"] += 1
            firsts = {spk: enrolls[(name, rid, spk)][0] for spk in {u[2] for u in entry["sups"]} if (name, rid, spk) in enrolls}
            items = candidates(entry, firsts)
            ncand += len(items)
            rejected = []

            def accept(item, recs=recs, rid=rid, rejected=rejected):
                if label_check(checker, recs, rid, item):
                    return True
                rejected.append({"recording": rid, "start": item[0], "target": item[3],
                                 "own": item[4]["target_profile_own"], "other": item[4]["target_profile_other"]})
                return False

            chosen = pick(items, random.Random(f"{SEED}:{name}:{rid}"), accept)
            report["label_check_rejected"][name] += rejected
            per[len(chosen)] += 1
            picked[name] += [(rid, *item) for item in chosen]
        report["candidates"][name] = ncand
        report["windows_per_recording"][name] = dict(sorted(per.items()))
        print(name, len(recs), "recordings,", len(picked[name]), "windows", dict(sorted(per.items())), flush=True)
    total = sum(len(v) for v in picked.values())
    print("positive windows", total, "recordings", sum(len({p[0] for p in v}) for v in picked.values()), flush=True)
    if args.plan_only:
        checker.embed.close()
        return
    if partial.exists():
        shutil.rmtree(partial)
    crop = int(real.ENROLL_CROP * SR)
    results, mixes, enroll_files = [], {}, {}
    vector_cache = {}

    def enroll_vector(key):
        if key not in vector_cache:
            vector_cache[key] = checker.embed(enrolls[key][1][:crop])
        return vector_cache[key]

    def entry_row(cut_id, w, folder):
        return ms._write(partial, folder, cut_id, w)

    split_index = Counter()
    for name in args.sources:
        recs = sources[name]
        windows = picked[name]
        n_neg = round(len(windows) * NEG_SHARE / (1 - NEG_SHARE))
        rng = random.Random(f"{SEED}:{name}:negatives")
        neg_windows = set(rng.sample(range(len(windows)), min(n_neg, len(windows))))
        for wi, (rid, lo, hi, utts, target, wlabels) in enumerate(windows):
            entry = recs[rid]
            mix = real.cut(recs, rid, lo, hi)
            if abs(len(mix) / SR - (hi - lo)) > 0.05:
                raise ValueError(f"{name}/{rid}: the audio is shorter than its annotation")
            wid = f"{name}-{wi:04d}"
            mixes[wid] = entry_row(f"{wid}-mix", mix, f"{name}-mix")
            wutts = window_utts(name, lo, utts, entry.get("excluded", {}))
            vectors = scores.speaker_vectors(checker.embed, mix, wutts)
            opener_speaker = min(utts)[2]
            opener = f"{name}:{opener_speaker}"
            base_labels = {
                "group": "ownerprobe", "corpus": name, "recording": rid, "annotation": "human", "reference_kind": "human",
                "window_id": wid, "window_start_s": round(lo, 3), "duration_s": round(hi - lo, 3),
                "speakers_in_window": len({u[2] for u in utts}),
                "mixture_rms_dbfs": round(float(20 * np.log10(np.sqrt(np.mean(mix ** 2)) + 1e-9)), 2),
                "first_speaker": "target" if opener_speaker == target else "other",
                "train_split_speaker": bool(entry.get("train_split_speaker")),
            }
            kinds = [("pos", (name, rid, target))]
            if wi in neg_windows:
                present = {u[2] for u in utts}
                pool = sorted(k for k in enrolls if k[0] == name and k[1] != rid and k[2] not in present)
                rng.shuffle(pool)
                stranger = None
                for key in pool:
                    sims = [float(enroll_vector(key) @ v) for v in vectors.values()]
                    if sims and max(sims) < STRANGER_MAX_SIM:
                        stranger = key
                        break
                if stranger is None:
                    report.setdefault("no_stranger", []).append(wid)
                else:
                    kinds.append(("neg", stranger))
            for kind, key in kinds:
                _, erid, espk = key
                pieces, audio, verdict, tried = enrolls[key]
                split = f"owner-{kind}"
                index = split_index[split]
                split_index[split] += 1
                if key not in enroll_files:
                    enroll_files[key] = entry_row(f"{name}-{erid}-{espk}-enroll".replace(":", "_"), audio, f"{name}-enroll")
                sims, per_speaker = scores.similarity_labels(enroll_vector(key), vectors, f"{name}:{espk}", opener, kind == "pos")
                erec = recs[erid]
                others_s = real.pieces_others(erec, espk, pieces)[0]
                labels = {"scenario": split, "kind": kind, "target_present": kind == "pos", **base_labels,
                          "n_interferers": base_labels["speakers_in_window"] - (kind == "pos"),
                          "enroll_seconds": round(len(audio) / SR, 3), "enroll_others_s": others_s,
                          "enroll_condition": "clean" if others_s < real.ENROLL_CROP_OTHERS_MAX else "others_speech",
                          "enroll_header": header_in_crop(erec, espk, pieces), "enroll_first_start_s": round(pieces[0][0], 3),
                          "enroll_tried": tried, **sims}
                if kind == "pos":
                    labels.update(wlabels)
                else:
                    labels["absent_source"] = "other_recording"
                metadata = {"split": split, "index": index, "target_speaker": f"{name}:{espk}",
                            "enrollment": {"recording": erid, "start": round(pieces[0][0], 3), "end": round(pieces[0][1], 3)},
                            "enrollment_pieces": [[round(s, 3), round(e, 3)] for s, e in pieces],
                            "enroll_voice_check": verdict, "speaker_sims": per_speaker, "window_utts": wutts}
                if kind == "neg":
                    metadata["window_target_speaker"] = f"{name}:{target}"
                text = join([u[3] for u in sorted(utts) if u[2] == target]) if kind == "pos" else ""
                results.append({"split": split, "index": index, "target": text, "labels": labels, "metadata": metadata,
                                "entries": [mixes[wid], enroll_files[key]]})
            if wi % 50 == 0:
                print(name, wi, len(windows), flush=True)
    checker.embed.close()

    def median(values):
        values = [v for v in values if v is not None]
        return round(statistics.median(values), 3) if values else None

    report["records"] = dict(Counter(r["split"] for r in results))
    report["records_by_corpus"] = dict(Counter(f"{r['labels']['corpus']}/{r['split']}" for r in results))
    report["medians"] = {split: {k: median([r["labels"].get(k) for r in results if r["split"] == split])
                                 for k in ("duration_s", "target_seconds", "target_turns", "other_solo_share",
                                           "other_after_s", "after_stretch_s", "target_sim", "impostor_sim")}
                         for split in sorted(report["records"])}
    report["enroll_header"] = dict(Counter(f"{r['labels']['corpus']}/{r['labels']['enroll_header']}" for r in results
                                           if r["split"] == "owner-pos"))
    report["voice_check"] = {"/".join(map(str, k)): v for k, v in sorted(checker.stats.items())}
    report["no_enrollment"] = dict(report["no_enrollment"])
    report["enroll_tried"] = dict(sorted(report["enroll_tried"].items()))
    partial.mkdir(parents=True, exist_ok=True)
    (partial / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2, default=list) + "\n")
    print(json.dumps({k: report[k] for k in ("records", "records_by_corpus", "medians")}, ensure_ascii=False, indent=1), flush=True)
    partial.rename(final)
    register(results, data_root, args)


def register(results, data_root, args):
    """Records, audio index and catalog entry (as ``first_speaker_crowded.py``: one index row per cut)."""
    def rel(*parts):
        return "/".join(("versions", VERSION, *parts))

    by_split, index_rows = defaultdict(list), {}
    for r in results:
        by_split[r["split"]].append(r)
        for e in r["entries"]:
            index_rows[e["cut_id"]] = {**e, "root_alias": DATASET_ID, "sample_rate": SR, "channels": 1,
                                       "relative_path": f"source/{VERSION}/{e['relative_path']}"}
    artifacts, split_decl = [], {}
    texts = {"owner-pos": "目标在场：注册取目标本人（部署规则），答案为目标在窗口内的话",
             "owner-neg": "目标缺席：注册取同来源另一段录音里的人，答案为空"}
    for name in sorted(by_split, reverse=True):
        records = []
        for r in sorted(by_split[name], key=lambda r: r["index"]):
            mix, enroll = r["entries"]

            def ref(e, split_name=name):
                return {"dataset_id": DATASET_ID, "version": VERSION, "split": split_name, "cut_id": e["cut_id"],
                        "duration": e["duration"]}

            records.append(AudioRecord.from_dict({
                "schema_version": "audio-record/1.0", "id": f"{name}:{r['index']:04d}", "task": "ts_asr",
                "audio_slots": [{"name": "enrollment", "purpose": "enrollment", "ref": ref(enroll)},
                                {"name": "mixture", "purpose": "mixture", "ref": ref(mix)}],
                "target": r["target"], "language": "zh", "labels": r["labels"], "metadata": r["metadata"],
            }).to_dict())
        path = rel("records", f"{name}.jsonl.gz")
        synth.write_jsonl_gz(data_root / path, records)
        artifacts.append({"name": f"{name}-records", "kind": "audio-records", "root_alias": DATASET_ID,
                          "relative_path": path, "sha256": synth.sha256_file(data_root / path),
                          "metadata": {"record_count": len(records)}})
        seconds = sum(r["audio_slots"][1]["ref"]["duration"] for r in records)
        corpora = Counter(r["labels"]["corpus"] for r in records)
        split_decl[name] = {
            "artifacts": {"records": [f"{name}-records"], "audio_index": ["audio-index"]}, "task": "ts_asr",
            "statistics": {"records": len(records), "duration_hours": round(seconds / 3600, 4),
                           "duration_basis": "Mixture duration",
                           "recordings": len({(r["labels"]["corpus"], r["labels"]["recording"]) for r in records}),
                           "by_corpus": dict(sorted(corpora.items()))},
            "provenance": {"description": f"机主模式串人探针，{texts[name]}；来源见 labels.corpus"}}
    synth.write_jsonl_gz(data_root / rel("audio-index.jsonl.gz"), sorted(index_rows.values(), key=lambda e: e["cut_id"]))
    artifacts.insert(0, {"name": "audio-index", "kind": "audio-index", "root_alias": DATASET_ID,
                         "relative_path": rel("audio-index.jsonl.gz"),
                         "sha256": synth.sha256_file(data_root / rel("audio-index.jsonl.gz")),
                         "metadata": {"record_count": len(index_rows)}})
    sources = [ref for name in args.sources for ref in source_refs(name)]
    declaration = {
        "schema_version": "dataset-catalog/2.0", "dataset_id": DATASET_ID, "version": VERSION, "languages": ["zh"],
        "tasks": ["ts_asr"], "artifacts": artifacts, "splits": split_decl,
        "provenance": {"summary": "目标说话人评测：真实对话的机主模式串人探针", "status": "complete", "synthetic": "partial",
                       "description": DESCRIPTION, "sources": sources},
    }
    if args.no_register:
        return
    path = REPO / "catalog" / f"{DATASET_ID}.yaml"
    rows = list(yaml.safe_load(path.read_text()))
    validate_catalog([*load_catalog(REPO / "catalog"), DatasetSpec.from_dict(declaration)])
    path.write_text(yaml.safe_dump([*rows, declaration], allow_unicode=True, sort_keys=False, width=512), encoding="utf-8")
    print("registered", VERSION, len(results), "records", flush=True)


def source_refs(name):
    if name == "ramc":
        return [f"{RAMC['dataset']}@{RAMC['version']}:dev", f"{RAMC['dataset']}@{RAMC['version']}:test"]
    if name in ("mhconv", "mdt"):
        dataset, version, _ = MHCONV if name == "mhconv" else MDT
        return [f"{dataset}@{version}:all"]
    if name in TRACKS:
        return [f"{d}@{v}:{'all' if s == 'source' else s}" for d, v, s in TRACKS[name]]
    spec, near_dir = MEETINGS[name]
    return [f"{spec['dataset']}@{spec['version']}:{spec['split']}"] + ([f"alimeeting:{near_dir.parent.name}"] if near_dir else [])


DESCRIPTION = (
    "机主模式串人探针（交付线任务 42）。客户机主模式串人目前只有一条真实录音能测（tdtech_badcase@v4-20261210:owner，65 秒，机主说 5 次短句，"
    "另一个人在机主的话之间和之后说长段；17 条是同一段录音配不同注册音），相邻存档点在 14/17、5/17、10/17 之间跳，分不开信号和波动。"
    "本版从不进任何训练的真实中文对话里切出同样结构的窗口：来源（labels.corpus）为 MagicData-RAMC dev/test 手机面对面对话"
    "（有人也出现在 RAMC train 的录音保留，labels.train_split_speaker 为真）、MagicHub 普通话面对面对话 ASR-CCSC（30 段，2017–2019，非 RAMC）、"
    "MagicHub 多设备对话 ASR-MultiDeviCCSC 的安卓手机那一路（与两人近讲音轨核对时间轴，偏差超过 30 ms 的 7 段不用）、"
    "MagicHub 重口音普通话和中英混说对话（两人各用一部手机、互无串音，混合为两轨相加）、AliMeeting Test/Eval 与 AISHELL-4 test 远场通道 0。"
    "单靠 RAMC dev/test 只有 62 段录音，凑不到 300 个窗口。窗口由完整语句组成，40–70 秒；目标的“轮次”（中间没有别人语句的连续语句）"
    "至少 3 次实际说话 ≥1 秒、每次连停顿不超过 8 秒，说话不到 1 秒的短应答（嗯、对等）允许出现、计入答案（labels.target_backchannels）；"
    "目标每两次说话之间和最后一句之后都有别人不碰目标语音（前后 0.2 秒，与 leak_segments.py 相同）的独说；别人在目标语音之外的说话占窗口 ≥40%；"
    "目标最后一句之后有一段 ≥5 秒的他人连续说话（语句间隔 ≤0.5 秒算一段）；窗口里 2–3 人说话，目标的语句都听得清、转写完整；目标在窗口里的独说语音与本人在本录音其余部分的声纹，比与窗口里其他人的更像（labels.target_profile_own / target_profile_other），不满足的换同一录音的下一个候选窗口（RAMC 与 ASR-CCSC 两人共用一部手机，个别片段说话人标错或两人声音分不开）。"
    "注册按部署规则（meeting_segments.enroll，同训练计划的 pos_first）：目标在本录音最早一句可作注册的话（≥3 秒、他人重叠 ≤20%、前 5 秒他人 <0.3 秒）"
    "连同其后的干净语句存到 10 秒（客户端取 5 秒），须过声纹核对，不过换下一句；与注册片段相距不到 1 秒的窗口不用。"
    "RAMC 的最早一句常是采集员念的“爱数智慧语音采集”开头，labels.enroll_header 标出。每段录音最多 3 个互不重叠的窗口，目标在两人之间轮换。"
    "owner-neg：从每个来源的正样本窗口里随机抽约 15%，注册换成同来源另一段录音的人（说话人编号不同，且声纹与窗口内每个人的余弦 <0.5），答案为空。"
    "每条记录有 metadata.window_utts（speaker/start/duration/text）、metadata.target_speaker、labels.kind，"
    "以及目标句数 target_utts、轮次 target_turns、他人独说语句数 other_solo_utts 与时长 other_solo_s、目标最后一句之后的他人时长 other_after_s 和最长连续段 after_stretch_s、"
    "按 leak_segments.py 分类的他人语句数 leak_before/leak_between/leak_after/leak_overlap（≥4 字，即泄漏率的分母）、"
    "target_sim/impostor_sim/sim_margin（注册前 5 秒与窗口内各人独说的 ECAPA 余弦）。统计见 source/<版本>/report.json。"
    "生成脚本 scripts/ts_real/owner_probe.py。只用于评测，不进训练；MagicHub 与 MagicData 数据为 CC BY-NC-ND 4.0，仅内部评测使用。"
)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Build and register the target-speaker ASR benchmark (ts_asr_benchmark).

Scenes are synthesized from the test splits of registered single-speaker corpora
(speakers unseen in training) following ``recipe.yaml``. Every sample is an
``audio-record/1.0`` ``ts_asr`` record with an ``enrollment`` and a ``mixture``
slot; the reference is the concatenated text of the target utterances, or empty
when the target is absent. Each recipe version is a new immutable dataset version.

    python scripts/ts_benchmark/build.py --roots /workspace/data/registry/roots.json \
        --embeddings <speaker-embeddings.npz> --workers 16

``speaker_embeddings.py`` writes the embedding file used to pick hard negatives.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import itertools
import json
import math
import random
import re
import shutil
import sys
import tarfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mixer
import qc_gate

from audio_data_contract import AudioRecord, load_catalog, resolve_split
from audio_data_contract.catalog import validate_catalog
from audio_data_contract.types import DatasetSpec

REPO = Path(__file__).resolve().parents[2]
SR = mixer.SAMPLE_RATE
GENERATOR_VERSION = "1"
ATTEMPTS = 40
G = {}  # worker-global state, set before the pool forks


# --- recipe ----------------------------------------------------------------


def expand_splits(recipe):
    """Flat list of {name, group, n, params} from the recipe's split entries."""
    out = []
    for entry in recipe["splits"]:
        entry = dict(entry)
        group = entry.pop("group")
        n = entry.pop("n", recipe.get("default_n", 100))
        if "expand" in entry:
            spec, base = entry["expand"], entry["base"]
            names = list(spec["over"])
            for values in itertools.product(*(spec["over"][k] for k in names)):
                bound = dict(zip(names, values))
                if "cond_params" in spec:  # the condition sets arbitrary parameters, not only the enrollment
                    params = {**base[bound["kind"]], **spec["cond_params"][bound["cond"]],
                              "pair": spec.get("pair", f"{group}-{{kind}}").format(**bound)}
                else:
                    params = {**base[bound["kind"]], "enroll": bound["cond"], "pair": f"{group}-{bound['kind']}"}
                out.append({"name": spec["template"].format(**bound), "group": group, "n": n,
                            "params": params})
        else:
            name = entry.pop("name")
            out.append({"name": name, "group": group, "n": entry.pop("n", n), "params": entry})
    if len({s["name"] for s in out}) != len(out):
        raise ValueError("duplicate split names in the recipe")
    for split in out:  # parameters every split shares unless it sets its own
        for key, value in (recipe.get("split_defaults") or {}).items():
            split["params"].setdefault(key, value)
    if recipe.get("noise_floor"):
        for split in out:
            split["params"].setdefault("noise_floor", recipe["noise_floor"])
    if recipe.get("enroll_store_seconds"):
        for split in out:
            split["params"].setdefault("enroll_store_seconds", recipe["enroll_store_seconds"])
            if recipe.get("enroll_trim_silence"):
                split["params"].setdefault("enroll_trim_silence", True)
    if recipe.get("language"):  # recipes without it are Chinese (the handover openings compare characters)
        for split in out:
            split["params"].setdefault("language", recipe["language"])
    return out


# --- audio -------------------------------------------------------------------


def read_audio(path):
    w, sr = sf.read(path, dtype="float32", always_2d=False)
    if w.ndim > 1:
        w = w.mean(axis=1)
    if sr != SR:
        from scipy.signal import resample_poly

        g = math.gcd(sr, SR)
        w = resample_poly(w, SR // g, sr // g).astype(np.float32)
    return w


def write_wav(path, w):
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(path, np.clip(w, -1.0, 1.0), SR, subtype="PCM_16")


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


# --- pools -------------------------------------------------------------------


def _rows(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def load_speaker_records(source, catalog, roots):
    """{speaker: [Utt]} of a speaker-record split without transcripts, kept to ``source['genres']``.

    Only usable as interferers (an interferer's words are never scored). The genre is the first part of a
    CN-Celeb file name (``drama-01-003.flac``).
    """
    index = {row["cut_id"]: row for path in resolve_split(
        catalog, source["dataset"], source["version"], source["split"], "audio_index", roots) for row in _rows(path)}
    by_speaker = defaultdict(list)
    for path in resolve_split(catalog, source["dataset"], source["version"], source["split"], "records", roots):
        for row in _rows(path):
            genre = re.search(r"([a-z_]+)-\d+-\d+\.\w+$", row["metadata"]["archive_member"])
            if not genre or genre.group(1) not in source["genres"]:
                continue
            entry = index[row["audio_slots"][0]["ref"]["cut_id"]]
            speaker = f"{source['dataset']}:{row['labels']['source_speaker_id']}"
            by_speaker[speaker].append(mixer.Utt(
                id=f"{source['dataset']}:{row['id']}", speaker=speaker, text="", duration=float(entry["duration"]),
                path=str(Path(roots[entry["root_alias"]]) / entry["relative_path"]), corpus=source["dataset"]))
    return dict(by_speaker)


def normalize_text(text, language):
    """Chinese text loses its spaces; other languages lose annotation tags (``<FIL/>``) and keep single spaces."""
    if language == "zh":
        return re.sub(r"\s+", "", text)
    text = " ".join(re.sub(r"<[^>]*>", " ", text).split())
    return re.sub(r" ([.,!?;:])", r"\1", text)


def manifest_rows(source, roots):
    """Supervision-like rows of an exported utterance list (``export_tts_pool.py``), audio paths made absolute."""
    path = Path(roots[source["manifest"]["alias"]]) / source["manifest"]["path"]
    for row in _rows(path):
        yield {**row, "recording_id": row["id"], "audio": str(path.parent / row["path"])}


def load_source(source, catalog, roots, rng, language="zh"):
    """{speaker: [Utt]} of one registered single-speaker split, or of an exported utterance list."""
    if "genres" in source:
        return load_speaker_records(source, catalog, roots)
    if "manifest" in source:
        rows = list(manifest_rows(source, roots))
        audio = {row["id"]: row["audio"] for row in rows}
    else:
        paths = {role: resolve_split(catalog, source["dataset"], source["version"], source["split"], role, roots)
                 for role in ("recordings", "supervisions")}
        audio = {r["id"]: r["sources"][0]["source"] for path in paths["recordings"] for r in _rows(path)}
        rows = (row for path in paths["supervisions"] for row in _rows(path))
    by_speaker = defaultdict(list)
    for row in rows:
        raw = row.get("text") or ""
        if source.get("skip_text") and re.search(source["skip_text"], raw):  # e.g. a tag for someone else's voice
            continue
        text = normalize_text(raw, language)
        if language != "zh" and not re.search(r"[^\W_]", text):  # only tags and punctuation were left
            continue
        if not text or row.get("start", 0) != 0 or row["recording_id"] not in audio:
            continue
        speaker = f"{source['dataset']}:{row['speaker']}"
        by_speaker[speaker].append(mixer.Utt(
            id=f"{source['dataset']}:{row['id']}", speaker=speaker, text=text,
            duration=float(row["duration"]), path=audio[row["recording_id"]],
            corpus=source["dataset"], gender=row.get("gender")))
    keep = sorted(by_speaker)
    if source.get("max_speakers"):
        keep = sorted(rng.sample(keep, min(source["max_speakers"], len(keep))))
    return {s: by_speaker[s] for s in keep}


def build_pools(recipe, catalog, roots):
    rng = random.Random(f"{recipe['seed']}:pools")
    lo, hi = recipe["utterance_seconds"]
    short_lo, short_hi = recipe["short_utterance_seconds"]
    pools, raw = {}, {}
    for name, spec in recipe["pools"].items():
        if "union" in spec:
            continue
        speakers = {}
        for source in spec["sources"]:
            speakers.update(load_source(source, catalog, roots, rng, recipe.get("language", "zh")))
        raw[name] = speakers
    for name, spec in recipe["pools"].items():
        if "union" in spec:
            raw[name] = {s: u for member in spec["union"] for s, u in raw[member].items()}
    for name, speakers in raw.items():
        normal, short = {}, {}
        for speaker, utts in speakers.items():
            fits = [u for u in utts if lo <= u.duration <= hi]
            if len(fits) >= recipe["min_utterances_per_speaker"] and any(
                    u.duration >= mixer.ENROLL_SECONDS + 0.5 for u in fits):
                normal[speaker] = fits
                quick = [u for u in utts if short_lo <= u.duration <= short_hi]
                if len(quick) >= 2:
                    short[speaker] = quick
        session = (recipe["pools"][name] or {}).get("session")
        if session:
            normal, short = _by_session(normal, session, recipe["min_utterances_per_speaker"]), {}
        pools[name] = {"speakers": normal, "short": short}
    return pools


def _by_session(speakers, pattern, min_utterances):
    """Speakers split by recording session as ``speaker#session`` (``pattern``: regex whose first group is the
    session in an utterance id, e.g. a LibriSpeech chapter). Kept: sessions with ``min_utterances`` and three
    enrollment-long ones, of speakers with two such sessions, so a target sentence from one session can be enrolled
    from the same session or from another."""
    out = {}
    for speaker, utts in speakers.items():
        sessions = defaultdict(list)
        for utt in utts:
            sessions[re.search(pattern, utt.id).group(1)].append(utt)
        usable = {k: v for k, v in sessions.items() if len(v) >= min_utterances
                  and sum(u.duration >= mixer.ENROLL_SECONDS + 0.5 for u in v) >= 3}
        if len(usable) >= 2:
            out.update({f"{speaker}#{k}": v for k, v in sorted(usable.items())})
    return out


def noise_files(spec, catalog, roots):
    """Noise clips of a catalog recordings split, a directory glob, or a label-filtered FSD50K split."""
    if "glob" in spec:
        return sorted(str(p) for p in Path(roots[spec["alias"]]).glob(spec["glob"]))
    if "fsd" in spec:
        return fsd_files(spec, roots)
    (path,) = resolve_split(catalog, spec["dataset"], spec["version"], spec["split"], "recordings", roots)
    return [r["sources"][0]["source"] for r in _rows(path) if r.get("duration", 0) >= 3.0]


def fsd_files(spec, roots):
    """FSD50K clips whose labels include one of ``include`` and none of ``exclude``, long enough."""
    import csv

    fsd = spec["fsd"]
    base = Path(roots[spec["alias"]]) / "fsd50k" / "extracted"
    with (base / "FSD50K.ground_truth" / f"{fsd['split']}.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    keep = []
    for row in rows:
        labels = set(row["labels"].split(","))
        if labels & set(fsd["include"]) and not labels & set(fsd.get("exclude", [])):
            keep.append(base / f"FSD50K.{fsd['split']}_audio" / f"{row['fname']}.wav")
    keep.sort(key=lambda p: hashlib.sha256(p.name.encode()).hexdigest())
    out = []
    for path in keep:
        if sf.info(path).duration >= fsd["min_seconds"]:
            out.append(str(path))
        if len(out) >= fsd["count"]:
            break
    return out


def enrollment_files(recipe, roots):
    """Recorded registrations (business feedback) usable as the enrollment of an absent target."""
    out = {}
    for name, spec in (recipe.get("enrollment_files") or {}).items():
        path = Path(roots[spec["alias"]]) / spec["path"]
        if not path.is_file():
            raise FileNotFoundError(f"enrollment file {name}: {path}")
        out[name] = str(path)
    return out


def prepared_noise(directory):
    """Pools of the clips ``prepare_noise.py`` wrote: all clips and the steady ones, plus RIR pools."""
    manifest = json.loads((directory / "manifest.json").read_text())
    noise, rirs = defaultdict(list), defaultdict(list)
    for entry in manifest:
        path = str(directory / entry["path"])
        if entry["path"].startswith("rir/"):
            rirs[entry["pool"]].append(path)
        else:
            noise[entry["pool"]].append(path)
            if entry["stationary"]:
                noise[entry["pool"] + "_stationary"].append(path)
    return {k: sorted(v) for k, v in noise.items()}, {k: sorted(v) for k, v in rirs.items()}


def prepare_rirs(recipe, directory):
    """Stream a deterministic sample of room impulse responses out of the DNS5 archive."""
    directory.mkdir(parents=True, exist_ok=True)
    wanted = recipe["rir"]["count"]
    seen = []
    with tarfile.open(recipe["rir"]["archive"], "r|bz2") as archive:
        for member in archive:
            if not member.isfile() or not member.name.endswith(".wav"):
                continue
            key = int(hashlib.sha256(member.name.encode()).hexdigest(), 16)
            seen.append((key, member.name, archive.extractfile(member).read()))
    seen.sort()
    paths = []
    for _, name, data in seen[:wanted]:
        w, sr = sf.read(io.BytesIO(data), dtype="float32")
        if w.ndim > 1:
            w = w[:, 0]
        if sr != SR:
            from scipy.signal import resample_poly

            g = math.gcd(sr, SR)
            w = resample_poly(w, SR // g, sr // g).astype(np.float32)
        target = directory / (hashlib.sha256(name.encode()).hexdigest()[:16] + ".wav")
        sf.write(target, w, SR, subtype="FLOAT")
        paths.append(str(target))
    return sorted(paths)


# --- sample construction ------------------------------------------------------


def _label_text(items, language="zh"):
    # Japanese sentences run on without a space, like Chinese; Thai separates sentences with one
    return ("" if language in ("zh", "ja") else " ").join(u.text for u, _ in sorted(items, key=lambda x: x[1]))


def _utt_json(utt, start):
    return {"id": utt.id, "start": round(start, 3), "duration": round(utt.duration, 3), "text": utt.text}


SILENCE_MIN_OTHERS_S = 0.5  # a gap in the target's speech counts as target silence when others talk this long in it


def _union_seconds(spans):
    total, end = 0.0, float("-inf")
    for a, b in sorted(spans):
        if b > end:
            total += b - max(a, end)
            end = b
    return total


def target_timeline(plan, load):
    """Labels ``target_segments`` (speech of each target sentence, in mixture seconds, with its text; the texts
    joined as in ``_label_text`` give the record's target) and ``target_silence`` (the stretches before, between
    and after those segments in which someone else talks), for scoring words output while the target is silent."""
    target = next((t for t in plan["tracks"] if t.role == "target"), None)
    if target is None:
        return {}

    def spans(items):
        out = []
        for utt, start in items:
            a, b = mixer.speech_bounds(load(utt))
            out.append((start + a, start + b, utt.text))
        return sorted(out, key=lambda x: x[0])

    segments = spans(target.items)
    others = [(a, b) for t in plan["tracks"] if t.role == "interferer" for a, b, _ in spans(t.items)]
    edges = [0.0] + [x for a, b, _ in segments for x in (a, b)] + [plan["total"]]
    silence = []
    for lo, hi in zip(edges[0::2], edges[1::2]):
        talk = [(max(a, lo), min(b, hi)) for a, b in others if min(b, hi) > max(a, lo)]
        if talk and _union_seconds(talk) >= SILENCE_MIN_OTHERS_S:
            silence.append({"start": round(min(a for a, _ in talk), 2), "end": round(max(b for _, b in talk), 2)})
    return {"target_segments": [{"start": round(a, 2), "end": round(b, 2), "text": text} for a, b, text in segments],
            "target_silence": silence}


def describe(plan, split, index):
    params = plan["params"]
    target = next((t for t in plan["tracks"] if t.role == "target"), None)
    interferers = [t for t in plan["tracks"] if t.role == "interferer"]
    kind = plan["kind"]
    labels = {
        "scenario": split["name"], "group": split["group"], "kind": kind,
        "target_present": kind == "pos", "enroll_condition": params.get("enroll", "clean"),
        "duration_s": plan["total"], "n_interferers": len(interferers),
    }
    for key in ("schedule", "interferer_schedule", "hard", "pair", "handover", "enroll_pool", "enroll_session"):
        if key in params:
            labels[key] = params[key]
    if "handover" in plan:
        labels["handover_pause_s"] = plan["handover"]["pause_s"]
    if "enroll_level_db" in plan:  # recipe key enroll_level: source
        labels["enroll_minus_target_db"] = plan["enroll_level_db"]
    if plan.get("noise"):
        labels["noise"] = plan["noise"]["kind"]
        if "snr_db" in plan["noise"]:
            labels["snr_db"] = plan["noise"]["snr_db"]
    if params.get("rir"):
        labels["reverb"] = True
    if "rir_roles" in plan:
        labels["rir_target"] = plan["rir_roles"]["target"]
        labels["rir_interferer"] = plan["rir_roles"]["interferer"]
        labels["rir_shared"] = plan["rir_roles"]["share"]
    if params.get("enroll_rir_pool"):
        labels["enroll_rir_pool"] = params["enroll_rir_pool"]
    if "target_overlap_ratio" in plan:
        labels["target_overlap_ratio"] = plan["target_overlap_ratio"]
    if plan.get("floor"):
        floor = plan["floor"]["mix"]
        labels["noise_floor_dbfs"] = floor["dbfs"]
        labels["noise_floor_kind"] = floor.get("pool", floor["kind"])
        if "file" in floor:
            labels["noise_floor_clip"] = Path(floor["file"]).stem
    if "rir_pool" in plan:
        labels["rir_pool"] = plan["rir_pool"]
    if "mix_gain_db" in plan:
        labels["mix_gain_db"] = plan["mix_gain_db"]
    if params.get("mix_effect"):
        labels["mix_effect"] = params["mix_effect"]
    if "enroll_file" in plan:
        labels["enroll_file"] = plan["enroll_file"]["id"]
    if "target_gap" in plan:
        labels["target_gap_s"] = plan["target_gap"]
    if "interferer_gap" in plan:
        labels["interferer_gap_s"] = plan["interferer_gap"]
    if interferers:
        labels["interferer_gain_db"] = round(float(np.mean([t.gain_db for t in interferers])), 2)
    if "hard_cosine" in plan:
        labels["hard_cosine"] = plan["hard_cosine"]
    if params.get("max_talkers"):
        labels["max_talkers"] = params["max_talkers"]
    if "room" in plan:  # all talkers in one simulated room; the target's distance and measured RT60
        room = plan["room"]
        labels.update(scene=room["scene"], room_size_m=room["size"], rt60_s=room.get("rt60_measured"))
        if target:
            labels["target_distance_m"] = room["distances"][0]
    metadata = {
        "generator": GENERATOR_VERSION, "seed": G["recipe"]["seed"], "split": split["name"], "index": index,
        "enrollment_utt": _utt_json(plan["enroll_utt"], 0.0),
        "target_speaker": plan.get("target_speaker") or plan.get("enroll_speaker"),
        "target_utts": [_utt_json(u, s) for u, s in sorted(target.items, key=lambda x: x[1])] if target else [],
        "interferers": [{"speaker": t.speaker, "gain_db": round(t.gain_db, 2),
                         "utts": [_utt_json(u, s) for u, s in t.items]} for t in interferers],
    }
    if plan.get("hard_anchor"):
        metadata["hard_anchor"] = plan["hard_anchor"]
    if "room" in plan:  # positions in metres, in track order: target first (when present), then interferers
        metadata["room"] = plan["room"]
    if "enroll_extra" in plan:
        metadata["enrollment_extra_utts"] = [{**_utt_json(u, 0.0), "gap_before_s": g} for u, g in plan["enroll_extra"]]
    if "enroll_other" in plan:
        metadata["enrollment_other_utts"] = [_utt_json(plan["enroll_other"], 0.0)] + [
            {**_utt_json(u, 0.0), "gap_before_s": g} for u, g in plan.get("enroll_other_extra", [])]
    return labels, metadata


def _uses_excluded(plan, exclude):
    """Whether the target's sentences or the enrollment use an excluded utterance or speaker, or an interferer is
    listed as possibly the enrolled person under another label (``--exclude``)."""
    ids = {u.id for t in plan["tracks"] if t.role == "target" for u, _ in t.items}
    ids |= {u.id for u, _ in plan.get("enroll_extra", [])}
    if plan.get("enroll_utt"):
        ids.add(plan["enroll_utt"].id)
    speakers = {mixer._person(s) for s in (plan.get("target_speaker"), plan.get("enroll_speaker")) if s}
    others = {mixer._person(t.speaker) for t in plan["tracks"] if t.role == "interferer"}
    twins = any(frozenset((a, b)) in exclude.get("same_person", ()) for a in speakers for b in others)
    return bool(ids & exclude["utterances"]) or bool(speakers & exclude["speakers"]) or twins


def plan_split(recipe, split, pools, similarity, used=None, exclude=None, start=None):
    """Plans of one split. ``used`` (recipe key ``unique_target_utterances``): target utterance ids taken by
    earlier samples of the build; a draw that repeats one is redrawn, so no target sentence is in two samples.
    ``exclude`` ({"utterances", "speakers", "same_person"}): a draw whose target or enrollment uses one is redrawn;
    every other sample keeps its first draw, so only the affected samples change. ``start``: {index: first
    attempt}, to keep the splits of a pair on one scene (``align_pairs``). Each plan records its ``attempt`` and
    whether the exclusion turned a draw down (``excluded``)."""
    plans = []
    for index in range(split["n"]):
        excluded = False
        for attempt in range((start or {}).get(index, 0), ATTEMPTS + (start or {}).get(index, 0)):
            # Splits that share a pair key draw the same scene, so their differences are paired.
            rng = random.Random(f"{recipe['seed']}:{split['params'].get('pair', split['name'])}:{index}:{attempt}")
            try:
                plan = mixer.plan_scene(rng, split["params"], pools, similarity)
            except mixer.PlanError:
                continue
            if exclude and _uses_excluded(plan, exclude):
                excluded = True
                continue
            target = {u.id for t in plan["tracks"] if t.role == "target" for u, _ in t.items}
            if used is not None and target & used:
                continue
            if used is not None:
                used |= target
            plan["attempt"], plan["excluded"] = attempt, excluded
            plans.append(plan)
            break
        else:
            raise RuntimeError(f"could not plan {split['name']}[{index}]")
    return plans


def align_pairs(recipe, splits, plans, pools, similarity, exclude):
    """After an exclusion, the splits of a pair must still share each scene: where one of them redrew sample i,
    all of them take the latest attempt any of them needed (each still passing its own exclusion check)."""
    groups = defaultdict(list)
    for split in splits:
        groups[split["params"].get("pair", split["name"])].append(split)
    for members in groups.values():
        if len(members) < 2:
            continue
        while True:
            changed = False
            for index in range(min(s["n"] for s in members)):
                attempts = [plans[s["name"]][index]["attempt"] for s in members]
                if len(set(attempts)) == 1 or not any(plans[s["name"]][index]["excluded"] for s in members):
                    continue
                top = max(attempts)
                for s in members:
                    if plans[s["name"]][index]["attempt"] != top:
                        one = {**s, "n": index + 1}
                        plans[s["name"]][index] = plan_split(recipe, one, pools, similarity, None, exclude,
                                                             {i: (top if i == index else 0) for i in range(index + 1)})[index]
                        plans[s["name"]][index]["excluded"] = True
                        changed = True
            if not changed:
                break
    return plans


def _cached(loader, size=64):
    cache = {}

    def get(key):
        if key not in cache:
            if len(cache) >= size:
                cache.pop(next(iter(cache)))
            cache[key] = loader(key)
        return cache[key]

    return get


def render_job(job):
    split, index, plan, out = job
    name = split["name"]
    load = _cached(lambda utt: read_audio(utt.path))
    load_rir = _cached(lambda path: sf.read(path, dtype="float32")[0])

    def noise_loader(kind, path):
        if kind == "quiet":
            return np.random.default_rng(0).standard_normal(SR * 30).astype(np.float32)
        return _cached_noise(path)

    references = {} if G["recipe"].get("references") else None
    mix = mixer.render_mixture(plan, load, load_rir, noise_loader, references)
    enroll = mixer.render_enrollment(plan, load, load_rir, noise_loader)
    base = f"{name}-{index:04d}"
    entries = []
    # references (recipe key ``references``): the target alone for intrusive TSE metrics, only when it is present
    for suffix, w in (("mix", mix), ("enroll", enroll), *sorted((references or {}).items())):
        relative = f"audio/{name}/{base}-{suffix}.wav"
        path = out / relative
        write_wav(path, w)
        entries.append({"cut_id": f"{base}-{suffix}", "relative_path": relative,
                        "num_frames": len(w), "duration": round(len(w) / SR, 4),
                        "sha256": sha256_file(path)})
    labels, metadata = describe(plan, split, index)
    labels.update(target_timeline(plan, load))
    if plan.get("enroll_store_seconds"):  # what the stored enrollment holds; a client sends its first L seconds
        labels["enroll_seconds"] = entries[1]["duration"]
    target = next((t for t in plan["tracks"] if t.role == "target"), None)
    text = _label_text(target.items, G["recipe"].get("language", "zh")) if target else ""
    return {"split": name, "index": index, "target": text, "labels": labels,
            "metadata": metadata, "entries": entries}


_NOISE = {}


def _cached_noise(path):
    if path not in _NOISE:
        if len(_NOISE) >= 16:
            _NOISE.pop(next(iter(_NOISE)))
        _NOISE[path] = read_audio(path)
    return _NOISE[path]


# --- registration --------------------------------------------------------------


def write_jsonl_gz(path, rows, *, mtime=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.GzipFile(path, "wb", mtime=mtime) as stream:
        for row in rows:
            stream.write((json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n").encode())


def register(recipe, splits, results, data_root, alias):
    version, dataset_id = recipe["version"], recipe["dataset_id"]
    language = recipe.get("language", "zh")
    by_split = defaultdict(list)
    for r in results:
        by_split[r["split"]].append(r)
    index_rows, records_by_split = [], {}
    mtime = 0 if recipe.get("compact_ko") else None
    for split in splits:
        rows = sorted(by_split[split["name"]], key=lambda r: r["index"])
        records = []
        for r in rows:
            mix, enroll, *refs = r["entries"]
            for entry in r["entries"]:
                index_rows.append({**entry, "root_alias": alias, "sample_rate": SR, "channels": 1,
                                   "relative_path": f"source/{version}/{entry['relative_path']}"})
            def ref(e, split_name=split["name"]):
                return {"dataset_id": dataset_id, "version": version, "split": split_name,
                        "cut_id": e["cut_id"], "duration": e["duration"]}

            records.append(AudioRecord.from_dict({
                "schema_version": "audio-record/1.0", "id": f"{split['name']}:{r['index']:04d}",
                "task": recipe.get("task", "ts_asr"),
                "audio_slots": [{"name": "enrollment", "purpose": "enrollment", "ref": ref(enroll)},
                                {"name": "mixture", "purpose": "mixture", "ref": ref(mix)},
                                *({"name": e["cut_id"].rsplit("-", 1)[1], "purpose": "reference", "ref": ref(e)}
                                  for e in refs)],
                "target": r["target"], "language": language, "labels": r["labels"], "metadata": r["metadata"],
            }).to_dict())
        records_by_split[split["name"]] = records
        write_jsonl_gz(data_root / "versions" / version / "records" / f"{split['name']}.jsonl.gz", records, mtime=mtime)
    if len({e["cut_id"] for e in index_rows}) != len(index_rows):
        raise ValueError("duplicate cut ids: two samples would share one audio index entry")
    write_jsonl_gz(data_root / "versions" / version / "audio-index.jsonl.gz",
                   sorted(index_rows, key=lambda e: e["cut_id"]), mtime=mtime)

    def relative(*parts):
        return "/".join(("versions", version, *parts))

    artifacts = [{"name": "audio-index", "kind": "audio-index", "root_alias": alias,
                  "relative_path": relative("audio-index.jsonl.gz"),
                  "sha256": sha256_file(data_root / relative("audio-index.jsonl.gz")),
                  "metadata": {"record_count": len(index_rows)}}]
    split_decl = {}
    for split in splits:
        name = split["name"]
        path = relative("records", f"{name}.jsonl.gz")
        artifacts.append({"name": f"{name}-records", "kind": "audio-records", "root_alias": alias,
                          "relative_path": path, "sha256": sha256_file(data_root / path),
                          "metadata": {"record_count": len(records_by_split[name])}})
        seconds = sum(r["audio_slots"][1]["ref"]["duration"] for r in records_by_split[name])
        split_decl[name] = {"artifacts": {"records": [f"{name}-records"], "audio_index": ["audio-index"]},
                            "task": recipe.get("task", "ts_asr"),
                            "statistics": {"records": len(records_by_split[name]),
                                           "duration_hours": round(seconds / 3600, 4),
                                           "duration_basis": "Mixture duration"},
                            "provenance": {"description": f"{split['group']}: {json.dumps(split['params'], ensure_ascii=False)}"}}
    return {
        "schema_version": "dataset-catalog/2.0", "dataset_id": dataset_id, "version": version,
        "languages": [language], "tasks": [recipe.get("task", "ts_asr")], "artifacts": artifacts, "splits": split_decl,
        "provenance": {
            "status": "complete", "synthetic": "full",
            "description": recipe.get("description") or (
                "目标说话人 ASR 评测集：由 AISHELL-3、KeSpeech、MagicData、AISHELL-2、AISHELL-1 的官方 test "
                "划分合成，覆盖注册音频劣化、目标说话人进场离场与缺席、纯噪声、环境与设备。只用于评测，不进训练。"
                "场景见 scripts/ts_benchmark/recipe.yaml。"),
            "sources": [f"{s['dataset']}@{s['version']}:{s['split']}" for p in recipe["pools"].values()
                        for s in p.get("sources", [])],
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--recipe", type=Path, default=Path(__file__).with_name("recipe.yaml"))
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, default=Path("/workspace/data/registry/catalog"))
    parser.add_argument("--embeddings", type=Path)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--limit", type=int, help="samples per split (smoke runs)")
    parser.add_argument("--only", help="regex on split names")
    parser.add_argument("--noise-cache", type=Path, help="output of prepare_noise.py (real noise and RIR pools)")
    parser.add_argument("--rir-cache", type=Path, help="reuse (or fill) extracted room impulse responses")
    parser.add_argument("--no-register", action="store_true", help="write audio and records but not the catalog")
    parser.add_argument("--exclude", type=Path,
                        help='JSON {"utterances": [...], "speakers": [...], "same_person": [[a, b], ...]}: a target or '
                             "enrollment must not use them, an interferer must not be the enrolled person's twin label "
                             "(source defects found by an audit); only the samples that hit one are redrawn")
    parser.add_argument("--reference-version",
                        help="gate every split against this version of the dataset (qc_gate.py) before registering")
    args = parser.parse_args()

    recipe = yaml.safe_load(args.recipe.read_text())
    roots = json.loads(args.roots.read_text())
    alias = recipe["dataset_id"]
    data_root = Path(roots[alias])
    version = recipe["version"]
    final = data_root / "source" / version
    if (data_root / "versions" / version).exists() or final.exists():
        raise FileExistsError(f"refusing to replace registered version {version}")
    splits = expand_splits(recipe)
    if args.only:
        splits = [s for s in splits if re.search(args.only, s["name"])]
    if args.limit:
        for s in splits:
            s["n"] = min(s["n"], args.limit)

    catalog = load_catalog(args.catalog)
    pools = build_pools(recipe, catalog, roots)
    pools["__enroll_files__"] = enrollment_files(recipe, roots)
    pools["__noise__"] = {kind: noise_files(spec, catalog, roots) for kind, spec in recipe["noise"].items()}
    partial = data_root / "source" / (version + ".partial")
    if partial.exists():
        shutil.rmtree(partial)
    noise_dir = partial / "noise"
    if not (args.noise_cache and (args.noise_cache / "manifest.json").is_file()):
        parser.error("--noise-cache must hold the output of prepare_noise.py")
    shutil.copytree(args.noise_cache, noise_dir)
    extra_noise, rir_pools = prepared_noise(noise_dir)
    pools["__noise__"].update(extra_noise)
    pools["__rir_pools__"] = rir_pools
    if args.rir_cache and any(args.rir_cache.glob("*.wav")):
        shutil.copytree(args.rir_cache, partial / "rir")
        pools["__rirs__"] = sorted(str(p) for p in (partial / "rir").glob("*.wav"))
    else:
        pools["__rirs__"] = prepare_rirs(recipe, partial / "rir")
        if args.rir_cache:
            shutil.copytree(partial / "rir", args.rir_cache, dirs_exist_ok=True)
    similarity = None
    if args.embeddings:
        data = np.load(args.embeddings, allow_pickle=False)
        vectors = dict(zip(data["keys"].tolist(), data["vectors"]))
        similarity = lambda a, b: float(vectors[a] @ vectors[b])
    elif any(s["params"].get("hard") for s in splits):
        parser.error("the recipe has hard-negative splits; pass --embeddings")

    pools["__rir_pools__"]["dns5_sim"] = list(pools["__rirs__"])
    pools["__rirs__"] = sorted(p for v in pools["__rir_pools__"].values() for p in v)
    if args.embeddings:
        shutil.copy(args.embeddings, partial / "speaker-embeddings.npz")
    G.update(recipe=recipe, pools=pools)
    exclude = None
    if args.exclude:
        raw = json.loads(args.exclude.read_text())
        exclude = {"utterances": set(raw.get("utterances", [])), "speakers": set(raw.get("speakers", [])),
                   "same_person": {frozenset(pair) for pair in raw.get("same_person", [])}}
    jobs = []
    used = set() if recipe.get("unique_target_utterances") else None
    if recipe.get("compact_ko"):
        import compact_ko

        if args.only or args.limit or exclude or recipe["dataset_id"] != "ts_asr_crosslingual":
            parser.error("compact_ko requires the complete paired benchmark")
        compact_ko.isolate(recipe, roots, pools)
        planned = compact_ko.plan_pairs(recipe, splits, pools, plan_split)
    else:
        planned = {split["name"]: plan_split(recipe, split, pools, similarity, used, exclude) for split in splits}
    if exclude:
        planned = align_pairs(recipe, splits, planned, pools, similarity, exclude)
    for split in splits:
        jobs.extend((split, i, p, partial) for i, p in enumerate(planned[split["name"]]))
    print(f"{len(splits)} splits, {len(jobs)} samples", flush=True)
    with ProcessPoolExecutor(args.workers) as pool:
        results = []
        for done, result in enumerate(pool.map(render_job, jobs, chunksize=8), 1):
            results.append(result)
            if done % 500 == 0:
                print(f"rendered {done}/{len(jobs)}", flush=True)
    partial.rename(final)
    declaration = register(recipe, splits, results, data_root, alias)
    if recipe["dataset_id"] == "ts_asr_crosslingual" and not args.limit and not args.only:
        import qc_crosslingual  # exits non-zero, before the catalog is written, when a pair group fails

        report = qc_crosslingual.check(recipe, data_root, roots, data_root / "versions" / version / "qc.json")
        if recipe.get("compact_ko"):
            compact_ko.verify(report, results)
    if args.reference_version and not qc_gate.report(qc_gate.check(
            data_root, version, args.reference_version, {s["name"]: s["n"] for s in splits})):
        sys.exit(f"quality gate failed against {args.reference_version}; {version} is not registered")
    if args.no_register:
        return
    path = REPO / "catalog" / f"{recipe['dataset_id']}.yaml"
    if recipe.get("compact_ko"):
        path = REPO / "catalog" / "ko_crosslingual_20261228.yaml"
        provenance = declaration["provenance"]
        provenance.update(audio_construction=["concatenated", "simulated_mix"], text_source="unknown",
                          speaker_source="construction", listening={"status": "none"}, allowed_uses=["model_selection"])
        provenance["sources"] = list(dict.fromkeys(provenance["sources"]))
    rows = list(yaml.safe_load(path.read_text())) if path.exists() else []
    if any(r["version"] == version for r in rows):
        raise FileExistsError(f"version already registered: {version}")
    validate_catalog([*load_catalog(REPO / "catalog"), DatasetSpec.from_dict(declaration)])
    path.write_text(yaml.safe_dump([*rows, declaration], allow_unicode=True, sort_keys=False, width=512),
                    encoding="utf-8")
    print(json.dumps(Counter(s["group"] for s in splits)), "registered", version)


if __name__ == "__main__":
    main()

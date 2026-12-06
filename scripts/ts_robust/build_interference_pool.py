#!/usr/bin/env python3
"""Build the v2 pool of single-speaker utterances used as online TS-ASR interferers.

v1 held 181 h from four sources and had no cap per speaker. v2 adds speaker-labelled
corpora (KeSpeech, Common Voice), caps the number of utterances per speaker or per
source video, and takes WenetSpeech / GigaSpeech segments straight from their long
recordings by offset (no copies of the audio are written).

Output is a registrable dataset version (audio-data-contract records + audio_index):
  records_{zh,en}.jsonl.gz      one AudioRecord per clip; the primary slot names the source
                                file and, for segments, start and duration. metadata holds
                                the quality columns loudness_dbfs, clip_ratio, voiced_ratio
                                (absent for Emilia2, which is not measured) and, for real
                                speaker labels, a dataset-prefixed speaker.
  audio_index_{zh,en}.jsonl.gz  one row per source file: where it is and how long.
  report.json                   counts, hours, groups and what the quality gates dropped.

Not used on purpose: LibriSpeech and AISHELL-2. The LibriMix targets are LibriSpeech
speakers and the AISHELLMix targets are all AISHELL-2 speakers, so those corpora would
put a target's own voice into the interference.

    python build_interference_pool_v2.py --output-dir DIR [--scale 0.01] [--workers 12]

Spanish (``--languages es --version es-v1-20261110``) is its own version with one split, ``es``: YODAS es
(YouTube sentences, one file each, grouped by video) and MLS es (audiobooks, real speaker labels). Common Voice es
is left out for the same reason as LibriSpeech: it holds every Spanish TS-ASR target (ts_scene_pool es-*).

Portuguese (``--languages pt --version pt-v1-20261117``), split ``pt``: YODAS-Granary pt000 (clean pass), MLS pt and
the Common Voice pt train speakers that are not Portuguese TS targets, built like es-v2-20261110.

Portuguese v2 (``--languages pt --version pt-v2-20261129 --voice-check DIR``, DIR from ar_voice_identities.py --language
pt) is the Arabic layout: YODAS-Granary pt000 and MLS pt as in pt-v1, the non-target half of the Emilia2 pt labels and every
Common Voice pt speaker that is not a target nor dropped as like an eval speaker; every clip is voice-checked against the
Portuguese TS targets (Emilia2 pt and Common Voice pt) and the Common Voice / MLS pt dev / test speakers.

Arabic (``--languages ar --version ar-v1-20261129 --voice-check DIR``), split ``ar``: MGB-2 (broadcast segments,
grouped by programme), MASC and YODAS ar (YouTube, grouped by video), the non-target half of the Emilia2 labels and every
Common Voice ar speaker that is not a target (ar_voice_identities.py in DIR). MGB-2, MASC and YODAS have no speaker labels
to trust and are never targets. Every clip is checked against the Arabic TS targets (Emilia2 and Common Voice):
a clip whose ERes2NetV2 embedding has cosine >= VOICE_MAX with a target's mean embedding is dropped (``target_voice``
in the report), since a YouTube video or a broadcast can hold an Emilia2 speaker, and so is one with cosine >= EVAL_MAX
with a Common Voice ar dev / test speaker's (``eval_voice``; ar_voice_identities.EVAL_SAME).

ru / ja / ko / id / th (``--languages <lang> --version <lang>-v1-20261203 --voice-check DIR``, DIR from
ar_voice_identities.py --language <lang>), the Arabic layout on the <lang>-train-v1-20261203 versions, about the Arabic size
where the sources allow (ML_SOURCES): the non-target half of the main corpus's labels (Emilia2; id: GigaSpeech 2 id videos),
the Common Voice <lang> speakers that are not targets (ko / id: all 4, none is a target), and the sources that are never
targets: ru RuLibriSpeech (grouped by book chapter) and FLEURS ru (no speaker label: one group a sentence file), ja
Emilia / Emilia-YODAS (their speaker labels) and YODAS ja (by video), ko Emilia-YODAS / Emilia, id FLEURS id, th
GigaSpeech 2 th (by video). Every clip is voice-checked as for ar.

``--version es-v2-20261110`` adds the Common Voice es train speakers without an accent answer. The Spanish TS-ASR
targets are the accent-labelled speakers (the es scene pools; ts_scene_pool@es-1spk-v2-20261110), so these share no
speaker with a target, and without them a Common Voice voice was only ever the target: v70 (es-v1) tripled the false
alarms of ts-asr-benchmark-es, whose other speakers are Common Voice es dev speakers (enroll-*-neg 0.04-0.13 -> 0.21-0.39).
"""

import argparse
import gzip
import json
import os
import random
import re
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import build_ts_scene_pool
import numpy as np
from build_ts_scene_pool import (
    AR_TRAIN,
    ML_TRAIN,
    _plain,
    _row_id,
    accent_group,
    ar_identities,
    pt_target_speakers,
    pt_test_sentences,
)

from audio_data_contract import load_catalog, resolve_split
from audio_data_contract.roots import load_roots

CATALOG = os.environ.get("ADC_CATALOG", "/workspace/data/registry/catalog")
ROOTS = "/workspace/data/registry/roots.json"
ROOT_ALIAS = "aidc_data"
HELD_OUT_MEDIA = "/workspace/data/datasets/ts_asr_real/source/v2-20261013/excluded-media-emilia2_short.txt"
DATASET_ID, VERSION = "ts_interference_pool", "v2-20261016"
TASK = "ts_asr_interference"
SEED = 20261016
SAMPLE_RATE = 16000
MIN_SECONDS, MAX_SECONDS = 1.0, 15.0
# Segments are cut from podcasts and videos: too short ones are mostly fragments.
SEGMENT_MIN_SECONDS = 2.0
# Quality gates on the decoded clip. Only voiced_ratio matters for an interferer: mixing sets the
# level from the active samples, so a clip that is mostly noise or music would be turned up into a
# wall of noise. Loudness only needs a loose floor, and a clipped voice is still a real voice, so
# clip_ratio is recorded but not gated.
MIN_LOUDNESS_DBFS = -50.0
MIN_VOICED_RATIO = 0.5
VOICED_FRAME_DBFS = -50.0
# Over-draw candidates because the gates drop some.
OVERDRAW = 1.2
# --voice-check (Arabic): a clip this close (cosine) to a target's mean embedding is taken for that target's voice.
# 2026-11-28: a target's own utterance reaches 0.7 to its label's mean 90% of the time (median 0.84); the best of the
# 22k target means for a clip of another corpus has a median of 0.60 (MGB-2) / 0.63 (MASC), so 0.6 drops half of them,
# 0.7 drops 5% / 15% and 0.8 0% / 1.3%. 0.7 is ar_voice_identities.SAME_VOICE.
VOICE_MAX = 0.7
EVAL_MAX = 0.8
SPEAKER_MODEL = "/workspace/model/modelscope/models/iic--speech_eres2netv2_sv_zh-cn_16k-common/snapshots/master"

# kind: recordings = one file per utterance, speaker from supervisions;
#       audio_index = Emilia2 short files, grouped by source video directory;
#       segments = supervisions taken from long recordings by offset.
# speaker: the group is a real speaker label (not only valid inside one recording).
# measure: decode every clip for the quality columns. Emilia2 is already filtered upstream and is
#          the slowest to decode (44.1 kHz stereo m4a), so its quality columns stay empty.
# cap = most utterances kept per group (speaker, video or recording).
SOURCES = [
    {"language": "zh", "kind": "audio_index", "dataset": "emilia2_short", "version": "short-20261014", "split": "train_zh", "count": 150000, "cap": 15, "speaker": False, "measure": False},
    {"language": "zh", "kind": "recordings", "dataset": "kespeech", "version": "legacy-20260804", "split": "train", "count": 90000, "cap": 40, "speaker": True, "measure": True},
    {"language": "zh", "kind": "segments", "dataset": "wenetspeech_youtube", "version": "l-20261014", "split": "train", "count": 40000, "cap": 10, "speaker": False, "measure": True},
    {"language": "zh", "kind": "segments", "dataset": "wenetspeech_podcast", "version": "l-20261014", "split": "train", "count": 40000, "cap": 10, "speaker": False, "measure": True},
    {"language": "en", "kind": "audio_index", "dataset": "emilia2_short", "version": "short-20261014", "split": "train_en", "count": 100000, "cap": 15, "speaker": False, "measure": False},
    {"language": "en", "kind": "recordings", "dataset": "common_voice_en", "version": "legacy-20260804", "split": "train", "count": 50000, "cap": 20, "speaker": True, "measure": True},
    {"language": "en", "kind": "segments", "dataset": "gigaspeech", "version": "legacy-20260804", "split": "train", "count": 50000, "cap": 10, "speaker": False, "measure": True},
    # videos = one file per sentence with no speaker label, grouped by the video it was cut from.
    {"language": "es", "kind": "videos", "dataset": "yodas_es", "version": "legacy", "split": "all", "count": 100000, "cap": 10, "speaker": False, "measure": True},
    {"language": "es", "kind": "recordings", "dataset": "mls_es", "version": "legacy", "split": "train", "count": 12000, "cap": 400, "speaker": True, "measure": True},
    # unlabelled_accent: only speakers none of whose utterances has an accent group; 2,735 speakers, 33,209 utterances
    # under the cap. Versions before es-v2-20261110 do not have it.
    {"language": "es", "kind": "recordings", "dataset": "common_voice_es", "version": "es-train-v1-20261108", "split": "train", "count": 30000, "cap": 20, "speaker": True, "measure": True, "unlabelled_accent": True, "since": "es-v2-20261110"},
    # Portuguese (pt-v1-20261117): YODAS-Granary pt000 clean sentences grouped by source video, MLS pt train (clean-pass)
    # and the Common Voice pt train speakers that are not TS targets (non_target: build_ts_scene_pool.pt_target_speakers).
    # Common Voice pt has 525 such speakers, so their cap is 60 and YODAS is cut to keep Common Voice near the 21% of
    # es-v2-20261110 (interferers are drawn uniformly over the pool's clips). 24% of its clips fail the gates (sparse:
    # Common Voice pt clips carry long silences; es 8%), hence the overdraw. MLS pt has 2,670 clips of 15 s or less.
    # "until": the first version without the source.
    {"language": "pt", "kind": "granary", "dataset": "yodas_granary_es_pt", "version": "pt000-clean-v1-20261114", "split": "train", "count": 30000, "cap": 10, "speaker": False, "measure": True, "until": "pt-v2-20261129"},
    {"language": "pt", "kind": "recordings", "dataset": "mls_pt", "version": "pt-train-v1-20261117", "split": "train", "count": 2000, "cap": 400, "speaker": True, "measure": True, "until": "pt-v2-20261129"},
    {"language": "pt", "kind": "recordings", "dataset": "common_voice_pt", "version": "pt-train-v1-20261117", "split": "train", "count": 7000, "cap": 60, "speaker": True, "measure": True, "non_target": True, "overdraw": 1.4, "until": "pt-v2-20261129"},
    # Portuguese v2 (pt-v2-20261129), the Arabic layout, about the pt-v1 size: YODAS-Granary and MLS pt as pt-v1, the
    # non-target Emilia2 pt labels (ar_voice_identities.py --language pt) and the non-target Common Voice pt speakers near
    # the 18% of pt-v1; every clip voice-checked (VOICE_MAX to a target, EVAL_MAX to an eval speaker), hence the overdraws (MLS pt:
    # 1,922 of 2,400 passed at the default 1.2). Common Voice pt: 6,000 (6,019 of the 8,596 that 163 speakers at 60 each
    # allow passed), about 16%.
    {"language": "pt", "kind": "granary", "dataset": "yodas_granary_es_pt", "version": "pt000-clean-v1-20261114", "split": "train", "count": 22000, "cap": 10, "speaker": False, "measure": True, "voice_check": True, "overdraw": 1.4, "since": "pt-v2-20261129"},
    {"language": "pt", "kind": "recordings", "dataset": "mls_pt", "version": "pt-train-v1-20261117", "split": "train", "count": 2000, "cap": 400, "speaker": True, "measure": True, "voice_check": True, "overdraw": 1.4, "since": "pt-v2-20261129"},
    {"language": "pt", "kind": "identities", "dataset": "emilia2", "version": "pt-train-v2-20261129", "split": "train", "count": 8000, "cap": 10, "speaker": True, "measure": True, "voice_check": True, "overdraw": 2.4, "since": "pt-v2-20261129"},
    {"language": "pt", "kind": "recordings", "dataset": "common_voice_pt", "version": "pt-train-v1-20261117", "split": "train", "count": 6000, "cap": 60, "speaker": True, "measure": True, "non_target": True, "overdraw": 1.5, "voice_check": True, "since": "pt-v2-20261129"},
    # Arabic (ar-v1-20261129), about the pt-v1 size (38,500): four sources without target speakers and the non-target
    # Common Voice ar speakers near the 18% of pt-v1 (the 36 non-target speakers with enough utterances and the 236 with
    # fewer, 17,630 clips of 1-15 s; a few speakers hold most of them, so the cap is 800 and 6,500 clips are 17%).
    # The voice check drops 8-14% of MGB-2 / MASC / YODAS clips, about half of the non-target Emilia2 ones (one person's
    # labels can fall on both sides of the voice split) and 1% of Common Voice ones, hence the overdraws. YODAS is v1.1
    # (v1 has 377 truncated wav files).
    {"language": "ar", "kind": "segments", "dataset": "mgb2", "version": AR_TRAIN, "split": "train", "count": 8000, "cap": 10, "speaker": False, "measure": True, "voice_check": True, "overdraw": 1.4},
    {"language": "ar", "kind": "masc", "dataset": "masc", "version": AR_TRAIN, "split": "train", "count": 8000, "cap": 10, "speaker": False, "measure": True, "voice_check": True, "overdraw": 1.4},
    {"language": "ar", "kind": "videos", "dataset": "yodas_ar", "version": "ar-train-v1.1-20261128", "split": "train", "count": 8000, "cap": 10, "speaker": False, "measure": True, "voice_check": True, "overdraw": 1.4},
    {"language": "ar", "kind": "identities", "dataset": "emilia2", "version": AR_TRAIN, "split": "train", "count": 8000, "cap": 10, "speaker": True, "measure": True, "voice_check": True, "overdraw": 2.4},
    {"language": "ar", "kind": "recordings", "dataset": "common_voice_ar", "version": AR_TRAIN, "split": "train", "count": 6500, "cap": 800, "speaker": True, "measure": True, "non_target": True, "overdraw": 1.5, "voice_check": True},
]
# ru / ja / ko / id / th (<lang>-v1-20261203): counts from the candidates of the extraction manifests / inputs of
# ml-train-20261203 on 2026-12-03 (see ml-ts-train-20261203/README.md); overdraws above the Arabic ones (measuring is
# CPU only): of 300 random Common Voice train clips 9% (ru), 18% (ja), 5% (ko) fail the sparse gate (voiced ratio < 0.5),
# and half the Common Voice speakers are targets (ja: about 6.7k non-target clips of 1-15 s). "group_re": the group of
# a "videos" source is the first group of this pattern on the file ID (default YODAS <video>-<n>-<start>-<end>).
GS2_VIDEO = r"^(.*)-\d+$"  # GigaSpeech 2 <archive>-<video>-<segment>


def _ml(language, dataset, kind, count, cap, overdraw, **extra):
    return {"language": language, "kind": kind, "dataset": dataset, "version": ML_TRAIN.format(language), "split": "train",
            "count": count, "cap": cap, "speaker": kind in ("recordings", "identities"), "measure": True, "voice_check": True,
            "overdraw": overdraw, **extra}


ML_SOURCES = [
    # ru: rulibrispeech_ru 12,000 -> 9,000 and emilia2 16,000 -> 19,000 (12-06): with 60 clips per book only 15,899
    # could be measured and 42% sat at a target voice (9,170 passed); the total and the Common Voice share stay
    _ml("ru", "emilia2", "identities", 19000, 10, 3.0),
    _ml("ru", "common_voice_ru", "recordings", 6500, 800, 2.5, non_target=True),
    _ml("ru", "rulibrispeech_ru", "videos", 9000, 60, 2.0, group_re=r"^train_\d+_(.*)_\d+$"),
    _ml("ru", "fleurs_ru", "videos", 1500, 1, 2.0, group_re=r"^(.*)$"),
    _ml("ja", "emilia2", "identities", 8000, 10, 2.4),
    _ml("ja", "common_voice_ja", "recordings", 4500, 800, 2.5, non_target=True),
    _ml("ja", "emilia", "recordings", 8000, 10, 2.0),
    _ml("ja", "emilia_yodas", "recordings", 8000, 10, 2.0),
    _ml("ja", "yodas_ja", "videos", 8000, 10, 2.0),
    _ml("ko", "emilia2", "identities", 14000, 10, 2.4),
    _ml("ko", "common_voice_ko", "recordings", 300, 800, 2.5, non_target=True),
    _ml("ko", "emilia_yodas", "recordings", 14000, 10, 2.0),
    _ml("ko", "emilia", "recordings", 5000, 10, 2.0),
    # id: interference and targets are both GigaSpeech 2 video voices and one speaker spans many videos; at 2.4 only
    # 22,785 of 57,600 measured passed (34,766 too close to a target voice, 12-06), so draw all ~85k candidates
    _ml("id", "gigaspeech2_id", "identities", 24000, 10, 3.5),
    _ml("id", "common_voice_id", "recordings", 2000, 800, 2.5, non_target=True),
    _ml("id", "fleurs_id", "videos", 1500, 1, 2.0, group_re=r"^(.*)$"),
    _ml("th", "emilia2", "identities", 8000, 10, 2.4),
    _ml("th", "common_voice_th", "recordings", 6500, 800, 2.5, non_target=True),
    _ml("th", "gigaspeech2_th", "videos", 12000, 10, 2.0, group_re=GS2_VIDEO),
]
SOURCES += ML_SOURCES


def lines(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as stream:
        yield from (json.loads(line) for line in stream)


def candidate(source, clip_id, file_id, path, rate, frames, duration, channels, group, start=None, span=None):
    """One usable clip: the file it lives in and, for segments, the span inside it."""
    return {"id": f"{source['dataset']}:{clip_id}", "file": f"{source['dataset']}:{file_id}",
            "path": path, "rate": rate, "frames": frames, "duration": duration, "channels": channels,
            "group": group, "start": start, "span": span}


def emilia_candidates(catalog, roots, source, held_out):
    index = resolve_split(catalog, source["dataset"], source["version"], source["split"], "audio_index", roots)
    rows, resolved_dirs = [], {}
    for path in index:
        for row in lines(path):
            if not MIN_SECONDS <= row["duration"] <= MAX_SECONDS:
                continue
            # Resolving each of millions of paths costs ~1 ms on quarkfs; the files of a
            # directory share one resolution.
            location = Path(roots[row["root_alias"]]) / row["relative_path"]
            if location.parent not in resolved_dirs:
                resolved_dirs[location.parent] = location.parent.resolve()
            if str(resolved_dirs[location.parent] / location.name) in held_out:
                continue
            rows.append(candidate(source, row["cut_id"], row["cut_id"], str(location), row["sample_rate"],
                                  row["num_frames"], row["duration"], row["channels"],
                                  f"{source['dataset']}:{location.parent.name}"))
    return rows


def test_sentences(source):
    """Sentences no clip may say: the Portuguese test sets' for the pt sources (build_ts_scene_pool.pt_test_sentences)."""
    return pt_test_sentences() if source["language"] == "pt" else frozenset()


def utterance_candidates(catalog, roots, source):
    speakers, labelled, test = {}, set(), test_sentences(source)
    for path in resolve_split(catalog, source["dataset"], source["version"], source["split"], "supervisions", roots):
        for sup in lines(path):
            speaker = sup.get("speaker")
            if speaker and speaker != "N/A" and not (test and _plain(sup.get("text")) in test):
                speakers[sup["recording_id"]] = speaker
                if source.get("unlabelled_accent") and accent_group((sup.get("custom") or {}).get("accents"), source["dataset"]):
                    labelled.add(speaker)
    if source.get("non_target"):
        if build_ts_scene_pool.identity_pools(source["language"]):  # the Common Voice targets of ar_voice_identities.py and its eval-like drops
            prefix, identities = f"{source['dataset']}:", ar_identities()
            labelled = {n[len(prefix):] for n in identities["targets"] | identities["drop"] if n.startswith(prefix)}
        else:
            labelled = pt_target_speakers()
    if labelled:
        speakers = {rec: spk for rec, spk in speakers.items() if spk not in labelled}
        print(f"  {source['dataset']}: {len(labelled)} accent-labelled (target) speakers left out", flush=True)
    rows, missing = [], 0
    for path in resolve_split(catalog, source["dataset"], source["version"], source["split"], "recordings", roots):
        for rec in lines(path):
            if not MIN_SECONDS <= rec["duration"] <= MAX_SECONDS:
                continue
            speaker = speakers.get(rec["id"])
            if speaker is None:
                missing += 1
                continue
            rows.append(candidate(source, rec["id"], rec["id"], rec["sources"][0]["source"], rec["sampling_rate"],
                                  rec["num_samples"], rec["duration"], len(rec["channel_ids"]),
                                  f"{source['dataset']}:{speaker}"))
    if missing:
        print(f"  {source['dataset']}: {missing} recordings without a speaker label were skipped", flush=True)
    return rows


def video_candidates(catalog, roots, source):
    """Sentence files cut from videos (YODAS ids ``<video>-<n>-<start>-<end>``), grouped by video (or by the source's
    ``group_re``), transcript non-empty."""
    texted = set()
    for path in resolve_split(catalog, source["dataset"], source["version"], source["split"], "supervisions", roots):
        texted.update(sup["recording_id"] for sup in lines(path) if (sup.get("text") or "").strip())
    rows = []
    for path in resolve_split(catalog, source["dataset"], source["version"], source["split"], "recordings", roots):
        for rec in lines(path):
            if rec["id"] not in texted or not MIN_SECONDS <= rec["duration"] <= MAX_SECONDS:
                continue
            group = re.sub(source["group_re"], r"\1", rec["id"]) if "group_re" in source else rec["id"].rsplit("-", 3)[0]
            rows.append(candidate(source, rec["id"], rec["id"], rec["sources"][0]["source"], rec["sampling_rate"],
                                  rec["num_samples"], rec["duration"], len(rec["channel_ids"]), f"{source['dataset']}:{group}"))
    return rows


def masc_candidates(catalog, roots, source):
    """MASC sentence files (one per supervision, clean-pass rows of the training version), grouped by YouTube video."""
    video = {}
    for path in resolve_split(catalog, source["dataset"], source["version"], source["split"], "supervisions", roots):
        for sup in lines(path):
            if (sup.get("text") or "").strip() and ((sup.get("custom") or {}).get("clean") or {}).get("pass"):
                video[sup["recording_id"]] = sup["custom"]["video_id"]
    rows = []
    for path in resolve_split(catalog, source["dataset"], source["version"], source["split"], "recordings", roots):
        for rec in lines(path):
            if rec["id"] not in video or not MIN_SECONDS <= rec["duration"] <= MAX_SECONDS:
                continue
            rows.append(candidate(source, rec["id"], rec["id"], rec["sources"][0]["source"], rec["sampling_rate"],
                                  rec["num_samples"], rec["duration"], len(rec["channel_ids"]),
                                  f"{source['dataset']}:{video[rec['id']]}"))
    return rows


def identity_candidates(catalog, roots, source):
    """The kept utterances (ar_voice_identities.py) of the non-target Emilia2 labels, grouped by label."""
    identities = ar_identities()
    label_of = {i: n for n, ids in identities["utterances"].items() if n in identities["others"] for i in ids}
    # only recordings with a supervision in the version: the Emilia recordings of the ml-train versions are the merged
    # manifests (a superset), and a row finalize dropped has no text, so verify.py cannot resolve it (ru, 12-06)
    kept = set()
    for path in resolve_split(catalog, source["dataset"], source["version"], source["split"], "supervisions", roots):
        with gzip.open(path, "rt", encoding="utf-8") as stream:
            kept.update(json.loads(line)["recording_id"] for line in stream if line.strip())
    label_of = {i: n for i, n in label_of.items() if i in kept}
    rows = []
    for path in resolve_split(catalog, source["dataset"], source["version"], source["split"], "recordings", roots):
        with gzip.open(path, "rt", encoding="utf-8") as stream:
            for line in stream:
                if _row_id(line) not in label_of:
                    continue
                rec = json.loads(line)
                if MIN_SECONDS <= rec["duration"] <= MAX_SECONDS:
                    rows.append(candidate(source, rec["id"], rec["id"], rec["sources"][0]["source"], rec["sampling_rate"],
                                          rec["num_samples"], rec["duration"], len(rec["channel_ids"]),
                                          label_of[rec["id"]]))
    return rows


class VoiceCheck:
    """Cosine of a clip's ERes2NetV2 embedding to the closest Arabic TS target (centroids.npz of ar_voice_identities.py)."""

    def __init__(self, directory, device):
        from modelscope.pipelines import pipeline

        z = np.load(Path(directory) / "centroids.npz")
        targets = ar_identities()["targets"]
        keep = np.array([n in targets for n in z["names"].tolist()])
        self.vectors = z["vectors"][keep]
        self.eval_vectors = z["eval_vectors"]
        self.model = pipeline(task="speaker-verification", model=SPEAKER_MODEL, device=device)
        print(f"  voice check against {len(self.vectors)} target voices and {len(self.eval_vectors)} eval speakers", flush=True)

    def closest(self, row):
        from lhotse import AudioSource, Recording

        recording = Recording(id="x", sources=[AudioSource("file", list(range(row["channels"])), row["path"])],
                              sampling_rate=row["rate"], num_samples=row["frames"], duration=row["duration"])
        audio = recording.load_audio() if row["span"] is None else recording.load_audio(offset=row["start"], duration=row["span"])
        clip = audio.mean(axis=0).astype(np.float32)
        if row["rate"] != SAMPLE_RATE:
            from scipy.signal import resample_poly

            clip = resample_poly(clip, SAMPLE_RATE, row["rate"]).astype(np.float32)
        vector = np.asarray(self.model([clip], output_emb=True)["embs"])[0]
        vector = vector / np.linalg.norm(vector)
        return float(np.max(self.vectors @ vector)), float(np.max(self.eval_vectors @ vector))


def granary_candidates(catalog, roots, source):
    """YODAS-Granary sentence files (one per clean-pass supervision), grouped by the source video (original_audio_id)."""
    video, test = {}, test_sentences(source)
    for path in resolve_split(catalog, source["dataset"], source["version"], source["split"], "supervisions", roots):
        for sup in lines(path):
            if (sup.get("text") or "").strip() and ((sup.get("custom") or {}).get("clean") or {}).get("pass") \
                    and _plain(sup["text"]) not in test:
                video[sup["recording_id"]] = sup["custom"]["original_audio_id"]
    rows = []
    for path in resolve_split(catalog, source["dataset"], source["version"], source["split"], "recordings", roots):
        for rec in lines(path):
            if rec["id"] not in video or not MIN_SECONDS <= rec["duration"] <= MAX_SECONDS:
                continue
            rows.append(candidate(source, rec["id"], rec["id"], rec["sources"][0]["source"], rec["sampling_rate"],
                                  rec["num_samples"], rec["duration"], len(rec["channel_ids"]),
                                  f"{source['dataset']}:{video[rec['id']]}"))
    return rows


def segment_candidates(catalog, roots, source, rng):
    """Per long recording keep a seeded sample of at most ``cap`` usable segments."""
    recordings = {}
    for path in resolve_split(catalog, source["dataset"], source["version"], source["split"], "recordings", roots):
        for rec in lines(path):
            recordings[rec["id"]] = rec
    kept, seen = defaultdict(list), defaultdict(int)
    for path in resolve_split(catalog, source["dataset"], source["version"], source["split"], "supervisions", roots):
        for sup in lines(path):
            text = sup.get("text") or ""
            # GigaSpeech marks music, noise and silence with <TAGS>.
            if not text.strip() or "<" in text:
                continue
            if not SEGMENT_MIN_SECONDS <= sup["duration"] <= MAX_SECONDS or sup["recording_id"] not in recordings:
                continue
            rid = sup["recording_id"]
            seen[rid] += 1
            if len(kept[rid]) < source["cap"]:
                kept[rid].append(sup)
            elif (slot := rng.randrange(seen[rid])) < source["cap"]:
                kept[rid][slot] = sup
    rows = []
    for rid, sups in kept.items():
        rec = recordings[rid]
        for sup in sups:
            rows.append(candidate(source, sup["id"], rid, rec["sources"][0]["source"], rec["sampling_rate"],
                                  rec["num_samples"], rec["duration"], len(rec["channel_ids"]),
                                  f"{source['dataset']}:{rid}", start=sup["start"], span=sup["duration"]))
    return rows


def quality(audio):
    frame = 400
    n = len(audio) // frame
    level = 10 * np.log10(np.mean(audio[: n * frame].reshape(n, frame) ** 2, axis=1) + 1e-12)
    return {"loudness_dbfs": round(float(20 * np.log10(np.sqrt(np.mean(audio**2)) + 1e-12)), 2),
            "clip_ratio": round(float(np.mean(np.abs(audio) >= 0.999)), 5),
            "voiced_ratio": round(float(np.mean(level > VOICED_FRAME_DBFS)) if n else 0.0, 3)}


def measure_file(job):
    """Measure every clip of one file. Segments are read by offset, like training reads them."""
    from lhotse import AudioSource, Recording

    path, rate, frames, duration, channels, clips = job
    recording = Recording(id="x", sources=[AudioSource("file", list(range(channels)), path)],
                          sampling_rate=rate, num_samples=frames, duration=duration)
    out = []
    for index, start, span in clips:
        try:
            audio = recording.load_audio() if span is None else recording.load_audio(offset=start, duration=span)
        except Exception as error:  # noqa: BLE001  a damaged file or span costs only its own clip
            out.append((index, None, f"decode_failed: {repr(error)[:80]}"))
            continue
        clip = audio.mean(axis=0).astype(np.float32)
        if len(clip) < MIN_SECONDS * rate:
            out.append((index, None, "too_short"))
            continue
        if rate != SAMPLE_RATE:
            from scipy.signal import resample_poly

            clip = resample_poly(clip, SAMPLE_RATE, rate).astype(np.float32)
        out.append((index, quality(clip), None))
    return out


def gate(stats):
    if stats["loudness_dbfs"] < MIN_LOUDNESS_DBFS:
        return "quiet"
    if stats["voiced_ratio"] < MIN_VOICED_RATIO:
        return "sparse"
    return None


def take_with_cap(rng, rows, count, cap):
    """Shuffle, then keep rows while no group exceeds ``cap``."""
    rng.shuffle(rows)
    used, kept = defaultdict(int), []
    for row in rows:
        if used[row["group"]] >= cap:
            continue
        used[row["group"]] += 1
        kept.append(row)
        if len(kept) == count:
            break
    return kept


def measure(rows, workers):
    by_file = defaultdict(list)
    for index, row in enumerate(rows):
        by_file[row["file"]].append((index, row["start"], row["span"]))
    jobs = []
    for clips in by_file.values():
        first = rows[clips[0][0]]
        jobs.append((first["path"], first["rate"], first["frames"], first["duration"], first["channels"], clips))
    results, dropped = {}, defaultdict(int)
    with ProcessPoolExecutor(workers) as pool:
        for number, out in enumerate(pool.map(measure_file, jobs, chunksize=8), 1):
            for index, stats, error in out:
                if error:
                    dropped[error.split(":")[0]] += 1
                elif (reason := gate(stats)):
                    dropped[reason] += 1
                else:
                    results[index] = stats
            if number % 20000 == 0:
                print(f"    measured {number}/{len(jobs)} files", flush=True)
    return results, dict(dropped)


def relative_to_root(path, root, checked):
    """Path of the file relative to the root; its resolved directory must stay inside the root."""
    location = Path(path)
    relative = location.relative_to(root)
    if location.parent not in checked:
        if not location.parent.resolve().is_relative_to(Path(root).resolve()):
            raise ValueError(f"{location} leaves the root {root}")
        checked.add(location.parent)
    return relative.as_posix()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--scale", type=float, default=1.0, help="fraction of each source count (smoke tests)")
    parser.add_argument("--workers", type=int, default=12)
    parser.add_argument("--languages", nargs="+", default=["zh", "en"])
    parser.add_argument("--version", default=VERSION)
    parser.add_argument("--voice-check", type=Path, help="ar_voice_identities.py output (required with --languages ar, and pt from pt-v2)")
    parser.add_argument("--device", default="cuda:0", help="for --voice-check")
    args = parser.parse_args()
    # "since" / "until": the first version holding / no longer holding the source (versions of one language sort by number)
    selected = [s for s in SOURCES if s["language"] in args.languages and s.get("since", "") <= args.version < s.get("until", "~")]
    if any(s.get("voice_check") for s in selected) != bool(args.voice_check):
        parser.error("--languages ar (and pt from pt-v2) needs --voice-check, and --voice-check is only for them")
    voice = None
    if args.voice_check:
        build_ts_scene_pool.AR_IDENTITIES = str(args.voice_check / "identities.json")
        voice = VoiceCheck(args.voice_check, args.device)
    catalog, roots = load_catalog(CATALOG), load_roots(ROOTS)
    root = str(roots[ROOT_ALIAS])
    held_out = set(Path(HELD_OUT_MEDIA).read_text().split())
    args.output_dir.mkdir(parents=True, exist_ok=True)
    records, indexes, report = defaultdict(list), defaultdict(dict), {}
    checked_dirs = set()
    for source in selected:
        name = f"{source['dataset']}:{source['split']}"
        count = max(1, int(source["count"] * args.scale))
        rng = random.Random(f"{SEED}:{name}")
        if source["kind"] == "segments":
            rows = segment_candidates(catalog, roots, source, rng)
        elif source["kind"] == "videos":
            rows = video_candidates(catalog, roots, source)
        elif source["kind"] == "granary":
            rows = granary_candidates(catalog, roots, source)
        elif source["kind"] == "masc":
            rows = masc_candidates(catalog, roots, source)
        elif source["kind"] == "identities":
            rows = identity_candidates(catalog, roots, source)
        elif source["kind"] == "audio_index":
            rows = emilia_candidates(catalog, roots, source, held_out)
        else:
            rows = utterance_candidates(catalog, roots, source)
        if source["measure"]:
            drawn = take_with_cap(rng, rows, int(count * source.get("overdraw", OVERDRAW)), source["cap"])
            print(f"{name}: {len(rows)} candidates, measuring {len(drawn)}", flush=True)
            stats, dropped = measure(drawn, args.workers)
            passed = [(row, stats[i]) for i, row in enumerate(drawn) if i in stats]
            if source.get("voice_check"):
                checked = []
                for row, columns in passed:
                    if len(checked) == count:
                        break
                    cosine, held = voice.closest(row)
                    if cosine >= VOICE_MAX or held >= EVAL_MAX:
                        reason = "target_voice" if cosine >= VOICE_MAX else "eval_voice"
                        dropped[reason] = dropped.get(reason, 0) + 1
                        continue
                    checked.append((row, {**columns, "target_cosine_max": round(cosine, 4), "eval_cosine_max": round(held, 4)}))
                passed = checked
            passed = passed[:count]
        else:
            drawn = take_with_cap(rng, rows, count, source["cap"])
            print(f"{name}: {len(rows)} candidates, taking {len(drawn)} unmeasured", flush=True)
            dropped, passed = {}, [(row, {}) for row in drawn]
        if len(passed) < count:
            raise ValueError(f"{name}: wanted {count}, only {len(passed)} passed the gates (dropped {dropped})")
        language = source["language"]
        for row, quality_columns in passed:
            ref = {"dataset_id": DATASET_ID, "version": args.version, "split": language, "cut_id": row["file"]}
            if row["start"] is not None:
                ref.update(start=row["start"], duration=row["span"])
            metadata = {"source_dataset": source["dataset"], "source_group": row["group"], **quality_columns}
            if source["speaker"]:
                metadata["speaker"] = row["group"]
            records[language].append({
                "schema_version": "audio-record/1.0", "id": row["id"], "task": TASK,
                "audio_slots": [{"name": "primary", "ref": ref}], "target": "", "language": language,
                "labels": {}, "hotwords": [], "metadata": metadata})
            if row["file"] not in indexes[language]:
                indexes[language][row["file"]] = {
                    "cut_id": row["file"], "root_alias": ROOT_ALIAS,
                    "relative_path": relative_to_root(row["path"], root, checked_dirs),
                    "sample_rate": row["rate"], "channels": row["channels"],
                    "num_frames": row["frames"], "duration": row["duration"]}
        seconds = [row["span"] or row["duration"] for row, _ in passed]
        report[name] = {"language": language, "kind": source["kind"], "count": len(passed),
                        "hours": round(sum(seconds) / 3600, 1), "groups": len({row["group"] for row, _ in passed}),
                        "cap_per_group": source["cap"], "dropped_by_gate": dropped,
                        "measured": source["measure"]}
        if source["measure"]:
            report[name]["loudness_dbfs_median"] = float(np.median([q["loudness_dbfs"] for _, q in passed]))
            report[name]["voiced_ratio_median"] = float(np.median([q["voiced_ratio"] for _, q in passed]))
        print(f"  {report[name]}", flush=True)
    for language, rows in records.items():
        rows.sort(key=lambda row: row["id"])
        files = sorted(indexes[language].values(), key=lambda row: row["cut_id"])
        for stem, items in (("records", rows), ("audio_index", files)):
            with gzip.open(args.output_dir / f"{stem}_{language}.jsonl.gz", "wt", encoding="utf-8") as stream:
                for item in items:
                    stream.write(json.dumps(item, ensure_ascii=False) + "\n")
        hours = sum(r["audio_slots"][0]["ref"].get("duration") or indexes[language][r["audio_slots"][0]["ref"]["cut_id"]]["duration"]
                    for r in rows) / 3600
        report[f"total_{language}"] = {"clips": len(rows), "files": len(files), "hours": round(hours, 1)}
        print(f"{language}: {len(rows)} clips in {len(files)} files, {hours:.1f} h", flush=True)
    (args.output_dir / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()

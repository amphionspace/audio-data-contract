#!/usr/bin/env python3
"""Which Arabic TS-ASR speaker labels are one clean voice, and which labels sound like one person: input to
``build_ts_scene_pool.py --ar``, ``build_ts_1spk_es.py --language ar`` and ``build_interference_pool.py --languages ar``.

The Arabic targets are Emilia2 speakers (emilia2@ar-train-v1-20261128) and Common Voice ar train speakers
(common_voice_ar@ar-train-v1-20261128). An Emilia2 speaker label (emilia2:<recording>:<recording>_spkN) comes from
Emilia2's diarization of one "recording", which is a chunk of about a minute of a longer source, so
  - one label can hold two voices (a diarization error): the enrollment would then be another person than the target;
  - one person has a new label in every chunk: on 2026-11-28 (ERes2NetV2, 10 utterances a label), the median label had
    149 other labels at cosine >= 0.7 and 8 at >= 0.9, the largest 1,789 at >= 0.9. Linking labels at a threshold chains
    nearly all of them into one group (99.7% at 0.6, 35% at 0.8), so labels are grouped by voice instead (below).
Neither shows in the labels, so both are checked on ERes2NetV2 embeddings (speaker_neighbors.MODEL).

    plan    (CPU)  candidates.jsonl: the utterances to embed (one fixed draw)
    embed   (GPU)  up to UNIT_UTTERANCES utterances of 1-8 s of every Emilia2 label with MIN_SPEAKER_UTTERANCES of them,
                   up to UNIT_UTTERANCES of every Common Voice speaker with MIN_SPEAKER_UTTERANCES, EVAL_UTTERANCES of
                   every Common Voice 24.0 ar dev / test speaker (the Arabic benchmarks' speakers): embeddings-*.npz
    decide  (CPU)  with the Emilia2 clean-pass rows (finals of the ar-train run, after its clean):
      purity   an Emilia2 utterance stays when its cosine to the mean of the label's other utterances is >= PURITY
               (twice; 0.6% of the utterances fall below); a label with fewer than MIN_SPEAKER_UTTERANCES left is
               dropped, the rest use only these
      drop     labels with cosine >= EVAL_SAME to a Common Voice dev / test speaker's mean. Different Common Voice IDs
               reach 0.7 often (222 of the 1,073 dev / test IDs have another one there: read speech, similar devices),
               0.8 rarely; at 0.8 three Common Voice train speakers go (0.81-0.88, one person under two IDs, which
               Common Voice allows) and no Emilia2 label (54 at 0.75, 1,429 at 0.7)
      voices   leader clustering of the label means, largest labels first: a label joins the voice whose leader is
               closest when that cosine is >= SAME_VOICE, else it leads a new voice (no chaining)
      targets  voices split in half as pt_target_speakers() does: ranked and taken in pairs, the one of each pair with
               the lower sha256(SPLIT_SEED:leader) is a target voice, every label of it a target. Voices with a Common
               Voice speaker are split first, ranked by Common Voice utterances (Common Voice ar has 72 speakers with
               enough utterances and 236 with 602 utterances between them; without the split a Common Voice voice is
               nearly always the target, the es v70 error), the Emilia2-only voices by kept utterances.
               ``--cv-all-targets`` makes every voice with a Common Voice speaker a target instead.
The builders keep one person out of a scene twice on the label means (centroids.npz): no two speakers of a scene, nor
an enrollment and its scene, have cosine >= SAME_VOICE; neighbors.json holds only labels below SAME_VOICE, so a "near
voice" is never the same person (NEAR_MAX, with a margin); build_interference_pool.py drops clips that sound like a target.
SAME_VOICE (0.7): labels of one chunk (mostly two people of one conversation) have a median cosine of 0.47 and 26% reach
0.6, random label pairs 0.34 (P90 0.53); one person's labels in two RAMC recordings scored 0.72-0.93.

Labels are written as build_ts_scene_pool.Corpus names them, <dataset>:<speaker> (emilia2:emilia2:<recording>:<label>,
common_voice_ar:<client_id>). Output identities.json {utterances: {label: [utterance id]}, voices: {label: leader},
drop: {label: [eval speaker, cosine]}, targets: [label], others: [label]}, neighbors.json {"ar": {target: [[label,
cosine], ...]}} (the TOP closest labels of the pools below NEAR_MAX), centroids.npz (label names and vectors, and those
of the Common Voice dev / test speakers),
report.json with the distributions behind PURITY and SAME_VOICE.

    python ar_voice_identities.py plan --output-dir DIR
    CUDA_VISIBLE_DEVICES=4 python ar_voice_identities.py embed --output-dir DIR --shard 0 --shards 8
    python ar_voice_identities.py decide --output-dir DIR

``--language pt`` (the second Portuguese TS pools, pt-v2-20261129, the same rules): Emilia2 pt labels
(emilia2@pt-train-v2-20261129, its clean-pass rows: finals/emilia2.jsonl.gz of the pt-train run) and Common Voice pt train
speakers (common_voice_pt@pt-train-v1-20261117); the eval speakers are those of Common Voice 27.0 pt and MLS pt dev / test
(pt-eval-v1-20261117, as pt_voice_check.py of that run). Common Voice gives an anonymous contributor a new ID per
session, so Common Voice pt train IDs at cosine >= EVAL_SAME to an eval speaker are dropped here too (the 71 IDs of
eval_overlap@pt-voice-v1-20261129 used the same model and threshold). Labels: emilia2:emilia2:<recording>:<label>,
common_voice_pt:<client_id>, eval speakers <dataset>_eval_<split>:<speaker>; neighbors.json {"pt": ...}.
``decide --also-drop FILE`` ({label: [eval speaker, cosine]}) adds labels found by another check to drop, whether or not
they were embedded here (pt: the 71 Common Voice pt train IDs of eval_overlap@pt-voice-v1-20261129, whose check
averaged more utterances per speaker; 29 of them reach EVAL_SAME here too, 35 have too few utterances to be embedded);
the builders then keep them out of the targets, the other speakers, the interferers and the babble talkers.

``--language ru|ja|ko|id|th`` (ml-ts-train-20261203, the same rules): plan and embed read the extraction manifests of
the ml-train-20261203 run (before its clean, so the GPU step can run early), decide keeps the rows of its finals
(finals/<lang>/<source>.jsonl.gz, the clean-pass rows). The main corpus is Emilia2 <lang> (labels as for ar), for id
GigaSpeech 2 id, which has no speaker labels: a label is one source video (gigaspeech2_id:<archive>-<video>, the ID read
off <archive>-<video>-<segment>), up to VIDEO_UTTERANCES of its 1-8 s segments are embedded, and the voice of the label
is its dominant one: leader clustering of the segments at VIDEO_SAME (largest cluster first), the segments at cosine
>= PURITY to that cluster's mean, then the purity filter as for Emilia2. Common Voice <lang> train speakers (the ml-train
inputs; clean-pass counts from its finals) are split in half as for ar, except where ``cv_targets`` is False (ko and id:
4 speakers each), whose Common Voice voices are all on the other side. Eval speakers: Common Voice dev / test of
<lang>-eval-v1-20261203 (CV 24.0 ru / ja / ko, CV 17.0 id / th) and for ko the Zeroth-Korean test and held-out
speakers (zeroth_korean@ko-eval-v1-20261203, up to 20 s: half of its utterances run over 8 s). ``--sources FILE``
replaces the language's entry of LANGUAGES with a JSON object of the same keys (a dry run on subset manifests).
"""

import argparse
import gzip
import hashlib
import json
import os
import random
import sys
from collections import Counter, defaultdict
from glob import glob
from pathlib import Path

import numpy as np
import soundfile as sf

DATA = Path("/workspace/data")
MODEL = "/workspace/model/modelscope/models/iic--speech_eres2netv2_sv_zh-cn_16k-common/snapshots/master"
TRAIN = "ar-train-v1-20261128"
EMILIA2 = DATA / f"datasets/emilia2/versions/{TRAIN}/manifests/emilia2-ar"
CV_TRAIN = DATA / f"datasets/common_voice_ar/versions/{TRAIN}/cv-ar"
CV_EVAL = DATA / "datasets/common_voice_ar/versions/ar-eval-v1-20261127/manifests/cv24-ar"
FINALS = "/workspace/workspace/mingdong/data/amphiondata/ar-train-20261128/finals/emilia2-emilia2-*.jsonl.gz"
SECONDS = (1.0, 8.0)  # build_ts_scene_pool.UTTERANCE_SECONDS["ar"]
PT_EMILIA2 = DATA / "datasets/emilia2/versions/pt-train-v2-20261129/manifests/emilia2-pt"
PT_EVAL = DATA / "datasets/{}/versions/pt-eval-v1-20261117/manifests/{}_{}_{}.jsonl.gz"
# per language: Emilia2 (recordings, supervisions), the Common Voice dataset and its train (recordings, supervisions),
# the eval splits (label prefix, recordings, supervisions, longest utterance in seconds), the Emilia2 clean-pass finals,
# the split seed and the draw seed. MLS pt dev / test utterances run 10-20 s, so its eval speakers take them up to 20 s.
LANGUAGES = {
    "ar": {"emilia2": (f"{EMILIA2}_recordings_train.jsonl.gz", f"{EMILIA2}_supervisions_train.jsonl.gz"),
           "cv": "common_voice_ar", "cv_train": (f"{CV_TRAIN}_recordings_train.jsonl.gz", f"{CV_TRAIN}_supervisions_train.jsonl.gz"),
           "eval": [(f"common_voice_ar_eval_{split}", f"{CV_EVAL}_recordings_{split}.jsonl.gz", f"{CV_EVAL}_supervisions_{split}.jsonl.gz",
                     SECONDS[1]) for split in ("dev", "test")],
           "finals": FINALS, "split_seed": "ar-targets-20261128", "seed": 20261128},
    "pt": {"emilia2": (f"{PT_EMILIA2}_recordings_train.jsonl.gz", f"{PT_EMILIA2}_supervisions_train.jsonl.gz"),
           "cv": "common_voice_pt",
           "cv_train": (DATA / "datasets/common_voice_pt/versions/mdc-27.0/manifests/cv27-pt_recordings.jsonl.gz",
                        DATA / "datasets/common_voice_pt/versions/pt-train-v1-20261117/cv27-pt_supervisions_train.jsonl.gz"),
           "eval": [(f"{dataset}_eval_{split}", str(PT_EVAL).format(dataset, prefix, "recordings", split),
                     str(PT_EVAL).format(dataset, prefix, "supervisions", split), high)
                    for dataset, prefix, high in (("common_voice_pt", "cv27-pt", SECONDS[1]), ("mls_pt", "mls-portuguese", 20.0))
                    for split in ("dev", "test")],
           "finals": "/workspace/workspace/mingdong/data/amphiondata/pt-train-20261129/finals/emilia2.jsonl.gz",
           "split_seed": "pt-targets-20261129", "seed": 20261129},
}
# ru / ja / ko / id / th (ml-ts-train-20261203): the ml-train-20261203 run's extraction manifests and inputs, its finals,
# and the eval sources of ml-benchmarks-20261203 (registered in catalog/ml_eval_v1.yaml).
ML_RUN = "/workspace/workspace/mingdong/data/amphiondata/ml-train-20261203"
ML_TRAIN = "{}-train-v1-20261203"
ML_EVAL = DATA / "datasets/{0}/versions/{1}-eval-v1-20261203/manifests/{2}_{3}_{4}.jsonl.gz"


def _ml(language, main="emilia2", cv_targets=True, video=False):
    """The LANGUAGES entry of a ml-ts-train-20261203 language."""
    version = ML_TRAIN.format(language)
    if main == "emilia2":
        prefix = DATA / f"datasets/emilia2/versions/{version}/manifests/emilia2-{language}"
        files = (f"{prefix}_recordings_train.jsonl.gz", f"{prefix}_supervisions_train.jsonl.gz")
    else:
        files = tuple(f"{ML_RUN}/inputs/{language}/{main}_{kind}.jsonl.gz" for kind in ("recordings", "supervisions"))
    cv = f"common_voice_{language}"
    evals = [(f"{cv}_eval_{split}", *(str(ML_EVAL).format(cv, language, f"cv-{language}", kind, split)
                                     for kind in ("recordings", "supervisions")), SECONDS[1]) for split in ("dev", "test")]
    if language == "ko":
        evals += [(f"zeroth_korean_eval_{split}", *(str(ML_EVAL).format("zeroth_korean", language, "zeroth-ko", kind, split)
                                                   for kind in ("recordings", "supervisions")), 20.0) for split in ("test", "heldout")]
    return {"main": main, "emilia2": files, "cv": cv,
            "cv_train": tuple(f"{ML_RUN}/inputs/{language}/{cv}_{kind}.jsonl.gz" for kind in ("recordings", "supervisions")),
            "eval": evals, "finals": f"{ML_RUN}/finals/{language}/{main}*.jsonl.gz", "cv_finals": f"{ML_RUN}/finals/{language}/{cv}*.jsonl.gz",
            "cv_targets": cv_targets, "video": video, "split_seed": f"{language}-targets-20261203", "seed": 20261203}


LANGUAGES.update({"ru": _ml("ru"), "ja": _ml("ja"), "ko": _ml("ko", cv_targets=False),
                  "id": _ml("id", main="gigaspeech2_id", cv_targets=False, video=True), "th": _ml("th")})
MIN_SPEAKER_UTTERANCES = 6
UNIT_UTTERANCES = 10
# video labels (GigaSpeech 2 id): segments embedded per video, and the cosine at which leader clustering of one video's
# segments puts two of them in one voice. VIDEO_SAME from 80 GigaSpeech 2 id videos x 16 segments (2026-12-03, CPU):
# segment pairs of different videos have cosine 0.47 / 0.57 at the 95th / 99th percentile, pairs within a video are
# bimodal (median 0.60, 75th percentile 0.78); at 0.6 the dominant voice holds a median 62% of a video's segments and
# 77 of 80 videos keep 6 or more (0.7: 50%, 67 of 80).
VIDEO_UTTERANCES = 16
VIDEO_SAME = 0.6
EVAL_UTTERANCES = 4
PURITY = 0.45
SAME_VOICE = 0.7
EVAL_SAME = 0.8
NEAR_MAX = 0.65
SPLIT_SEED = "ar-targets-20261128"
TOP = 30
SEED = 20261128
LANGUAGE = "ar"  # --language: main() sets the module names above from LANGUAGES


def jsonl(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def candidates():
    """[(utterance id, label, audio path)] to embed, in a fixed order."""
    rng = random.Random(SEED)
    out = []
    config = LANGUAGES[LANGUAGE]
    paths = {r["id"]: r["sources"][0]["source"] for r in jsonl(config["emilia2"][0])}
    by_label = defaultdict(list)
    video, unit = config.get("video"), VIDEO_UTTERANCES if config.get("video") else UNIT_UTTERANCES
    for r in jsonl(config["emilia2"][1]):
        # a video corpus (GigaSpeech 2 id) has no speaker label: the label is the video, <archive>-<video>-<segment>
        label = f"{config['main']}:{r['id'].rsplit('-', 1)[0]}" if video else r.get("speaker")
        if label and SECONDS[0] <= r["duration"] <= SECONDS[1]:
            by_label[label].append(r["id"])
    for label in sorted(by_label):
        ids = by_label[label]
        if len(ids) >= MIN_SPEAKER_UTTERANCES:
            out += [(i, label, paths[i]) for i in sorted(rng.sample(ids, min(unit, len(ids))))]
    # the ml-ts languages read the Common Voice inputs before the clean (its finals count at decide)
    cv_clean = "cv_finals" not in config
    for tag, recordings, supervisions, count, everyone, high in (
            (config["cv"], *config["cv_train"], UNIT_UTTERANCES, False, SECONDS[1]),
            *((t, rec, sup, EVAL_UTTERANCES, True, h) for t, rec, sup, h in config["eval"])):
        if not everyone and not Path(supervisions).exists():  # Common Voice id has no Lhotse manifests before its version
            if config.get("cv_targets", True):  # its speakers are targets: a split without them would be wrong
                sys.exit(f"{supervisions} missing: {tag} train speakers are targets of --language {LANGUAGE}")
            print(f"warning: {supervisions} missing, {tag} train speakers (no targets) not embedded", flush=True)
            continue
        by_label = defaultdict(list)
        for r in jsonl(supervisions):
            passed = everyone or not cv_clean or ((r.get("custom") or {}).get("clean") or {}).get("pass") is True
            if r.get("speaker") and passed and SECONDS[0] <= r["duration"] <= high:
                by_label[r["speaker"]].append(r["id"])
        wanted = {i for ids in by_label.values() for i in ids}
        paths = {r["id"]: r["sources"][0]["source"] for r in jsonl(recordings) if r["id"] in wanted}
        for speaker in sorted(by_label):
            ids = by_label[speaker]
            if everyone or len(ids) >= MIN_SPEAKER_UTTERANCES:
                out += [(i, f"{tag}:{speaker}", paths[i]) for i in sorted(rng.sample(ids, min(count, len(ids))))]
    return out


def plan(args):
    rows = candidates()
    with open(args.output_dir / "candidates.jsonl.tmp", "w", encoding="utf-8") as stream:
        stream.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    (args.output_dir / "candidates.jsonl.tmp").replace(args.output_dir / "candidates.jsonl")
    print(json.dumps({"utterances": len(rows), "labels": dict(Counter(r[1].split(":", 1)[0] for r in rows))}), flush=True)


def embed(args):
    from concurrent.futures import ThreadPoolExecutor

    from modelscope.pipelines import pipeline

    with open(args.output_dir / "candidates.jsonl", encoding="utf-8") as stream:
        todo = [r for r in (json.loads(line) for line in stream) if r[1].startswith(args.only or "")][args.shard::args.shards]
    out = args.output_dir / f"embeddings-{args.only + '-' if args.only else ''}{args.shard}.npz"
    print(f"shard {args.shard}/{args.shards}: {len(todo)} utterances", flush=True)
    model = pipeline(task="speaker-verification", model=MODEL, device=args.device)

    def read(item):
        try:
            audio, rate = sf.read(item[2], dtype="float32", always_2d=True)
        except Exception:  # noqa: BLE001  an unreadable clip is left out
            return None
        audio = audio.mean(axis=1)
        if rate != 16000:  # Common Voice files are 48 / 32 kHz
            from math import gcd

            from scipy.signal import resample_poly

            g = gcd(rate, 16000)
            audio = resample_poly(audio, 16000 // g, rate // g).astype(np.float32)
        return audio

    ids, labels, vectors = [], [], []
    with ThreadPoolExecutor(4) as pool:
        for number, (item, audio) in enumerate(zip(todo, pool.map(read, todo))):
            if audio is None:
                continue
            vector = np.asarray(model([audio], output_emb=True)["embs"])[0]
            ids.append(item[0])
            labels.append(item[1])
            vectors.append(vector / np.linalg.norm(vector))
            if number % 10000 == 0:
                print(f"  {number}/{len(todo)}", flush=True)
    with open(f"{out}.tmp", "wb") as stream:  # renamed when complete: a shard file on disk is a finished shard
        np.savez(stream, ids=np.array(ids), labels=np.array(labels), vectors=np.array(vectors, dtype=np.float32))
    os.replace(f"{out}.tmp", out)
    print(f"shard {args.shard} done: {len(ids)}", flush=True)


def percentiles(values):
    return np.round(np.percentile(values, [1, 5, 10, 25, 50, 75, 90]), 3).tolist() if len(values) else []


def leave_one_out(vectors):
    """Cosine of every row to the normalised mean of the other rows."""
    total = vectors.sum(axis=0)
    others = total[None, :] - vectors
    others /= np.maximum(np.linalg.norm(others, axis=1, keepdims=True), 1e-9)
    return (vectors * others).sum(axis=1)


def leaders(names, matrix, weight, threshold=SAME_VOICE):
    """Leader clustering: in order of weight (largest first), a label joins the closest leader at cosine >= threshold
    (SAME_VOICE), else it leads a new voice. {label: leader}."""
    order = sorted(range(len(names)), key=lambda i: (-weight(names[i]), names[i]))
    lead = np.zeros((len(names), matrix.shape[1]), dtype=np.float32)
    lead_names, voice = [], {}
    for i in order:
        if lead_names:
            scores = lead[: len(lead_names)] @ matrix[i]
            j = int(np.argmax(scores))
            if scores[j] >= threshold:
                voice[names[i]] = lead_names[j]
                continue
        lead[len(lead_names)] = matrix[i]
        lead_names.append(names[i])
        voice[names[i]] = names[i]
    return voice


def split_halves(groups, weight):
    """pt_target_speakers() over groups (leader, [labels]): ranked by weight and taken in pairs, the one of each pair with
    the lower sha256(SPLIT_SEED:leader) is the target half (an odd last group is not a target)."""
    ranked = sorted(groups, key=lambda g: (-weight(g[1]), g[0]))
    targets = set()
    for i in range(0, len(ranked) - 1, 2):
        targets.update(min(ranked[i:i + 2], key=lambda g: hashlib.sha256(f"{SPLIT_SEED}:{g[0]}".encode()).hexdigest())[1])
    return targets


def cv_counts():
    """Clean-pass 1-8 s utterances per Common Voice train speaker (Corpus name); the ml-ts languages take the clean-pass
    rows from the finals of their Common Voice inputs."""
    config = LANGUAGES[LANGUAGE]
    finals = {r["id"] for path in sorted(glob(config["cv_finals"])) for r in jsonl(path)} if "cv_finals" in config else None
    counts = Counter()
    for r in jsonl(config["cv_train"][1]):
        passed = r["id"] in finals if finals is not None else ((r.get("custom") or {}).get("clean") or {}).get("pass") is True
        if r.get("speaker") and passed and SECONDS[0] <= r["duration"] <= SECONDS[1]:
            counts[f"{config['cv']}:{r['speaker']}"] += 1
    return counts


def dominant(vectors):
    """Rows of a video label's dominant voice: the largest leader cluster at VIDEO_SAME (most rows; ties by order), then
    every row at cosine >= PURITY to that cluster's mean. A video often holds more than one person."""
    names = list(range(len(vectors)))
    voice = leaders(names, vectors, lambda n: 0, threshold=VIDEO_SAME)
    sizes = Counter(voice.values())
    seed = [n for n in names if voice[n] == max(sizes, key=lambda k: (sizes[k], -k))]
    mean = vectors[seed].mean(axis=0)
    mean /= np.linalg.norm(mean)
    return [n for n in names if float(vectors[n] @ mean) >= PURITY]


def decide(args):
    shards = sorted(glob(str(args.output_dir / "embeddings-*.npz")))
    ids, labels, vectors = [], [], []
    for path in shards:
        z = np.load(path)
        ids += z["ids"].tolist()
        # build_ts_scene_pool.Corpus names a speaker <dataset>:<speaker>; the Emilia2 speaker already starts with "emilia2:"
        labels += [f"emilia2:{x}" if x.startswith("emilia2:") else x for x in z["labels"].tolist()]
        vectors.append(z["vectors"])
    vectors = np.concatenate(vectors)
    with open(args.output_dir / "candidates.jsonl", encoding="utf-8") as stream:  # a partial embed must not pass
        missing = {json.loads(line)[0] for line in stream} - set(ids)
    if len(missing) > 0.01 * len(ids):  # unreadable clips are left out by embed; more than 1% is shards still to come
        sys.exit(f"{len(missing)} candidates have no embedding ({len(shards)} shard files): finish embed first")
    passed = set()
    config = LANGUAGES[LANGUAGE]
    main, cv_prefix = config.get("main", "emilia2"), f"{config['cv']}:"
    for path in sorted(glob(config["finals"])):
        passed.update(r["id"] for r in jsonl(path))
    out = args.output_dir / "dry-run" if args.skip_clean else args.output_dir  # --skip-clean: a look before the clean
    out.mkdir(exist_ok=True)
    if args.skip_clean:
        passed = set(ids)
    elif not passed:  # no finals yet: every main-corpus label would be dropped
        sys.exit(f"no {main} clean-pass rows in {config['finals']}: run decide after the clean (or --skip-clean)")
    print(f"{len(ids)} embeddings from {len(shards)} shards, {len(passed)} {main} clean-pass rows", flush=True)
    rows = defaultdict(list)
    for n, label in enumerate(labels):
        rows[label].append(n)
    report = Counter()
    utterances, centroids, purity_scores, kept_scores, eval_centroids = {}, {}, [], [], {}
    for label, members in rows.items():
        corpus = label.split(":", 1)[0]
        if "_eval_" in corpus:
            v = vectors[members].mean(axis=0)
            eval_centroids[label] = v / np.linalg.norm(v)
            continue
        if corpus == main:
            members = [n for n in members if ids[n] in passed]
            report[f"{main} utterances not clean-pass"] += len(rows[label]) - len(members)
            if config.get("video") and len(members) >= 2:  # a video label: its dominant voice
                kept = dominant(vectors[members])
                report[f"{main} utterances not of the video's dominant voice"] += len(members) - len(kept)
                members = [members[n] for n in kept]
            clean = len(members)
            if len(members) >= 2:
                scores = leave_one_out(vectors[members])
                purity_scores += scores.tolist()
                for _ in range(2):
                    members = [n for n, s in zip(members, scores) if s >= PURITY]
                    if len(members) < 2:
                        break
                    scores = leave_one_out(vectors[members])
                report[f"{main} utterances below purity"] += clean - len(members)
            if len(members) < MIN_SPEAKER_UTTERANCES:
                report[f"{main} labels dropped: too few clean-pass, pure utterances"] += 1
                continue
            kept_scores += leave_one_out(vectors[members]).tolist()
            utterances[label] = [ids[n] for n in members]
        v = vectors[members].mean(axis=0)
        centroids[label] = v / np.linalg.norm(v)
    names = sorted(centroids)
    matrix = np.stack([centroids[n] for n in names]).astype(np.float32)
    index = {n: i for i, n in enumerate(names)}
    drop = {}
    if eval_centroids:
        held_names = sorted(eval_centroids)
        scores = matrix @ np.stack([eval_centroids[n] for n in held_names]).T
        for i, j in zip(*np.nonzero(scores >= EVAL_SAME)):
            drop.setdefault(names[i], [held_names[j], round(float(scores[i, j]), 4)])
    if args.also_drop:
        for name, why in json.loads(args.also_drop.read_text()).items():
            drop.setdefault(name, why)
    pool = [n for n in names if n not in drop]
    cv = cv_counts()
    weight = {n: cv[n] if n.startswith(cv_prefix) else len(utterances[n]) for n in pool}
    voice = leaders(pool, matrix[[index[n] for n in pool]], weight.get)
    members = defaultdict(list)
    for n in pool:
        members[voice[n]].append(n)
    with_cv = [(k, m) for k, m in members.items() if any(x.startswith(cv_prefix) for x in m)]
    emilia2_only = [(k, m) for k, m in members.items() if not any(x.startswith(cv_prefix) for x in m)]
    if args.cv_all_targets:
        targets = {x for _, m in with_cv for x in m}
    elif not config.get("cv_targets", True):  # ko, id: 4 Common Voice speakers, all on the other side
        targets = set()
    else:
        targets = split_halves(with_cv, lambda m: sum(cv[x] for x in m if x.startswith(cv_prefix)))
    targets |= split_halves(emilia2_only, lambda m: sum(weight[x] for x in m))
    others = sorted(set(pool) - targets)
    # neighbours: the TOP closest labels below NEAR_MAX (a near voice is never one person under two labels)
    pool_matrix = matrix[[index[n] for n in pool]]
    neighbors = {}
    for name in sorted(targets):
        scores = pool_matrix @ matrix[index[name]]
        order = [j for j in np.argsort(-scores) if scores[j] < NEAR_MAX][:TOP]
        neighbors[name] = [[pool[j], round(float(scores[j]), 4)] for j in order]
    (out / "neighbors.json").write_text(json.dumps({LANGUAGE: neighbors}, ensure_ascii=False))
    top1 = np.array([v[0][1] for v in neighbors.values() if v])
    # how often a random other label of the pool is the same voice as a target (what the scene check blocks)
    rng = np.random.default_rng(SEED)
    t_idx = np.array([index[n] for n in sorted(targets)])
    o_idx = np.array([index[n] for n in pool])
    a, b = rng.choice(t_idx, 100000), rng.choice(o_idx, 100000)
    random_pairs = (matrix[a] * matrix[b]).sum(axis=1)[a != b]
    result = {"utterances": utterances, "voices": voice, "drop": drop, "targets": sorted(targets), "others": others,
              "parameters": {"purity": PURITY, "same_voice": SAME_VOICE, "eval_same": EVAL_SAME, "near_max": NEAR_MAX, "min_speaker_utterances": MIN_SPEAKER_UTTERANCES,
                             "unit_utterances": UNIT_UTTERANCES, "split_seed": SPLIT_SEED, "model": MODEL,
                             "cv_all_targets": args.cv_all_targets, "cv_targets": config.get("cv_targets", True),
                             **({"video_same": VIDEO_SAME, "video_utterances": VIDEO_UTTERANCES} if config.get("video") else {}),
                             **({"also_drop": str(args.also_drop)} if args.also_drop else {})}}
    (out / "identities.json").write_text(json.dumps(result, ensure_ascii=False))
    held_names = sorted(eval_centroids)
    np.savez(out / "centroids.npz", names=np.array(names), vectors=matrix, eval_names=np.array(held_names),
             eval_vectors=np.stack([eval_centroids[n] for n in held_names]).astype(np.float32))
    voice_sizes = Counter(len(m) for m in members.values())
    cv_t = [n for n in targets if n.startswith(cv_prefix)]
    cv_o = [n for n in others if n.startswith(cv_prefix)]
    summary = {**dict(report), "labels": len(names), "dropped: like an eval speaker (cosine >= EVAL_SAME)": len(drop),
               "dropped among the embedded labels": len(set(drop) & set(names)),
               "dropped by corpus": dict(Counter(n.split(":", 1)[0] for n in drop)),
               "voices": len(members), "voices with a Common Voice speaker": len(with_cv),
               "labels per voice (size: voices), largest": dict(sorted(voice_sizes.items())[-12:]),
               "largest voices": sorted((len(m) for m in members.values()), reverse=True)[:10],
               f"{main} targets": sum(1 for n in targets if n.startswith(f"{main}:")),
               f"{main} others": sum(1 for n in others if n.startswith(f"{main}:")),
               "common voice targets": len(cv_t), "common voice others": len(cv_o),
               "common voice target utterances": sum(cv[n] for n in cv_t), "common voice other utterances": sum(cv[n] for n in cv_o),
               "purity: utterance to rest-of-label cosine, percentiles 1 5 10 25 50 75 90": percentiles(purity_scores),
               "purity after the filter": percentiles(kept_scores),
               "target to closest neighbour below NEAR_MAX, percentiles": percentiles(top1),
               "random target / pool label pairs >= SAME_VOICE": round(float((random_pairs >= SAME_VOICE).mean()), 4),
               "random target / pool label pairs, percentiles": percentiles(random_pairs)}
    (out / "report.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(summary, ensure_ascii=False, indent=1))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=("plan", "embed", "decide"))
    parser.add_argument("--language", choices=sorted(LANGUAGES), default="ar")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--shard", type=int, default=0)
    parser.add_argument("--shards", type=int, default=1)
    parser.add_argument("--only", help="embed: only the candidates whose label starts with this (a re-run of one corpus)")
    parser.add_argument("--skip-clean", action="store_true", help="decide: without the clean-pass filter, into DIR/dry-run")
    parser.add_argument("--cv-all-targets", action="store_true", help="decide: every Common Voice speaker is a target (no split)")
    parser.add_argument("--also-drop", type=Path, help="decide: JSON {label: [eval speaker, cosine]} of labels to drop as well")
    parser.add_argument("--device", default="cuda:0", help="embed: torch device (cpu for a dry run)")
    parser.add_argument("--sources", type=Path, help="JSON replacing the language's LANGUAGES entry (a dry run on subset manifests)")
    args = parser.parse_args()
    if args.sources:
        LANGUAGES[args.language] = json.loads(args.sources.read_text())
    global LANGUAGE, SPLIT_SEED, SEED
    LANGUAGE, SPLIT_SEED, SEED = args.language, LANGUAGES[args.language]["split_seed"], LANGUAGES[args.language]["seed"]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    {"plan": plan, "embed": embed, "decide": decide}[args.stage](args)


if __name__ == "__main__":
    main()

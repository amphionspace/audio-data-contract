"""Scene planning and rendering for the target-speaker ASR benchmark.

Planning only needs utterance durations and speaker identities, so it is cheap and
deterministic. Rendering loads audio, applies room, noise and enrollment
degradations, and returns the waveforms. Both steps take explicit random
generators, so a scene is reproducible from its seed.

Conventions
-----------
* Every utterance is RMS-normalized to ``UTT_DBFS`` before any gain, so the
  signal-to-interference ratio (SIR) of a scene is set by the gains alone.
* ``sir_db`` is target level minus interferer level; a negative value means the
  interferer is louder than the target.
* The target speaker only ever speaks whole utterances, so the reference is the
  concatenation of the placed target utterances in time order.
"""

from __future__ import annotations

import math
import random
import re
from collections import defaultdict
from dataclasses import dataclass, field

import numpy as np

SAMPLE_RATE = 16000
UTT_DBFS = -25.0
# enroll "quiet": 25 dB down. Stored enrollments (v4 on) apply it after the noise floor, as a low recording gain would;
# before 20261210 it came before the floor, and with a floor up to -35 dBFS a quarter of them had no audible voice.
QUIET_GAIN = 10.0 ** (-25.0 / 20.0)
ENROLL_SECONDS = 3.0
# Long enrollment (ts_asr_enroll_len): further utterances of the enrolled speaker follow the first with
# short pauses, up to enroll_long_seconds, so an evaluation can send the first L seconds for any L.
ENROLL_LONG_GAP = (0.3, 0.6)
# Stored enrollment (recipe key enroll_store_seconds, from ts_asr_benchmark v4): every condition keeps that many
# seconds of the enrolled speaker, the first utterance followed by others the same way as "long", so one dataset
# serves any client length L (the deployed client sends 5 s, older ones 3 s). The extra draws come after all other
# draws of the enrollment stream, so scenes, mixtures and the first utterance stay as without them; a speaker
# short of speech keeps what there is instead of failing the scene.
# Trimmed stored enrollment (recipe key enroll_trim_silence, from tse_benchmark v2): every utterance loses its leading
# and trailing silence before the pieces are joined, and the plan draws utterances for twice the stored length so the
# trimmed run still fills it (the first draws, pauses included, are those of the untrimmed plan). Untrimmed, VCTK clips
# (1.2 s of silence at the two ends, median) left 5.9 s of speech in 10 s of English enrollment. Against silero VAD on
# 300 clips per source (tse-benchmark-20261209 run, v2/qc/trim-probe.jsonl), trim_silence leaves a median 0.17 s of
# silence at the ends of VCTK clips (LibriSpeech 0.18 s, AISHELL 0.30 s) and cuts 23 ms of speech on average (at most
# 0.38 s, soft endings; LibriSpeech 30 ms, AISHELL 2 ms).
TRIM_ABOVE_FLOOR_DB = 8.0
TRIM_MARGIN = 0.15
# Registrations shorter than the client length: the recording is only this long and the client zero-pads it.
SHORT_REGISTRATION = {"len2": 2.0, "len3": 3.0, "len4": 4.0}
MAX_MIXTURE_SECONDS = 27.0
FADE_SECONDS = 0.03
# Interferer pauses between utterances: dense (near-continuous), medium and sparse talk, so the
# overlap with the target varies within a scenario; the realized overlap is recorded per sample.
GAP_PROFILES = [(0.2, 1.0), (0.2, 1.0), (1.0, 3.0), (2.5, 6.0)]
CONTINUOUS_SCHEDULES = ("burst", "enter", "leave", "short")
# A recorded registration has no speaker in the pool, so its hard negatives are interferers drawn from
# the test speakers whose embeddings are closest to the recording.
HARD_FILE_NEIGHBOURS = 10
# Handover (business batch 4, row 39): the owner says one sentence, pauses, then someone else says one,
# without overlap. Both sentences last 1.5-4 s, around the 2.6 s and 2.7 s of that case.
HANDOVER_SECONDS = (1.5, 4.0)
HANDOVER_START = (0.0, 0.5)
HANDOVER_PAUSE = (0.5, 2.0)
HANDOVER_TAIL = (0.3, 1.0)
HANDOVER_VARIANTS = ("same_open", "rand", "rev_same_open")
# Outputting the interferer's sentence must cost at least this character error rate, so the two
# sentences stay distinguishable beyond their shared opening.
HANDOVER_MIN_DISTANCE = 0.5
# Acoustic scenes of the TSE benchmark (split parameter ``room``), after RealSSA-Sim (Falcon, arXiv 2610.32749,
# Table 11): room size (m), RT60 (s) and the distance (m) from the microphone of the target and of every near-field
# interferer. All talkers of a sample stand in one room. Open air is the 50 x 50 x 20 m box with absorption 0.99
# that RealSSA uses for it. Impulse responses come from the image-source method (pyroomacoustics) at render time.
ROOM_SCENES = {
    "small": {"size": ((4.0, 6.0), (3.0, 5.0), (2.5, 3.0)), "rt60": (0.3, 0.6), "distance": (0.5, 1.5)},
    "medium": {"size": ((8.0, 15.0), (8.0, 12.0), (3.0, 4.0)), "rt60": (0.5, 0.9), "distance": (1.0, 2.5)},
    "large": {"size": ((20.0, 40.0), (15.0, 30.0), (4.0, 8.0)), "rt60": (1.0, 2.0), "distance": (1.0, 3.0)},
    "outdoor": {"size": ((50.0, 50.0), (50.0, 50.0), (20.0, 20.0)), "rt60": None, "distance": (1.0, 4.0)},
}
ROOM_MIC_HEIGHT = (1.2, 1.8)
ROOM_SPEAKER_HEIGHT = (1.0, 1.9)
ROOM_WALL_MARGIN = 0.5
OPEN_AIR_ABSORPTION = 0.99
# The measured RT60 of the target's response is brought within this fraction of the planned one.
RT60_TOLERANCE = 0.1
# Half-width of the direct-path window of a response (pyroomacoustics spreads a fractional delay over 81 taps).
DIRECT_HALF_WIDTH = 40


@dataclass(frozen=True)
class Utt:
    id: str
    speaker: str
    text: str
    duration: float
    path: str
    corpus: str = ""
    gender: str | None = None


@dataclass
class Track:
    role: str  # "target" or "interferer"
    speaker: str
    items: list = field(default_factory=list)  # [(Utt, start_seconds)]
    gain_db: float = 0.0
    rir: str | None = None


def rms(x):
    return float(np.sqrt(np.mean(np.square(x, dtype=np.float64)) + 1e-12))


def db(value):
    return 20.0 * math.log10(max(value, 1e-9))


def normalize_rms(x, dbfs=UTT_DBFS):
    return (x * (10.0 ** (dbfs / 20.0) / rms(x))).astype(np.float32)


def trim_leading_silence(w, sr=SAMPLE_RATE, threshold_db=-25.0, frame=0.02, min_frames=5):
    """Drop the frames before the first ``min_frames`` in a row within ``threshold_db`` of the loudest frame.

    A run, not a single frame, so a click or a breath before the speech is not taken for its start (one
    frame within 35 dB often started on the silence of a Common Voice recording).
    """
    step = int(sr * frame)
    n = len(w) // step
    if n == 0:
        return w
    levels = np.array([db(rms(w[i * step:(i + 1) * step])) for i in range(n)])
    loud = (levels > levels.max() + threshold_db).astype(int)
    runs = np.nonzero(np.convolve(loud, np.ones(min_frames, int), "valid") == min_frames)[0]
    return w[runs[0] * step:] if len(runs) else w


def trim_silence(w, sr=SAMPLE_RATE, above_floor_db=TRIM_ABOVE_FLOOR_DB, margin=TRIM_MARGIN, frame=0.02, min_frames=5):
    """``w`` without its leading and trailing silence, keeping ``margin`` seconds on each side for soft onsets and
    endings. The speech runs from the first to the last ``min_frames`` frames in a row more than ``above_floor_db``
    above the noise floor (the 10th-percentile frame level), at most 15 dB below the loudest frame. A threshold
    relative to the loudest frame alone (``trim_leading_silence``) keeps the whole silence of clips with a high floor:
    VCTK mic1 hums at -35 to -40 dBFS under speech that peaks at -14 to -18 dBFS."""
    step = int(sr * frame)
    n = len(w) // step
    if n < min_frames:
        return w
    levels = np.array([db(rms(w[i * step:(i + 1) * step])) for i in range(n)])
    loud = (levels > min(np.percentile(levels, 10) + above_floor_db, levels.max() - 15.0)).astype(int)
    runs = np.nonzero(np.convolve(loud, np.ones(min_frames, int), "valid") == min_frames)[0]
    if not len(runs):
        return w
    keep = int(margin * sr)
    return w[max(0, runs[0] * step - keep):(runs[-1] + min_frames) * step + keep]


def speech_bounds(w, sr=SAMPLE_RATE):
    """(start, end) in seconds of the speech in a clean utterance: the onset rule of ``trim_leading_silence``
    applied from both ends."""
    start = len(w) - len(trim_leading_silence(w, sr))
    end = len(trim_leading_silence(w[::-1], sr))
    return start / sr, max(start, end) / sr


def loudest_second(w, sr=SAMPLE_RATE, frame=0.02):
    """The one-second stretch of ``w`` with the most energy, on a ``frame`` grid: inside the speech even
    when the first second after the onset holds a pause."""
    if len(w) <= sr:
        return w
    step = int(sr * frame)
    energy = np.concatenate([[0.0], np.cumsum(w.astype(np.float64) ** 2)])
    start = int(np.argmax((energy[sr:] - energy[:-sr])[::step])) * step
    return w[start:start + sr]


# --- planning -------------------------------------------------------------


def _uniform(rng, bounds):
    return rng.uniform(bounds[0], bounds[1])


def fill_stream(rng, speaker_utts, total, gap, start_range=(0.0, 1.5)):
    """Back-to-back utterances of one speaker with random gaps until ``total``.

    The last utterance may run past ``total``; rendering truncates it.
    """
    items, now = [], _uniform(rng, start_range)
    used = set()
    while now < total:
        choices = [u for u in speaker_utts if u.id not in used] or speaker_utts
        utt = rng.choice(choices)
        used.add(utt.id)
        items.append((utt, now))
        now += utt.duration + _uniform(rng, gap)
    return items


def single_utterance(rng, utts, total, start_range):
    """One whole utterance that ends inside the segment: a VAD-cut segment holding a single short phrase."""
    start = _uniform(rng, start_range)
    fits = [u for u in utts if start + u.duration <= total]
    if not fits:
        raise PlanError("no interferer utterance fits the segment")
    return [(rng.choice(fits), start)]


def _place_target(rng, schedule, utts, total, others, gap=(0.2, 1.0)):
    """Target utterance placements for a schedule; always whole utterances."""

    def sequential(first, limit, gap, count):
        placed, now = [], first
        for utt in rng.sample(utts, min(count, len(utts))):
            if now + utt.duration > limit:
                break
            placed.append((utt, now))
            now += utt.duration + _uniform(rng, gap)
        return placed

    utts = [u for u in utts if u.duration <= total * 0.6]
    if not utts:
        raise PlanError("no target utterance fits the segment")
    if schedule == "full":
        return sequential(_uniform(rng, (0.0, 1.0)), total, gap, 12)
    if schedule == "burst":  # others talk throughout, target cuts in once or twice
        count = rng.choice([1, 1, 2])
        return sequential(_uniform(rng, (0.3 * total, 0.5 * total)), 0.85 * total, (0.4, 1.2), count)
    if schedule == "enter":  # target joins in the second half
        return sequential(_uniform(rng, (0.5 * total, 0.62 * total)), total, (0.2, 0.8), 3)
    if schedule == "leave":  # target speaks at the start, then stops
        return sequential(_uniform(rng, (0.0, 0.8)), 0.5 * total, (0.2, 0.8), 3)
    if schedule == "single":  # one whole sentence near the start, as in LibriSpeechMix
        utt = rng.choice(utts)
        return [(utt, _uniform(rng, (0.2, min(1.0, total - utt.duration))))]
    if schedule == "short":  # one very short utterance somewhere in the segment
        utt = rng.choice(utts)
        return [(utt, _uniform(rng, (0.2 * total, max(0.2 * total, total - utt.duration - 0.2))))]
    if schedule == "overlap":  # starts together with an interferer utterance
        anchors = [(u, s) for track in others for u, s in track.items
                   if u.duration >= 1.5 and s + u.duration < total]
        if not anchors:
            return []
        anchor, start = rng.choice(anchors)
        fit = [u for u in utts if u.duration <= anchor.duration] or utts
        utt = rng.choice(fit)
        return [(utt, min(start + _uniform(rng, (0.0, 0.4)), total - utt.duration - 0.05))]
    raise ValueError(f"unknown schedule: {schedule}")


def _alternate(rng, target_utts, interferer_utts, total):
    """Dialog-like turns, mostly non-overlapping; returns target track and others.

    Without ``target_utts`` only the interferers talk to each other (a dialogue played back nearby).
    """
    speakers = (["target"] if target_utts is not None else []) + list(interferer_utts)
    turns, now, last = [], _uniform(rng, (0.0, 0.5)), None
    while now < total - 1.0:
        order = [s for s in speakers if s != last]
        who = rng.choice(order)
        pool = target_utts if who == "target" else interferer_utts[who]
        utt = rng.choice([u for u in pool if now + u.duration <= total] or pool)
        if now + utt.duration > total:
            break
        turns.append((who, utt, now))
        now += utt.duration + _uniform(rng, (-0.2, 0.7))
        last = who
    target = [(u, s) for who, u, s in turns if who == "target"]
    others = {who: [] for who in interferer_utts}
    for who, u, s in turns:
        if who != "target":
            others[who].append((u, s))
    return target, others


# Japanese and Thai are written without spaces between words: compared by character like Chinese. A Thai
# character keeps its vowel and tone marks (combining, so not \w), which ``\W`` alone would strip. Korean is compared
# by syllable too: its space-separated units carry particles, and in a pool of many readers of the same sentences
# (Zeroth-Korean) another sentence opening with the same two units is nearly always the same sentence.
CHARACTER_LANGUAGES = {"zh", "ja", "ko", "th"}
_CHARACTER = re.compile(r"[^\W_][\u0E31\u0E34-\u0E3A\u0E47-\u0E4E\u3099\u309A]*")


def _plain(text, language="zh"):
    """Units the handover rules compare: characters without punctuation for zh / ja / ko / th, lower-cased words otherwise."""
    if language == "zh":
        return re.sub(r"\W", "", text)
    if language in CHARACTER_LANGUAGES:
        return _CHARACTER.findall(text.lower())
    return re.findall(r"[^\W_]+(?:'[^\W_]+)*", text.lower())


def same_opening(target, other, language="zh"):
    """The other sentence has the target's first two units (characters or words) among its own first four."""
    target, other = _plain(target, language), _plain(other, language)
    return len(target) >= 2 and any(other[i:i + 2] == target[:2] for i in range(min(len(other), 4) - 1))


def shares_no_opening(target, other, language="zh"):
    return not set(_plain(target, language)[:4]) & set(_plain(other, language)[:4])


def _edit_distance(a, b):
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (ca != cb)))
        previous = current
    return previous[-1]


def _distinguishable(target, other, language="zh"):
    target, other = _plain(target, language), _plain(other, language)
    return _edit_distance(target, other) >= HANDOVER_MIN_DISTANCE * len(target)


def handover_index(speakers, seconds=HANDOVER_SECONDS, language="zh"):
    """Sentences of the right length, indexed by every pair of adjacent units in their first four units."""
    fits = {s: [u for u in utts if seconds[0] <= u.duration <= seconds[1] and len(_plain(u.text, language)) >= 4]
            for s, utts in speakers.items()}
    by_opening = defaultdict(list)
    for speaker in sorted(fits):
        for utt in fits[speaker]:
            text = _plain(utt.text, language)
            for key in sorted({tuple(text[i:i + 2]) for i in range(3)}):
                by_opening[key].append(utt)
    targets = [u for s in sorted(fits) for u in fits[s]
               if any(o.speaker != u.speaker for o in by_opening[tuple(_plain(u.text, language)[:2])])]
    return {"fits": fits, "by_opening": dict(by_opening), "targets": targets}


def _plan_handover(rng, params, target_pool, plan):
    """One target sentence and one interferer sentence in turn, never overlapping.

    The draw does not depend on the variant, so the three variants of a pair share the target sentence,
    the interferer, the timing and the gain; only the interferer's sentence or the order changes.
    """
    variant = params["handover"]
    if variant not in HANDOVER_VARIANTS:
        raise ValueError(f"unknown handover variant: {variant}")
    seconds = tuple(params.get("handover_seconds", HANDOVER_SECONDS))
    language = params.get("language", "zh")
    index = target_pool.setdefault("_handover", {}).get(seconds)
    if index is None:
        index = target_pool["_handover"][seconds] = handover_index(target_pool["speakers"], seconds, language)
    if not index["targets"]:
        raise ValueError("no sentence pair opens the same way in this pool")
    target = rng.choice(index["targets"])
    partner = rng.choice(index["by_opening"][tuple(_plain(target.text, language)[:2])])
    if partner.speaker == target.speaker or not _distinguishable(target.text, partner.text, language):
        raise PlanError("no same-opening sentence from another speaker")
    controls = [u for u in index["fits"][partner.speaker]
                if shares_no_opening(target.text, u.text, language) and _distinguishable(target.text, u.text, language)]
    if not controls:
        raise PlanError("the interferer has no sentence with a different opening")
    control = min(controls, key=lambda u: (abs(u.duration - partner.duration), u.id))
    start, pause = _uniform(rng, HANDOVER_START), _uniform(rng, HANDOVER_PAUSE)
    gain = -_uniform(rng, params.get("sir_db", (-3.0, 3.0))) + rng.uniform(-2.0, 2.0)
    tail = _uniform(rng, HANDOVER_TAIL)

    other = control if variant == "rand" else partner
    first, second = (other, target) if variant == "rev_same_open" else (target, other)
    second_start = start + first.duration + pause
    placed = {first.id: start, second.id: second_start}
    plan["total"] = round(second_start + second.duration + tail, 3)
    plan["target_speaker"] = target.speaker
    plan["tracks"] = [Track("target", target.speaker, [(target, placed[target.id])], 0.0),
                      Track("interferer", other.speaker, [(other, placed[other.id])], gain_db=gain)]
    plan["target_overlap_ratio"] = 0.0
    plan["handover"] = {"variant": variant, "pause_s": round(pause, 3), "same_opening": other is partner}


def overlap_ratio(target_items, other_tracks):
    """Fraction of target-utterance time during which any interferer utterance is active."""
    covered = total = 0.0
    spans = sorted((s, s + u.duration) for t in other_tracks for u, s in t.items)
    merged = []
    for a, b in spans:
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    for utt, start in target_items:
        end = start + utt.duration
        total += utt.duration
        covered += sum(max(0.0, min(end, b) - max(start, a)) for a, b in merged)
    return covered / total if total else 0.0


def plan_scene(rng, params, pools, similarity=None):
    """Choose speakers, utterances, timings and degradations for one sample.

    ``pools`` maps a pool name to ``{"speakers": {speaker: [Utt]}, "short": {speaker: [Utt]}}``.
    ``similarity(a, b)`` is the speaker-embedding cosine, only used for hard negatives.

    Three independent random streams keep paired scenarios comparable: the scene (speakers,
    timings, gains) never depends on the enrollment condition or on the background, so two splits
    that differ only in those share the same scene when they share a seed.
    """
    kind = params["kind"]
    scene = random.Random(rng.getrandbits(64))
    enroll = random.Random(rng.getrandbits(64))
    background = random.Random(rng.getrandbits(64))
    floors = random.Random(rng.getrandbits(64))  # its own stream: floors do not depend on rooms or noise
    plan = {"kind": kind, "params": params, "tracks": []}
    target_pool = pools[params.get("target_pool", "mixed")]
    if params.get("schedule") == "handover":  # the segment ends after the second sentence
        _plan_handover(scene, params, target_pool, plan)
        used = {u.id for t in plan["tracks"] for u, _ in t.items}
        plan["enroll_utt"] = _enroll_utt(enroll, target_pool["speakers"][plan["target_speaker"]], used)
        _plan_enrollment(enroll, params, pools, target_pool, plan, plan["target_speaker"])
        _plan_floors(floors, params, plan, pools)
        return plan
    plan["total"] = round(_uniform(scene, params["duration"]), 3)
    total = plan["total"]
    interferer_pool = pools[params.get("interferer_pool", params.get("target_pool", "mixed"))]
    if kind == "nonspeech":
        enroll_speaker = enroll.choice(sorted(target_pool["speakers"]))
        plan["enroll_speaker"] = enroll_speaker
        plan["enroll_utt"] = _enroll_utt(enroll, target_pool["speakers"][enroll_speaker], [])
        _plan_recorded_enrollment(params, pools, plan)
        plan["noise"] = {**plan_noise(background, params["noise"]["kind"], pools),
                         "level_dbfs": round(_uniform(background, params["noise"].get("level_dbfs", (-35.0, -20.0))), 2)}
        _plan_enrollment(enroll, params, pools, target_pool, plan, enroll_speaker)
        _plan_floors(floors, params, plan, pools)
        return plan

    k = params["k"]
    k = scene.choice(k) if isinstance(k, list) else k
    speaker_utts = target_pool["short"] if params.get("schedule") == "short" else target_pool["speakers"]
    target = scene.choice(sorted(speaker_utts)) if kind == "pos" else None
    taken = {_person(target)} if target else set()
    candidates = [s for s in sorted(interferer_pool["speakers"]) if _person(s) not in taken]
    single_short = params.get("interferer_utts") == "single_short"  # each interferer says one short phrase
    if single_short:
        candidates = [s for s in candidates if s in interferer_pool["short"]]
    file_key = f"file:{params['enroll_file']}" if params.get("enroll_file") else None
    if kind == "neg" and params.get("hard") and file_key:
        if similarity is None:
            raise ValueError("hard negatives need speaker embeddings")
        candidates = sorted(candidates, key=lambda s: -similarity(file_key, s))[:HARD_FILE_NEIGHBOURS]
    interferers = scene.sample(candidates, k)
    if kind == "neg":  # the enrollment speaker is absent from the mixture
        if params.get("hard") and file_key:  # cosine of the closest interferer to the recording
            plan["hard_cosine"] = round(max(float(similarity(file_key, s)) for s in interferers), 4)
        elif params.get("hard"):
            if similarity is None:
                raise ValueError("hard negatives need speaker embeddings")
            anchor = enroll.choice(interferers)
            ranked = sorted((s for s in sorted(target_pool["speakers"])
                             if s != anchor and s not in interferers),
                            key=lambda s: -similarity(anchor, s))
            target = ranked[enroll.randrange(min(5, len(ranked)))]
            plan["hard_anchor"] = anchor
            plan["hard_cosine"] = round(float(similarity(anchor, target)), 4)
        elif not params.get("enroll_file"):
            present = {_person(s) for s in interferers}
            target = enroll.choice([s for s in sorted(target_pool["speakers"]) if _person(s) not in present])
    plan["target_speaker"] = target
    if kind == "neg":
        _plan_recorded_enrollment(params, pools, plan)

    interferer_tracks = []
    gap = params.get("interferer_gap")
    if gap is None:
        gap = (0.0, 0.5) if params.get("schedule") in CONTINUOUS_SCHEDULES else scene.choice(GAP_PROFILES)
    plan["interferer_gap"] = list(gap)
    sir = params.get("sir_db", (-3.0, 3.0))
    if params.get("interferer_schedule") == "dialogue":  # the interferers take turns, like the cast of a film
        _, turns = _alternate(scene, None, {s: interferer_pool["speakers"][s] for s in interferers}, total)
    for speaker in interferers:
        start = params.get("interferer_start", (0.0, 1.5))
        if params.get("interferer_schedule") == "dialogue":
            items = turns[speaker]
        elif single_short:
            items = single_utterance(scene, interferer_pool["short"][speaker], total, start)
        else:
            items = fill_stream(scene, interferer_pool["speakers"][speaker], total, gap, start)
        interferer_tracks.append(Track("interferer", speaker, items,
                                       gain_db=-_uniform(scene, sir) + scene.uniform(-2.0, 2.0)))
    target_track = Track("target", target, [], 0.0)
    if kind == "pos":
        schedule = params.get("schedule", "full")
        if schedule == "alternate":
            target_items, others = _alternate(
                scene, speaker_utts[target],
                {t.speaker: interferer_pool["speakers"][t.speaker] for t in interferer_tracks}, total)
            for track in interferer_tracks:
                track.items = others[track.speaker]
        else:
            target_gap = params.get("target_gap") or scene.choice(GAP_PROFILES)
            plan["target_gap"] = list(target_gap)
            target_items = _place_target(scene, schedule, speaker_utts[target], total, interferer_tracks, target_gap)
        if not target_items or any(
                start < 0 or start + utt.duration > total + 1e-6 for utt, start in target_items):
            raise PlanError("no target placement")
        target_track.items = target_items
        if params.get("max_talkers"):
            interferer_tracks = limit_talkers(target_items, interferer_tracks, params["max_talkers"])
        plan["target_overlap_ratio"] = round(overlap_ratio(target_items, interferer_tracks), 3)
        plan["tracks"].append(target_track)
    elif params.get("max_talkers"):
        interferer_tracks = limit_talkers([], interferer_tracks, params["max_talkers"])
    plan["tracks"].extend(interferer_tracks)

    if "enroll_file" not in plan:
        used = {u.id for t in plan["tracks"] for u, _ in t.items}
        # enroll_pool: the same speaker's utterances in another pool (e.g. the other language); the scene stream is
        # untouched, so a split pairs with its same-pool twin on identical scenes.
        enroll_pool = pools[params["enroll_pool"]] if params.get("enroll_pool") else target_pool
        if target not in enroll_pool["speakers"]:
            raise PlanError(f"{target} has no utterances in enroll_pool {params.get('enroll_pool')}")
        if params.get("enroll_session"):  # same / other: from the target's recording session or from another one
            enroll_pool = {"speakers": {target: _session_utts(enroll, params["enroll_session"], enroll_pool, target)}}
        plan["enroll_utt"] = _enroll_utt(enroll, enroll_pool["speakers"][target], used)
        _plan_enrollment(enroll, params, pools, enroll_pool, plan, target)
    if params.get("room"):
        _plan_room(background, params["room"], plan)
    elif isinstance(params.get("rir"), dict):
        _plan_role_rirs(background, params["rir"], plan, pools)
    elif params.get("rir"):
        pool = pools.get("__rir_pools__", {}).get(params["rir"]) if isinstance(params["rir"], str) else None
        plan["rir_pool"] = params["rir"] if pool else "all"
        for track in plan["tracks"]:
            track.rir = background.choice(pool or pools["__rirs__"])
    if params.get("noise"):
        plan["noise"] = {**plan_noise(background, params["noise"]["kind"], pools),
                         "snr_db": round(_uniform(background, params["noise"]["snr_db"]), 2)}
    _plan_floors(floors, params, plan, pools)
    return plan


def _plan_role_rirs(rng, spec, plan, pools):
    """Room responses per role: ``{target: pool|null, interferer: pool|null, share: bool}``.

    A null role stays dry. Without ``share`` every reverberant track gets a different response
    (drawn without replacement per pool); with ``share`` they all use one response, as if they
    sat at the same spot in the room.
    """
    wet = {}
    for track in plan["tracks"]:
        pool_name = spec.get(track.role)
        if pool_name:
            wet.setdefault(pool_name, []).append(track)
    if spec.get("share") and len(wet) > 1:
        raise PlanError("a shared room response needs one pool")
    for pool_name, tracks in wet.items():
        pool = pools["__rir_pools__"][pool_name]
        if spec.get("share"):
            chosen = [rng.choice(pool)] * len(tracks)
        else:
            chosen = rng.sample(pool, len(tracks)) if len(pool) >= len(tracks) else [rng.choice(pool) for _ in tracks]
        for track, path in zip(tracks, chosen):
            track.rir = path
    plan["rir_roles"] = {"target": spec.get("target") or "dry", "interferer": spec.get("interferer") or "dry",
                         "share": bool(spec.get("share"))}


def limit_talkers(target_items, interferer_tracks, most):
    """Drop interferer utterances, in start order, that would make more than ``most`` people talk at once.

    The target always keeps every utterance; tracks left without an utterance are removed.
    """
    kept = [(s, s + u.duration) for u, s in target_items]
    keep = {id(t): [] for t in interferer_tracks}
    for track, utt, start in sorted(((t, u, s) for t in interferer_tracks for u, s in t.items), key=lambda x: x[2]):
        end = start + utt.duration
        inside = [(a, b) for a, b in kept if a < end and start < b]
        points = [start] + [a for a, _ in inside if a > start]
        if max((sum(a <= p < b for a, b in inside) for p in points), default=0) + 1 > most:
            continue
        kept.append((start, end))
        keep[id(track)].append((utt, start))
    out = []
    for track in interferer_tracks:
        if keep[id(track)]:
            track.items = keep[id(track)]
            out.append(track)
    return out


def _plan_room(rng, name, plan):
    """Room size, RT60 and positions (microphone, then one talker per track) for a ``ROOM_SCENES`` scene."""
    spec = ROOM_SCENES[name]
    size = [round(_uniform(rng, r), 2) for r in spec["size"]]
    rt60 = round(_uniform(rng, spec["rt60"]), 3) if spec["rt60"] else None

    def inside(p):
        return all(ROOM_WALL_MARGIN <= p[i] <= size[i] - ROOM_WALL_MARGIN for i in (0, 1))

    for _ in range(50):
        mic = [round(rng.uniform(ROOM_WALL_MARGIN, size[i] - ROOM_WALL_MARGIN), 2) for i in (0, 1)]
        mic.append(round(_uniform(rng, ROOM_MIC_HEIGHT), 2))
        sources, distances = [], []
        for _track in plan["tracks"]:
            for _ in range(50):
                distance, height = _uniform(rng, spec["distance"]), _uniform(rng, ROOM_SPEAKER_HEIGHT)
                if distance <= abs(height - mic[2]):
                    continue
                flat, angle = math.sqrt(distance ** 2 - (height - mic[2]) ** 2), rng.uniform(0.0, 2 * math.pi)
                p = [round(mic[0] + flat * math.cos(angle), 2), round(mic[1] + flat * math.sin(angle), 2),
                     round(height, 2)]
                if inside(p):
                    sources.append(p)
                    distances.append(round(math.dist(p, mic), 2))
                    break
            else:
                break
        if len(sources) == len(plan["tracks"]):
            break
    else:
        raise PlanError("the talkers do not fit in the room")
    plan["room"] = {"scene": name, "size": size, "rt60": rt60, "mic": mic, "sources": sources,
                    "distances": distances}


def schroeder_rt60(h, sr=SAMPLE_RATE):
    """RT60 from the energy decay curve: three times the -5 to -25 dB decay time (T20)."""
    h = np.asarray(h, dtype=np.float64)
    h = h[int(np.argmax(np.abs(h))):]
    energy = np.cumsum((h ** 2)[::-1])[::-1]
    edc = 10 * np.log10(energy / energy[0] + 1e-20)
    below5, below25 = np.flatnonzero(edc <= -5), np.flatnonzero(edc <= -25)
    return float("nan") if not len(below5) or not len(below25) else 3 * (below25[0] - below5[0]) / sr


def room_responses(room):
    """(one impulse response per track, measured RT60 of the target's) for a planned room.

    The image-source absorption is set from the planned RT60 by Sabine's formula, then rescaled (at most 4 times)
    until the measured RT60 of the first track is within ``RT60_TOLERANCE`` of it.
    """
    import pyroomacoustics as pra

    def compute(rt60):
        if rt60 is None:
            material, order = pra.Material(OPEN_AIR_ABSORPTION), 3
        else:
            absorption, order = pra.inverse_sabine(rt60, room["size"])
            material = pra.Material(min(absorption, 1.0))
        shoebox = pra.ShoeBox(room["size"], fs=SAMPLE_RATE, materials=material, max_order=order)
        for p in room["sources"]:
            shoebox.add_source(p)
        shoebox.add_microphone(room["mic"])
        shoebox.compute_rir()
        return [np.asarray(shoebox.rir[0][i], dtype=np.float32) for i in range(len(room["sources"]))]

    target = room["rt60"]
    if target is None:
        rirs = compute(None)
        return rirs, round(schroeder_rt60(rirs[0]), 3)
    setting = target
    for _ in range(4):
        rirs = compute(setting)
        measured = schroeder_rt60(rirs[0])
        if abs(measured - target) <= RT60_TOLERANCE * target:
            break
        setting *= target / measured
    return rirs, round(measured, 3)


def direct_image(w, rir, tail=0.4):
    """Direct-path part of ``apply_rir(w, rir)``: same delay and scale, without the reflections."""
    from scipy.signal import fftconvolve

    ir = rir / (np.abs(rir).max() + 1e-9)
    peak = int(np.argmax(np.abs(ir)))
    direct = np.zeros_like(ir)
    direct[max(0, peak - DIRECT_HALF_WIDTH): peak + DIRECT_HALF_WIDTH + 1] = \
        ir[max(0, peak - DIRECT_HALF_WIDTH): peak + DIRECT_HALF_WIDTH + 1]
    full = fftconvolve(w, ir)[: len(w) + int(tail * SAMPLE_RATE)]
    out = fftconvolve(w, direct)[: len(w) + int(tail * SAMPLE_RATE)]
    return (out * (rms(w) / rms(full))).astype(np.float32)


def _plan_recorded_enrollment(params, pools, plan):
    """A real registration recording as the enrollment of an absent target (``enroll_file``)."""
    name = params.get("enroll_file")
    if name:
        path = pools["__enroll_files__"][name]
        plan["enroll_file"] = {"id": name, "path": path}
        plan["enroll_utt"] = Utt(f"file:{name}", f"file:{name}", "", ENROLL_SECONDS, path)
        plan["target_speaker"] = f"file:{name}"
        plan["params"] = {**params, "enroll": "file"}


def _plan_floors(rng, params, plan, pools):
    """Drawn last from the background stream, so a floor never changes an existing scene."""
    spec = params.get("noise_floor")
    if spec:
        plan["floor"] = {"mix": plan_floor(rng, spec, pools), "enroll": plan_floor(rng, spec, pools)}
    gain = params.get("mix_gain_db")
    if gain is not None:
        plan["mix_gain_db"] = round(_uniform(rng, gain if isinstance(gain, list) else [gain, gain]), 2)


def _plan_enrollment(rng, params, pools, target_pool, plan, speaker):
    """Resources the enrollment condition needs, drawn at plan time so rendering is deterministic."""
    cond = params.get("enroll", "clean")
    if cond == "reverb":
        pool = pools["__rir_pools__"][params["enroll_rir_pool"]] if params.get("enroll_rir_pool") else pools["__rirs__"]
        plan["enroll_rir"] = rng.choice(pool)
    elif cond == "noise10":
        plan["enroll_noise"] = plan_noise(rng, "musan_noise", pools)
    elif cond in ("contam10", "contam0"):
        others = [s for s in sorted(target_pool["speakers"]) if s != speaker]
        voiced = [u for u in target_pool["speakers"][rng.choice(others)] if u.duration >= ENROLL_SECONDS]
        plan["enroll_other"] = rng.choice(voiced)
    elif cond == "long":  # never an utterance of the mixture, so the enrollment cannot give the answer away
        used = {u.id for t in plan["tracks"] for u, _ in t.items} | {plan["enroll_utt"].id}
        rest = [u for u in target_pool["speakers"][speaker] if u.id not in used]
        rng.shuffle(rest)
        need, extra = params["enroll_long_seconds"] - plan["enroll_utt"].duration, []
        for utt in rest:
            if need <= 0:
                break
            gap = round(rng.uniform(*ENROLL_LONG_GAP), 3)
            extra.append((utt, gap))
            need -= gap + utt.duration
        if need > 0:
            raise PlanError("not enough speech for a long enrollment")
        plan["enroll_extra"] = extra
    if params.get("enroll_store_seconds") and cond != "long" and "enroll_file" not in plan:
        _plan_stored_enrollment(rng, params["enroll_store_seconds"], target_pool, plan, speaker,
                                params.get("enroll_trim_silence", False))


def _more_speech(rng, utts, have, seconds):
    """Utterances (with the pause before each) that bring ``have`` seconds of speech up to ``seconds``."""
    utts = list(utts)
    rng.shuffle(utts)
    extra, need = [], seconds - have
    for utt in utts:
        if need <= 0:
            break
        gap = round(rng.uniform(*ENROLL_LONG_GAP), 3)
        extra.append((utt, gap))
        need -= gap + utt.duration
    return extra


def _plan_stored_enrollment(rng, seconds, target_pool, plan, speaker, trim=False):
    used = {u.id for t in plan["tracks"] for u, _ in t.items} | {plan["enroll_utt"].id}
    rest = [u for u in target_pool["speakers"][speaker] if u.id not in used]
    plan["enroll_store_seconds"] = seconds
    if trim:  # rendering keeps the utterances that fit once trimmed (_trimmed_run)
        plan["enroll_trim_silence"] = True
    plan["enroll_extra"] = _more_speech(rng, rest, plan["enroll_utt"].duration, seconds * (2 if trim else 1))
    if "enroll_other" in plan:  # the contaminating voice covers the whole stored enrollment too
        other = plan["enroll_other"]
        rest = [u for u in target_pool["speakers"][other.speaker] if u.id != other.id]
        plan["enroll_other_extra"] = _more_speech(rng, rest, other.duration, seconds)


def _person(speaker):
    """The speaker behind a pool key; pools split by recording session key them ``speaker#session``."""
    return speaker.split("#", 1)[0] if speaker else speaker


def _session_utts(rng, mode, pool, target):
    """The target speaker's utterances from the target's own session (``same``) or from one other session."""
    if mode == "same":
        return pool["speakers"][target]
    if mode != "other":
        raise ValueError(f"unknown enroll_session: {mode}")
    others = [s for s in sorted(pool["speakers"]) if _person(s) == _person(target) and s != target]
    if not others:
        raise PlanError(f"{target} has no other session")
    return pool["speakers"][rng.choice(others)]


class PlanError(ValueError):
    """The drawn speakers could not satisfy the scene; the caller redraws."""


def _enroll_utt(rng, utts, used):
    longer = [u for u in utts if u.duration >= ENROLL_SECONDS + 0.5 and u.id not in used]
    if not longer:
        raise PlanError("no enrollment utterance")
    return rng.choice(longer)


# --- rendering ------------------------------------------------------------


def _speech_run(first, extra, load, limit):
    pieces = [first]
    for utt, gap in extra:
        pieces += [np.zeros(int(gap * SAMPLE_RATE), np.float32), normalize_rms(load(utt))]
    return np.concatenate(pieces)[:limit]


def _trimmed_run(plan, first, load, limit):
    """``_speech_run`` with every utterance trimmed (``trim_silence``). The planned utterances that no longer fit are
    dropped from the plan, so the record lists only what the enrollment holds."""
    pieces, kept = [trim_silence(first)], []
    length = len(pieces[0])
    for utt, gap in plan["enroll_extra"]:
        if length >= limit:
            break
        piece = trim_silence(normalize_rms(load(utt)))
        pieces += [np.zeros(int(gap * SAMPLE_RATE), np.float32), piece]
        length += int(gap * SAMPLE_RATE) + len(piece)
        kept.append((utt, gap))
    plan["enroll_extra"] = kept
    return np.concatenate(pieces)[:limit]


def _stored_enrollment(plan, cond, w, load, load_rir, load_noise):
    """The planned condition applied to the whole stored enrollment (before the floor)."""
    limit = int(plan["enroll_store_seconds"] * SAMPLE_RATE)
    if plan.get("enroll_trim_silence"):
        base = _trimmed_run(plan, w, load, limit)
    else:
        base = _speech_run(w, plan["enroll_extra"], load, limit)
    m = len(base)
    if cond == "clean":
        return base
    if cond in SHORT_REGISTRATION:
        return base[: int(SHORT_REGISTRATION[cond] * SAMPLE_RATE)]
    if cond == "short1":  # one second of speech in a recording as long as the others
        voiced = loudest_second(w)
        return np.pad(voiced, (0, m - len(voiced)))
    if cond == "lead_silence":
        speech = _speech_run(trim_leading_silence(w), plan["enroll_extra"], load, limit)
        return np.concatenate([np.zeros(int(1.5 * SAMPLE_RATE), np.float32), speech])[:m]
    if cond == "lp4k":
        from scipy.signal import butter, sosfilt

        return sosfilt(butter(8, 4000, "low", fs=SAMPLE_RATE, output="sos"), base).astype(np.float32)
    if cond == "noise10":
        spec = plan["enroll_noise"]
        return add_noise(base, load_noise(spec["kind"], spec["file"]), 10.0, spec["offset"]).astype(np.float32)
    if cond == "reverb":
        return apply_rir(base, load_rir(plan["enroll_rir"]))[:m]
    if cond in ("contam10", "contam0"):
        other = _speech_run(normalize_rms(load(plan["enroll_other"])), plan["enroll_other_extra"], load, m)
        sir = 10.0 if cond == "contam10" else 0.0
        return (base + np.pad(other, (0, m - len(other))) * 10.0 ** (-sir / 20.0)).astype(np.float32)
    if cond == "quiet":  # the gain comes after the floor (render_enrollment): the whole recording is quieter
        return base
    raise ValueError(f"unknown enrollment condition: {cond}")


def speech_dbfs(w, sr=SAMPLE_RATE):
    """RMS level of the speech in a clean utterance (between its ``speech_bounds``)."""
    a, b = speech_bounds(w, sr)
    seg = w[int(a * sr):int(b * sr)]
    return db(rms(seg if len(seg) else w))


def _source_level(plan, stored, load):
    """The (normalized) stored enrollment moved by the level difference of the source recordings: enrollment
    sentence minus the target's sentences, as a real enrollment from another session would differ. Peaks are kept
    below full scale; ``plan["enroll_level_db"]`` holds the gain actually applied."""
    target = next(t for t in plan["tracks"] if t.role == "target")
    diff = speech_dbfs(load(plan["enroll_utt"])) - float(np.mean([speech_dbfs(load(u)) for u, _ in target.items]))
    gain = 10.0 ** (diff / 20.0)
    peak = float(np.abs(stored).max()) * gain
    if peak > 0.89:
        gain *= 0.89 / peak
    plan["enroll_level_db"] = round(20.0 * math.log10(gain), 2)
    return (stored * gain).astype(np.float32)


def apply_rir(w, rir, tail=0.4):
    """Convolve with a room response and keep the dry level; the tail is kept."""
    from scipy.signal import fftconvolve

    ir = rir / (np.abs(rir).max() + 1e-9)
    out = fftconvolve(w, ir)[: len(w) + int(tail * SAMPLE_RATE)]
    return (out * (rms(w) / rms(out))).astype(np.float32)


def _fit(noise, n, offset):
    """``n`` samples of ``noise`` starting at fraction ``offset`` of the slack; loops short files."""
    if len(noise) < n:
        noise = np.tile(noise, n // len(noise) + 1)
    return noise[int(offset * (len(noise) - n)):][:n]


def add_noise(signal, noise, snr_db, offset):
    segment = _fit(noise, len(signal), offset)
    scale = rms(signal) / rms(segment) * 10.0 ** (-snr_db / 20.0)
    return signal + segment * scale


def plan_floor(rng, spec, pools):
    """Noise floor for one waveform: real recordings always have one, digital silence does not.

    ``spec['kinds']`` maps a kind to a weight (a list means equal weights). ``white`` and ``pink``
    are synthetic; ``real`` draws one of ``spec['real_pools']``; any other name is a prepared noise
    pool (``wham``, ``dns5_audioset``, ...). Only steady clips are used as a floor.
    """
    kinds = spec.get("kinds", ["white", "pink"])
    kinds = {k: 1.0 for k in kinds} if isinstance(kinds, list) else dict(kinds)
    kind = rng.choices(sorted(kinds), weights=[kinds[k] for k in sorted(kinds)])[0]
    out = {"kind": kind, "dbfs": round(_uniform(rng, spec["dbfs"]), 2), "seed": rng.getrandbits(32)}
    if kind in ("white", "pink"):
        return out
    names = spec.get("real_pools", []) if kind == "real" else [kind]
    available = [n for n in names if pools["__noise__"].get(n + "_stationary")]
    if not available:
        raise ValueError(f"no steady noise clips for floor kind {kind!r}")
    pool = rng.choice(available)
    out.update(pool=pool, file=rng.choice(pools["__noise__"][pool + "_stationary"]), offset=round(rng.random(), 4))
    return out


def floor_noise(n, spec, load_noise=None):
    """``n`` samples of floor noise at ``spec['dbfs']`` RMS."""
    if "file" in spec:
        return normalize_rms(_fit(load_noise(spec["pool"], spec["file"]), n, spec["offset"]).astype(np.float32),
                             spec["dbfs"])
    g = np.random.default_rng(spec["seed"])
    noise = g.standard_normal(n)
    if spec["kind"] == "pink":
        spectrum = np.fft.rfft(noise)
        spectrum[1:] /= np.sqrt(np.arange(1, len(spectrum)))
        noise = np.fft.irfft(spectrum, n)
    elif spec["kind"] != "white":
        raise ValueError(f"unknown floor kind: {spec['kind']}")
    return normalize_rms(noise.astype(np.float32), spec["dbfs"])


def apply_floor(w, spec, load_noise=None):
    return w if spec is None else (w + floor_noise(len(w), spec, load_noise)).astype(np.float32)


# --- recording-chain effects on the speech mixture (before the noise floor) ---


def mulaw(w, mu=255.0):
    """8-bit mu-law companding, as in telephony."""
    y = np.sign(w) * np.log1p(mu * np.abs(w)) / np.log1p(mu)
    q = np.round(y * 127) / 127
    return (np.sign(q) * ((1 + mu) ** np.abs(q) - 1) / mu).astype(np.float32)


def apply_effect(w, effect):
    if effect is None:
        return w
    if effect == "lp3400":
        from scipy.signal import butter, sosfilt

        return sosfilt(butter(8, 3400, "low", fs=SAMPLE_RATE, output="sos"), w).astype(np.float32)
    if effect == "mulaw":
        return mulaw(w)
    if effect == "clip":  # hard saturation of an over-driven microphone, set by the gain
        return np.clip(w, -0.9, 0.9).astype(np.float32)
    raise ValueError(f"unknown mixture effect: {effect}")


def plan_noise(rng, kind, pools):
    """Noise file and crop offset for one use; ``quiet`` is generated at render time."""
    files = pools["__noise__"].get(kind)
    return {"kind": kind, "file": rng.choice(files) if files else None, "offset": round(rng.random(), 4)}


def render_mixture(plan, load, load_rir, load_noise, references=None):
    """Mixture waveform (float32) for a planned scene.

    ``references`` (a dict) receives the target alone, scaled exactly as in the mixture, without noise or floor:
    ``target_reverb`` through its room response as heard at the microphone, ``target_direct`` the direct path only
    (both equal the dry speech when the target has no room response). Left empty when the target is absent.
    """
    total = int(plan["total"] * SAMPLE_RATE)
    floor = (plan.get("floor") or {}).get("mix")
    if plan["kind"] == "nonspeech":
        spec = plan["noise"]
        segment = _fit(load_noise(spec["kind"], spec["file"]), total, spec["offset"])
        return apply_floor(normalize_rms(segment.astype(np.float32), spec["level_dbfs"]), floor, load_noise)
    rooms = None
    if plan.get("room"):
        rooms, plan["room"]["rt60_measured"] = room_responses(plan["room"])
    want = references is not None and any(t.role == "target" for t in plan["tracks"])
    if want and plan["params"].get("mix_effect"):
        raise ValueError("target references are not defined through a mixture effect")
    mix = np.zeros(total + int(0.4 * SAMPLE_RATE), dtype=np.float32)
    reverb, direct = (np.zeros_like(mix), np.zeros_like(mix)) if want else (None, None)

    def place(w, start, gain_db):
        w = w * 10.0 ** (gain_db / 20.0)
        begin = int(start * SAMPLE_RATE)
        end = min(begin + len(w), total)
        if end <= begin:
            return None
        truncated = end - begin < len(w)
        w = w[: end - begin].copy()
        if truncated:
            fade = min(len(w), int(FADE_SECONDS * SAMPLE_RATE))
            w[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
        return begin, end, w

    for i, track in enumerate(plan["tracks"]):
        rir = rooms[i] if rooms is not None else (load_rir(track.rir) if track.rir else None)
        for utt, start in track.items:
            dry = normalize_rms(load(utt))
            placed = place(apply_rir(dry, rir) if rir is not None else dry, start, track.gain_db)
            if placed is None:
                continue
            begin, end, w = placed
            mix[begin:end] += w
            if want and track.role == "target":
                reverb[begin:end] += w
                direct[begin:end] += place(direct_image(dry, rir) if rir is not None else dry, start,
                                           track.gain_db)[2]
    mix = mix[:total]
    spec = plan.get("noise")
    if spec:
        mix = add_noise(mix, load_noise(spec["kind"], spec["file"]), spec["snr_db"], spec["offset"])
    peak = np.abs(mix).max()
    mix = (mix * (0.5 / peak)).astype(np.float32) if peak > 0 else mix
    gain = 10.0 ** (plan.get("mix_gain_db", 0.0) / 20.0)
    if want:
        scale = (0.5 / peak if peak > 0 else 1.0) * gain
        references["target_reverb"] = (reverb[:total] * scale).astype(np.float32)
        references["target_direct"] = (direct[:total] * scale).astype(np.float32)
    mix = apply_effect(mix * gain, plan["params"].get("mix_effect"))
    return apply_floor(mix, floor, load_noise)


def render_enrollment(plan, load, load_rir, load_noise):
    """(waveform, condition) for the planned enrollment utterance.

    The ``clean`` condition keeps the whole utterance, as a deployed client would
    send it; every degraded condition is exactly 3 s, the length the model consumes.
    With ``enroll_store_seconds`` every condition keeps the stored length instead
    (``_stored_enrollment``), and the short registrations keep their own length.
    """
    cond = plan["params"].get("enroll", "clean")
    floor = (plan.get("floor") or {}).get("enroll")
    utt = plan["enroll_utt"]
    n = int(ENROLL_SECONDS * SAMPLE_RATE)
    if cond == "file":  # a recorded registration is used as it is
        w = load(utt).astype(np.float32)
        store = plan["params"].get("enroll_store_seconds")
        if store:  # as long as the recording, up to the stored length (the earlier ones are exactly 3 s)
            return apply_floor(w[: int(store * SAMPLE_RATE)], floor, load_noise)
        return apply_floor(np.pad(w[:n], (0, max(0, n - len(w)))), floor, load_noise)
    w = normalize_rms(load(utt))
    if plan.get("enroll_store_seconds"):
        stored = _stored_enrollment(plan, cond, w, load, load_rir, load_noise)
        if plan["params"].get("enroll_level") == "source":
            stored = _source_level(plan, stored, load)
        stored = apply_floor(stored, floor, load_noise)
        if cond == "quiet":  # a low-gain recording: speech and floor 25 dB down together, the SNR of clean
            stored = (stored * QUIET_GAIN).astype(np.float32)
        return stored
    if cond == "clean":
        return apply_floor(w, floor, load_noise)
    if cond == "long":
        pieces = [trim_leading_silence(w)]
        for extra, gap in plan["enroll_extra"]:
            pieces += [np.zeros(int(gap * SAMPLE_RATE), np.float32), normalize_rms(load(extra))]
        seg = np.concatenate(pieces)[: int(plan["params"]["enroll_long_seconds"] * SAMPLE_RATE)]
        return apply_floor(seg, floor, load_noise)
    voiced = trim_leading_silence(w)
    if cond == "short1":
        seg = loudest_second(w)
    elif cond == "lead_silence":
        seg = np.concatenate([np.zeros(int(1.5 * SAMPLE_RATE), np.float32), voiced[: int(1.5 * SAMPLE_RATE)]])
    elif cond == "lp4k":
        from scipy.signal import butter, sosfilt

        seg = sosfilt(butter(8, 4000, "low", fs=SAMPLE_RATE, output="sos"), w[:n]).astype(np.float32)
    elif cond == "noise10":
        spec = plan["enroll_noise"]
        seg = add_noise(w[:n], load_noise(spec["kind"], spec["file"]), 10.0, spec["offset"])
    elif cond == "reverb":
        seg = apply_rir(w[:n], load_rir(plan["enroll_rir"]))
    elif cond in ("contam10", "contam0"):
        other = normalize_rms(load(plan["enroll_other"]))[:n]
        other = np.pad(other, (0, n - len(other)))
        sir = 10.0 if cond == "contam10" else 0.0
        seg = w[:n] + other * 10.0 ** (-sir / 20.0)
    elif cond == "quiet":
        seg = w[:n] * 10.0 ** (-25.0 / 20.0)
    else:
        raise ValueError(f"unknown enrollment condition: {cond}")
    seg = np.asarray(seg, dtype=np.float32)[:n]
    return apply_floor(np.pad(seg, (0, n - len(seg))), floor, load_noise)

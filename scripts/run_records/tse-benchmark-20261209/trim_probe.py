"""How much speech an energy trim of the leading and trailing silence cuts, and how much silence it leaves.

Samples utterances of each recipe's target pool (``clean``), finds silero VAD speech on the RMS-normalized
waveform, and compares it with mixer.trim_leading_silence applied at both ends, for a few thresholds and margins.
    cd repo/adc-tse-bench && PYTHONPATH=<pylib with silero_vad> uv run -q --extra preparation --with pyyaml \
        python <this> OUT.json
"""
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import yaml

ADC = Path("/workspace/workspace/mingdong/repo/adc-tse-bench")
sys.path.insert(0, str(ADC / "scripts" / "ts_benchmark"))
import build  # noqa: E402
import mixer  # noqa: E402
from audio_data_contract import load_catalog  # noqa: E402

SR = mixer.SAMPLE_RATE
# (name, rule, value): "peak" = frames within value dB of the loudest (mixer.trim_leading_silence);
# "floor" = frames more than value dB above the 10th-percentile frame level, at most 15 dB below the loudest
# "both:<D>:<P>" = the higher of floor + D and loudest - P (round 3, after floor8 left VCTK end noise in)
RULES = [("peak25", "peak", -25.0), ("floor8", "floor", 8.0),
         ("f8p25", "both", (8.0, 25.0)), ("f8p28", "both", (8.0, 28.0)), ("f8p30", "both", (8.0, 30.0)),
         ("f6p25", "both", (6.0, 25.0))]
MARGINS = (0.15,)
_model = None


def speech_spans(w):
    global _model
    import torch
    from silero_vad import get_speech_timestamps, load_silero_vad

    torch.set_num_threads(1)
    if _model is None:
        _model = load_silero_vad()
    return [(t["start"] / SR, t["end"] / SR)
            for t in get_speech_timestamps(torch.from_numpy(w), _model, sampling_rate=SR)]


def first_run(loud, min_frames=5):
    runs = np.nonzero(np.convolve(loud.astype(int), np.ones(min_frames, int), "valid") == min_frames)[0]
    return runs[0] if len(runs) else 0


def bounds(w, rule, value, frame=0.02):
    step = int(SR * frame)
    levels = np.array([mixer.db(mixer.rms(w[i * step:(i + 1) * step])) for i in range(len(w) // step)])
    if rule == "peak":
        threshold = levels.max() + value
    elif rule == "floor":
        threshold = min(np.percentile(levels, 10) + value, levels.max() - 15.0)
    else:
        threshold = min(max(np.percentile(levels, 10) + value[0], levels.max() - value[1]), levels.max() - 15.0)
    loud = levels > threshold
    head = first_run(loud) * step
    tail = len(w) - (len(levels) - first_run(loud[::-1])) * step
    return head / SR, tail / SR


def probe(job):
    lang, utt_id, path = job
    w = mixer.normalize_rms(build.read_audio(path))
    dur = len(w) / SR
    spans = speech_spans(w)
    speech = sum(e - s for s, e in spans)
    row = {"lang": lang, "id": utt_id, "duration": round(dur, 3), "speech": round(speech, 3),
           "lead": round(spans[0][0], 3) if spans else None, "trail": round(dur - spans[-1][1], 3) if spans else None}
    for name, rule, value in RULES:
        a0, b0 = bounds(w, rule, value)
        for m in MARGINS:
            lo, hi = max(0.0, a0 - m), dur - max(0.0, b0 - m)
            inside = sum(max(0.0, min(e, hi) - max(s, lo)) for s, e in spans)
            edge = (max(0.0, spans[0][0] - lo) + max(0.0, hi - spans[-1][1])) if spans else hi - lo
            row[f"{name}_{m}"] = {"kept": round(hi - lo, 3), "lost": round(speech - inside, 3), "edge": round(edge, 3)}
    return row


def jobs(n=300):
    catalog = load_catalog(Path("/workspace/data/registry/catalog"))
    roots = json.loads(Path("/workspace/workspace/mingdong/data/amphiondata/tse-benchmark-20261209/roots-build.json")
                       .read_text())
    for name, lang in (("recipe-tse.yaml", "zh"), ("recipe-tse-en.yaml", "en")):
        recipe = yaml.safe_load((ADC / "scripts" / "ts_benchmark" / name).read_text())
        pools = build.build_pools(recipe, catalog, roots)
        utts = [u for us in pools["clean"]["speakers"].values() for u in us]
        for u in random.Random(0).sample(utts, n):
            yield lang, u.id, u.path


def main(out):
    rows = list(ProcessPoolExecutor(16).map(probe, list(jobs()), chunksize=8))
    Path(out).write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    print("source rule | speech lost mean/p99/max ms | edge silence left med/p90/max s, >0.5 s")
    for src in ("zh", "vctk", "libri"):
        rs = [r for r in rows if r["lead"] is not None and (r["lang"] == "zh") == (src == "zh")
              and (src == "vctk") == r["id"].startswith("vctk:")]
        edge0 = np.array([r["lead"] + r["trail"] for r in rs])
        print(src, f"n={len(rs)} edge silence untrimmed med {np.median(edge0):.2f} p90 {np.percentile(edge0, 90):.2f}")
        for name, _, _ in RULES:
            for m in MARGINS:
                lost = 1000 * np.array([r[f"{name}_{m}"]["lost"] for r in rs])
                edge = np.array([r[f"{name}_{m}"]["edge"] for r in rs])
                print(f"  {name} m{m} | {lost.mean():.0f}/{np.percentile(lost, 99):.0f}/{lost.max():.0f} | "
                      f"{np.median(edge):.2f}/{np.percentile(edge, 90):.2f}/{edge.max():.2f}, {(edge > 0.5).sum()}")


if __name__ == "__main__":
    main(sys.argv[1])

"""QC of the synthetic TSE versions: counts, talker limit, uniqueness, RT60 / distance, input SI-SDR per class.

Usage: python qc_syn.py VERSION [VERSION ...]   (versions of /workspace/data/datasets/tse_benchmark)
Writes qc/<version>.json and prints a per-class table.
"""
import gzip
import json
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path("/workspace/data/datasets/tse_benchmark")
RUN = Path(__file__).resolve().parent.parent


def si_sdr(est, ref):
    ref, est = ref - ref.mean(), est - est.mean()
    alpha = (est @ ref) / (ref @ ref + 1e-12)
    t = alpha * ref
    e = est - t
    return float(10 * np.log10((t @ t) / (e @ e + 1e-12)))


def audio(version, ref):
    return sf.read(ROOT / "source" / version / "audio" / ref["split"] / f"{ref['cut_id']}.wav", dtype="float64")[0]


def one(args):
    version, r = args
    slots = {s["name"]: s["ref"] for s in r["audio_slots"]}
    out = {}
    if "target_reverb" in slots:
        mix, rev, direct = (audio(version, slots[k]) for k in ("mixture", "target_reverb", "target_direct"))
        out = {"in_sisdr_reverb": si_sdr(mix, rev), "in_sisdr_direct": si_sdr(mix, direct),
               "direct_vs_reverb": si_sdr(direct, rev), "target_peak": float(np.abs(rev).max())}
    return out


def talkers(md):
    segs = [(u["start"], u["start"] + u["duration"]) for u in md.get("target_utts", [])]
    segs += [(u["start"], u["start"] + u["duration"]) for it in md.get("interferers", []) for u in it["utts"]]
    return max((sum(a <= p < b for a, b in segs) for p in {a for a, _ in segs}), default=0)


def main(versions):
    (RUN / "qc").mkdir(exist_ok=True)
    for version in versions:
        recs = []
        for f in sorted((ROOT / "versions" / version / "records").glob("*.jsonl.gz")):
            recs += [json.loads(line) for line in gzip.open(f, "rt")]
        with ProcessPoolExecutor(32) as ex:
            audio_stats = list(ex.map(one, [(version, r) for r in recs], chunksize=16))
        sha = {json.loads(line)["cut_id"]: json.loads(line)["sha256"]
               for line in gzip.open(ROOT / "versions" / version / "audio-index.jsonl.gz", "rt")}
        mix_sha = Counter(sha[next(s["ref"]["cut_id"] for s in r["audio_slots"] if s["name"] == "mixture")] for r in recs)
        utt_use = Counter(u["id"] for r in recs for u in r["metadata"].get("target_utts", []))
        by = defaultdict(list)
        for r, a in zip(recs, audio_stats):
            by[(r["labels"]["group"], r["labels"]["kind"])].append((r, a))
        table = {}
        for (group, kind), rows in sorted(by.items()):
            labs = [r["labels"] for r, _ in rows]

            def pct(values):
                values = [v for v in values if v is not None]
                return [round(float(x), 2) for x in np.percentile(values, [10, 50, 90])] if values else None

            table[f"{group}/{kind}"] = {
                "records": len(rows), "target_speakers": len({r["metadata"]["target_speaker"] for r, _ in rows}),
                "max_talkers": max(talkers(r["metadata"]) for r, _ in rows),
                "n_interferers": dict(sorted(Counter(lab["n_interferers"] for lab in labs).items())),
                "duration_s": pct([lab["duration_s"] for lab in labs]),
                "rt60_s": pct([lab.get("rt60_s") for lab in labs]),
                "target_distance_m": pct([lab.get("target_distance_m") for lab in labs]),
                "target_overlap_ratio": pct([lab.get("target_overlap_ratio") for lab in labs]),
                "snr_db": pct([lab.get("snr_db") for lab in labs]),
                "in_sisdr_reverb": pct([a.get("in_sisdr_reverb") for _, a in rows]),
                "in_sisdr_direct": pct([a.get("in_sisdr_direct") for _, a in rows]),
                "direct_vs_reverb": pct([a.get("direct_vs_reverb") for _, a in rows]),
            }
        report = {"version": version, "records": len(recs), "duplicate_mixtures": sum(v > 1 for v in mix_sha.values()),
                  "target_utterances_reused": sum(v > 1 for v in utt_use.values()),
                  "max_target_utterance_use": max(utt_use.values(), default=0), "classes": table}
        (RUN / "qc" / f"{version}.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
        print(json.dumps({k: v for k, v in report.items() if k != "classes"}, ensure_ascii=False))
        for name, t in table.items():
            print(f"  {name:14s} n={t['records']:4d} spk={t['target_speakers']:3d} talk<={t['max_talkers']} "
                  f"rt60={t['rt60_s']} dist={t['target_distance_m']} ovl={t['target_overlap_ratio']} "
                  f"inSI-SDR(rev)={t['in_sisdr_reverb']} (dir)={t['in_sisdr_direct']} dir~rev={t['direct_vs_reverb']}")


if __name__ == "__main__":
    main(sys.argv[1:])

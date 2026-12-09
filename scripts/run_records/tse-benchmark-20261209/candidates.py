"""First-pass environment class and eligibility of every target-present record (zh v18 + en v1).

Class rules (draft, see README):
  near     no room response on the target (synthetic dry, RAMC phone, AliMeeting headset mix) and no outdoor noise
  outdoor  no room response, road-traffic background
  room:<pool>  synthetic target through a room response; pool = sim_small / sim_medium / sim_large / real / dns5_sim / all
  real:<corpus>  real far-field recording (class decided per corpus later)
Eligibility: target present, >= 2 s of target speech, at most 2 talkers at any moment (babble noise is not a talker).
Speech-scene signature dedups paired variants (same utterances and timing, different noise / enrollment / room).
Usage: python candidates.py OUT_JSONL_GZ
"""
import gzip
import json
import sys
from pathlib import Path

ROOT = Path("/workspace/data/datasets")
RUN = Path(__file__).resolve().parent.parent
OUTDOOR_NOISE = {"traffic"}


def main(out):
    inv = {}
    with gzip.open(RUN / "inventory/records.jsonl.gz", "rt") as f:
        for line in f:
            r = json.loads(line)
            inv.setdefault((r["dataset"], r["version"], r["split"]), {})[r["id"]] = r
    cc = {}
    with gzip.open(RUN / "inventory/concurrency.jsonl.gz", "rt") as f:
        for line in f:
            c = json.loads(line)
            cc[(c["dataset"], c["version"], c["split"], c["id"])] = c
    with gzip.open(out, "wt") as fo:
        for (ds, ver, split), recs in sorted(inv.items()):
            with gzip.open(ROOT / ds / "versions" / ver / "records" / f"{split}.jsonl.gz", "rt") as f:
                for line in f:
                    r = json.loads(line)
                    row = recs.get(r["id"])
                    if row is None:
                        continue
                    lab, md = r.get("labels", {}), r.get("metadata", {})
                    c = cc[(ds, ver, split, r["id"])]
                    if "window_utts" in md:  # real recording window
                        sig = ("real", lab.get("corpus"), lab.get("recording"), lab.get("mix_domain") or
                               lab.get("mixture_view") or "far", round(float(lab.get("window_start_s", -1)), 2),
                               round(float(lab.get("duration_s", 0)), 2))
                        near = lab.get("mix_domain") == "near" or lab.get("mixture_view") in ("near", "headset") \
                            or lab.get("corpus") == "ramc"
                        env = "near" if near else f"real:{lab.get('corpus')}"
                        source = "real"
                    elif "target_utts" in md or "interferers" in md:
                        sig = ("syn", ver, tuple((u["id"], u["start"]) for u in md.get("target_utts") or []),
                               tuple((u["id"], u["start"]) for it in md.get("interferers") or [] for u in it["utts"]))
                        rir_t = lab.get("rir_target") or (lab.get("rir_pool") if lab.get("reverb") else None)
                        if lab.get("reverb") and not rir_t:
                            rir_t = "real"
                        if rir_t and rir_t != "dry":
                            env = f"room:{lab.get('rir_pool') or rir_t}"
                        elif lab.get("noise") in OUTDOOR_NOISE:
                            env = "outdoor"
                        else:
                            env = "near"
                        source = "synthetic"
                    else:
                        sig, env, source = ("other", r["id"]), "other", "other"
                    eligible = (lab.get("kind") == "pos" and c["target_s"] >= 2.0 and c["max_concurrent"] <= 2)
                    fo.write(json.dumps({**{k: row[k] for k in ("set", "label", "dataset", "version", "split", "id",
                                                                 "mix_sha", "target_speaker")},
                                         "kind": lab.get("kind"), "env": env, "source": source,
                                         "sig": json.dumps(sig, ensure_ascii=False), "eligible": eligible,
                                         "max_concurrent": c["max_concurrent"], "overlap_s": c["overlap_s"],
                                         "target_s": c["target_s"], "noise": lab.get("noise"),
                                         "snr_db": lab.get("snr_db"), "floor_dbfs": lab.get("noise_floor_dbfs"),
                                         "enroll_condition": lab.get("enroll_condition"),
                                         "mix_effect": lab.get("mix_effect"), "duration_s": lab.get("duration_s")},
                                        ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])

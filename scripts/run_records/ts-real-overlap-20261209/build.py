"""Write the TS AudioRecords of the real-overlap pair version from work/selected_neg.jsonl.

    python build.py work/selected_neg.jsonl --out-dir /workspace/data/datasets/ts_scene_pool/versions/<version>
One window -> one positive record per present speaker (mixture = the recording's track sum over the interval,
enrollment = that speaker's single-speaker span elsewhere in the same recording, target = its verified turns), plus
optionally one negative (enrollment from a speaker of another recording, target empty). All audio refs point at the
source versions' audio16k_mix files; the version's audio index lists those cuts.
"""
import argparse
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path

SRC = {
    "duplexconv": ("duplexconv", "train-label-v1-20261201",
                   "/workspace/data/datasets/duplexconv/versions/train-label-v1-20261201/audio-index.jsonl.gz"),
    "seamless_interaction": ("seamless_interaction", "train-label-v1-20261203",
                             "/workspace/data/datasets/seamless_interaction/versions/train-label-v1-20261203/audio-index.jsonl.gz"),
}
SPLIT = {"zh": "zh", "en": "en"}
TEXT_RULES = {
    "zh": "duplexconv@train-label-v1-20261201-ctxclean-20261202-nolyrics-20261203 turn texts (training-text v6 rules 1, 3, 5, 7, 9); "
          "isolated upstream 'the' runs removed; turns joined without separator",
    "en": "seamless_interaction@train-label-v1-20261203 turn texts (upstream per-word transcripts, Qwen3-ASR agg<=30 check); turns joined with a space",
}


def join(texts, lang):
    if lang == "en":
        return " ".join(t.strip() for t in texts if t.strip())
    out = ""
    for t in texts:
        t = t.strip()
        if out and t and out[-1].isascii() and out[-1].isalnum() and t[0].isascii() and t[0].isalnum():
            out += " "
        out += t
    return out


def ref(corpus, cut, start, dur):
    ds, ver, _ = SRC[corpus]
    return {"dataset_id": ds, "version": ver, "split": "train", "cut_id": cut, "start": round(start, 3), "duration": round(dur, 3)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("selected")
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--id-digits", type=int, default=5)
    args = ap.parse_args()
    sel = [json.loads(l) for l in open(args.selected)]
    index = {}
    for corpus, (_, _, p) in SRC.items():
        for line in gzip.open(p, "rt"):
            r = json.loads(line)
            index[(corpus, r["cut_id"])] = r
    recs, cuts = defaultdict(list), defaultdict(dict)
    st = Counter()
    counters = Counter()
    for w in sorted(sel, key=lambda x: (x["lang"], x["stratum"], x["record_id"], x["interval"][0])):
        lang, corpus = w["lang"], w["corpus"]
        split = SPLIT[lang]
        counters[split] += 1
        wid = f"{split}:realpair-{counters[split]:0{args.id_digits}d}"
        a, b = w["interval"]
        dur = round(b - a, 3)
        utts = [{"speaker": k, "start": round(s - a, 3), "end": round(e - a, 3), "text": t} for s, e, k, t in w["turns"]]
        first_spk = min(w["turns"])[2]
        mix = ref(corpus, w["mix_cut"], a, dur)
        cuts[split][w["mix_cut"]] = index[(corpus, w["mix_cut"])]
        common = {"corpus": corpus, "stratum": w["stratum"], "pair_window": wid, "pair_size": len(w["present"]),
                  "speakers_in_window": len(w["present"]), "duration_s": dur,
                  "overlap_s": w["overlap_energy_s"], "overlap_ratio": round(w["overlap_energy_s"] / dur, 4),
                  "overlap_utt_s": w["overlap_utt_s"], "overlap_utt_ratio": round(w["overlap_utt_s"] / dur, 4)}
        meta_common = {"source_dataset": corpus, "source_record": w["record_id"], "recording": w["recording"],
                       "mixture_start": a, "mixture_end": b, "source_window": [w["window_start"], w["window_end"]], "window_utts": utts, "speech_db": w["speech_db"],
                       "tor_db": w["tor_db"], "text_rules": TEXT_RULES[lang]}
        for s in w["present"]:
            sp = w["enroll"][s]
            chk = w["enroll_check"][s]["chosen"]
            text = join([t for _, _, k, t in w["turns"] if k == s], lang)
            own = w["speech_s"].get(s, 0.0)
            recs[split].append({
                "schema_version": "audio-record/1.0", "id": f"{wid}-{s}", "task": "ts_asr", "target": text, "language": lang,
                "labels": {"target_present": True, "kind": "pos", "pair_role": "first" if s == first_spk else "other",
                           **common, "n_interferers": len(w["present"]) - 1, "target_seconds": round(own, 3),
                           "target_overlap_utt_ratio": round(w["overlap_own_s"].get(s, 0.0) / own, 4) if own else 0.0,
                           "enroll_seconds": round(sp[1] - sp[0], 3), "enroll_first_utt": sp[2] == w["first_turn"][s],
                           "enroll_source": "same_recording"},
                "hotwords": [],
                "audio_slots": [{"name": "enrollment", "purpose": "enrollment", "ref": ref(corpus, w["mix_cut"], sp[0], sp[1] - sp[0])},
                                {"name": "mixture", "purpose": "mixture", "ref": mix}],
                "metadata": {**meta_common, "target_speaker": s,
                             "enrollment": {"recording": w["recording"], "speaker": s, "start": sp[0], "end": sp[1],
                                            "first_turn_start": sp[2], "speaker_first_turn": w["first_turn"][s],
                                            "own_active": chk[1], "other_loud": chk[2]}}})
            st[f"{split}:pos"] += 1
            st[f"{split}:pos_enroll_first_utt"] += sp[2] == w["first_turn"][s]
        if "neg" in w:
            n = w["neg"]
            sp = n["span"]
            cuts[split][n["mix_cut"]] = index[(n["corpus"], n["mix_cut"])]
            recs[split].append({
                "schema_version": "audio-record/1.0", "id": f"{wid}-neg", "task": "ts_asr", "target": "", "language": lang,
                "labels": {"target_present": False, "kind": "neg", "pair_role": "neg", **common,
                           "n_interferers": len(w["present"]), "target_seconds": 0.0,
                           "enroll_seconds": round(sp[1] - sp[0], 3), "enroll_first_utt": None,
                           "enroll_source": "other_recording"},
                "hotwords": [],
                "audio_slots": [{"name": "enrollment", "purpose": "enrollment", "ref": ref(n["corpus"], n["mix_cut"], sp[0], sp[1] - sp[0])},
                                {"name": "mixture", "purpose": "mixture", "ref": mix}],
                "metadata": {**meta_common, "target_speaker": None,
                             "enrollment": {"recording": n["recording"], "speaker": n["speaker"], "start": sp[0], "end": sp[1],
                                            "source_record": n["from_record"]},
                             "neg_voice_cos": n["cos"]}})
            st[f"{split}:neg"] += 1
    args.out_dir.mkdir(parents=True, exist_ok=True)
    stats = {}
    for split, rows in recs.items():
        with gzip.open(args.out_dir / f"records_{split}.jsonl.gz", "wt") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        with gzip.open(args.out_dir / f"audio_index_{split}.jsonl.gz", "wt") as f:
            for cut in sorted(cuts[split]):
                f.write(json.dumps(cuts[split][cut], ensure_ascii=False) + "\n")
        wins = {r["labels"]["pair_window"]: r["labels"] for r in rows}
        npos = Counter(r["labels"]["pair_window"] for r in rows if r["labels"]["kind"] == "pos")
        mix_s = sum(v["duration_s"] for v in wins.values())
        stats[split] = {
            "windows": len(wins), "records": len(rows), "pos": st[f"{split}:pos"], "neg": st[f"{split}:neg"],
            "neg_share": round(st[f"{split}:neg"] / len(rows), 4),
            "windows_fully_paired": sum(1 for k, v in wins.items() if npos[k] == v["pair_size"]),
            "pos_enroll_first_utt": st[f"{split}:pos_enroll_first_utt"],
            "mixture_hours": round(mix_s / 3600, 3),
            "record_hours": round(sum(r["labels"]["duration_s"] for r in rows) / 3600, 3),
            "overlap_share": round(sum(v["overlap_s"] for v in wins.values()) / mix_s, 4),
            "overlap_utt_share": round(sum(v["overlap_utt_s"] for v in wins.values()) / mix_s, 4),
            "audio_index_cuts": len(cuts[split]),
            "speakers_per_window": dict(Counter(v["speakers_in_window"] for v in wins.values())),
            "strata": dict(Counter(v["stratum"] for v in wins.values())),
        }
    (args.out_dir / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1))
    print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

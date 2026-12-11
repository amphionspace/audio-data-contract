"""Assemble deliverables per language from the per-source candidate files (+ diarization recheck, + ASR consensus).

  prep:  python merge.py prep REAL_DIR   -> REAL_DIR/diar/in.jsonl, REAL_DIR/asr/in-{zh,en}.jsonl
  merge: python merge.py merge REAL_DIR  -> REAL_DIR/windows-{zh,en}.jsonl, REAL_DIR/enroll-cands-{zh,en}.jsonl
Diarization flag: >2 simultaneous speakers for more than DIAR_OVER2_TOL s (diarize.py output `over2_s`).
Emilia2 transcripts: a window keeps its transcript only if every target utterance has two-ASR consensus; the text is
the primary model's hypothesis (Paraformer-zh / Whisper-large-v3), text_source names both models.
"""
import json
import os
import sys

from write_audio import clean_text

SOURCES = {"zh": ["alimeeting", "emilia2_dialog_zh", "aishell4"],
           "en": ["ami", "chime6", "dipco", "notsofar", "icsi", "emilia2_dialog_en"]}
BACKUP = {"aishell4": "AISHELL-4 has no near-talk audio; scheme uses it only if near-talk exists",
          "icsi": "ICSI audio on disk is the headset mix only (no far-field, no per-speaker headsets)"}
DIAR_OVER2_TOL = 1.0  # DiariZen gives many <0.5 s blips of 3 speakers; flag only >= 1 s


def jl(path):
    return [json.loads(l) for l in open(path)] if os.path.exists(path) else []


def prep(real):
    os.makedirs(f"{real}/diar", exist_ok=True)
    os.makedirs(f"{real}/asr", exist_ok=True)
    with open(f"{real}/diar/in.jsonl", "w") as fd:
        for lang, srcs in SOURCES.items():
            asr = []
            for s in srcs:
                for w in jl(f"{real}/cands/windows-{s}.audio.jsonl"):
                    fd.write(json.dumps({"id": w["id"], "audio": w["audio"]}) + "\n")
                    if w["source"] == "emilia2_dialog":
                        for i, u in enumerate(w["target_utts"]):
                            asr.append({"id": f"{w['id']}#u{i}", "path": w["mix_src"]["path"], "lang": lang,
                                        "start": u["start"], "end": u["end"], "ref_text": u["text"]})
                if s.startswith("emilia2"):
                    for e in jl(f"{real}/cands/enroll-{s}.audio.jsonl"):
                        asr.append({"id": e["id"], "path": e["path"], "lang": lang, "start": e["start"],
                                    "end": e["end"], "ref_text": e["text"]})
            with open(f"{real}/asr/in-{lang}.jsonl", "w") as fa:
                for r in asr:
                    fa.write(json.dumps(r, ensure_ascii=False) + "\n")
            print(lang, "asr items", len(asr))


def _union(iv):
    out = []
    for a, b in sorted(iv):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def unannotated(diar_segs, ann_segs, pad=0.3):
    """Seconds of diarized speech not within pad of any annotated segment (window-relative times)."""
    ann = _union([(a - pad, b + pad) for a, b in ann_segs])
    tot = 0.0
    for a, b in _union([(x[0], x[1]) for x in diar_segs]):
        cov = sum(max(0.0, min(b, e) - max(a, s)) for s, e in ann)
        tot += (b - a) - cov
    return round(tot, 2)


def load_annot(real):
    import glob
    import gzip
    ann = {}
    for f in glob.glob(f"{real}/work/annot-*.jsonl.gz"):
        for line in gzip.open(f, "rt"):
            r = json.loads(line)
            ann[(r["source"], r["rec"])] = [(x[1], x[2]) for x in r["segs"]]
    return ann


def merge(real):
    diar = {r["id"]: r for r in jl(f"{real}/diar/out.jsonl")}
    ann = load_annot(real) if diar else {}
    for lang, srcs in SOURCES.items():
        asr = {r["id"]: r for r in jl(f"{real}/asr/out-{lang}.jsonl")}
        wins, enrs = [], []
        for s in srcs:
            for w in jl(f"{real}/cands/windows-{s}.audio.jsonl"):
                w["pool"] = "backup" if s in BACKUP else "main"
                if s in BACKUP:
                    w["pool_reason"] = BACKUP[s]
                d = diar.get(w["id"])
                if d:
                    w["diar_recheck"] = {k: d.get(k) for k in ("model", "n_speakers", "max_concurrent", "over2_s", "overlap_s")}
                    w["diar_recheck"]["segments"] = d.get("segments")
                    w["diar_flag_over2"] = bool((d.get("over2_s") or 0) >= DIAR_OVER2_TOL)
                    segs = [(a - w["start"], b - w["start"]) for a, b in ann.get((w["source"], w["rec"]), [])
                            if b > w["start"] and a < w["end"]]
                    w["diar_unannotated_speech_s"] = unannotated(d.get("segments") or [], segs)
                else:
                    w["diar_recheck"], w["diar_flag_over2"] = None, None
                if w["source"] == "emilia2_dialog":
                    hyps = [asr.get(f"{w['id']}#u{i}") for i in range(len(w["target_utts"]))]
                    if all(hyps):
                        for u, h in zip(w["target_utts"], hyps):
                            u.update(text_emilia=u["text"], text=h["text"], asr=h["asr"], asr_diff_rate=h["diff_rate"],
                                     asr_consensus=h["consensus"], text_source=h["text_source"])
                        w["asr_consensus_all"] = all(h["consensus"] for h in hyps)
                        w["text"] = (" " if lang == "en" else "").join(u["text"] for u in w["target_utts"]).strip()
                        w["text_source"] = hyps[0]["text_source"]
                    else:
                        w["asr_consensus_all"] = None
                w["text_clean"] = clean_text(w["text"], lang)
                wins.append(w)
            for e in jl(f"{real}/cands/enroll-{s}.audio.jsonl"):
                e["pool"] = "backup" if s in BACKUP else "main"
                h = asr.get(e["id"])
                if h:
                    e.update(text_emilia=e["text"], text=h["text"], asr=h["asr"], asr_diff_rate=h["diff_rate"],
                             asr_consensus=h["consensus"], text_source=h["text_source"])
                enrs.append(e)
        with open(f"{real}/windows-{lang}.jsonl", "w") as f:
            for w in wins:
                f.write(json.dumps(w, ensure_ascii=False) + "\n")
        with open(f"{real}/enroll-cands-{lang}.jsonl", "w") as f:
            for e in enrs:
                f.write(json.dumps(e, ensure_ascii=False) + "\n")
        print(lang, "windows", len(wins), "enroll", len(enrs), "diar", sum(w["diar_recheck"] is not None for w in wins),
              "asr-windows", sum(w.get("asr_consensus_all") is not None for w in wins))


if __name__ == "__main__":
    {"prep": prep, "merge": merge}[sys.argv[1]](sys.argv[2])

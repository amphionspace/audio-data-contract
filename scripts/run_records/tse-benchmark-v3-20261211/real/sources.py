"""Load annotation of the real-recording sources into one format.

Every recording becomes a dict:
  {source, lang, split, rec, mix: {path, channel} | {parquet,...}, duration,
   near: {spk: {path, channel}} (may be empty), segs: [[spk, start, end, text], ...],
   spk_global: {spk: global speaker id}}
Times are in the mixture (far-field) timeline, seconds.
Usage: python sources.py OUT_DIR [source ...]   -> OUT_DIR/annot-<source>.jsonl.gz
"""
import glob
import gzip
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict

import soundfile as sf

D = "/workspace/data/datasets"
ALI = f"{D}/alimeeting/source/openslr-119-local-20260826"
A4 = f"{D}/aishell4/versions/legacy-20260804"
AMI_IHM = f"{D}/ami_ihm/source/hf-edinburghcstr-20261023/ihm"
AMI_SDM = f"{D}/ami_sdm/source/ami_full-0690e5f9/sdm"
CH6 = f"{D}/chime6/source/speaker-records-v1-20260912/extracted"
DIPCO = f"{D}/dipco/source/zenodo-8122551-20261023/extracted/Dipco"
NSF = f"{D}/notsofar/source/hf-ba8fd0f034ce-recorded-240825.1"
ICSI_TR = f"{D}/icsi/source/edinburgh-annotations-20261025/extracted/ICSI_original_transcripts/transcripts"
ICSI_PQ = f"{D}/icsi/source/modelscope-argmaxinc-20261025/data"
EMI = f"{D}/emilia2/m4a-128k"
EMI_DLG = f"{D}/emilia2_dialog/versions/dialog-turn-taking-20261013-enroll/records"
# ICSI has no official split; Kaldi egs/icsi split: dev Bmr021 Bns001, eval Bmr013 Bmr018 Bro021
ICSI_SPLIT = {"Bmr013": "eval", "Bmr018": "eval", "Bro021": "eval", "Bmr021": "dev", "Bns001": "dev"}


def textgrid(path):
    tiers, cur, iv = {}, None, {}
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        m = re.match(r'name = "(.*)"', line)
        if m:
            cur = m.group(1)
            tiers[cur] = []
            continue
        m = re.match(r"(xmin|xmax) = ([\d.]+)", line)
        if m and cur is not None:
            iv[m.group(1)] = float(m.group(2))
            continue
        m = re.match(r'text = "(.*)"\s*$', line)
        if m and cur is not None:
            t = m.group(1).replace('""', '"').strip()
            if t:
                tiers[cur].append((iv["xmin"], iv["xmax"], t))
    return tiers


def hms(s):
    h, m, x = s.split(":")
    return int(h) * 3600 + int(m) * 60 + float(x)


def alimeeting():
    for split, sub in (("eval", "Eval_Ali/Eval_Ali"), ("test", "Test_Ali/Test_Ali")):
        for tg in sorted(glob.glob(f"{ALI}/{sub}_far/textgrid_dir/*.TextGrid")):
            mtg = os.path.basename(tg)[:-9]
            far = glob.glob(f"{ALI}/{sub}_far/audio_dir/{mtg}_MS*.wav")[0]
            segs, near = [], {}
            for spk, ivs in textgrid(tg).items():
                p = f"{ALI}/{sub}_near/audio_dir/{mtg}_{spk}.wav"
                if os.path.exists(p):
                    near[spk] = {"path": p, "channel": 0}
                segs += [[spk, s, e, t] for s, e, t in ivs]
            yield dict(source="alimeeting", lang="zh", split=split, rec=mtg, mix={"path": far, "channel": 0},
                       duration=sf.info(far).duration, near=near, segs=sorted(segs, key=lambda x: x[1]),
                       spk_global={s: f"alimeeting:{s.replace('N_', '')}" for s in {x[0] for x in segs}})


def aishell4():
    recs = {r["id"]: r for r in map(json.loads, gzip.open(f"{A4}/test_rec_0/aishell4_recordings_test.jsonl.gz", "rt"))}
    by = defaultdict(list)
    for s in map(json.loads, gzip.open(f"{A4}/test_sup_0/aishell4_supervisions_test.jsonl.gz", "rt")):
        by[s["recording_id"]].append([s["speaker"], s["start"], s["start"] + s["duration"], s["text"]])
    for rid in sorted(by):
        r = recs[rid]
        yield dict(source="aishell4", lang="zh", split="test", rec=rid,
                   mix={"path": r["sources"][0]["source"], "channel": 0}, duration=r["duration"], near={},
                   segs=sorted(by[rid], key=lambda x: x[1]),
                   spk_global={s: f"aishell4:{s}" for s in {x[0] for x in by[rid]}})


def ami():
    import pyarrow.parquet as pq
    for split, pat in (("test", "test"), ("dev", "validation")):
        by = defaultdict(list)
        for f in sorted(glob.glob(f"{AMI_IHM}/{pat}-*.parquet")):
            t = pq.read_table(f, columns=["meeting_id", "audio_id", "text", "begin_time", "end_time",
                                          "microphone_id", "speaker_id"]).to_pylist()
            for i, r in enumerate(t):
                by[r["meeting_id"]].append([r["speaker_id"], round(r["begin_time"], 3), round(r["end_time"], 3),
                                            r["text"], {"parquet": f, "row": i, "audio_id": r["audio_id"],
                                                        "mic": r["microphone_id"]}])
        for m in sorted(by):
            far = f"{AMI_SDM}/{m}/audio/{m}.Array1-01.wav"
            if not os.path.exists(far):
                print("ami missing far", m, file=sys.stderr)
                continue
            segs = sorted(by[m], key=lambda x: x[1])
            yield dict(source="ami", lang="en", split=split, rec=m, mix={"path": far, "channel": 0},
                       duration=sf.info(far).duration, near={s: {"kind": "ihm_segments"} for s in {x[0] for x in segs}},
                       segs=segs, spk_global={s: f"ami:{s}" for s in {x[0] for x in segs}})


def chime6():
    for split, arch, sub in (("eval", "test_archive/CHiME6_eval", "eval"), ("dev", "dev_archive/CHiME6_dev", "dev")):
        for js in sorted(glob.glob(f"{CH6}/transcriptions_repaired_archive/transcriptions/transcriptions/{sub}/*.json")):
            sess = os.path.basename(js)[:-5]
            adir = f"{CH6}/{arch}/CHiME6/audio/{sub}"
            far = f"{adir}/{sess}_U01.CH1.wav"
            segs = [[u["speaker"], hms(u["start_time"]), hms(u["end_time"]), u["words"]] for u in json.load(open(js))]
            segs = [s for s in segs if s[2] > s[1]]
            near = {s: {"path": f"{adir}/{sess}_{s}.wav", "channel": 0} for s in {x[0] for x in segs}}
            yield dict(source="chime6", lang="en", split=split, rec=sess, mix={"path": far, "channel": 0},
                       duration=sf.info(far).duration, near=near, segs=sorted(segs, key=lambda x: x[1]),
                       spk_global={s: f"chime6:{s}" for s in near})


def dipco():
    for split in ("eval", "dev"):
        for js in sorted(glob.glob(f"{DIPCO}/transcriptions/{split}/*.json")):
            sess = os.path.basename(js)[:-5]
            far = f"{DIPCO}/audio/{split}/{sess}_U01.CH1.wav"
            segs = []
            for u in json.load(open(js)):
                s, e = hms(u["start_time"]["U01"]), hms(u["end_time"]["U01"])
                ns, ne = hms(u["start_time"]["close-talk"]), hms(u["end_time"]["close-talk"])
                if e > s:
                    segs.append([u["speaker_id"], s, e, u["words"], {"near_start": ns, "near_end": ne}])
            near = {s: {"path": f"{DIPCO}/audio/{split}/{sess}_{s}.wav", "channel": 0} for s in {x[0] for x in segs}}
            yield dict(source="dipco", lang="en", split=split, rec=sess, mix={"path": far, "channel": 0},
                       duration=sf.info(far).duration, near=near, segs=sorted(segs, key=lambda x: x[1]),
                       spk_global={s: f"dipco:{s}" for s in near})


def notsofar():
    for split, sub in (("eval", "240825.1_eval_full_with_GT"), ("dev", "240825.1_dev1")):
        for mdir in sorted(glob.glob(f"{NSF}/{sub}/MTG/MTG_*")):
            far = f"{mdir}/mc_plaza_0/ch0.wav"
            if not os.path.exists(far):
                continue
            gt = json.load(open(f"{mdir}/gt_transcription.json"))
            segs, near = [], {}
            for u in gt:
                txt = re.sub(r"<[^>]+>", " ", u["text"])
                txt = re.sub(r"\s+", " ", txt).strip()
                segs.append([u["speaker_id"], u["start_time"], u["end_time"], txt])
                near[u["speaker_id"]] = {"path": f"{mdir}/{u['ct_wav_file_name']}", "channel": 0}
            near = {k: v for k, v in near.items() if os.path.exists(v["path"])}
            yield dict(source="notsofar", lang="en", split=split, rec=os.path.basename(mdir),
                       mix={"path": far, "channel": 0}, duration=sf.info(far).duration, near=near,
                       segs=sorted([s for s in segs if s[2] > s[1]], key=lambda x: x[1]),
                       spk_global={s: f"notsofar:{s}" for s in {x[0] for x in segs}})


def _mrt_text(el):
    parts = [el.text or ""]
    for c in el:
        if c.tag in ("Uncertain", "Foreign", "Pronounce", "Emphasis"):
            parts.append(_mrt_text(c))
        parts.append(c.tail or "")
    return re.sub(r"\s+", " ", " ".join(parts)).strip()


def icsi():
    import pyarrow.parquet as pq
    loc = {}
    for f in sorted(glob.glob(f"{ICSI_PQ}/test-*.parquet")):
        pf = pq.ParquetFile(f)
        for g in range(pf.metadata.num_row_groups):
            paths = pf.read_row_group(g, columns=["audio.path"]).column("audio").to_pylist()
            for i, p in enumerate(paths):
                loc[p["path"].split(".")[0]] = {"parquet": f, "row_group": g, "row": i}
    for mtg, split in sorted(ICSI_SPLIT.items()):
        root = ET.parse(f"{ICSI_TR}/{mtg}.mrt").getroot()
        segs = []
        for s in root.iter("Segment"):
            p = s.get("Participant")
            if not p:
                continue
            st, en = float(s.get("StartTime")), float(s.get("EndTime"))
            if en > st:
                segs.append([p, st, en, _mrt_text(s)])
        yield dict(source="icsi", lang="en", split=split, rec=mtg, mix={"icsi_parquet": loc[mtg], "kind": "headset_mix"},
                   duration=max(s[2] for s in segs), near={}, segs=sorted(segs, key=lambda x: x[1]),
                   spk_global={s: f"icsi:{s}" for s in {x[0] for x in segs}})


def emilia_recs():
    out = {}
    for f in sorted(glob.glob(f"{EMI_DLG}/*.jsonl.gz")):
        split = os.path.basename(f).split("_")[0]
        if split not in ("eval", "test"):
            continue
        for line in gzip.open(f, "rt"):
            r = json.loads(line)
            out[r["metadata"]["recording_id"]] = (split, r["language"])
    return out


def _norm(s):
    return re.sub(r"[\W_]+", "", s.lower())


def emilia_one(args):
    rec, split, lang = args
    res = []
    for js in sorted(glob.glob(f"{EMI}/{lang}/dialog/{rec}/{rec}_dlg_*.json")):
        d = json.load(open(js))
        shorts = d.get("short", [])
        # a "long" utterance is usually several same-speaker "short" ones joined; keep it only where shorts miss it
        longs = []
        for u in d.get("long", []):
            span = u["rel_end"] - u["rel_start"]
            cov_s = sum(max(0.0, min(u["rel_end"], x["rel_end"]) - max(u["rel_start"], x["rel_start"]))
                        for x in shorts if x["speaker"] == u["speaker"])
            if cov_s < 0.8 * span:
                longs.append(u)
        utts = shorts + longs
        full = _norm(re.sub(r"\[S\d+\]", "", d["dialogue"]["text"]))
        cov = sum(len(_norm(u["text"])) for u in utts) / max(1, len(full))
        segs = sorted([[u["speaker"], u["rel_start"], u["rel_end"], u["text"], {"utt": u["id"], "kind": "long" if u in longs else "short", "dnsmos": u.get("dnsmos")}]
                       for u in utts], key=lambda x: x[1])
        res.append(dict(source="emilia2_dialog", lang=lang, split=split, rec=os.path.basename(js)[:-5],
                        episode=rec, mix={"path": js[:-5] + ".flac", "channel": 0}, duration=d["duration"],
                        near={}, segs=segs, coverage=round(cov, 3),
                        num_turns_meta=d["dialogue"]["num_turns"], num_speakers_meta=d["dialogue"]["num_speakers"],
                        spk_global={s: f"emilia2:{s}" for s in {x[0] for x in segs}}))
    return res


def emilia(lang):
    from multiprocessing import Pool
    recs = [(r, s, l) for r, (s, l) in sorted(emilia_recs().items()) if l == lang]
    with Pool(32) as p:
        for res in p.imap_unordered(emilia_one, recs, chunksize=4):
            yield from res


LOADERS = {"alimeeting": alimeeting, "aishell4": aishell4, "ami": ami, "chime6": chime6, "dipco": dipco,
           "notsofar": notsofar, "icsi": icsi, "emilia2_dialog_zh": lambda: emilia("zh"),
           "emilia2_dialog_en": lambda: emilia("en")}

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name in sys.argv[2:] or LOADERS:
        n = nseg = 0
        with gzip.open(f"{out}/annot-{name}.jsonl.gz", "wt") as f:
            for r in LOADERS[name]():
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
                n += 1
                nseg += len(r["segs"])
        print(name, "recordings", n, "segments", nseg, flush=True)

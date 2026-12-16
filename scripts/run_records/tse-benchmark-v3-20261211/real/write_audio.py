"""Write 16 kHz mono audio for window and enrollment candidates; align near-talk to far-field per segment.

Mixture: the window [start, end] of the far-field channel 0 (meetings) / the original dialog FLAC (Emilia2),
  ICSI: the headset mix (no far-field audio on disk).
Enrollment: the target-only stretch [ann_start - 0.25, ann_end + 0.25] from the near-talk channel when available
  (AMI: the whole IHM segment), else from the mixture channel.
Near/far alignment: GCC-PHAT between the near-talk slice and far-field ch0 over +-1 s; offset_s = t_far - t_near.
  When the peak is clear (psr >= 6) the near slice is shifted by the offset (DiPCo: near times come from the
  close-talk annotation, offset only recorded).
Usage: python write_audio.py CANDS_DIR AUDIO_DIR SOURCE [SOURCE ...]
  -> CANDS_DIR/windows-<source>.audio.jsonl, CANDS_DIR/enroll-<source>.audio.jsonl
"""
import io
import json
import os
import re
import sys
from collections import defaultdict
from multiprocessing import Pool

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

SR = 16000
EMI = "/workspace/data/datasets/emilia2/m4a-128k"
PAD = 0.25
MAXLAG = 1.0
_cache = {}
# CHiME-6 binaural / DiPCo close-talk cuts are often around -50 dBFS RMS; DeepFilterNet3 then suppresses the whole cut
# (SE output -75..-117 dBFS). These enrollment cuts are written with a fixed gain to LEVEL_DBFS RMS (peak <= 0.9).
NORM_SOURCES = {"chime6", "dipco"}
LEVEL_DBFS = -26.0


def level(x, source):
    """Return (x scaled, gain_db) for NORM_SOURCES, else (x, None)."""
    if source not in NORM_SOURCES or not len(x):
        return x, None
    g = LEVEL_DBFS - 20 * np.log10(np.sqrt(np.mean(x.astype(np.float64) ** 2)) + 1e-12)
    y = x * 10 ** (g / 20)
    pk = np.abs(y).max()
    if pk > 0.9:
        g += 20 * np.log10(0.9 / pk)
        y = x * 10 ** (g / 20)
    return y.astype("float32"), round(float(g), 2)


def clean_text(t, lang):
    t = re.sub(r"\[[^\]]*\]|<[^>]*>|@+", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t if lang == "en" else t.replace(" ", "")


def read(path, start, end, channel=0):
    info = sf.info(path)
    a, b = max(0, int(round(start * info.samplerate))), min(info.frames, int(round(end * info.samplerate)))
    x, sr = sf.read(path, start=a, stop=b, dtype="float32", always_2d=True)
    x = x[:, channel]
    if sr != SR:
        x = resample_poly(x, SR, sr).astype("float32")
    return x


def icsi_audio(loc):
    key = (loc["parquet"], loc["row_group"], loc["row"])
    if key not in _cache:
        import pyarrow.parquet as pq
        _cache.clear()
        col = pq.ParquetFile(loc["parquet"]).read_row_group(loc["row_group"], columns=["audio"]).column("audio")
        x, sr = sf.read(io.BytesIO(col[loc["row"]]["bytes"].as_py()), dtype="float32", always_2d=True)
        x = x[:, 0]
        _cache[key] = resample_poly(x, SR, sr).astype("float32") if sr != SR else x
    return _cache[key]


def ami_ihm(meta):
    key = ("ami", meta["parquet"])
    if key not in _cache:
        import pyarrow.parquet as pq
        _cache.clear()
        _cache[key] = pq.read_table(meta["parquet"], columns=["audio"]).column("audio")
    x, sr = sf.read(io.BytesIO(_cache[key][meta["row"]]["bytes"].as_py()), dtype="float32", always_2d=True)
    x = x[:, 0]
    return resample_poly(x, SR, sr).astype("float32") if sr != SR else x


def mix_slice(src, start, end):
    if "icsi_parquet" in src:
        x = icsi_audio(src["icsi_parquet"])
        return x[max(0, int(start * SR)):int(end * SR)]
    return read(src["path"], start, end, src.get("channel", 0))


def gcc_phat(far, near):
    """lag (s) of near inside far (far = [t0 - MAXLAG, t1 + MAXLAG]); returns (lag - MAXLAG, psr)."""
    n = len(far) + len(near)
    nfft = 1 << (n - 1).bit_length()
    F, N = np.fft.rfft(far, nfft), np.fft.rfft(near, nfft)
    R = F * np.conj(N)
    cc = np.fft.irfft(R / (np.abs(R) + 1e-12), nfft)
    L = int(2 * MAXLAG * SR)
    cc = cc[:L + 1]
    i = int(np.argmax(cc))
    psr = float((cc[i] - cc.mean()) / (cc.std() + 1e-12))
    return i / SR - MAXLAG, psr


def do_window(w, adir):
    out = f"{adir}/mix/{w['id']}.wav"
    if not os.path.exists(out):
        x = mix_slice(w["mix_src"], w["start"], w["end"])
        os.makedirs(os.path.dirname(out), exist_ok=True)
        sf.write(out, x, SR, subtype="PCM_16")
    return {**w, "audio": out, "audio_sr": SR}


def do_enroll(e, recinfo, adir):
    out = f"{adir}/enroll/{e['id']}.wav"
    s, en = e["ann_start"], e["ann_end"]
    res = dict(near_far_offset_s=None, xcorr_psr=None, shift_applied=False)
    kind = e["channel_kind"]
    mix = recinfo["mix_src"]
    if kind == "near:ami_ihm_segment":
        near = ami_ihm(e["seg_meta"][0])
        far = mix_slice(mix, s - MAXLAG, en + MAXLAG)
        if len(far) > len(near) > SR:
            off, psr = gcc_phat(far, near)
            res.update(near_far_offset_s=round(off, 4), xcorr_psr=round(psr, 1))
        x, src = near, dict(kind="ami_ihm_parquet", **{k: e["seg_meta"][0][k] for k in ("parquet", "row", "audio_id", "mic")},
                            src_start=s, src_end=en)
    elif kind.startswith("near:"):
        p, ch = e["near"]["path"], e["near"].get("channel", 0)
        if e["source"] == "dipco":
            ns, ne = e["seg_meta"][0]["near_start"], e["seg_meta"][-1]["near_end"]
        else:
            ns, ne = s, en
        near = read(p, ns, ne, ch)
        far = mix_slice(mix, s - MAXLAG, en + MAXLAG)
        off, psr = gcc_phat(far, near) if len(far) > len(near) > SR else (None, None)
        if off is not None:
            res.update(near_far_offset_s=round(off, 4), xcorr_psr=round(psr, 1))
        shift = off if (off is not None and e["source"] != "dipco" and psr >= 6 and abs(off) <= MAXLAG - 0.05) else 0.0
        res["shift_applied"] = bool(shift)
        a, b = ns - PAD - shift, ne + PAD - shift
        x = read(p, a, b, ch)
        src = dict(kind="near", path=p, channel=ch, src_start=round(a, 3), src_end=round(b, 3))
    else:
        a, b = s - PAD, en + PAD
        x = mix_slice(mix, a, b)
        src = dict(kind=kind, path=mix.get("path", "icsi_parquet"), channel=mix.get("channel", 0),
                   src_start=round(a, 3), src_end=round(b, 3))
    x, gain = level(x, e["source"])
    src["gain_db"] = gain
    if not os.path.exists(out) or gain is not None:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        sf.write(out, x, SR, subtype="PCM_16")
    dur = round(len(x) / SR, 3)
    return {"id": e["id"], "path": out, "lang": e["lang"], "text": clean_text(e["text"], e["lang"]),
            "start": 0.0, "end": dur, **{k: v for k, v in e.items() if k not in ("id", "lang", "text", "near", "seg_meta")},
            "text_raw": e["text"], "audio_src": src, **res}


def refine_offsets(oe, tol=0.1):
    """Per-recording robust offset: a segment offset that strays > tol from the recording median (of psr >= 6
    segments) is treated as a false peak; such slices (and unconfident ones) are re-cut with the median shift."""
    import statistics
    med = defaultdict(list)
    for e in oe:
        if e["audio_src"]["kind"] == "near" and e["xcorr_psr"] is not None and e["xcorr_psr"] >= 6:
            med[e["rec"]].append(e["near_far_offset_s"])
    med = {r: statistics.median(v) for r, v in med.items()}
    for e in oe:
        e["rec_median_offset_s"] = round(med[e["rec"]], 4) if e["rec"] in med else None
        if e["audio_src"]["kind"] != "near" or e["source"] == "dipco" or e["rec"] not in med:
            continue
        off = e["near_far_offset_s"]
        ok = off is not None and e["xcorr_psr"] >= 6 and abs(off - med[e["rec"]]) <= tol
        e["offset_outlier"] = not ok
        if ok:
            e["offset_used_s"] = off
            continue
        m = med[e["rec"]]
        src = e["audio_src"]
        old_shift = off if e["shift_applied"] else 0.0
        a, b = src["src_start"] + old_shift - m, src["src_end"] + old_shift - m
        x = read(src["path"], a, b, src["channel"])
        x, src["gain_db"] = level(x, e["source"])
        sf.write(e["path"], x, SR, subtype="PCM_16")
        src.update(src_start=round(a, 3), src_end=round(b, 3))
        e.update(shift_applied=True, offset_used_s=round(m, 4), end=round(len(x) / SR, 3))
    return oe


def work(args):
    rec, wins, enrs, mix, adir = args
    if mix is None:  # Emilia2: enrollment from another dialog of the same episode
        e = enrs[0]
        mix = {"path": f"{EMI}/{e['lang']}/dialog/{rec.split('_dlg_')[0]}/{rec}.flac", "channel": 0}
    recinfo = {"mix_src": mix}
    out_w = [do_window(w, adir) for w in wins]
    out_e = [do_enroll(e, recinfo, adir) for e in enrs]
    return out_w, out_e


def main(cdir, adir, sources):
    for name in sources:
        wins = [json.loads(l) for l in open(f"{cdir}/windows-{name}.jsonl")]
        enrs = [json.loads(l) for l in open(f"{cdir}/enroll-{name}.jsonl")]
        mixsrc = {}
        for w in wins:
            mixsrc[w["rec"]] = w["mix_src"]
        by_w, by_e = defaultdict(list), defaultdict(list)
        for w in wins:
            by_w[w["rec"]].append(w)
        for e in enrs:
            by_e[e["rec"]].append(e)
        jobs = [(rec, by_w.get(rec, []), by_e.get(rec, []), mixsrc.get(rec), adir)
                for rec in sorted(set(by_w) | set(by_e))]
        ow, oe = [], []
        with Pool(16) as p:
            for a, b in p.imap_unordered(work, jobs):
                ow += a
                oe += b
        oe = refine_offsets(oe)
        with open(f"{cdir}/windows-{name}.audio.jsonl", "w") as f:
            for w in sorted(ow, key=lambda w: w["id"]):
                f.write(json.dumps(w, ensure_ascii=False) + "\n")
        with open(f"{cdir}/enroll-{name}.audio.jsonl", "w") as f:
            for e in sorted(oe, key=lambda e: e["id"]):
                f.write(json.dumps(e, ensure_ascii=False) + "\n")
        print(name, "windows", len(ow), "enroll", len(oe), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])

#!/usr/bin/env python3
"""Per-utterance screening for the TSE benchmark (AF-630).

Input jsonl rows: {id, path, lang: zh|en, text?, start?, end?, pre_path?, pre_start?, pre_end?}
(start/end in seconds inside `path`; pre_* = the same utterance before processing/SE).
Output jsonl, one row per id (resumable: ids already present are skipped):
  dur, sig, bak, ovl           DNSMOS P.835 (non-personalized), same code as LTR evaluation/evaluate.py
  nisqa                        NISQA v2 MOS (weights/nisqa.tar), run through NISQA's own predict_dir pipeline
  asr_hyp                      zh: Paraformer-zh; en: Whisper-large-v3 (raw hypothesis)
  cer / wer (+ err, nref)      vs `text`: zh CER with punctuation/space stripped; en WER with EnglishTextNormalizer
  with pre_path:
    sim_pre                    WeSpeaker ResNet221-LM cosine, processed vs pre  (sim_pre01 = (cos+1)/2 as in evaluate.py)
    asr_hyp_pre, cer_pre/wer_pre   (pre vs text), cer_vs_pre/wer_vs_pre (processed hyp vs pre hyp)
--emb-out FILE.npz saves the unit-norm WeSpeaker embedding per id (arrays keyed by id).
All audio is read with soundfile, mixed to mono, resampled to 16 kHz when needed.
"""
import argparse
import glob
import json
import os
import re
import shutil
import sys
import tempfile
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from math import gcd
from multiprocessing import get_context

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.join(HERE, "models")
SR = 16000


# ---------------------------------------------------------------- audio
def load(path, start=None, end=None):
    info = sf.info(path)
    sr = info.samplerate
    a = int(round(start * sr)) if start else 0
    b = int(round(end * sr)) if end else None
    w, sr = sf.read(path, start=a, stop=b, dtype="float32", always_2d=True)
    w = w.mean(1)
    if sr != SR:
        from scipy.signal import resample_poly
        g = gcd(SR, sr)
        w = resample_poly(w, SR // g, sr // g).astype(np.float32)
    return np.ascontiguousarray(w)


def load_row(r):
    w = load(r["path"], r.get("start"), r.get("end"))
    p = load(r["pre_path"], r.get("pre_start"), r.get("pre_end")) if r.get("pre_path") else None
    return w, p


# ---------------------------------------------------------------- CPU workers (code copied from LTR evaluate.py)
W = {}
P_SIG = np.poly1d([-0.08397278, 1.22083953, 0.0052439])
P_BAK = np.poly1d([-0.13166888, 1.60915514, -0.39604546])
P_OVR = np.poly1d([-0.06766283, 1.11546468, 0.04602535])


def cpu_init(dnsmos_path, wespeaker_path, threads):
    import torch
    import onnxruntime as ort
    torch.set_num_threads(threads)
    so = ort.SessionOptions()
    so.intra_op_num_threads, so.inter_op_num_threads = threads, 1
    W["dns"] = ort.InferenceSession(dnsmos_path, so, providers=["CPUExecutionProvider"])
    W["wesp"] = ort.InferenceSession(wespeaker_path, so, providers=["CPUExecutionProvider"])


def dnsmos(w):
    dns = W["dns"]
    n = int(9.01 * 16000)
    while len(w) < n:
        w = np.append(w, w)
    hops = int(np.floor(len(w) / 16000) - 9.01) + 1
    s = []
    for h in range(max(1, hops)):
        seg = w[h * 16000:h * 16000 + n]
        if len(seg) < n:
            continue
        raw = dns.run(None, {dns.get_inputs()[0].name: seg.astype(np.float32)[None]})[0][0]
        s.append([P_SIG(raw[0]), P_BAK(raw[1]), P_OVR(raw[2])])
    return np.mean(s, 0)


def wesp_emb(w):
    import torch
    import torchaudio
    x = torch.from_numpy(w)[None] * (1 << 15)
    fb = torchaudio.compliance.kaldi.fbank(x, num_mel_bins=80, frame_length=25, frame_shift=10, dither=0.0,
                                           sample_frequency=16000, window_type="hamming", use_energy=False)
    fb = fb - fb.mean(0, keepdim=True)
    s = W["wesp"]
    e = s.run(None, {s.get_inputs()[0].name: fb[None].numpy().astype(np.float32)})[0][0]
    return e / (np.linalg.norm(e) + 1e-8)


def cpu_job(row):
    """DNSMOS + WeSpeaker embedding of the processed audio (and embedding of `pre`)."""
    try:
        w, p = load_row(row)
        if len(w) < 1600:
            return row["id"], {"error": f"too short ({len(w)} samples)"}, None
        sig, bak, ovr = dnsmos(w)
        e = wesp_emb(w)
        out = {"dur": len(w) / SR, "sig": float(sig), "bak": float(bak), "ovl": float(ovr)}
        if p is not None and len(p) >= 1600:
            ep = wesp_emb(p)
            c = float(e @ ep)
            out.update({"sim_pre": c, "sim_pre01": (c + 1) / 2})
        return row["id"], out, e.astype(np.float32)
    except Exception as ex:  # keep the run going; error recorded per row
        return row["id"], {"error": f"{type(ex).__name__}: {ex}"}, None


# ---------------------------------------------------------------- text / error counts
def edit_counts_tokens(r, h):
    d = np.arange(len(h) + 1)
    for i in range(1, len(r) + 1):
        prev, d[0] = d.copy(), i
        for j in range(1, len(h) + 1):
            d[j] = min(prev[j] + 1, d[j - 1] + 1, prev[j - 1] + (r[i - 1] != h[j - 1]))
    return int(d[len(h)]), len(r)


def zh_norm(s):
    s = unicodedata.normalize("NFKC", s or "").lower()
    return "".join(c for c in s if not unicodedata.category(c)[0] in "PSZC")


# ---------------------------------------------------------------- GPU models
class Asr:
    def __init__(self, langs, whisper, paraformer):
        import torch
        self.torch = torch
        self.dev = torch.device("cuda")
        self.wm = None
        self.pf = None
        if "en" in langs:
            from transformers import WhisperForConditionalGeneration, WhisperProcessor
            from whisper_normalizer.english import EnglishTextNormalizer
            self.norm = EnglishTextNormalizer()
            self.wp = WhisperProcessor.from_pretrained(whisper)
            self.wm = WhisperForConditionalGeneration.from_pretrained(whisper, dtype=torch.float16).to(self.dev).eval()
        if "zh" in langs:
            from funasr import AutoModel
            self.pf = AutoModel(model=paraformer, disable_update=True, device="cuda:0")

    def whisper(self, wavs, bs=16):
        torch = self.torch
        order = sorted(range(len(wavs)), key=lambda i: len(wavs[i]))
        out = [None] * len(wavs)
        with torch.no_grad():
            for k in range(0, len(order), bs):
                idx = order[k:k + bs]
                feats = self.wp([wavs[i] for i in idx], sampling_rate=16000,
                                return_tensors="pt").input_features.to(self.dev, torch.float16)
                ids = self.wm.generate(feats, language="en", task="transcribe", max_new_tokens=220)
                for i, t in zip(idx, self.wp.batch_decode(ids, skip_special_tokens=True)):
                    out[i] = t
        return out

    def paraformer(self, wavs, bs=32):
        out = [None] * len(wavs)
        order = sorted(range(len(wavs)), key=lambda i: len(wavs[i]))
        for k in range(0, len(order), bs):
            idx = order[k:k + bs]
            res = self.pf.generate(input=[wavs[i] for i in idx], batch_size=len(idx), disable_pbar=True)
            for i, r in zip(idx, res):
                out[i] = r["text"]
        return out


class Nisqa:
    def __init__(self, nisqa_dir, workers):
        sys.path.insert(0, nisqa_dir)
        from nisqa.NISQA_model import nisqaModel
        self.td0 = tempfile.mkdtemp(dir="/dev/shm")
        sf.write(os.path.join(self.td0, "dummy.wav"), np.zeros(16000, np.float32), SR)
        so = sys.stdout
        sys.stdout = open(os.devnull, "w")
        try:
            self.nm = nisqaModel({"mode": "predict_dir", "pretrained_model": os.path.join(nisqa_dir, "weights", "nisqa.tar"),
                                  "data_dir": self.td0, "output_dir": None, "csv_file": None, "csv_deg": None,
                                  "num_workers": 0, "bs": 16, "ms_channel": None, "tr_bs_val": 16,
                                  "tr_num_workers": workers})
        finally:
            sys.stdout = so
        self.nm.args["tr_parallel"] = False

    def predict(self, ids, wavs):
        td = tempfile.mkdtemp(dir="/dev/shm")
        try:
            names = {f"u{k}.wav": i for k, i in enumerate(ids)}
            for f, w in zip(names, wavs):
                sf.write(os.path.join(td, f), w, SR, subtype="PCM_16")
            self.nm.args["data_dir"] = td
            so = sys.stdout
            sys.stdout = open(os.devnull, "w")
            try:
                self.nm._loadDatasetsFolder()
                df = self.nm.predict()
            finally:
                sys.stdout = so
            return {names[f]: float(m) for f, m in zip(df["deg"], df["mos_pred"])}
        finally:
            shutil.rmtree(td, ignore_errors=True)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--emb-out", default=None)
    ap.add_argument("--chunk", type=int, default=256)
    ap.add_argument("--workers", type=int, default=24, help="CPU processes for DNSMOS / WeSpeaker")
    ap.add_argument("--threads", type=int, default=2, help="onnxruntime threads per CPU process")
    ap.add_argument("--no-nisqa", action="store_true")
    ap.add_argument("--no-asr", action="store_true")
    ap.add_argument("--dnsmos", default=os.path.join(MODELS, "sig_bak_ovr.onnx"))
    ap.add_argument("--wespeaker", default=os.path.join(MODELS, "hf", "wespeaker-voxceleb-resnet221-LM",
                                                        "voxceleb_resnet221_LM.onnx"))
    ap.add_argument("--nisqa-dir", default=os.path.join(MODELS, "NISQA"))
    ap.add_argument("--whisper", default="openai/whisper-large-v3")
    ap.add_argument("--paraformer", default=os.path.join(MODELS, "hf", "paraformer-zh"))
    args = ap.parse_args()

    rows = [json.loads(l) for l in open(args.inp) if l.strip()]
    done = set()
    if os.path.exists(args.out):
        done = {json.loads(l)["id"] for l in open(args.out) if l.strip()}
    todo = [r for r in rows if r["id"] not in done]
    print(f"{len(rows)} rows, {len(done)} done, {len(todo)} to do", flush=True)
    if not todo:
        return
    langs = {r["lang"] for r in todo}

    import torch
    torch.set_num_threads(4)
    parts_dir = args.emb_out + ".parts" if args.emb_out else None
    if parts_dir:
        os.makedirs(parts_dir, exist_ok=True)
    asr = None if args.no_asr else Asr(langs, args.whisper, args.paraformer)
    nq = None if args.no_nisqa else Nisqa(args.nisqa_dir, 0)  # DataLoader workers forked inside a thread deadlocked (12-11)
    pool = get_context("spawn").Pool(args.workers, initializer=cpu_init,
                                     initargs=(args.dnsmos, args.wespeaker, args.threads))
    tp = ThreadPoolExecutor(16)
    tq = ThreadPoolExecutor(1)  # NISQA runs concurrently with ASR
    chunks = [todo[k:k + args.chunk] for k in range(0, len(todo), args.chunk)]
    t0 = time.time()
    fout = open(args.out, "a")
    nxt = pool.map_async(cpu_job, chunks[0], chunksize=4)
    nxt_load = [tp.submit(_safe_load, r) for r in chunks[0]]
    for ci, ch in enumerate(chunks):
        cpu = nxt
        cur_load = nxt_load
        if ci + 1 < len(chunks):
            nxt_load = [tp.submit(_safe_load, r) for r in chunks[ci + 1]]
        if ci + 1 < len(chunks):
            nxt = pool.map_async(cpu_job, chunks[ci + 1], chunksize=4)
        T = {}
        t_ = time.time()
        loaded = [f.result() for f in cur_load]
        T["load"] = time.time() - t_
        per = {r["id"]: {} for r in ch}
        wav = {}
        for r, x in zip(ch, loaded):
            if isinstance(x, str):
                per[r["id"]]["error"] = x
            else:
                wav[r["id"]] = x
        ok = [r for r in ch if r["id"] in wav and len(wav[r["id"]][0]) >= 1600]
        with torch.no_grad():
            t_ = time.time()
            fq = tq.submit(nq.predict, [r["id"] for r in ok], [wav[r["id"]][0] for r in ok]) if nq is not None and ok else None
            if asr is not None:
                for lang in ("en", "zh"):
                    sel = [r for r in ok if r["lang"] == lang]
                    if not sel:
                        continue
                    jobs = [(r["id"], "", wav[r["id"]][0]) for r in sel]
                    jobs += [(r["id"], "_pre", wav[r["id"]][1]) for r in sel if wav[r["id"]][1] is not None]
                    hyps = (asr.whisper if lang == "en" else asr.paraformer)([j[2] for j in jobs])
                    for (i, suf, _), h in zip(jobs, hyps):
                        per[i]["asr_hyp" + suf] = h
                    for r in sel:
                        _score(asr, r, per[r["id"]], lang)
        T["asr"] = time.time() - t_
        t_ = time.time()
        if fq is not None:
            for k, v in fq.result().items():
                per[k]["nisqa"] = v
        T["nisqa_wait"] = time.time() - t_
        t_ = time.time()
        embs = {}
        for i, o, e in cpu.get():
            per[i].update(o)
            if e is not None:
                embs[i] = e
        for r in ch:
            fout.write(json.dumps({"id": r["id"], "lang": r["lang"], **per[r["id"]]}, ensure_ascii=False) + "\n")
        fout.flush()
        if parts_dir and embs:
            np.savez(os.path.join(parts_dir, f"part_{int(time.time() * 1000)}_{ci}.npz"), **embs)
        n = min((ci + 1) * args.chunk, len(todo))
        el = time.time() - t0
        T["cpu_wait"] = time.time() - t_
        print(f"{n}/{len(todo)} {el:.0f}s  {n / el * 3600:.0f} utt/h  " + " ".join(f"{k}={v:.1f}" for k, v in T.items()), flush=True)
    pool.close()
    if args.emb_out:
        allv = {}
        if os.path.exists(args.emb_out):
            allv.update(dict(np.load(args.emb_out)))
        for f in sorted(glob.glob(os.path.join(parts_dir, "part_*.npz"))):
            allv.update(dict(np.load(f)))
        np.savez(args.emb_out, **allv)
        shutil.rmtree(parts_dir, ignore_errors=True)
    print(f"done {time.time() - t0:.0f}s", flush=True)


def _safe_load(r):
    try:
        return load_row(r)
    except Exception as ex:
        return f"load: {type(ex).__name__}: {ex}"


def _score(asr, r, p, lang):
    text = r.get("text")
    if lang == "en":
        norm = asr.norm
        f = lambda s: norm(s).split()
        key = "wer"
    else:
        f = lambda s: list(zh_norm(s))
        key = "cer"
    hyp = f(p.get("asr_hyp", ""))
    if text:
        e, n = edit_counts_tokens(f(text), hyp)
        p.update({"err": e, "nref": n, key: e / max(1, n)})
    if "asr_hyp_pre" in p:
        hp = f(p["asr_hyp_pre"])
        e2, n2 = edit_counts_tokens(hp, hyp)
        p[key + "_vs_pre"] = e2 / max(1, n2)
        if text:
            e3, n3 = edit_counts_tokens(f(text), hp)
            p.update({"err_pre": e3, key + "_pre": e3 / max(1, n3)})


if __name__ == "__main__":
    main()

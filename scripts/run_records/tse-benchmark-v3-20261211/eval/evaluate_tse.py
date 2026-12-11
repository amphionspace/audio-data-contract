#!/usr/bin/env python3
"""TSE benchmark v3 evaluation (scheme section 7, aligned with LTR evaluation/evaluate.py). See README.md.

  python evaluate_tse.py --manifest M.jsonl --mode synthetic|real --system DIR|mixture --out-dir OUT [--chunk 64]

Reuses the metric code of ../tools/screen.py (DNSMOS, WeSpeaker, NISQA, ASR, edit distance), which is copied from LTR evaluate.py.
"""
import argparse
import json
import os
import sys
import time
import unicodedata
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import get_context

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(os.path.dirname(HERE), "tools")
sys.path.insert(0, TOOLS)
PYLIB = "/workspace/workspace/mingdong/data/amphiondata/ts-short1-fix-20261209/pylib"
import screen  # noqa: E402

SR = 16000
MODELS = os.path.join(TOOLS, "models")
HUBERT = {"en": os.path.join(MODELS, "hf", "hubert-base-ls960"), "zh": os.path.join(MODELS, "hf", "chinese-hubert-base")}
WAVLM = os.path.join(MODELS, "hf", "wavlm-base-plus-sv")
SHRINK, MIN_PIECE = 0.3, 0.5


# ------------------------------------------------------------ silence regions
def silent_regions(activity, dur):
    """complement of target_activity on [0, dur], each piece shrunk by SHRINK on both sides, keep pieces >= MIN_PIECE."""
    act = sorted((max(0.0, s), min(dur, e)) for s, e in activity)
    gaps, t = [], 0.0
    for s, e in act:
        if s > t:
            gaps.append((t, s))
        t = max(t, e)
    if t < dur:
        gaps.append((t, dur))
    out = []
    for a, b in gaps:
        a2, b2 = a + SHRINK, b - SHRINK
        if b2 - a2 >= MIN_PIECE:
            out.append((a2, b2))
    return out


V = {}


def worker_init(dnsmos_path, wesp_path, threads):
    screen.cpu_init(dnsmos_path, wesp_path, threads)
    sys.path.insert(0, PYLIB)
    import torch
    from silero_vad import load_silero_vad
    V["model"] = load_silero_vad(onnx=True)
    V["torch"] = torch


def cpu_job(job):
    """DNSMOS, WeSpeaker cos (output vs ref/enroll) and silence-insertion stats for one item."""
    try:
        o = screen.load(job["out_path"])
        out = {}
        if len(o) < 1600:
            return job["id"], {"error": f"output too short ({len(o)} samples)"}
        sig, bak, ovr = screen.dnsmos(o)
        out.update({"sig": float(sig), "bak": float(bak), "ovl": float(ovr), "dur_out": len(o) / SR})
        eo = screen.wesp_emb(o)
        ref_path = job["ref_path"]  # reference (synthetic) or enrollment (real)
        er = screen.wesp_emb(screen.load(ref_path))
        c = float(eo @ er)
        out.update({"sim_wespeaker": c, "sim_wespeaker01": (c + 1) / 2})
        dur_mix = job["mixture_seconds"]
        regs = silent_regions(job["target_activity"], dur_mix) if job.get("target_activity") is not None else []
        if regs:
            torch = V["torch"]
            from silero_vad import get_speech_timestamps
            sp = 0.0
            for a, b in regs:
                seg = o[int(a * SR):int(b * SR)]
                if len(seg) >= 512:
                    ts = get_speech_timestamps(torch.from_numpy(seg), V["model"], sampling_rate=SR)
                    sp += sum(t["end"] - t["start"] for t in ts) / SR
            tot = sum(b - a for a, b in regs)
            act = [(max(0, s), min(dur_mix, e)) for s, e in job["target_activity"]]
            pa = np.concatenate([o[int(s * SR):int(e * SR)] for s, e in act]) if act else np.zeros(1, np.float32)
            ps = np.concatenate([o[int(a * SR):int(b * SR)] for a, b in regs])
            out.update({"sil_seconds": tot, "sil_vad_speech_seconds": sp, "sil_vad_frac": sp / tot,
                        "sil_energy_db": float(10 * np.log10((np.mean(ps ** 2) + 1e-12) / (np.mean(pa ** 2) + 1e-12)))})
        return job["id"], out
    except Exception as ex:
        return job["id"], {"error": f"cpu: {type(ex).__name__}: {ex}"}


# ------------------------------------------------------------ ASR helpers
def whisper_long(asr, wavs, max_s=28.0):
    """Whisper handles 30 s; longer audio is cut into <=28 s pieces whose transcripts are joined."""
    pieces, idx = [], []
    for i, w in enumerate(wavs):
        n = int(max_s * SR)
        for k in range(0, max(1, len(w)), n):
            pieces.append(w[k:k + n])
            idx.append(i)
    hy = asr.whisper(pieces)
    out = [[] for _ in wavs]
    for i, h in zip(idx, hy):
        out[i].append(h.strip())
    return [" ".join(x) for x in out]


def counts(asr, lang, ref, hyp):
    if lang == "en":
        f = lambda s: asr.norm(s).split()
    else:
        f = lambda s: list(screen.zh_norm(s))
    return screen.edit_counts_tokens(f(ref), f(hyp))


# ------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--mode", choices=["synthetic", "real"], required=True)
    ap.add_argument("--system", required=True, help="dir with <id>.wav, or the word 'mixture' (unprocessed mixture)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--name", default=None)
    ap.add_argument("--chunk", type=int, default=64)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--report-only", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    per_path = os.path.join(a.out_dir, "per_item.jsonl")
    if a.report_only:
        report(per_path, a)
        return
    mdir = os.path.dirname(os.path.abspath(a.manifest))
    rows = [json.loads(l) for l in open(a.manifest) if l.strip()]
    P = lambda p: p if p is None or os.path.isabs(p) else os.path.join(mdir, p)
    done = set()
    if os.path.exists(per_path):
        done = {json.loads(l)["id"] for l in open(per_path) if l.strip()}
    todo = [r for r in rows if r["id"] not in done]
    print(f"{len(rows)} rows, {len(done)} done, {len(todo)} to do", flush=True)
    if todo:
        run(todo, a, P, per_path)
    report(per_path, a)


def item_paths(r, a, P):
    out = P(r["mixture"]) if a.system == "mixture" else os.path.join(a.system, r["id"] + ".wav")
    ref = P(r["reference"]) if a.mode == "synthetic" else P(r["enrollment"])
    return out, ref


def run(todo, a, P, per_path):
    import torch
    import torch.nn.functional as F
    from transformers import AutoFeatureExtractor, HubertModel, WavLMForXVector
    torch.set_num_threads(4)
    dev = torch.device("cuda")
    langs = {r["lang"] for r in todo}
    asr = screen.Asr(langs, "openai/whisper-large-v3", os.path.join(MODELS, "hf", "paraformer-zh"))
    nq = screen.Nisqa(os.path.join(MODELS, "NISQA"), 0)  # DataLoader workers deadlocked (fork in a multithreaded process)
    sv_fe = AutoFeatureExtractor.from_pretrained(WAVLM)
    sv = WavLMForXVector.from_pretrained(WAVLM).to(dev).eval()
    hub = {l: HubertModel.from_pretrained(HUBERT[l]).to(dev).eval() for l in langs}
    pool = get_context("spawn").Pool(a.workers, initializer=worker_init,
                                     initargs=(os.path.join(MODELS, "sig_bak_ovr.onnx"), os.path.join(
                                         MODELS, "hf", "wespeaker-voxceleb-resnet221-LM", "voxceleb_resnet221_LM.onnx"), 2))
    tp = ThreadPoolExecutor(8)
    tq = ThreadPoolExecutor(1)

    def xvec(w):
        inp = sv_fe(w, sampling_rate=SR, return_tensors="pt").to(dev)
        return F.normalize(sv(**inp).embeddings[0], dim=-1)

    def hub11(l, w):
        return hub[l](torch.from_numpy(w)[None].to(dev).float(), output_hidden_states=True).hidden_states[11][0]

    def loadrow(r):
        out, ref = item_paths(r, a, P)
        if not os.path.exists(out):
            return "missing output " + out
        try:
            return (screen.load(out), screen.load(ref), screen.load(P(r["enrollment"])))
        except Exception as ex:
            return f"load: {type(ex).__name__}: {ex}"

    chunks = [todo[k:k + a.chunk] for k in range(0, len(todo), a.chunk)]
    fout = open(per_path, "a")
    t0 = time.time()

    def jobs(ch):
        js = []
        for r in ch:
            out, ref = item_paths(r, a, P)
            if os.path.exists(out):
                js.append({"id": r["id"], "out_path": out, "ref_path": ref, "target_activity": r.get("target_activity"),
                           "mixture_seconds": r.get("mixture_seconds") or screen.sf.info(P(r["mixture"])).duration})
        return pool.map_async(cpu_job, js, chunksize=2)

    nxt = jobs(chunks[0])
    nl = [tp.submit(loadrow, r) for r in chunks[0]]
    for ci, ch in enumerate(chunks):
        cpu, cl = nxt, nl
        if ci + 1 < len(chunks):
            nxt = jobs(chunks[ci + 1])
            nl = [tp.submit(loadrow, r) for r in chunks[ci + 1]]
        data = {r["id"]: f.result() for r, f in zip(ch, cl)}
        per = {r["id"]: {"id": r["id"], "lang": r["lang"], "class": r.get("class"), "condition": r.get("condition")} for r in ch}
        ok = []
        for r in ch:
            d = data[r["id"]]
            if isinstance(d, str):
                per[r["id"]]["error"] = d
            elif len(d[0]) < 1600:
                per[r["id"]]["error"] = "output too short"
            else:
                ok.append(r)
        with torch.no_grad():
            fq = tq.submit(nq.predict, [r["id"] for r in ok], [data[r["id"]][0] for r in ok]) if ok else None
            for lang in ("en", "zh"):
                sel = [r for r in ok if r["lang"] == lang]
                if not sel:
                    continue
                ws = [data[r["id"]][0] for r in sel]
                if a.mode == "synthetic":
                    ws = ws + [data[r["id"]][1] for r in sel]
                hy = whisper_long(asr, ws) if lang == "en" else asr.paraformer(ws)
                for k, r in enumerate(sel):
                    p = per[r["id"]]
                    p["asr_hyp"] = hy[k]
                    if r.get("text"):
                        e, n = counts(asr, lang, r["text"], hy[k])
                        p.update({"err": e, "nref": n, "wer" if lang == "en" else "cer": e / max(1, n)})
                    if a.mode == "synthetic":
                        p["asr_hyp_ref"] = hy[len(sel) + k]
                        e, n = counts(asr, lang, hy[len(sel) + k], hy[k])
                        p.update({"err_d": e, "nref_d": n, "dwer" if lang == "en" else "dcer": e / max(1, n)})
            for r in ok:
                o, ref, enr = data[r["id"]]
                tgt = ref if a.mode == "synthetic" else enr
                p = per[r["id"]]
                p["sim_wavlm"] = float(xvec(o) @ xvec(tgt))
                if a.mode == "synthetic":
                    g, h = hub11(r["lang"], o), hub11(r["lang"], ref)
                    s = (g @ h.T) / (g.norm(dim=-1)[:, None] * h.norm(dim=-1)[None, :])
                    p["speechbert"] = float(s.max(1).values.mean())
            if fq is not None:
                for k, v in fq.result().items():
                    per[k]["nisqa"] = v
        for i, o in cpu.get():
            per[i].update(o)
        for r in ch:
            fout.write(json.dumps(per[r["id"]], ensure_ascii=False) + "\n")
        fout.flush()
        n = min((ci + 1) * a.chunk, len(todo))
        print(f"{n}/{len(todo)} {time.time() - t0:.0f}s", flush=True)
    pool.close()


# ------------------------------------------------------------ report
MEAN = ["sig", "bak", "ovl", "nisqa", "speechbert", "sim_wavlm", "sim_wespeaker", "sil_vad_frac", "sil_energy_db"]
CORP = [("dwer", "err_d", "nref_d"), ("wer", "err", "nref")]


def cell_stats(items, lang):
    ok = [x for x in items if "error" not in x]
    c = {"n": len(items), "n_failed": len(items) - len(ok)}
    for k in MEAN:
        v = [x[k] for x in ok if k in x]
        if v:
            c[k] = float(np.mean(v))
            c["n_" + k] = len(v)
    if "sim_wespeaker" in c:
        c["sim_wespeaker01"] = (c["sim_wespeaker"] + 1) / 2  # = what LTR prints
    pre = "w" if lang == "en" else "c"
    for name, e, n in CORP:
        if any(e in x for x in ok):
            sel = [x for x in ok if e in x]
            nm = ("d" if name == "dwer" else "") + ("wer" if lang == "en" else "cer")
            c[nm] = sum(x[e] for x in sel) / max(1, sum(x[n] for x in sel))
    return c


def report(per_path, a):
    items = [json.loads(l) for l in open(per_path) if l.strip()]
    keyf = (lambda x: (x["lang"], x["class"], x["condition"])) if a.mode == "synthetic" else (lambda x: (x["lang"], x["condition"]))
    g = defaultdict(list)
    for x in items:
        g[keyf(x)].append(x)
    cells = {"|".join(map(str, k)): cell_stats(v, k[0]) for k, v in sorted(g.items())}
    macro = {}
    for lang in sorted({k[0] for k in g}):
        cs = [c for k, c in cells.items() if k.split("|")[0] == lang]
        m = {"n_cells": len(cs), "n": sum(c["n"] for c in cs), "n_failed": sum(c["n_failed"] for c in cs)}
        for k in set().union(*[set(c) for c in cs]) - {"n", "n_failed"}:
            if not k.startswith("n_"):
                v = [c[k] for c in cs if k in c]
                m[k] = float(np.mean(v))
        macro[lang] = m
    name = a.name or os.path.basename(os.path.normpath(a.system))
    res = {"system": name, "mode": a.mode, "manifest": os.path.abspath(a.manifest), "cells": cells, "macro_per_language": macro,
           "notes": "SIM WeSpeaker: sim_wespeaker = raw cosine, sim_wespeaker01 = (cos+1)/2 which is what LTR evaluate.py prints (mean cos then mapped). "
                    "wer/cer, dwer/dcer are corpus-level (total errors / total reference tokens) per cell; other metrics are item means; "
                    "macro = unweighted mean over cells of a language. sil_* only when target_activity gives silent regions; "
                    "speechbert: HuBERT-L11 (en facebook/hubert-base-ls960, zh TencentGameMate/chinese-hubert-base)."}
    json.dump(res, open(os.path.join(a.out_dir, "report.json"), "w"), indent=1, ensure_ascii=False)
    cols = ["n", "n_failed", "sig", "bak", "ovl", "nisqa", "speechbert", "dwer", "dcer", "wer", "cer", "sim_wavlm", "sim_wespeaker", "sim_wespeaker01", "sil_vad_frac", "sil_energy_db"]
    cols = [c for c in cols if any(c in v for v in list(cells.values()) + list(macro.values()))]
    f = lambda v: "" if v is None else (str(v) if isinstance(v, int) else f"{v:.3f}")
    L = [f"# {name} ({a.mode})", "", "| cell | " + " | ".join(cols) + " |", "|---" * (len(cols) + 1) + "|"]
    for k, c in cells.items():
        L.append(f"| {k.replace(chr(124), ' / ')} | " + " | ".join(f(c.get(x)) for x in cols) + " |")
    for k, c in macro.items():
        L.append(f"| **macro {k}** | " + " | ".join(f(c.get(x)) for x in cols) + " |")
    open(os.path.join(a.out_dir, "report.md"), "w").write("\n".join(L) + "\n\n" + res["notes"] + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

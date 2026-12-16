#!/usr/bin/env python3
"""AF-630 point 3 pilot (李煦 12-14; founder 12-15: at most 20 gpt-6.3 calls): can gpt-6.3-astra
(a) separate / denoise / dereverberate real meeting audio itself, or (b) act as the listener that picks the best
of a fixed set of separation + enhancement pipelines for the target speaker of a real window?

Stages (each in its own env; outputs under pilot33/):
  pick      [tools env]    8 real windows (original condition) with overlap, windows.jsonl + manifest-<lang>.jsonl
  sep       [real/env-diar] SepFormer-WHAMR 16k (separation + denoise + dereverb, 2 streams) -> work/sep/<id>-s{0,1}.wav
  choose    [tools env]    stream closer to the enrollment (WeSpeaker cosine) = sep_tgt, the other = sep_other
                           (control: another speaker); writes work/dfn-in.jsonl for DeepFilterNet3
  (then tools/se.py on work/dfn-in.jsonl, baselines/wesep/run_wesep.py on work/wesep-in.tsv; see README.md)
  collect   [tools env]    cand/<name>/<id>.wav for every candidate, peak 0.9, 16 kHz PCM_16
  listen    [any python]   one gpt-6.3 call per window (+ repeats), resumable, answers.jsonl
  audio_out [any python]   one call asking for processed audio back (capability check)

Candidates: wesep, ltr (TSE baselines with the enrollment), sep_tgt (SepFormer stream of the target), sep_dfn
(sep_tgt -> DeepFilterNet3), dfn_wesep (DeepFilterNet3 on the mixture -> WeSep), sep_other (control).
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import random
import sys
import urllib.request
from pathlib import Path

P = Path(__file__).resolve().parent
V = P.parent
CANDS = ["wesep", "ltr", "sep_tgt", "sep_dfn", "dfn_wesep", "sep_other"]
QUOTA = {"zh": {"alimeeting": 2, "emilia2_dialog": 2}, "en": {"ami": 1, "dipco": 1, "notsofar": 1, "chime6": 1}}


def rows(path):
    return [json.loads(x) for x in open(path) if x.strip()]


def windows():
    return rows(P / "windows.jsonl")


def cmd_pick(args):
    rng = random.Random("20261215:pilot33")
    out = []
    for lang, quota in QUOTA.items():
        rs = [r for r in rows(V / "release" / f"real-{lang}" / "manifest.jsonl") if r["condition"] == "original"]
        for src, n in quota.items():
            pool = [r for r in rs if r["source"] == src and r["mixture_seconds"] <= 25]
            pool.sort(key=lambda r: -r["overlap_ratio"])
            top = [r for r in pool if r["overlap_ratio"] >= 0.1] or pool[:10]
            got = rng.sample(top, min(n, len(top)))
            for r in got:
                root = V / "release" / f"real-{lang}"
                out.append({**r, "mixture": str(root / r["mixture"]), "enrollment": str(root / r["enrollment"])})
    with open(P / "windows.jsonl", "w") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    for lang in QUOTA:
        with open(P / f"manifest-{lang}.jsonl", "w") as f:
            for r in out:
                if r["lang"] == lang:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps([(r["id"], r["overlap_ratio"], r["mixture_seconds"]) for r in out], ensure_ascii=False))


def cmd_sep(args):
    import torch
    import torchaudio
    from speechbrain.inference.separation import SepformerSeparation

    m = P / "models" / "sepformer-whamr16k"
    model = SepformerSeparation.from_hparams(source=str(m), savedir=str(m), run_opts={"device": "cuda"})
    (P / "work" / "sep").mkdir(parents=True, exist_ok=True)
    for r in windows():
        w, sr = torchaudio.load(r["mixture"])
        assert sr == 16000
        with torch.no_grad():
            est = model.separate_batch(w[:1].to("cuda"))[0].cpu()  # [T, 2]
        for k in range(est.shape[1]):
            torchaudio.save(str(P / "work" / "sep" / f"{r['id']}-s{k}.wav"), est[:, k][None], 16000)
    print("sep done")


def cmd_choose(args):
    sys.path.insert(0, str(V / "tools"))
    import numpy as np
    import screen

    m = V / "tools" / "models"
    screen.cpu_init(str(m / "sig_bak_ovr.onnx"),
                    str(m / "hf" / "wespeaker-voxceleb-resnet221-LM" / "voxceleb_resnet221_LM.onnx"), 4)
    sel, dfn = {}, []
    for r in windows():
        e = screen.wesp_emb(screen.load(r["enrollment"]))
        cos = []
        for k in (0, 1):
            x = screen.wesp_emb(screen.load(str(P / "work" / "sep" / f"{r['id']}-s{k}.wav")))
            cos.append(float(np.dot(e, x) / (np.linalg.norm(e) * np.linalg.norm(x))))
        t = int(np.argmax(cos))
        sel[r["id"]] = {"sep_tgt": t, "sep_other": 1 - t, "cos": [round(c, 3) for c in cos]}
        dfn.append({"id": f"{r['id']}-sep", "path": str(P / "work" / "sep" / f"{r['id']}-s{t}.wav")})
        dfn.append({"id": f"{r['id']}-mix", "path": r["mixture"]})
    (P / "work" / "choose.json").write_text(json.dumps(sel, indent=1))
    with open(P / "work" / "dfn-in.jsonl", "w") as f:
        for x in dfn:
            f.write(json.dumps(x) + "\n")
    print(json.dumps(sel))


def cmd_collect(args):
    import numpy as np
    import soundfile as sf

    sel = json.loads((P / "work" / "choose.json").read_text())
    with open(P / "work" / "wesep-in.tsv", "w") as f:
        for r in windows():
            f.write(f"{r['id']}\t{P / 'work' / 'dfn' / (r['id'] + '-mix.wav')}\t{r['enrollment']}\n")
    for r in windows():
        lang, i = r["lang"], r["id"]
        src = {"wesep": V / "eval/sys/wesep" / f"real-{lang}" / f"{i}.wav",
               "ltr": V / "eval/sys/ltr560" / f"real-{lang}" / f"{i}.wav",
               "sep_tgt": P / "work" / "sep" / f"{i}-s{sel[i]['sep_tgt']}.wav",
               "sep_other": P / "work" / "sep" / f"{i}-s{sel[i]['sep_other']}.wav",
               "sep_dfn": P / "work" / "dfn" / f"{i}-sep.wav",
               "dfn_wesep": P / "work" / "wesep-out" / f"{i}.wav"}
        for name, s in src.items():
            if not s.exists():
                print("missing", name, s)
                continue
            w, sr = sf.read(s, dtype="float32")
            assert sr == 16000, s
            w = w * (0.9 / max(float(np.abs(w).max()), 1e-9))
            d = P / "cand" / name
            d.mkdir(parents=True, exist_ok=True)
            sf.write(d / f"{i}.wav", w, 16000, subtype="PCM_16")
    print("collected")


# --- model calls (gpt-6.3-astra via the ai2api gateway; key read at run time, never copied) --------------------------
BASE = "https://ai2api.amphiondev.com/v1"
MODEL = "gpt-6.3-astra"
PROMPT = (
    "你在给真实会议录音做目标说话人提取的人工核验。只根据你实际听到的声音回答，听不出就说听不出，不要猜。\n"
    "音频 A 是会议原始录音（远场，可能有混响、噪声和别人说话）。音频 B 是目标说话人的另一段录音（注册段）。"
    "目标说话人在 A 里说的内容是：「{text}」\n"
    "后面的 1–{n} 号音频是不同处理方法从 A 里提取出来的目标说话人音轨。逐个听，然后对每一号回答：\n"
    "- speaker：主要是不是目标说话人（是 / 混有别人 / 主要是别人 / 听不出）\n"
    "- residue：噪声和混响残留（干净 / 轻微 / 明显）\n"
    "- distortion：处理带来的失真，比如吞字、断续、金属声、机器感（无 / 轻微 / 严重）\n"
    "- content：上面那句内容听得出多少（完整 / 大部分 / 少部分 / 基本没有）\n"
    "最后给出 ranking：从最好到最差的编号列表（最好 = 最像只有目标说话人、内容完整、干净自然的录音），"
    "以及 usable_as_reference：哪些编号可以直接当这句话的干净参考（可以为空列表）。\n"
    "只输出一行 JSON：{{\"items\": {{\"1\": {{\"speaker\": \"\", \"residue\": \"\", \"distortion\": \"\", \"content\": \"\"}}, ...}}, "
    "\"ranking\": [], \"usable_as_reference\": [], \"note\": \"一两句话说明依据\"}}")


def post(body):
    key = json.load(open(os.path.expanduser("~/.codex/auth.json")))["OPENAI_API_KEY"]
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({"https": "http://127.0.0.1:7890"}))
    req = urllib.request.Request(BASE + "/responses", data=json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    try:
        with opener.open(req, timeout=900) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")[:1000]


def audio(path):
    return {"type": "input_audio", "audio_url": "data:audio/wav;base64," + base64.b64encode(open(path, "rb").read()).decode()}


def text_of(r):
    return "".join(c.get("text", "") for o in r.get("output", []) if o.get("type") == "message" for c in o.get("content", []))


def cmd_listen(args):
    path = P / "answers.jsonl"
    done = {json.loads(x)["key"] for x in open(path)} if path.exists() else set()
    ws = windows()
    jobs = [(w, 0) for w in ws] + [(w, 1) for w in ws[:: max(1, len(ws) // args.repeats)][:args.repeats]]
    calls = 0
    with open(path, "a") as f:
        for w, rep in jobs:
            key = f"{w['id']}#{rep}"
            if key in done:
                continue
            if calls >= args.max_calls:
                break
            order = CANDS[:]
            random.Random(f"{key}:order").shuffle(order)
            content = [{"type": "input_text", "text": PROMPT.format(text=w["text"], n=len(order))},
                       {"type": "input_text", "text": "音频 A（会议原始录音）："}, audio(w["mixture"]),
                       {"type": "input_text", "text": "音频 B（注册段）："}, audio(w["enrollment"])]
            for k, name in enumerate(order, 1):
                content += [{"type": "input_text", "text": f"{k} 号："}, audio(P / "cand" / name / f"{w['id']}.wav")]
            st, r = post({"model": MODEL, "input": [{"role": "user", "content": content}]})
            calls += 1
            rec = {"key": key, "id": w["id"], "repeat": rep, "order": order, "status": st}
            if st == 200:
                rec.update({"answer": text_of(r), "usage": r.get("usage")})
            else:
                rec["error"] = r
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            print(key, st, (rec.get("answer") or rec.get("error"))[:200], flush=True)
    print("calls", calls)


def cmd_audio_out(args):
    """Capability check: ask for processed audio back (audio output modality), one window."""
    w = windows()[0]
    content = [{"type": "input_text", "text": "请把这段会议录音里与注册段同一个人的声音单独提取出来，去掉其他人声、噪声和混响，"
                                              "直接输出处理后的音频（wav）。音频 A 是会议录音，音频 B 是注册段。"},
               {"type": "input_text", "text": "音频 A："}, audio(w["mixture"]),
               {"type": "input_text", "text": "音频 B："}, audio(w["enrollment"])]
    out = []
    for body in ({"model": MODEL, "input": [{"role": "user", "content": content}], "modalities": ["text", "audio"],
                  "audio": {"voice": "alloy", "format": "wav"}},
                 {"model": MODEL, "input": [{"role": "user", "content": content}]}):
        st, r = post(body)
        kinds = sorted({c.get("type") for o in r.get("output", []) for c in o.get("content", []) or []}) if st == 200 else None
        rec = {"body_keys": sorted(body), "status": st, "output_types": kinds,
               "answer": text_of(r)[:1500] if st == 200 else r, "usage": r.get("usage") if st == 200 else None}
        out.append(rec)
        print(json.dumps(rec, ensure_ascii=False)[:800], flush=True)
        if st != 200 and len(out) == 1:
            continue  # parameter rejected: no generation; try the plain request once
        if st == 200:
            break
    (P / "audio_out.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("pick", "sep", "choose", "collect", "audio_out"):
        sub.add_parser(name)
    s = sub.add_parser("listen")
    s.add_argument("--repeats", type=int, default=2)
    s.add_argument("--max-calls", type=int, default=10)
    a = ap.parse_args()
    globals()[f"cmd_{a.cmd}"](a)


if __name__ == "__main__":
    main()

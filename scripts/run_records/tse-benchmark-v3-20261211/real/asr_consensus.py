#!/usr/bin/env python3
"""Two-ASR consensus transcription for utterance segments.

  asr_consensus.py run --model {paraformer,sensevoice,whisper,parakeet} IN OUT_PART [--bs N]
  asr_consensus.py merge IN PART_A PART_B OUT [--threshold 0.10]

IN rows: {"id","path","lang","start","end",...}. zh pair: paraformer(primary)+sensevoice;
en pair: whisper(primary)+parakeet. `run` is resumable (appends, skips done ids) and only
processes rows whose lang matches the model. Envs: zh -> fun-asr-nano (funasr), en -> nemo-asr.
"""
import argparse, glob, json, os, re, sys, time, unicodedata
import numpy as np

MODEL_LANG = {"paraformer": "zh", "sensevoice": "zh", "whisper": "en", "parakeet": "en"}
MODEL_NAME = {"paraformer": "paraformer-zh", "sensevoice": "sensevoice-small",
              "whisper": "whisper-large-v3", "parakeet": "parakeet-tdt-0.6b-v3"}
PRIMARY = {"zh": "paraformer", "en": "whisper"}
SR = 16000
HUB = os.path.expanduser("~/.cache/huggingface/hub")


def snap(repo):
    return sorted(glob.glob(f"{HUB}/models--{repo.replace('/', '--')}/snapshots/*"))[-1]


def load_seg(r):
    import soundfile as sf
    info = sf.info(r["path"])
    sr = info.samplerate
    s = int(round(float(r["start"]) * sr)); e = int(round(float(r["end"]) * sr))
    x, _ = sf.read(r["path"], start=s, stop=e, dtype="float32", always_2d=True)
    x = x.mean(1)
    if sr != SR:
        from scipy.signal import resample_poly
        from math import gcd
        g = gcd(sr, SR)
        x = resample_poly(x, SR // g, sr // g).astype("float32")
    return x


def read_jsonl(p):
    with open(p) as f:
        return [json.loads(l) for l in f if l.strip()]


# ---------------- run ----------------
def make_asr(model, dev):
    if model == "paraformer":
        from funasr import AutoModel
        m = AutoModel(model="paraformer-zh", punc_model="ct-punc", hub="ms",
                      device=dev, disable_update=True, disable_pbar=True)
        return lambda xs: [o["text"] for o in m.generate(input=xs, batch_size=len(xs), disable_pbar=True)]
    if model == "sensevoice":
        from funasr import AutoModel
        from funasr.utils.postprocess_utils import rich_transcription_postprocess as pp
        m = AutoModel(model="iic/SenseVoiceSmall", hub="ms", device=dev, disable_update=True,
                      disable_pbar=True)
        return lambda xs: [pp(o["text"]) for o in m.generate(input=xs, language="zh", use_itn=True,
                                                           batch_size=len(xs), disable_pbar=True)]
    if model == "whisper":
        import torch
        from transformers import WhisperForConditionalGeneration, WhisperProcessor
        p = WhisperProcessor.from_pretrained(snap("openai/whisper-large-v3"))
        w = WhisperForConditionalGeneration.from_pretrained(snap("openai/whisper-large-v3"),
                                                            torch_dtype=torch.float16).to(dev).eval()

        def f(xs):
            long = max(len(x) for x in xs) > 30 * SR
            inp = p(xs, sampling_rate=SR, return_tensors="pt", truncation=not long, padding="longest",
                    return_attention_mask=True)
            if not long:
                inp.pop("attention_mask", None)
            inp = {k: v.to(dev) for k, v in inp.items()}
            inp["input_features"] = inp["input_features"].half()
            with torch.no_grad():
                out = w.generate(**inp, language="en", task="transcribe", num_beams=1, condition_on_prev_tokens=False) if long else \
                      w.generate(**inp, language="en", task="transcribe", num_beams=1)
            return [t.strip() for t in p.batch_decode(out, skip_special_tokens=True)]
        return f
    if model == "parakeet":
        import nemo.collections.asr as nemo_asr
        path = os.environ.get("PARAKEET_NEMO", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../tmp-asr/parakeet.nemo"))
        m = nemo_asr.models.ASRModel.restore_from(path, map_location=dev)
        m.eval()

        def f(xs):
            out = m.transcribe(xs, batch_size=len(xs), verbose=False)
            if isinstance(out, tuple):
                out = out[0]
            return [(o.text if hasattr(o, "text") else o) for o in out]
        return f
    raise ValueError(model)


def cmd_run(a):
    import torch
    lang = MODEL_LANG[a.model]
    rows = [r for r in read_jsonl(a.inp) if r.get("lang") == lang]
    done = set()
    if os.path.exists(a.out):
        done = {r["id"] for r in read_jsonl(a.out)}
    rows = [r for r in rows if r["id"] not in done]
    print(f"[{a.model}] todo={len(rows)} done={len(done)}", file=sys.stderr)
    if not rows:
        return
    dev = "cuda:0" if torch.cuda.is_available() else "cpu"
    asr = make_asr(a.model, dev)
    rows.sort(key=lambda r: float(r["end"]) - float(r["start"]))
    t0 = time.time(); n = 0; audio_s = 0.0
    with open(a.out, "a") as fo:
        for i in range(0, len(rows), a.bs):
            b = rows[i:i + a.bs]
            xs = [load_seg(r) for r in b]
            xs = [x if len(x) >= 1600 else np.pad(x, (0, 1600 - len(x))) for x in xs]
            hyp = asr(xs)
            for r, h in zip(b, hyp):
                fo.write(json.dumps({"id": r["id"], "model": MODEL_NAME[a.model], "hyp": h}, ensure_ascii=False) + "\n")
            fo.flush(); n += len(b); audio_s += sum(len(x) for x in xs) / SR
    dt = time.time() - t0
    print(f"[{a.model}] {n} utts {audio_s:.0f}s audio in {dt:.1f}s -> {n/dt:.2f} utt/s, RTFx {audio_s/dt:.0f}", file=sys.stderr)


# ---------------- normalize / merge ----------------
CN_D = {c: i for i, c in enumerate("零一二三四五六七八九")}; CN_D["〇"] = 0; CN_D["两"] = 2
CN_U = {"十": 10, "百": 100, "千": 1000}
CN_RUN = re.compile("[零〇一二三四五六七八九两十百千万亿]+")


def _cn_to_int(s):
    if not any(c in CN_U or c in "万亿" for c in s):
        return "".join(str(CN_D[c]) for c in s)  # digit-by-digit (e.g. 二零二四)
    def sec(t):
        tot = cur = 0
        for c in t:
            if c in CN_D: cur = CN_D[c]
            else:
                tot += (cur or 1) * CN_U[c]; cur = 0
        return tot + cur
    total = 0
    if "亿" in s:
        h, s = s.split("亿", 1); total += sec(h) * 10**8
    if "万" in s:
        h, s = s.split("万", 1); total += sec(h) * 10**4
    return str(total + sec(s))


def _cn_num_sub(m):
    try:
        return _cn_to_int(m.group(0))
    except Exception:
        return m.group(0)


def norm_zh(t):
    t = re.sub(r"<\|[^|]*\|>", "", t)
    t = unicodedata.normalize("NFKC", t).lower()
    t = CN_RUN.sub(_cn_num_sub, t)
    return "".join(c for c in t if unicodedata.category(c)[0] in "LN")


_EN = None
def norm_en(t):
    global _EN
    if _EN is None:
        try:
            from whisper_normalizer.english import EnglishTextNormalizer
        except ImportError:
            from transformers.models.whisper.english_normalizer import EnglishTextNormalizer
            import json as _j
            _EN = EnglishTextNormalizer({})
        else:
            _EN = EnglishTextNormalizer()
    return _EN(t)


def lev_module():
    try:
        from rapidfuzz.distance import Levenshtein as L
        return L
    except ImportError:
        class L:  # pure-python fallback (works on str or list)
            @staticmethod
            def distance(a, b):
                prev = list(range(len(b) + 1))
                for i, x in enumerate(a, 1):
                    cur = [i]
                    for j, y in enumerate(b, 1):
                        cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
                    prev = cur
                return prev[-1]
        return L


def cmd_merge(a):
    L = lev_module()
    rows = read_jsonl(a.inp)
    parts = {}
    for p in (a.part_a, a.part_b):
        for r in read_jsonl(p):
            parts.setdefault(r["id"], {})[r["model"]] = r["hyp"]
    n = 0
    with open(a.out, "w") as fo:
        for r in rows:
            h = parts.get(r["id"], {})
            lang = r["lang"]
            ma, mb = (MODEL_NAME[PRIMARY[lang]], MODEL_NAME["sensevoice" if lang == "zh" else "parakeet"])
            if ma not in h or mb not in h:
                continue
            nf = norm_zh if lang == "zh" else norm_en
            na, nb = nf(h[ma]), nf(h[mb])
            if lang == "en":
                wa, wb = na.split(), nb.split()
                d = L.distance(wa, wb); den = len(wa)
            else:
                d = L.distance(na, nb); den = len(na)
            rate = d / den if den else (0.0 if not nb else 1.0)
            o = dict(r)
            o.update({"asr": {ma: h[ma], mb: h[mb]}, "norm": {ma: na, mb: nb}, "diff_rate": round(rate, 4),
                      "consensus": bool(rate <= a.threshold and den > 0), "text": h[ma],
                      "text_source": f"asr-consensus:{ma}+{mb}"})
            fo.write(json.dumps(o, ensure_ascii=False) + "\n"); n += 1
    print(f"merged {n}/{len(rows)} rows -> {a.out}", file=sys.stderr)


def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("run"); r.add_argument("--model", required=True, choices=list(MODEL_LANG))
    r.add_argument("inp"); r.add_argument("out"); r.add_argument("--bs", type=int, default=16)
    m = sp.add_parser("merge"); m.add_argument("inp"); m.add_argument("part_a"); m.add_argument("part_b")
    m.add_argument("out"); m.add_argument("--threshold", type=float, default=0.10)
    a = ap.parse_args()
    {"run": cmd_run, "merge": cmd_merge}[a.cmd](a)


if __name__ == "__main__":
    main()

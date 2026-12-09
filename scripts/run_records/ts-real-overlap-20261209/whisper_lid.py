"""Spoken-language probabilities from whisper-large-v3 for the rows of an Arabic training version (lid-v2, 2026-11-30).

Why: the ar-train-v1 cleaning decoded both engines with language=ar, so English speech under an Arabic translated
subtitle was "transcribed" into that Arabic translation and passed (open-audio-llm-71, task 32: yodas_ar 45.7% English
by the original Qwen3-ASR-1.7B with automatic language). Here whisper runs one decoder step after <|startoftranscript|>
on the clip (whole clip, <= 30 s, padded as whisper does) and the softmax over its language tokens is the spoken-language
distribution; no transcript, no forced language.

    python whisper_lid.py --dataset yodas_ar --version ar-train-v1.1-20261128 --prefix yodas-ar --out OUT.jsonl
        [--ids IDS.txt] [--shard K --shards N] [--batch 64]
Output rows: {"id", "duration", "p_ar", "top": [[lang, p], ...5]}.
"""
import argparse
import gzip
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from torch.utils.data import DataLoader, Dataset

D = "/workspace/data/datasets"
MODEL = "openai/whisper-large-v3"


def rows(dataset, version, prefix, ids=None):
    base = f"{D}/{dataset}/versions/{version}/{prefix}"
    rec = {}
    with gzip.open(f"{base}_recordings_train.jsonl.gz", "rt") as f:
        for line in f:
            r = json.loads(line)
            rec[r["id"]] = r
    out = []
    with gzip.open(f"{base}_supervisions_train.jsonl.gz", "rt") as f:
        for line in f:
            s = json.loads(line)
            if ids is not None and s["id"] not in ids:
                continue
            r = rec[s["recording_id"]]
            out.append((s["id"], r["sources"][0]["source"], r["sampling_rate"], s["start"], s["duration"]))
    return out


class Clips(Dataset):
    def __init__(self, items):
        self.items = items

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        sid, path, sr, start, dur = self.items[i]
        try:
            x, rate = sf.read(path, dtype="float32", start=int(round(start * sr)), frames=int(round(min(dur, 30.0) * sr)),
                              always_2d=True)
            x = x[:, 0]
            if rate != 16000:
                from scipy.signal import resample_poly
                g = np.gcd(rate, 16000)
                x = resample_poly(x, 16000 // g, rate // g).astype(np.float32)
            err = None
        except Exception as exc:  # unreadable clip: reported, not judged
            x, err = np.zeros(1600, dtype=np.float32), repr(exc)[:200]
        return sid, dur, x, err


def collate(batch):
    return list(zip(*batch))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", default="")
    p.add_argument("--version", default="")
    p.add_argument("--prefix", default="")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--ids", type=Path)
    p.add_argument("--items", type=Path, help="JSONL rows instead of a lhotse version (then --dataset/--version/--prefix unused)")
    p.add_argument("--shard", type=int, default=0)
    p.add_argument("--shards", type=int, default=1)
    p.add_argument("--batch", type=int, default=64)
    p.add_argument("--workers", type=int, default=12)
    args = p.parse_args()
    from transformers import WhisperFeatureExtractor, WhisperForConditionalGeneration, WhisperTokenizer

    ids = {l.strip() for l in open(args.ids) if l.strip()} if args.ids else None
    if args.items:  # pre-built rows: {"id", "path", "sr", "start", "duration"} per line (audio-record datasets)
        items = [tuple(r[k] for k in ("id", "path", "sr", "start", "duration")) for r in map(json.loads, open(args.items))
                 if ids is None or r["id"] in ids][args.shard::args.shards]
    else:
        items = rows(args.dataset, args.version, args.prefix, ids)[args.shard::args.shards]
    done = set()
    # resume: rows already in this file or in any sibling shard file of the same output (other shardings of other id lists)
    stem = args.out.name.split(".shard")[0]
    for f in [args.out] + sorted(args.out.parent.glob(stem + ".shard*.jsonl")):
        if f.exists():
            done |= {json.loads(l)["id"] for l in open(f) if l.strip()}
    items = [x for x in items if x[0] not in done]
    print(json.dumps({"todo": len(items), "done": len(done)}), file=sys.stderr, flush=True)
    fe = WhisperFeatureExtractor.from_pretrained(MODEL)
    tok = WhisperTokenizer.from_pretrained(MODEL)
    model = WhisperForConditionalGeneration.from_pretrained(MODEL, torch_dtype=torch.float16).cuda().eval()
    from transformers.models.whisper.tokenization_whisper import LANGUAGES
    names = [c for c in LANGUAGES if tok.convert_tokens_to_ids(f"<|{c}|>") != tok.unk_token_id]
    lang_ids = torch.tensor(tok.convert_tokens_to_ids([f"<|{c}|>" for c in names]), device="cuda")
    ar = names.index("ar")
    sot = tok.convert_tokens_to_ids("<|startoftranscript|>")
    loader = DataLoader(Clips(items), batch_size=args.batch, num_workers=args.workers, collate_fn=collate)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "a", encoding="utf-8") as f, torch.inference_mode():
        for n, (sids, durs, xs, errs) in enumerate(loader):
            feats = fe(list(xs), sampling_rate=16000, return_tensors="pt", device="cuda").input_features
            feats = feats.to("cuda", torch.float16)
            dec = torch.full((len(sids), 1), sot, device="cuda")
            logits = model(input_features=feats, decoder_input_ids=dec).logits[:, 0, :]
            prob = torch.softmax(logits[:, lang_ids].float(), dim=-1)
            top = torch.topk(prob, 5, dim=-1)
            for i, sid in enumerate(sids):
                row = {"id": sid, "duration": round(durs[i], 3), "p_ar": round(float(prob[i, ar]), 4),
                       "top": [[names[k], round(float(v), 4)] for v, k in zip(top.values[i].tolist(), top.indices[i].tolist())]}
                if errs[i]:
                    row["error"] = errs[i]
                f.write(json.dumps(row) + "\n")
            if n % 200 == 0:
                f.flush()
                print(json.dumps({"batches": n, "rows": (n + 1) * args.batch}), file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()

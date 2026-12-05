"""Transcribe every fleurs_zh train supervision with a local vLLM Qwen3-ASR-1.7B, language auto (no to_language), so
English that the speaker actually reads comes out in Latin letters. Used to decide whether the Latin parentheticals in
the training text are read. Usage: python asr_fleurs_zh.py PORT OUT.jsonl"""
import base64
import gzip
import io
import json
import sys
from concurrent.futures import ThreadPoolExecutor

import soundfile as sf
from lhotse import Recording
from openai import OpenAI

port, out = sys.argv[1], sys.argv[2]
D = "/workspace/data/datasets/fleurs_zh/versions"
sups = [json.loads(l) for l in gzip.open(f"{D}/legacy-20260804-final-v2-20261123/text/train_sup_0.jsonl.gz", "rt")]
recs = {r["id"]: Recording.from_dict(r) for r in map(json.loads, gzip.open(f"{D}/legacy/manifests/fleurs_zh_recordings_train.jsonl.gz", "rt"))}
client = OpenAI(base_url=f"http://127.0.0.1:{port}/v1", api_key="x", timeout=300)


def run(s):
    try:
        rec = recs[s["recording_id"]]
        a = rec.load_audio(offset=s["start"], duration=s["duration"], channels=s["channel"]).reshape(-1)
        if rec.sampling_rate != 16000:
            import librosa
            a = librosa.resample(a, orig_sr=rec.sampling_rate, target_sr=16000)
        buf = io.BytesIO()
        sf.write(buf, a, 16000, format="WAV")
        url = "data:audio/wav;base64," + base64.b64encode(buf.getvalue()).decode()
        x = client.chat.completions.create(model="Qwen3-ASR-1.7B", temperature=0, max_tokens=1024,
                                           messages=[{"role": "user", "content": [{"type": "audio_url", "audio_url": {"url": url}}]}],
                                           extra_body={"repetition_penalty": 1.1})
        raw = (x.choices[0].message.content or "").strip()
        return {"id": s["id"], "raw": raw, "asr": raw.split("<asr_text>", 1)[1].strip() if "<asr_text>" in raw else raw}
    except Exception as e:  # noqa: BLE001 - recorded in the row
        return {"id": s["id"], "error": repr(e)[:300]}


with ThreadPoolExecutor(32) as ex, open(out, "w") as f:
    n = err = 0
    for r in ex.map(run, sups):
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
        n += 1
        err += "error" in r
print("finished", n, "errors", err, flush=True)

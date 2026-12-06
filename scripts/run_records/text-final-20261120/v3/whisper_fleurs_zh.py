"""Second opinion for judge.py: whisper-large-v3 (vLLM, language zh) transcripts of every fleurs_zh train supervision.
Whisper has no FLEURS training data and no "中文名（English）" habit, so Latin letters in its output are evidence the
speaker said them. Usage: python whisper_fleurs_zh.py PORT OUT.jsonl"""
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
        buf.seek(0)
        x = client.audio.transcriptions.create(model="whisper-large-v3", file=("a.wav", buf), language="zh", temperature=0)
        return {"id": s["id"], "whisper": x.text.strip()}
    except Exception as e:  # noqa: BLE001 - recorded in the row
        return {"id": s["id"], "error": repr(e)[:300]}


with ThreadPoolExecutor(32) as ex, open(out, "w") as f:
    n = err = 0
    for r in ex.map(run, sups):
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
        n += 1
        err += "error" in r
print("finished", n, "errors", err, flush=True)

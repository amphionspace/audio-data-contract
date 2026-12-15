"""Regenerate every released real-scene mixture straight from the raw recording (write_audio.read semantics:
sample range [round(start*sr), round(end*sr)) of channel `channel`, resample_poly only if sr != 16000, PCM16 write)
and compare with release/real-*/audio/*/mixture/*.wav."""
import json, io, sys, collections, numpy as np, soundfile as sf
from scipy.signal import resample_poly
V = "/workspace/workspace/mingdong/data/amphiondata/tse-benchmark-v3-20261211"
SR = 16000
res = collections.defaultdict(list); sr_seen = collections.defaultdict(collections.Counter); bad = []
for lang in ["zh", "en"]:
    win = {}
    for l in open(f"{V}/real/windows-{lang}.jsonl"):
        w = json.loads(l); win[w["id"]] = w
    seen = set()
    for l in open(f"{V}/release/real-{lang}/manifest.jsonl"):
        m = json.loads(l)
        if m["window_id"] in seen: continue
        seen.add(m["window_id"]); w = win[m["window_id"]]
        src = w["mix_src"]; info = sf.info(src["path"])
        a, b = max(0, int(round(w["start"] * info.samplerate))), min(info.frames, int(round(w["end"] * info.samplerate)))
        x, sr = sf.read(src["path"], start=a, stop=b, dtype="float32", always_2d=True)
        x = x[:, src.get("channel", 0)]
        if sr != SR: x = resample_poly(x, SR, sr).astype("float32")
        bio = io.BytesIO(); sf.write(bio, x, SR, format="WAV", subtype="PCM_16"); bio.seek(0)
        mine = sf.read(bio, dtype="int16")[0]
        rel = sf.read(f"{V}/release/real-{lang}/{m['mixture']}", dtype="int16")[0]
        ok = len(mine) == len(rel) and bool(np.array_equal(mine, rel))
        res[(lang, w["source"])].append(ok); sr_seen[(lang, w["source"])][(sr, info.channels, info.format)] += 1
        if not ok: bad.append((m["window_id"], len(mine), len(rel), int(np.abs(mine.astype(int) - rel[:len(mine)]).max()) if len(mine) == len(rel) else None))
out = {f"{k[0]}:{k[1]}": dict(n=len(v), exact=sum(v), formats={str(f): c for f, c in sr_seen[k].items()}) for k, v in res.items()}
print(json.dumps(out, indent=1)); print("mismatches", bad[:20])
json.dump(dict(summary=out, mismatches=bad), open(f"{V}/repro/real_mix_test.json", "w"), indent=1)

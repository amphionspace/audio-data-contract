"""Exact sample-range cut table for the real part: 300 mixtures (stage: raw recording -> release mixture) and 222 unique
enrollment stage-A cuts (raw -> real/audio/enroll wav that DeepFilterNet3 reads). Output repro/real_cuts.json."""
import json, glob, hashlib, sys
import soundfile as sf
V = "/workspace/workspace/mingdong/data/amphiondata/tse-benchmark-v3-20261211"
sys.path.insert(0, V + "/real/scripts")
lags = json.load(open(V + "/repro/real_enroll_lags.json"))
cands = {}
for f in glob.glob(V + "/real/cands/enroll-*.audio.jsonl"):
    for l in open(f): r = json.loads(l); cands[r["id"]] = r
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
out = {"windows": [], "enrollments": []}
for lang in ["zh", "en"]:
    win = {json.loads(l)["id"]: json.loads(l) for l in open(f"{V}/real/windows-{lang}.jsonl")}
    seenw, seene = set(), set()
    for l in open(f"{V}/release/real-{lang}/manifest.jsonl"):
        m = json.loads(l)
        if m["window_id"] not in seenw:
            seenw.add(m["window_id"]); w = win[m["window_id"]]; s = w["mix_src"]; info = sf.info(s["path"])
            a = max(0, int(round(w["start"] * info.samplerate))); b = min(info.frames, int(round(w["end"] * info.samplerate)))
            out["windows"].append(dict(lang=lang, window_id=w["id"], source=w["source"], raw=s["path"], channel=s.get("channel", 0), raw_sr=info.samplerate,
                                       start_sample=a, n_samples=b - a, release_file=f"release/real-{lang}/{m['mixture']}", sha256_release_wav=sha(f"{V}/release/real-{lang}/{m['mixture']}")))
        if m["condition"] == "original" and m["enroll_id"] not in seene:
            seene.add(m["enroll_id"]); c = cands[m["enroll_id"]]; s = c["audio_src"]; st = sf.info(c["path"])
            row = dict(lang=lang, enroll_id=c["id"], source=c["source"], kind=s["kind"], n_samples=st.frames, gain_db=s.get("gain_db"), sha256_stageA_wav=sha(c["path"]))
            if s["kind"] == "ami_ihm_parquet":
                row.update(raw=s["parquet"], parquet_row=s["row"], audio_id=s.get("audio_id"))
            else:
                info = sf.info(s["path"]); a0 = int(round(s["src_start"] * info.samplerate))
                lag = lags.get(c["id"], {}).get("lag", 0)
                row.update(raw=s["path"], channel=s.get("channel", 0), raw_sr=info.samplerate, start_sample=a0 + lag, ms_rounding_lag_samples=lag)
            out["enrollments"].append(row)
json.dump(out, open(V + "/repro/real_cuts.json", "w"), indent=0)
print(len(out["windows"]), len(out["enrollments"]))

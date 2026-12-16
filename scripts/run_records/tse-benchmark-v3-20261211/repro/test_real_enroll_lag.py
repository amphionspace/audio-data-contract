"""For stage-A cuts that do not reproduce from the ms-rounded src_start/src_end recorded in real/cands, search the integer
sample lag (+-40) of the start index that reproduces the stored cut bit-exactly. Output: repro/real_enroll_lags.json"""
import json, glob, io, sys, collections, numpy as np, soundfile as sf
V = "/workspace/workspace/mingdong/data/amphiondata/tse-benchmark-v3-20261211"
sys.path.insert(0, V + "/real/scripts")
import write_audio as WA
SR = 16000
cands = {}
for f in glob.glob(V + "/real/cands/enroll-*.audio.jsonl"):
    for l in open(f): r = json.loads(l); cands[r["id"]] = r
bad = [b[0] for b in json.load(open(V + "/repro/real_enroll_AC.json"))["badA"]]
out = {}
for i in bad:
    c = cands[i]; s = c["audio_src"]; st = sf.read(c["path"], dtype="int16")[0]
    info = sf.info(s["path"]); a0 = int(round(s["src_start"] * info.samplerate)); n = len(st)
    found = None
    for d in range(-40, 41):
        x = sf.read(s["path"], start=a0 + d, stop=a0 + d + n, dtype="float32", always_2d=True)[0][:, s.get("channel", 0)]
        x, _ = WA.level(x, c["source"])
        bio = io.BytesIO(); sf.write(bio, x, SR, format="WAV", subtype="PCM_16"); bio.seek(0)
        if np.array_equal(sf.read(bio, dtype="int16")[0], st): found = d; break
    out[i] = dict(source=c["source"], recorded_start_sample=a0, n=n, lag=found, shift_applied=c.get("shift_applied"), offset_used_s=c.get("offset_used_s"))
cnt = collections.Counter((v["source"], v["lag"]) for v in out.values())
print(sorted(cnt.items(), key=str)); print("unresolved", sum(1 for v in out.values() if v["lag"] is None), "of", len(out))
json.dump(out, open(V + "/repro/real_enroll_lags.json", "w"), indent=1)

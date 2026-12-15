"""Real-scene enrollment chain, stage A (raw -> real/audio/enroll cut) and stage C (SE output -> trim -> peak -> release wav).
A: regenerate from audio_src recorded in real/cands/enroll-*.audio.jsonl (rounded ms start/end, gain) and compare with stored cut.
C: prep_pool.features trim on the stored SE wav, build.read_segment/peak-scale/write PCM16, compare with release original.enroll.wav."""
import json, glob, io, sys, collections, numpy as np, soundfile as sf
V = "/workspace/workspace/mingdong/data/amphiondata/tse-benchmark-v3-20261211"
sys.path.insert(0, V + "/gen"); sys.path.insert(0, V + "/real/scripts")
from scipy.signal import resample_poly
import write_audio as WA
import prep_pool
SR = 16000
cands = {}
for f in glob.glob(V + "/real/cands/enroll-*.audio.jsonl"):
    for l in open(f): r = json.loads(l); cands[r["id"]] = r
se = {}
for d in [V + "/screen/real-out", V + "/screen/real-out-fix"]:
    for f in sorted(glob.glob(d + "/*.in.jsonl")):
        for l in open(f): r = json.loads(l); se[r["id"]] = r
prep_pool.init()
rowsA = collections.defaultdict(list); rowsC = collections.defaultdict(list); badA = []; badC = []
for lang in ["zh", "en"]:
    done = set()
    for l in open(f"{V}/release/real-{lang}/manifest.jsonl"):
        m = json.loads(l)
        if m["condition"] != "original" or m["enroll_id"] in done: continue
        done.add(m["enroll_id"]); c = cands[m["enroll_id"]]; s = c["audio_src"]; kind = s["kind"]
        # stage A
        if kind == "ami_ihm_parquet":
            x = np.load(f"/tmp/tse-se-test/ami/{m['enroll_id']}.npy")  # decoded with write_audio.ami_ihm (needs pyarrow; dumped from another env)
        elif kind == "icsi_parquet": x = None
        else:
            x = WA.read(s["path"], s["src_start"], s["src_end"], s.get("channel", 0))
        x, _ = WA.level(x, c["source"])
        bio = io.BytesIO(); sf.write(bio, x, SR, format="WAV", subtype="PCM_16"); bio.seek(0)
        mine = sf.read(bio, dtype="int16")[0]; st = sf.read(c["path"], dtype="int16")[0]
        okA = len(mine) == len(st) and bool(np.array_equal(mine, st))
        rowsA[(lang, c["source"], kind)].append(okA)
        if not okA: badA.append((m["enroll_id"], len(mine), len(st), int(np.abs(mine[:min(len(mine),len(st))].astype(int)-st[:min(len(mine),len(st))]).max())))
        # stage C
        e = se[m["enroll_id"]]
        feat = prep_pool.features({"path": e["path"], "start": e.get("start"), "end": e.get("end")})
        w = prep_pool.read_segment(e["path"], e.get("start"), e.get("end"))
        a, b = int(feat["trim"][0] * SR), int(feat["trim"][1] * SR)
        w = w[a:b].copy()
        w *= min(1.0, 0.9 / max(float(np.abs(w).max()), 1e-9))
        bio = io.BytesIO(); sf.write(bio, w.astype(np.float32), SR, format="WAV", subtype="PCM_16"); bio.seek(0)
        mine = sf.read(bio, dtype="int16")[0]; rel = sf.read(f"{V}/release/real-{lang}/{m['enrollment']}", dtype="int16")[0]
        okC = len(mine) == len(rel) and bool(np.array_equal(mine, rel))
        rowsC[(lang, c["source"])].append(okC)
        if not okC: badC.append((m["enroll_id"], len(mine), len(rel), feat["trim"]))
json.dump({"A": {f"{k[0]}:{k[1]}:{k[2]}": [sum(v), len(v)] for k, v in rowsA.items()}, "badA": badA, "C": {f"{k[0]}:{k[1]}": [sum(v), len(v)] for k, v in rowsC.items()}, "badC": badC}, open(V + "/repro/real_enroll_AC.json", "w"), indent=1)
print(json.dumps({f"{k[0]}:{k[1]}:{k[2]}": [sum(v), len(v)] for k, v in rowsA.items()}, indent=0)); print("badA", badA[:15], len(badA))

print("C", {f"{k[0]}:{k[1]}": [sum(v), len(v)] for k, v in rowsC.items()}); print("badC", badC[:10], len(badC))

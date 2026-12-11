"""Select Emilia2-long speakers using the sentence-level intervals in the carrier json, cut them from the FLAC in place."""
import sys, json, gzip, random, os, collections
from concurrent.futures import ThreadPoolExecutor
import soundfile as sf
R = "/workspace/data/datasets/emilia2/"
IDX = R + "versions/extracted-enzh-flac16k-20261012/index.jsonl.gz"
V = "/workspace/workspace/mingdong/data/amphiondata/tse-benchmark-v3-20261211/sources/"
N_SPK, MAXU, NREC, MAXFILES = 150, 12, 1500, 10

def load_json(r):
    try: return r, json.load(open(R + r["metadata"]))
    except Exception as e: return r, None

def main(lang):
    rng = random.Random(f"20261211:emilia2-long:{lang}")
    recs = collections.defaultdict(list)
    for l in gzip.open(IDX, "rt"):
        r = json.loads(l)
        if r["type"] == "long" and r["language"] == lang and r["subset"] == "m4a-128k": recs[r["recording_id"]].append(r)
    cand = sorted(k for k, v in recs.items() if len(v) >= 4)
    print(lang, "recordings", len(recs), "with>=4 files", len(cand), flush=True)
    rng.shuffle(cand)
    files = []
    for k in cand[:NREC]: files += sorted(recs[k], key=lambda r: r["id"])[:MAXFILES]
    by = collections.defaultdict(list)
    with ThreadPoolExecutor(12) as ex:
        for r, d in ex.map(load_json, files):
            if not d or not d.get("long"): continue
            lspk = d["long"][0]["speaker"]
            for s in d["short"]:
                if s["speaker"] != lspk or s.get("language") != lang or not s["text"].strip() or not 1.5 <= s["duration"] <= 15: continue
                by[(r["recording_id"], s["speaker"])].append(dict(id=s["id"], text=s["text"].strip(), duration=s["duration"], start=s["rel_start"], end=s["rel_end"],
                    episode=r["recording_id"], speaker=s["speaker"], audio=R + r["audio"], carrier=r["id"], dnsmos=s.get("dnsmos"), sr_frames=(s["rel_start_samples"], s["rel_end_samples"], d["sample_rate"])))
    elig = [(k, v) for k, v in by.items() if len(v) >= 8 and sum(u["duration"] >= 5.5 for u in v) >= 2]
    print(lang, "speakers", len(by), "eligible", len(elig), flush=True)
    rng.shuffle(elig)
    out, n = [], 0
    for (rec, spk), v in elig[:N_SPK]:
        longs = [u for u in v if u["duration"] >= 5.5]; rng.shuffle(longs)
        pick = longs[:2]; ids = {u["id"] for u in pick}
        rest = [u for u in v if u["id"] not in ids]; rng.shuffle(rest)
        out += pick + rest[:MAXU - 2]
    out.sort(key=lambda u: (u["audio"], u["start"]))
    cache = {}
    with gzip.open(f"{V}manifests/{lang}-emilia2-long.jsonl.gz", "wt", encoding="utf-8") as w:
        for u in out:
            info = cache.get(u["audio"]) or cache.setdefault(u["audio"], sf.info(u["audio"]))
            sr = info.samplerate; assert sr == 16000
            a = round(u["sr_frames"][0] * 16000 / u["sr_frames"][2]); b = min(round(u["sr_frames"][1] * 16000 / u["sr_frames"][2]), info.frames)
            wav, _ = sf.read(u["audio"], start=a, stop=b, dtype="float32")
            uid = u["id"]
            p = f"{V}audio/emilia2-long/{lang}/{u['episode']}/{uid}.flac"
            os.makedirs(os.path.dirname(p), exist_ok=True)
            sf.write(p, wav, 16000, format="FLAC", subtype="PCM_16")
            w.write(json.dumps({"id": "emilia2-long:" + uid, "corpus": "emilia2-long", "lang": lang, "tier": "screen",
                "speaker": "emilia2-long:" + u["speaker"], "episode": u["episode"], "text": u["text"],
                "text_field": "carrier json short[].text (original sentence transcript)", "duration": round(len(wav) / 16000, 3), "path": p,
                "start": round(a / 16000, 3), "end": round(b / 16000, 3), "source_path": u["audio"], "carrier": u["carrier"], "gender": None,
                "dnsmos_upstream": u["dnsmos"]}, ensure_ascii=False) + "\n"); n += 1
    print(lang, "speakers", len({u["speaker"] for u in out}), "utterances", n, flush=True)

if __name__ == "__main__":
    for l in sys.argv[1:]: main(l)

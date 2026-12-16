"""Select Emilia2-short speakers and extract only the chosen rows from the DATA-TTS-UNIFIED Lance table."""
import sys, json, gzip, random, io, os, collections
from multiprocessing import Pool
import numpy as np
LANCE = "/workspace/data/DATA-TTS-UNIFIED/datasets/emilia2/v0.1/samples.lance"
REC = "/workspace/data/datasets/emilia2_short/versions/short-lance-20261023/records/train_%s.jsonl.gz"
V = "/workspace/workspace/mingdong/data/amphiondata/tse-benchmark-v3-20261211/sources/"
N_SPK, MAXU = 150, 12

def select(lang):
    rng = random.Random(f"20261211:emilia2-short:{lang}")
    by = collections.defaultdict(list)
    for l in gzip.open(REC % lang, "rt"):
        r = json.loads(l)
        d = r["audio_slots"][0]["ref"]["duration"]; t = (r["target"] or "").strip()
        m = r["metadata"]
        if r["language"] != lang or not t or not 1.5 <= d <= 15 or "/short/" not in m["audio_path"]: continue
        by[(m["recording_id"], m["speaker"])].append(dict(id=r["id"], sample_id=r["audio_slots"][0]["ref"]["cut_id"], text=t,
            duration=d, episode=m["recording_id"], speaker=m["speaker"], dnsmos=m.get("dnsmos"), audio_path=m["audio_path"]))
    elig = [(k, v) for k, v in by.items() if len(v) >= 8 and sum(u["duration"] >= 5.5 for u in v) >= 2]
    print(lang, "speakers", len(by), "eligible", len(elig), flush=True)
    rng.shuffle(elig)
    seen, out = set(), []
    for (rec, spk), v in elig:
        if rec in seen: continue  # one speaker per episode -> many episodes
        seen.add(rec)
        longs = [u for u in v if u["duration"] >= 5.5]; rng.shuffle(longs)
        pick = longs[:2]; ids = {u["id"] for u in pick}
        rest = [u for u in v if u["id"] not in ids]; rng.shuffle(rest)
        out += [(spk, u) for u in pick + rest[:MAXU - 2]]
        if len(seen) == N_SPK: break
    return out

def fetch(args):
    lang, chunk = args
    import lance, soundfile as sf
    from scipy.signal import resample_poly
    from math import gcd
    ds = lance.dataset(LANCE)
    ids = ",".join("'%s'" % u["sample_id"] for _, u in chunk)
    t = ds.scanner(columns=["sample_id", "text", "text_kind", "audio", "sample_rate", "channels"], filter=f"sample_id IN ({ids})").to_table().to_pylist()
    rows = {r["sample_id"]: r for r in t}
    res = []
    for spk, u in chunk:
        r = rows.get(u["sample_id"])
        if r is None: res.append((u, None, "missing")); continue
        w, sr = sf.read(io.BytesIO(r["audio"]["bytes"]), dtype="float32", always_2d=True)
        w = w.mean(1)
        if sr != 16000: g = gcd(sr, 16000); w = resample_poly(w, 16000 // g, sr // g).astype("float32")
        out = f"{V}audio/emilia2-short/{lang}/{u['episode']}/{u['id'].split(':',1)[-1]}.flac"
        os.makedirs(os.path.dirname(out), exist_ok=True)
        sf.write(out, w, 16000, format="FLAC", subtype="PCM_16")
        res.append((u, out, r["text"], r["text_kind"], len(w) / 16000, sr))
    return spk, res

if __name__ == "__main__":
    for lang in sys.argv[1:]:
        sel = select(lang)
        chunks = [(lang, sel[i:i + 12]) for i in range(0, len(sel), 12)]
        n = 0
        with Pool(10) as p, gzip.open(f"{V}manifests/{lang}-emilia2-short.jsonl.gz", "wt", encoding="utf-8") as w:
            for spk, res in p.imap(fetch, chunks):
                for item in res:
                    u = item[0]
                    if item[1] is None: print("MISSING", u["id"]); continue
                    _, out, text, kind, dur, sr = item
                    assert text.strip() == u["text"], (u["id"], text, u["text"])
                    w.write(json.dumps({"id": "emilia2-short:" + u["id"].split(":", 1)[-1], "corpus": "emilia2-short", "lang": lang, "tier": "screen",
                        "speaker": "emilia2-short:" + u["speaker"], "episode": u["episode"], "text": u["text"],
                        "text_field": "records.target == lance.text (%s, original, not context-cleaned)" % kind,
                        "duration": round(dur, 3), "path": out, "start": None, "end": None, "gender": None,
                        "dnsmos_upstream": u["dnsmos"], "source_sample_rate": sr}, ensure_ascii=False) + "\n"); n += 1
        print(lang, "utterances", n, flush=True)

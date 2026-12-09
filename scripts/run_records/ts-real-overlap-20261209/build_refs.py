import gzip, json, re, subprocess, sys, yaml
from collections import defaultdict
ADC = "/workspace/workspace/mingdong/repo/audio-data-contract"
BASE = "/workspace/workspace/mingdong/data/amphiondata/"
roots = json.load(open(BASE + "ts-v16-20261207/roots-scratch.json"))
roots["ts_asr_real"] = "/workspace/data/datasets/ts_asr_real"
CJK = re.compile(r"[぀-ヿ㐀-鿿豈-﫿]")
cats = {}
def cat(ds):
    if ds not in cats:
        out = subprocess.check_output(["git", "-C", ADC, "show", f"origin/main:catalog/{ds}.yaml"])
        cats[ds] = {d["version"]: d for d in yaml.safe_load(out)}
    return cats[ds]
v17 = [(e["dataset_id"], e["version"], e["split"]) for e in yaml.safe_load(open(BASE + "ts-filler-own-20261208/v17.yaml"))["evaluation"]]
v18 = []
for ds, ver, sp in v17:
    if ds == "ts_asr_real" and ver == "filler-v1-20261207": ver = "filler-v2-20261208"
    if ds == "ts_asr_real" and ver == "filler-own-v1-20261208": ver = "filler-own-v2-20261208"
    v18.append((ds, ver, sp))
entries = set(v17) | set(v18)
for ver, d in cat("ts_asr_nearfar").items():
    if ver.startswith("firstother"):
        entries |= {("ts_asr_nearfar", ver, s) for s in d.get("splits", {})}
entries = sorted(entries)
refs = {}  # text -> [lang, sources]
unres, nread = [], 0
def add(t, src):
    t = (t or "").strip()
    if not t: return
    r = refs.setdefault(t, ["zh" if CJK.search(t) else "en", []])
    if src not in r[1] and len(r[1]) < 5: r[1].append(src)
def texts(rec):
    yield rec.get("target")
    md = rec.get("metadata") or {}
    for u in md.get("window_utts") or []:
        if isinstance(u, dict): yield u.get("text")
    sc = md.get("scene")
    if isinstance(sc, dict):
        for t in sc.get("targets") or []:
            yield t.get("text") if isinstance(t, dict) else t
for ds, ver, sp in entries:
    src = f"{ds}@{ver}:{sp}"
    try:
        d = cat(ds)[ver]; s = d["splits"][sp]
        names = s["artifacts"]["records"]
        arts = {a["name"]: a for a in d["artifacts"]}
        n = 0
        for nm in names:
            a = arts[nm]
            p = f'{roots.get(a["root_alias"], "/workspace/data/datasets/" + a["root_alias"])}/{a["relative_path"]}'
            import os
            if not os.path.exists(p): p = f'/workspace/data/datasets/{a["root_alias"]}/{a["relative_path"]}'
            with (gzip.open if p.endswith(".gz") else open)(p, "rt", encoding="utf-8") as f:
                for line in f:
                    if not line.strip(): continue
                    for t in texts(json.loads(line)): add(t, src)
                    n += 1
        nread += 1
    except Exception as e:
        unres.append(f"{src}: {type(e).__name__}: {str(e)[:120]}")
with open("refs.jsonl", "w", encoding="utf-8") as f:
    for t, (l, s) in refs.items(): f.write(json.dumps({"text": t, "lang": l, "sources": s}, ensure_ascii=False) + "\n")
from collections import Counter
print("entries", len(entries), "read", nread, "unresolved", len(unres))
print(Counter(l for l, _ in refs.values()), len(refs))
print("\n".join(unres))

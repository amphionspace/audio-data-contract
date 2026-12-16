"""Collect the unique input audio files (path,start,end) referenced by release plans; categorize."""
import gzip, json, re, sys, collections
V = "/workspace/workspace/mingdong/data/amphiondata/tse-benchmark-v3-20261211"
def cat(p):
    if "/screen/full-out/se/" in p: return "SE:" + p.split("/se/")[1].split("/")[0]
    if "/sources/audio/emilia2-" in p: return "emilia2-" + p.split("/sources/audio/emilia2-")[1].split("/")[0] 
    if "/aishell3/" in p: return "aishell3"
    if "/librispeech/" in p: return "librispeech-" + ("test-clean" if "test-clean" in p else "other")
    if "vctk" in p: return "vctk"
    if "/musan/" in p: return "musan-" + p.split("/musan-")[1].split("/")[1] 
    if "dns5_noise_train" in p: return "dns5-" + p.split("/audio/")[1].split("/")[0]
    if "babble_synth" in p: return "babble"
    return "other:" + p[:60]
used = collections.defaultdict(set)
def walk(o):
    if isinstance(o, dict):
        if isinstance(o.get("path"), str) and o["path"].startswith("/"):
            used[cat(o["path"])].add((o["path"], o.get("start"), o.get("end")))
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
for d in ["syn-en-r2", "syn-zh-r2", "syn-en-v4", "syn-zh-v4"]:
    for l in gzip.open(f"{V}/release/{d}/plan.jsonl.gz", "rt"): walk(json.loads(l))
out = {k: sorted(map(list, v), key=str) for k, v in used.items()}
json.dump(out, open(f"{V}/repro/used_inputs.json", "w"))
for k, v in sorted(out.items()):
    print(k, len(v), "files", len({x[0] for x in v}), "with start/end:", sum(1 for x in v if x[1] is not None))

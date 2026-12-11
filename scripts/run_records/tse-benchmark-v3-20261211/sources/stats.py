import gzip, json, glob, os, collections
V="/workspace/workspace/mingdong/data/amphiondata/tse-benchmark-v3-20261211/sources/manifests/"
print("| lang | source | tier | speakers | utts | hours | spk with >=2 utts >=5.5 s | episodes |\n|---|---|---|---|---|---|---|---|")
miss=0
for f in sorted(glob.glob(V+"*.jsonl.gz")):
    rows=[json.loads(l) for l in gzip.open(f,"rt")]
    ids=[r["id"] for r in rows]; assert len(set(ids))==len(ids)
    by=collections.defaultdict(list)
    for r in rows: by[r["speaker"]].append(r["duration"])
    ok=sum(sum(d>=5.5 for d in v)>=2 for v in by.values())
    eps=len({r["episode"] for r in rows if r["episode"]})
    sample=rows[::max(1,len(rows)//200)]
    miss+=sum(not os.path.exists(r["path"]) for r in sample)
    r=rows[0]
    print(f"| {r['lang']} | {r['corpus']} | {r['tier']} | {len(by)} | {len(rows)} | {sum(x['duration'] for x in rows)/3600:.2f} | {ok} | {eps or '-'} |")
print("missing paths in sample:",miss)

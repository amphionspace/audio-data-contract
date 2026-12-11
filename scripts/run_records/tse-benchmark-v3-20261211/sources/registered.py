import sys, json, gzip, re, random
sys.path.insert(0, "/workspace/workspace/mingdong/repo/adc-tse-bench/scripts/ts_benchmark")
import build
from audio_data_contract import load_catalog
V = "/workspace/workspace/mingdong/data/amphiondata/tse-benchmark-v3-20261211/sources/manifests/"
roots = json.load(open("/workspace/data/registry/roots.json"))
cat = load_catalog("/workspace/data/registry/catalog")
CJK = re.compile(r"[㐀-鿿　-〿＀-￯]")
# (lang, name, tier, source dict)
S = [
 ("zh","aishell3","direct",{"dataset":"aishell3","version":"legacy-20260804","split":"test"}),
 ("zh","aishell1-test","direct",{"dataset":"aishell","version":"legacy-20260804","split":"test"}),
 ("en","vctk","direct",{"dataset":"vctk","version":"tts-unified-v0.1","split":"train","manifest":{"alias":"aidc_data","path":"datasets/ts_asr_benchmark/source/pools/vctk-tts-unified-v0.1-mic1/utterances.jsonl.gz"}}),
 ("en","librispeech-test-clean","direct",{"dataset":"librispeech","version":"legacy-20260804","split":"test_clean"}),
 ("zh","aishell2-test","screen_se",{"dataset":"aishell2","version":"legacy-20260804","split":"test"}),
 ("zh","magicdata-test","screen_se",{"dataset":"magicdata","version":"legacy-20260804","split":"test"}),
 ("zh","kespeech-test","screen_se",{"dataset":"kespeech","version":"legacy-20260804","split":"test","max_speakers":250}),
 ("en","librispeech-test-other","screen_se",{"dataset":"librispeech","version":"legacy-20260804","split":"test_other"}),
 ("en","cs-dialogue-en","screen_se",{"dataset":"cs_dialogue_en","version":"legacy-20260804","split":"test","skip_text":"<NPS/>|\\*\\*"}),
]
only = sys.argv[1:]
for lang,name,tier,src in S:
    if only and name not in only: continue
    rng = random.Random(f"20261211:{name}")
    sp = build.load_source(src, cat, roots, rng, lang)
    n=0
    with gzip.open(V+f"{lang}-{name}.jsonl.gz","wt",encoding="utf-8") as w:
        for s in sorted(sp):
            for u in sorted(sp[s], key=lambda u:u.id):
                if not 1.5 <= u.duration <= 15: continue
                if name=="cs-dialogue-en" and CJK.search(u.text): continue
                w.write(json.dumps({"id":f"{name}:{u.id.split(':',1)[-1]}","corpus":name,"lang":lang,"tier":tier,
                  "speaker":f"{name}:{s.split(':',1)[-1]}","episode":None,"text":u.text,
                  "text_field":"supervision.text (normalized: zh spaces removed; en <tags> removed)","duration":round(u.duration,3),
                  "path":u.path,"start":None,"end":None,"gender":u.gender},ensure_ascii=False)+"\n"); n+=1
    print(name,len(sp),n,flush=True)

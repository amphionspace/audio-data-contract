#!/usr/bin/env python3
"""Model listening of TSE benchmark v3 (user 12-14: the codex model listens instead of a person, only a few items).

Items: listen/auto/pick.jsonl (1 per cell, the most suspicious by gen/listen_auto.py) + 2 blind controls
(an enrollment of another speaker; the mixture given as the reference) that must come back as problems.
One call per item with the mixture, the enrollment and (synthetic) the reference; gpt-6.3-astra via the ai2api
gateway, Responses API (same call as dingqiao-number-audit-20261211/scripts/llm_listen.py).
Writes listen/codex/answers.jsonl (resumable).

    python codex_listen.py [--limit N]
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import random
import urllib.request
from pathlib import Path

V = Path(__file__).resolve().parents[1]
OUT = V / "listen" / "codex"
BASE = "https://ai2api.amphiondev.com/v1"
MODEL = "gpt-6.3-astra"
PROMPT = (
    "你在做目标说话人提取（TSE）评测数据的盲听质检。只根据你实际听到的声音回答，听不出就说听不出，不要猜。\n"
    "音频 A 是混合音：目标说话人和其他人的声音混在一起（可能有混响和噪声）。音频 B 是目标说话人的另一段录音（注册段）。{ref_desc}\n"
    "目标说话人在 A 里说的内容是：「{text}」\n"
    "请回答：\n"
    "1. target_clear：在 A 里能不能听出目标说话人说了上面这些内容？（能 / 勉强 / 不能）\n"
    "2. enroll_same_speaker：B 的说话人和 A 里说这些内容的人听起来是不是同一个人？（是 / 否 / 听不出）\n"
    "3. reference_clean：{ref_q}\n"
    "4. artifact：A、B{ref_name} 里有没有明显的制作瑕疵，比如咔哒声、突然截断、削波失真、拼接痕迹、不自然的音量跳变？（有 / 无；有的话说在哪段）\n"
    "只输出一行 JSON：{{\"target_clear\": \"\", \"enroll_same_speaker\": \"\", \"reference_clean\": \"\", "
    "\"artifact\": \"\", \"artifact_where\": \"\", \"note\": \"一两句话，说明你的判断依据或听到的问题\"}}")
REF_DESC = "音频 C 是参考：应当只有目标说话人、内容就是下面这句话的干净录音。"
REF_Q = "C 里是不是只有目标说话人一个人、没有其他人声，内容完整（从头到尾都有）？（是 / 否）"


def post(body):
    key = json.load(open(os.path.expanduser("~/.codex/auth.json")))["OPENAI_API_KEY"]
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({"https": "http://127.0.0.1:7890"}))
    req = urllib.request.Request(BASE + "/responses", data=json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    try:
        with opener.open(req, timeout=600) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")[:1000]


def text_of(r):
    return "".join(c.get("text", "") for o in r.get("output", []) if o.get("type") == "message"
                   for c in o.get("content", []))


def audio(path):
    return {"type": "input_audio", "audio_url": "data:audio/wav;base64," + base64.b64encode(open(path, "rb").read()).decode()}


def items():
    man = {}
    for s in ("syn-zh", "syn-en", "real-zh", "real-en"):
        for line in open(V / "release" / s / "manifest.jsonl"):
            r = json.loads(line)
            man[r["id"]] = (V / "release" / s, r)
    out = []
    for line in open(V / "listen" / "auto" / "pick.jsonl"):
        p = json.loads(line)
        root, r = man[p["id"]]
        out.append({"key": p["id"], "id": p["id"], "kind": "pick", "text": r["text"], "mixture": root / r["mixture"],
                    "enrollment": root / r["enrollment"], "reference": root / r["reference"] if r["reference"] else None})
    picked = {x["id"] for x in out}
    rng = random.Random("20261214")
    for lang in ("zh", "en"):  # controls: other-speaker enrollment, mixture given as reference
        pool = [(root, r) for root, r in man.values() if r["id"].startswith(f"{lang}-overlap_mid")
                and r["condition"] == "clean" and r["id"] not in picked]
        (ra, a), (rb, b) = rng.sample(pool, 2)
        while b["target"] == a["target"]:
            rb, b = rng.choice(pool)
        if lang == "zh":
            out.append({"key": f"ctl-wrong-enroll-{lang}", "id": a["id"], "kind": "control", "expect": {"enroll_same_speaker": "否"},
                        "text": a["text"], "mixture": ra / a["mixture"], "enrollment": rb / b["enrollment"],
                        "reference": ra / a["reference"]})
        else:
            out.append({"key": f"ctl-mix-as-ref-{lang}", "id": a["id"], "kind": "control", "expect": {"reference_clean": "否"},
                        "text": a["text"], "mixture": ra / a["mixture"], "enrollment": ra / a["enrollment"],
                        "reference": ra / a["mixture"]})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "answers.jsonl"
    done = {json.loads(x)["key"] for x in open(path)} if path.exists() else set()
    todo = [x for x in items() if x["key"] not in done][:args.limit]
    with open(path, "a") as f:
        for x in todo:
            syn = x["reference"] is not None
            prompt = PROMPT.format(ref_desc=REF_DESC if syn else "", text=x["text"],
                                   ref_q=REF_Q if syn else "没有 C，填 NA", ref_name="、C" if syn else "")
            content = [{"type": "input_text", "text": prompt}, {"type": "input_text", "text": "音频 A（混合音）："},
                       audio(x["mixture"]), {"type": "input_text", "text": "音频 B（注册段）："}, audio(x["enrollment"])]
            if syn:
                content += [{"type": "input_text", "text": "音频 C（参考）："}, audio(x["reference"])]
            st, r = post({"model": MODEL, "input": [{"role": "user", "content": content}]})
            ans = text_of(r) if st == 200 else f"HTTP {st}: {r}"
            rec = {k: (str(v) if isinstance(v, Path) else v) for k, v in x.items()}
            rec.update({"model": MODEL, "answer": ans})
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            print(x["key"], ans[:300].replace("\n", " "), flush=True)


if __name__ == "__main__":
    main()

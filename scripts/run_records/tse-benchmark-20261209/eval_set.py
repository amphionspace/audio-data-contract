"""Data configs of the tse eval sets (tse/tse-benchmark, tse/tse-benchmark-en) for ae eval-sets publish.

Synthetic splits are all scored (SI-SDR on target-present, output level on target-absent). Real recordings have
no clean target, so only their target-absent splits go in for now.
Eval sets @v2-20261210 take the synthetic v2 versions (enrollments without the silence of each utterance, mixtures as
in v1); @v1-20261209 took v1-20261209 / en-v1-20261209.
Usage: python eval_set.py OUT_DIR
"""
import sys
from pathlib import Path

import yaml

CATEGORIES = {
    "near": ("近讲", "手机、耳麦近讲，不过房间响应"),
    "small": ("小房间", "会议室、办公室，RT60 0.3–0.6 s，说话人 0.5–1.5 m"),
    "medium": ("中房间", "客厅、餐厅，RT60 0.5–0.9 s，说话人 1.0–2.5 m"),
    "large": ("大房间", "食堂、大厅，RT60 1.0–2.0 s，说话人 1.0–3.0 m"),
    "outdoor": ("室外", "街道、公园，几乎无混响，说话人 1.0–4.0 m"),
}
NOISES = {
    "noise": "MUSAN 噪声",
    "events": "FSD50K 事件声",
    "babble": "背景人声",
    "music": "MUSAN 音乐",
    "crowd": "FSD50K 人群声",
    "traffic": "交通噪声",
}
SYNTHETIC = [
    "near-noise-pos", "near-events-pos", "near-neg",
    "small-noise-pos", "small-events-pos", "small-neg",
    "medium-babble-pos", "medium-music-pos", "medium-neg",
    "large-babble-pos", "large-crowd-pos", "large-neg",
    "outdoor-traffic-pos", "outdoor-neg",
]
REAL_NEG = {
    "zh": {"near": "RAMC 通话、AliMeeting 耳麦混音", "small": "AliMeeting、AISHELL-4 远场会议"},
    "en": {"near": "ICSI 耳麦混音", "small": "AMI、NOTSOFAR-1 远场会议", "medium": "CHiME-6、DiPCo 家庭聚餐"},
}


SYNTHETIC_VERSION = {"zh": "v2-20261210", "en": "en-v2-20261210"}


def config(lang):
    version = SYNTHETIC_VERSION[lang]
    sources, groups = [], []
    for split in SYNTHETIC:
        category, *rest = split.split("-")
        name, scene = CATEGORIES[category]
        if rest[-1] == "pos":
            display = f"{name} · {NOISES[rest[0]]} · 目标在场"
            description = f"合成，{scene}；{NOISES[rest[0]]}；按 SI-SDR 计分"
        else:
            display = f"{name} · 目标缺席"
            description = f"合成，{scene}；目标不在混合音里，按输出电平计分"
        sources.append({"dataset_id": "tse_benchmark", "version": version, "split": split, "task": "tse",
                        "label": split, "display": display, "description": description})
    for category, (name, _) in CATEGORIES.items():
        for kind, word in (("pos", "目标在场"), ("neg", "目标缺席")):
            labels = [s for s in SYNTHETIC if s.startswith(f"{category}-") and s.endswith(f"-{kind}")]
            groups.append({"name": f"{name}（{word}）", "section": "合成", "labels": labels})
    for category, corpora in REAL_NEG[lang].items():
        name, _ = CATEGORIES[category]
        label = f"real-{category}-neg"
        sources.append({"dataset_id": "tse_benchmark", "version": "real-v1-20261209",
                        "split": f"{lang}-{category}-neg", "task": "tse", "label": label,
                        "display": f"真实录音 · {name} · 目标缺席",
                        "description": f"{corpora}；注册人不在窗口里，按输出电平计分"})
    groups.append({"name": "真实录音（目标缺席）", "section": "真实录音",
                   "labels": [f"real-{c}-neg" for c in REAL_NEG[lang]]})
    return {"task": "tse", "tags": [lang, "target-speaker"], "groups": groups, "evaluation": sources}


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for lang, name in (("zh", "tse-benchmark"), ("en", "tse-benchmark-en")):
        (out / f"{name}.yaml").write_text(yaml.safe_dump(config(lang), allow_unicode=True, sort_keys=False),
                                          encoding="utf-8")
        print(out / f"{name}.yaml")


if __name__ == "__main__":
    main(sys.argv[1])

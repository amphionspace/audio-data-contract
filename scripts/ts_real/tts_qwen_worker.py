#!/usr/bin/env python3
"""Qwen3-TTS CustomVoice synthesis for ``owner_probe_tts.py`` (run in an environment with ``qwen_tts``).

``calibrate``: a few sentences per voice, to embed each voice.
``jobs``: one wav per job (JSONL: id, text, voice, language, slot); jobs whose audio is longer than
``FIT`` x their slot are synthesized again with ``FAST`` and the shorter take is kept. Writes ``results-<shard>.jsonl``;
``--seed`` makes other takes of the same jobs (``owner_probe_tts.py assemble`` keeps the take Qwen3-ASR reads back best).
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

NATURAL = "用自然的口语语速说，稍快一些"
FAST = "语速很快"
FIT = 1.25  # the assembly may still speed a take up by this much
BATCH = 16
CALIBRATION = ["今天的会议主要讨论下个季度的安排。", "我觉得这个方案还可以再改一改。", "你们那边的进度现在怎么样了？",
               "周末的时候我一般在家看看书。", "这个问题我们之前也遇到过好几次。", "那我先把材料发给大家看一下。"]


def synthesize(model, texts, voices, languages, instruct, seed):
    torch.manual_seed(seed)
    wavs, sr = model.generate_custom_voice(text=texts, language=languages, speaker=voices,
                                           instruct=[instruct] * len(texts))
    return wavs, sr


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["calibrate", "jobs"])
    parser.add_argument("--model", default="/workspace/model/Qwen3-TTS-12Hz-1.7B-CustomVoice")
    parser.add_argument("--jobs", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--voices", nargs="*", default=["vivian", "serena", "uncle_fu", "dylan"])
    parser.add_argument("--shard", default="0/1", help="i/n: this worker's share of the jobs")
    parser.add_argument("--seed", type=int, default=0, help="another take of the same jobs: a different seed")
    args = parser.parse_args()
    model = Qwen3TTSModel.from_pretrained(args.model, device_map="cuda:0", dtype=torch.bfloat16)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.mode == "calibrate":
        for voice in args.voices:
            wavs, sr = synthesize(model, CALIBRATION, [voice] * len(CALIBRATION), ["Chinese"] * len(CALIBRATION), "", 0)
            for i, w in enumerate(wavs):
                sf.write(args.out / f"{voice}-{i:02d}.wav", w, sr)
        return
    index, count = map(int, args.shard.split("/"))
    jobs = [json.loads(line) for line in args.jobs.read_text().splitlines() if line.strip()]
    jobs = [j for n, j in enumerate(jobs) if n % count == index]
    done_path = args.out / f"results-{index}.jsonl"
    done = {json.loads(line)["id"] for line in done_path.read_text().splitlines()} if done_path.exists() else set()
    groups = defaultdict(list)
    for j in jobs:
        if j["id"] not in done:
            groups[(j["voice"], j["language"])].append(j)
    with done_path.open("a") as out:
        for (voice, language), group in sorted(groups.items()):
            for b in range(0, len(group), BATCH):
                batch = group[b:b + BATCH]
                texts = [j["text"] for j in batch]
                seed = args.seed * 100_000 + b
                wavs, sr = synthesize(model, texts, [voice] * len(batch), [language] * len(batch), NATURAL, seed)
                takes = [(w, NATURAL) for w in wavs]
                again = [i for i, (w, _) in enumerate(takes) if len(w) / sr > FIT * batch[i]["slot"]]
                if again:
                    fast, _ = synthesize(model, [texts[i] for i in again], [voice] * len(again), [language] * len(again),
                                         FAST, seed + 1)
                    for i, w in zip(again, fast, strict=True):
                        if len(w) < len(takes[i][0]):
                            takes[i] = (w, FAST)
                for i, (j, (w, instruct)) in enumerate(zip(batch, takes, strict=True)):
                    path = args.out / "wav" / f"{j['id']}.wav"
                    path.parent.mkdir(parents=True, exist_ok=True)
                    sf.write(path, w, sr)
                    out.write(json.dumps({"id": j["id"], "path": str(path), "instruct": instruct,
                                          "seconds": round(len(w) / sr, 3), "retried": i in again},
                                         ensure_ascii=False) + "\n")
                out.flush()
                print(voice, b + len(batch), "/", len(group), flush=True)


if __name__ == "__main__":
    main()

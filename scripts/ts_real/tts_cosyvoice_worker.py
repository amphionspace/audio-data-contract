#!/usr/bin/env python3
"""CosyVoice3 zero-shot synthesis for ``owner_probe_tts.py``'s clone arm (run in CosyVoice's environment).

One wav per job (JSONL: id, text, prompt_wav, prompt_text, slot): the person's own voice, cloned from a reference
utterance of theirs. Jobs whose audio is longer than ``FIT`` x their slot are synthesized again at ``SPEED`` and the
shorter take is kept. Writes ``results-<shard>.jsonl``; ``--seed`` makes other takes of the same jobs
(``owner_probe_tts.py assemble`` keeps the take Qwen3-ASR reads back best).
"""

import argparse
import json
import sys
from pathlib import Path

import soundfile as sf
import torch

PREFIX = "You are a helpful assistant.<|endofprompt|>"
FIT = 1.25
SPEED = 1.25


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True, help="CosyVoice checkout")
    parser.add_argument("--model", default="/workspace/model/Fun-CosyVoice3-0.5B-2512")
    parser.add_argument("--jobs", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--shard", default="0/1", help="i/n: this worker's share of the jobs")
    parser.add_argument("--seed", type=int, default=0, help="another take of the same jobs: a different seed")
    args = parser.parse_args()
    sys.path[:0] = [str(args.repo), str(args.repo / "third_party" / "Matcha-TTS")]
    from cosyvoice.cli.cosyvoice import AutoModel

    model = AutoModel(model_dir=args.model, load_vllm=False, fp16=False)
    index, count = map(int, args.shard.split("/"))
    jobs = [json.loads(line) for line in args.jobs.read_text().splitlines() if line.strip()]
    jobs = [j for n, j in enumerate(jobs) if n % count == index]
    args.out.mkdir(parents=True, exist_ok=True)
    done_path = args.out / f"results-{index}.jsonl"
    done = {json.loads(line)["id"] for line in done_path.read_text().splitlines()} if done_path.exists() else set()

    def synthesize(job, seed, speed):
        torch.manual_seed(seed)
        chunks = [item["tts_speech"] for item in model.inference_zero_shot(
            job["text"], PREFIX + job["prompt_text"], job["prompt_wav"], stream=False, speed=speed)]
        return torch.cat(chunks, dim=1)[0].cpu().numpy()

    with done_path.open("a") as out:
        for n, job in enumerate(jobs):
            if job["id"] in done:
                continue
            seed = args.seed * 100_000 + n
            w = synthesize(job, seed, 1.0)
            retried = len(w) / model.sample_rate > FIT * job["slot"]
            if retried:
                fast = synthesize(job, seed + 1, SPEED)
                w = fast if len(fast) < len(w) else w
            path = args.out / "wav" / f"{job['id']}.wav"
            path.parent.mkdir(parents=True, exist_ok=True)
            sf.write(path, w, model.sample_rate, subtype="PCM_16")
            out.write(json.dumps({"id": job["id"], "path": str(path), "seconds": round(len(w) / model.sample_rate, 3),
                                  "retried": retried}, ensure_ascii=False) + "\n")
            out.flush()
            if n % 100 == 0:
                print(n, "/", len(jobs), flush=True)


if __name__ == "__main__":
    main()

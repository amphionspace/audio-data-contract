"""Language spot check input: for a sample of (window, target speaker), the target's own track cut to its turns in the
mixture interval (0.1 s pad, joined with 0.3 s silence, at most 60 s of turns) -> work/lid/audio/*.wav + items.jsonl
({id, path, sr, start, duration, lang, ref}) for qwen3_lid.py (no language given).

    python lid_items.py work/selected.jsonl --zh 150 --en 100 --out work/lid
"""
import argparse
import json
import random
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pick import SR, tracks  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("selected")
    ap.add_argument("--zh", type=int, default=150)
    ap.add_argument("--en", type=int, default=100)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    rng = random.Random(7)
    pairs = [(w, s) for w in map(json.loads, open(args.selected)) for s in w["present"]]
    rng.shuffle(pairs)
    want = {"zh": args.zh, "en": args.en}
    (args.out / "audio").mkdir(parents=True, exist_ok=True)
    with open(args.out / "items.jsonl", "w") as f:
        for w, s in pairs:
            if want[w["lang"]] <= 0:
                continue
            want[w["lang"]] -= 1
            path, ch = tracks(w, [s])[s]
            pieces, texts, total = [], [], 0.0
            for a, b, k, text in w["turns"]:
                if k != s:
                    continue
                if total + (b - a) > 60 and pieces:
                    break
                x, _ = sf.read(path, start=int(max(0, a - 0.1) * SR), frames=int((b - a + 0.2) * SR), dtype="float32",
                               always_2d=True)
                pieces += [x[:, ch or 0], np.zeros(int(0.3 * SR), np.float32)]
                texts.append(text)
                total += b - a
            y = np.concatenate(pieces)
            sid = f"{w['record_id']}:{s}"
            dst = args.out / "audio" / (sid.replace(":", "_") + ".wav")
            sf.write(dst, y, SR, subtype="PCM_16")
            sep = "" if w["lang"] == "zh" else " "
            f.write(json.dumps({"id": sid, "path": str(dst), "sr": SR, "start": 0.0, "duration": round(len(y) / SR, 3),
                                "lang": w["lang"], "ref": sep.join(texts)}, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()

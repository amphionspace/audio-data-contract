#!/usr/bin/env python3
"""Test speaker and episode lists of TSE benchmark v3 (scheme §9), written to release/speakers/.

- syn-<lang>.tsv: every speaker in the synthetic set, counted on the 600 base samples (clean condition)
- real-<lang>.tsv: target speakers of the real set per recording
- emilia2-episodes.tsv: every Emilia2 episode selected as test candidate (short / long screening input, dialog windows),
  with whether it ended up in the benchmark; the training side excludes these episodes

    python speaker_lists.py --syn-suffix=-r2     # v3.1 synthetic sets (release/syn-<lang>-r2)
"""

from __future__ import annotations

import argparse
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path

V = Path(__file__).resolve().parents[1]
OUT = V / "release" / "speakers"


def rows(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as f:
        return [json.loads(x) for x in f]


def write(name, header, lines):
    (OUT / name).write_text("\t".join(header) + "\n" + "".join("\t".join(map(str, x)) + "\n" for x in lines),
                            encoding="utf-8")
    print(name, len(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--syn-suffix", default="")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    labels = defaultdict(list)  # merged Emilia2 identity -> original per-episode speaker labels
    for label, ident in json.loads((V / "screen/keep/speaker-map.json").read_text()).items():
        labels[ident].append(label)
    used_episodes = set()
    for lang in ("zh", "en"):
        role = defaultdict(Counter)
        for r in rows(V / "release" / f"syn-{lang}{args.syn_suffix}" / "manifest.jsonl"):
            if r["condition"] != "clean":
                continue
            for u in r["utterances"]:
                role[u["speaker"]][u["role"]] += 1
            role[r["target"]]["enrollment"] += 1
            for uid in [u["id"] for u in r["utterances"]] + [r["enroll_id"]]:
                corpus, name = uid.split(":", 1)
                if corpus.startswith("emilia2"):
                    used_episodes.add((lang, corpus.split("-")[1], name.split("_")[0]))
        out = []
        for spk, c in sorted(role.items()):
            out.append((spk, spk.split(":")[0], c["target"], c["interferer"], c["enrollment"],
                        ",".join(sorted(labels.get(spk, [])))))
        write(f"syn-{lang}.tsv", ["speaker", "corpus", "target_utterances", "interferer_utterances",
                                  "enrollments", "emilia2_labels"], out)
        win = Counter()
        for r in rows(V / "release" / f"real-{lang}" / "manifest.jsonl"):
            if r["condition"] == "original":
                win[(r["source"], r.get("split") or "", r["rec"], r["target"])] += 1
                if r["source"] == "emilia2_dialog":
                    used_episodes.add((lang, "dialog", r["rec"].split("_dlg")[0]))
        write(f"real-{lang}.tsv", ["source", "split", "recording", "target_speaker", "windows"],
              [(*k, n) for k, n in sorted(win.items())])
    cand = set()
    for lang in ("zh", "en"):
        for sub in ("short", "long"):
            for r in rows(V / "sources/manifests" / f"{lang}-emilia2-{sub}.jsonl.gz"):
                cand.add((lang, sub, r["episode"]))
        for r in rows(V / "real" / f"windows-{lang}.jsonl"):
            if r["source"] == "emilia2_dialog":
                cand.add((lang, "dialog", r["rec"].split("_dlg")[0]))
    assert used_episodes <= cand, sorted(used_episodes - cand)[:5]
    write("emilia2-episodes.tsv", ["lang", "subset", "episode", "in_benchmark"],
          [(*k, "Y" if k in used_episodes else "N") for k in sorted(cand)])


if __name__ == "__main__":
    main()

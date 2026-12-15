#!/usr/bin/env python3
"""Carry the WenetSpeech domain hotword labels (domainhw, Flow AF-349) to a later training-text parent (CPU only).

The labels (custom.hotwords / domain / hotword_labeling, Qwen3.8-27B) of LABELLED, a domainhw version, were taken
on its parent's text. A later parent (e.g. final-v7) rewrote some rows. The rows are selected again on the new parent
exactly as the first build did (run dir wenet-hotwords-20261210/scripts/candidates.py), and only labelled rows are
kept (rows that became eligible have no labels and stay out):
  - duration 3-30 s, not in the parent's eval-isolation exclude list (exclude-records-eval-isolation.txt);
  - no GigaSpeechBench Vertical-Domain Chinese text match (letters / digits / CJK only, lowercase: a shared
    10-character n-gram, or a 6-9 character row contained in a GSB segment); a recording with >= 3 matching rows,
    or whose id hashes (md5 / sha1 / sha256, 12 hex) to a GSB recording id, is dropped whole.
Each kept row is the new parent's row plus the three label fields; hotwords keep only words still in the new text
(a rewritten row may end with none; rows without hotwords stay, as in the first build). A row whose text did not
change comes out byte for byte as in LABELLED.

Writes OUT/text/train_supervisions_hotwords_0.jsonl.gz, OUT/evidence/gsb_isolation_matches.jsonl, OUT/stats.json,
OUT/sample200.jsonl.

    python -I scripts/hotword_bench/rebase_domain_hotwords.py --labelled <old version dir> --parent <new parent version dir> \\
        --gsb <run_dir>/gsb --out <new version dir>
"""

import argparse
import collections
import glob
import gzip
import hashlib
import json
import random
import re
import sys
from pathlib import Path

SUPERVISIONS = "text/train_supervisions_hotwords_0.jsonl.gz"
N = 10
SEED = 20261214


def norm(text):
    return re.sub(r"[^0-9a-z一-鿿]", "", text.lower())


def gsb_index(directory):
    grams, ids = set(), set()
    for path in glob.glob(f"{directory}/*.json"):
        with open(path, encoding="utf-8") as f:
            j = json.load(f)
        ids.add(j["aid"].split("#")[1])
        for segment in j["segments"]:
            t = norm(segment["text"])
            for n in range(6, N + 1):
                grams.update(t[i:i + n] for i in range(len(t) - n + 1))
    if not ids:
        raise SystemExit(f"no GSB recordings under {directory}")
    return grams, ids


def matches(text, grams):
    t = norm(text)
    if len(t) >= N:
        return any(t[i:i + N] in grams for i in range(len(t) - N + 1))
    return len(t) >= 6 and t in grams


def bucket(d):
    return "3-5" if d < 5 else "5-8" if d < 8 else "8-10" if d < 10 else "10-15" if d < 15 else "15-20" if d < 20 else "20-30"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--labelled", type=Path, required=True, help="domainhw version directory holding the labels")
    ap.add_argument("--parent", type=Path, required=True, help="new parent version directory (text/, exclude list)")
    ap.add_argument("--gsb", type=Path, required=True, help="GSB-VD *-CH recording JSON files")
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if (args.out / SUPERVISIONS).exists():
        raise SystemExit(f"refusing to replace {args.out / SUPERVISIONS}")

    old = {}
    with gzip.open(args.labelled / SUPERVISIONS, "rt", encoding="utf-8") as f:
        for line in f:
            s = json.loads(line)
            c = s["custom"]
            old[s["id"]] = (s["text"], c["hotwords"], c["domain"], c["hotword_labeling"])
    grams, gsb_ids = gsb_index(args.gsb)
    with open(args.parent / "exclude-records-eval-isolation.txt", encoding="utf-8") as f:
        excl = {line.strip().rsplit(":", 1)[-1] for line in f if line.strip()}

    stats = collections.Counter()
    kept, hit, rec_hits, recs, unlabelled = [], [], collections.Counter(), set(), collections.Counter()
    with gzip.open(args.parent / "text/train_supervisions_punc_0.jsonl.gz", "rt", encoding="utf-8") as f:
        for line in f:
            s = json.loads(line)
            recs.add(s["recording_id"])
            if not 3 <= s["duration"] <= 30 or s["id"] in excl:
                stats["labelled_in_exclude_list"] += s["id"] in old and s["id"] in excl
                continue
            if matches(s["text"], grams):
                hit.append({"id": s["id"], "text": s["text"], "duration": s["duration"], "rec": s["recording_id"]})
                rec_hits[s["recording_id"]] += 1
                stats["labelled_text_match"] += s["id"] in old
            elif s["id"] in old:
                kept.append(s)
            elif s["duration"] >= 5:
                unlabelled[s["recording_id"]] += 1
    hashed = set()
    for rec in recs:
        vid = rec.split("_", 1)[1] if "_" in rec else rec
        for x in (rec, vid):
            for h in (hashlib.md5, hashlib.sha1, hashlib.sha256):
                if h(x.encode()).hexdigest()[:12] in gsb_ids:
                    hashed.add(rec)
    bad = {r for r, c in rec_hits.items() if c >= 3} | hashed
    stats["eligible_unlabelled"] = sum(c for r, c in unlabelled.items() if r not in bad)

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "text").mkdir(exist_ok=True)
    (args.out / "evidence").mkdir(exist_ok=True)
    dom_n, dom_h, dur_b = collections.Counter(), collections.Counter(), collections.Counter()
    hours = hours_h = 0.0
    with_hw = []
    with gzip.open(args.out / SUPERVISIONS, "wt", encoding="utf-8") as fo:
        for s in kept:
            if s["recording_id"] in bad:
                stats["labelled_in_dropped_recording"] += 1
                continue
            text, hotwords, domain, labeling = old[s["id"]]
            hw = [w for w in hotwords if w in s["text"]]
            if text != s["text"]:
                stats["rewritten"] += 1
                stats["rewritten_words_dropped"] += len(hotwords) - len(hw)
                stats["rewritten_left_without_hotwords"] += bool(hotwords) and not hw
            s["custom"] = {**s.get("custom", {}), "hotwords": hw, "domain": domain, "hotword_labeling": labeling}
            fo.write(json.dumps(s, ensure_ascii=False) + "\n")
            stats["rows"] += 1
            hours += s["duration"]
            dom_n[domain] += 1
            if hw:
                stats["rows_with_hotwords"] += 1
                stats["hotwords"] += len(hw)
                hours_h += s["duration"]
                dom_h[domain] += 1
                dur_b[bucket(s["duration"])] += 1
                with_hw.append({"id": s["id"], "duration": s["duration"], "domain": domain, "text": s["text"], "hotwords": hw})
    with open(args.out / "evidence/gsb_isolation_matches.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps({**r, "recording_dropped": r["rec"] in bad}, ensure_ascii=False) + "\n" for r in hit)
    random.seed(SEED)
    with open(args.out / "sample200.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in random.sample(with_hw, 200))
    out = {
        "rows": stats["rows"], "hours": round(hours / 3600, 1), "rows_with_hotwords": stats["rows_with_hotwords"],
        "hours_with_hotwords": round(hours_h / 3600, 1), "hotwords": stats["hotwords"],
        "labelled_rows": len(old),
        "labelled_not_kept": {k: stats[k] for k in ("labelled_in_exclude_list", "labelled_text_match", "labelled_in_dropped_recording")},
        "labelled_missing_from_parent": len(old) - stats["rows"] - sum(stats[k] for k in ("labelled_in_exclude_list", "labelled_text_match", "labelled_in_dropped_recording")),
        "eligible_unlabelled_rows_5s_plus": stats["eligible_unlabelled"],
        "rewritten": {k: stats[k] for k in ("rewritten", "rewritten_words_dropped", "rewritten_left_without_hotwords")},
        "gsb": {"text_match_rows": len(hit), "recordings_with_matches": len(rec_hits),
                "recordings_dropped_ge3": len(bad - hashed), "recordings_hash_match": len(hashed),
                "match_rows_in_dropped_recordings": sum(r["rec"] in bad for r in hit)},
        "domain_rows_with_hotwords": dict(dom_h.most_common()), "domain_all_rows": dict(dom_n.most_common()),
        "duration_rows_with_hotwords": {k: dur_b[k] for k in ["3-5", "5-8", "8-10", "10-15", "15-20", "20-30"] if dur_b[k]},
    }
    (args.out / "stats.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))
    if out["labelled_missing_from_parent"]:
        sys.exit(f"{out['labelled_missing_from_parent']} labelled rows are not in the new parent")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""English real-speech pause and turn-end test cases from automatic decision points of held-out Seamless sessions.

Same cases and audio treatment as build_turn_testset.py (Chinese, expert labels), with these differences:
- input is build_auto_decision_points.py output on the held-out sessions (--only-test), whose events come from the
  acoustic reading and which also stores each channel's acoustic speech segments; gates and the start of the user's
  turn come from those segments;
- the user is always a held-out participant (select_seamless_holdout.py, test-sessions.tsv), so the voice in a test
  case is never trained on; the partner's channel is never written;
- there is no expert "complete" or pause-cue label: pause_hold keeps gaps >= MIN_PAUSE_TEST, turn_take keeps gaps
  in [0, 2] s; there is no side_talk;
- at most PER_USER cases per participant and kind, besides PER_SESSION per session.

    python -I build_turn_testset_auto.py --events auto_seamless_test.jsonl.gz --test-sessions test-sessions.tsv \
        --roots roots.json --per-kind 300 --output-dir <out>/en
"""

import argparse
import collections
import gzip
import hashlib
import importlib.util
import json
import re
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

spec = importlib.util.spec_from_file_location("zh", Path(__file__).with_name("build_turn_testset.py"))
zh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(zh)

PER_USER = 20
PID = re.compile(r"_P(\d+)[A-Za-z]?\.flac$")


def keep(kind, e):
    if kind == "pause_hold":
        return e["gap"] >= zh.MIN_PAUSE_TEST
    return kind == "turn_take" and 0.0 <= e["gap"] <= 2.0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--events", type=Path, required=True)
    parser.add_argument("--test-sessions", type=Path, required=True)
    parser.add_argument("--roots", default="/workspace/data/registry/roots.json")
    parser.add_argument("--per-kind", type=int, default=300)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--keep-ids", type=Path, help="only cases listed here, e.g. those that passed"
                        " check_turn_testset.py")
    args = parser.parse_args()
    users = {}
    for line in args.test_sessions.read_text().splitlines()[1:]:
        session, parts = line.split("\t")
        users[session] = set(parts.split(","))
    roots = json.loads(Path(args.roots).read_text())
    keep_ids = set(args.keep_ids.read_text().split()) if args.keep_ids else None
    candidates = collections.defaultdict(list)
    rows = {}
    with gzip.open(args.events, "rt", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            if row["session"] not in users:
                continue
            rows[row["id"]] = row
            pids = [PID.search(p).group(1) for p in row["pair"]["files"]]
            for k, e in enumerate(row["events"]):
                if e["type"] in ("pause_hold", "turn_take") and pids[e["user_ch"]] in users[row["session"]] \
                        and keep(e["type"], e):
                    key = hashlib.sha256(f"{row['id']}#{k}".encode()).hexdigest()
                    candidates[e["type"]].append((key, row["id"], e, pids[e["user_ch"]]))
    cases, counts = [], collections.Counter()
    for kind, items in sorted(candidates.items()):
        per_session, per_user = collections.Counter(), collections.Counter()
        for key, row_id, e, pid in sorted(items, key=lambda x: x[0]):
            row = rows[row_id]
            if counts[kind] >= args.per_kind or per_session[row_id] >= zh.PER_SESSION or per_user[pid] >= PER_USER:
                continue
            case_id = f"{row_id}#{kind}@{e['t']:.3f}"
            if keep_ids is not None and case_id not in keep_ids:
                continue
            per_session[row_id] += 1
            per_user[pid] += 1
            counts[kind] += 1
            instances = [{"channelIndex": c, "start": s, "end": t, "turn": turn}
                         for s, t, c, turn in row["segments"]]
            u, a = e["user_ch"], e["assistant_ch"]
            start = max(0.0, zh.user_turn_start(instances, u, a, e["t"]) - 0.5)
            end = (e["t_end"] if kind == "pause_hold" else e["t"]) + zh.TAIL
            gate_end = e["t"] + zh.PAD if kind == "turn_take" else end
            gate = [[round(i["start"] - zh.PAD - start, 3), round(min(i["end"] + zh.PAD, gate_end) - start, 3)]
                    for i in instances if i["channelIndex"] == u and i["end"] > start and i["start"] < gate_end]
            cases.append({"id": case_id, "kind": kind, "language": "en", "dataset_id": row["dataset_id"],
                          "version": row["version"], "audio": row["pair"]["files"][u], "channel": 0,
                          "user_participant": pid, "cut_start": round(start, 3), "cut_end": round(end, 3),
                          "decision_t": round(e["t"] - start, 3), "decision_t_end": round(e["t_end"] - start, 3),
                          "expected": {"pause_hold": "silent_until_t_end", "turn_take": "speak_after_t"}[kind],
                          "human_gap": e["gap"], "gate": gate, "gate_db": zh.GATE_DB, "label_source": "auto"})
    wav_dir = args.output_dir / "wav"
    wav_dir.mkdir(parents=True, exist_ok=True)
    for c in cases:
        path = Path(roots[c["dataset_id"]]) / c["audio"]
        info = sf.info(path)
        x, sr = sf.read(path, start=int(c["cut_start"] * info.samplerate), stop=int(c["cut_end"] * info.samplerate),
                        dtype="float64", always_2d=True)
        x = x[:, 0]
        gain = np.full(len(x), 10 ** (-c["gate_db"] / 20))
        for s, e in c["gate"]:
            gain[max(0, int(s * sr)):max(0, int(e * sr))] = 1.0
        y = (resample_poly(x * gain, 16000, sr) if sr != 16000 else x * gain).astype("float32")
        name = hashlib.sha256(c["id"].encode()).hexdigest()[:16] + ".wav"
        sf.write(wav_dir / name, y, 16000, subtype="PCM_16")
        c["wav"] = f"wav/{name}"
    with open(args.output_dir / "cases.jsonl", "w", encoding="utf-8") as f:
        for c in cases:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    report = {"cases": dict(counts), "candidates": {k: len(v) for k, v in candidates.items()},
              "users": len({c["user_participant"] for c in cases}), "sessions": len({c["id"].split("#")[0]
                                                                                    for c in cases}),
              "params": {"per_user": PER_USER, "per_session": zh.PER_SESSION, "per_kind": args.per_kind}}
    (args.output_dir / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()

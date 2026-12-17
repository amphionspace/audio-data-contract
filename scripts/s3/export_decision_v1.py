#!/usr/bin/env python3
"""Write checked decision points in the duplex-decision-v1 interface agreed with the S3 training line (AF-928).

One JSON object per (clip, assistant channel): every event in it supervises that channel as the assistant. Rows with
consistency_status "pass" hold only events where the expert label and the independent acoustic reading
(acoustic_cross_check.py) give the same event type; all other events go to "pending" rows, which are kept for rework
and must not be trained on. Times are seconds within the clip; frame labels are left to the loader.

Event mapping (speaker is the talker whose behaviour defines the event):
- turn_take       -> 接话 / 该开口, speaker = assistant, span = [user end, assistant onset]
- pause_hold      -> 停顿后继续 / 该等, speaker = user, span = the pause
- interrupt_yield -> 让话 / 该让, speaker = assistant, span = [user onset over the assistant, assistant stop]
- backchannel     -> 附和 / 继续说, speaker = user (backchanneling while the assistant holds the floor)
- side_talk       -> 对旁人说话 / 该等, speaker = user (no acoustic check, so always pending)
take_incomplete and overlap_hold are not exported: they show what humans did, not what an assistant should do.

    python -I export_decision_v1.py --checked <out>/events_train.checked.jsonl.gz --dataset-root <smoothconv> \
        --source-version hf-cd74b4fca285 --label-revision v1-20261228 --output-dir <out>/decision-v1
"""

import argparse
import collections
import gzip
import json
from pathlib import Path

import soundfile as sf

MAP = {"turn_take": ("接话", "该开口", "assistant"), "pause_hold": ("停顿后继续", "该等", "user"),
       "interrupt_yield": ("让话", "该让", "assistant"), "backchannel": ("附和", "继续说", "user"),
       "side_talk": ("对旁人说话", "该等", "user")}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--checked", type=Path, nargs="+", required=True)
    parser.add_argument("--dataset-root", type=Path, required=True)
    parser.add_argument("--source-version", required=True)
    parser.add_argument("--label-revision", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    out = {s: gzip.open(args.output_dir / f"decision_{s}.jsonl.gz", "wt", encoding="utf-8") for s in ("pass", "pending")}
    counts = collections.Counter()
    for path in args.checked:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for line in f:
                row = json.loads(line)
                wav = args.dataset_root / "source" / args.source_version / row["audio"]
                info = sf.info(wav)
                duration = info.frames / info.samplerate
                by_side = collections.defaultdict(lambda: {"pass": [], "pending": []})
                for e in row["events"]:
                    if e["type"] not in MAP:
                        continue
                    name, action, who = MAP[e["type"]]
                    speaker = e["assistant_ch"] if who == "assistant" else e["user_ch"]
                    ok = (e.get("acoustic") or {}).get("type") == e["type"]
                    start, end = min(e["t"], e["t_end"]), max(e["t"], e["t_end"])
                    item = {"start_s": round(max(0.0, start), 3), "end_s": round(min(duration, end), 3),
                            "speaker": f"ch{speaker}", "event_type": name, "assistant_action": action,
                            "confidence": e["conf"], "source": "专家", "gap_s": e["gap"],
                            "user_turn_label": e["user_turn"],
                            "acoustic_check": "agree" if ok else ("disagree" if e.get("acoustic") else "missing")}
                    by_side[e["assistant_ch"]]["pass" if ok else "pending"].append(item)
                channels = sorted({e["user_ch"] for e in row["events"]} | {e["assistant_ch"] for e in row["events"]})
                audio = [{"speaker": f"ch{c}", "path": str(wav), "channel": c, "sample_rate_hz": info.samplerate,
                          "num_frames": info.frames} for c in channels]
                for ch, groups in sorted(by_side.items()):
                    for status, events in groups.items():
                        if not events:
                            continue
                        events.sort(key=lambda x: (x["start_s"], x["event_type"]))
                        for k, item in enumerate(events):
                            item["event_id"] = f"e{k:04d}"
                            counts[(row["split"], status, item["event_type"])] += 1
                        out[status].write(json.dumps({
                            "schema_version": "duplex-decision-v1", "session_id": row["id"],
                            "row_id": f"{row['id']}#assistant=ch{ch}#{status}", "dataset": row["dataset_id"],
                            "dataset_version": args.source_version, "assistant_speaker": f"ch{ch}", "audio": audio,
                            "consistency_status": "pass" if status == "pass" else "pending",
                            "label_revision": args.label_revision, "split": row["split"],
                            "annotation_notes": "SmoothConv expert turn labels; pass = acoustic reading agrees",
                            "events": events}, ensure_ascii=False) + "\n")
    for w in out.values():
        w.close()
    summary = collections.defaultdict(dict)
    for (split, status, name), n in sorted(counts.items()):
        summary[f"{split}/{status}"][name] = n
    (args.output_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

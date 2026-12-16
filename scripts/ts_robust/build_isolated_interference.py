"""Build the AF-151 interference-only pool from the six task 43 sources."""

import argparse
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

POOL = "ts_interference_pool"
VERSION = "isolation-20261216"
SOURCES = {
    "zh": (POOL, "v3-20261018", "zh"),
    "en": (POOL, "v3-20261018", "en"),
    "es": (POOL, "es-v2.1-20261215", "es"),
    "ar": (POOL, "ar-v1-20261129", "ar"),
    "aishellmix": ("aishellmix", "pack3-current-audio-record-20260910", "train_1spk"),
    "librimix": ("librimix", "960-current-audio-record-20260910", "train_1spk"),
}


def rows(path):
    with gzip.open(path) as stream:
        yield from map(json.loads, stream)


def write_rows(path, records):
    with path.open("wb") as output, gzip.GzipFile(
        filename="", mode="wb", fileobj=output, mtime=0, compresslevel=4
    ) as stream:
        for record in records:
            stream.write((json.dumps(record, ensure_ascii=False) + "\n").encode())


def load_lists(root, plan):
    blocked = defaultdict(set)
    for item in plan:
        path = root / item["path"]
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != item["sha256"]:
            raise ValueError(f"Input changed: {path}")
        for ident in content.decode().split():
            blocked[item["group"]].add(ident.removeprefix(item["prefix"]))
    return blocked


def source_files(root, split):
    dataset, version, original = SOURCES[split]
    folder = root / "datasets" / dataset / "versions" / version
    if dataset == POOL:
        return folder / f"records_{original}.jsonl.gz", folder / f"audio_index_{original}.jsonl.gz"
    return folder / original / f"{original}.jsonl.gz", folder / "audio_index/audio-index.jsonl.gz"


def build_split(root, output, split, blocked):
    dataset, version, original = SOURCES[split]
    records, index = source_files(root, split)
    listed = blocked[f"{dataset}@{version}@{original}"]
    files = {row["cut_id"]: row for row in rows(index)}
    members = {}
    if split in {"zh", "en"}:
        previous = root / "datasets/ts_interference_pool/versions/v2-20261016"
        members = {
            entry["cut_id"]: Path(entry["relative_path"]).stem.rsplit("_spk", 1)[0]
            for entry in rows(previous / f"audio_index_{split}.jsonl.gz")
            if entry["cut_id"].startswith("emilia2_short:")
        }
    banned_paths = defaultdict(set)
    for row in rows(records):
        if row["id"] in listed:
            for slot in row["audio_slots"]:
                path = files[slot["ref"]["cut_id"]]["relative_path"]
                banned_paths[path].add(slot["name"])
    used = set()
    dropped = []
    counts = Counter()
    seconds = Counter()

    def filtered():
        for row in rows(records):
            ident = row["id"]
            slot = row["audio_slots"][0]
            ref = slot["ref"]
            owner = (ref["dataset_id"], ref["version"], ref["split"])
            cut = ref["cut_id"]
            reasons = set()
            if ident in listed:
                reasons.add("listed")
            if owner == SOURCES[split]:
                media = files[cut]
                path = media["relative_path"]
                duration = ref.get("duration", media["duration"])
                reasons.update(banned_paths.get(path, ()))
                if dataset == POOL:
                    source, key = ident.split(":", 1)
                    if source in {"wenetspeech_youtube", "wenetspeech_podcast"}:
                        source = "wenetspeech_clean"
                    if key in blocked[source]:
                        reasons.add(source)
                elif split == "librimix" and Path(path).stem in blocked["librispeech"]:
                    reasons.add("librispeech")
                ref.update(dataset_id=POOL, version=VERSION, split=split)
            elif owner == ("emilia2", "tts-unified-v0.1", "train"):
                duration = row["metadata"]["duration"]
                if members[row["metadata"]["source_cut_id"]] in blocked["emilia2_short"]:
                    reasons.add("emilia2_short")
            else:
                raise ValueError(f"Unexpected owner: {owner} in {ident}")
            if reasons:
                dropped.append({"id": ident, "cut_id": cut, "reasons": sorted(reasons)})
                seconds["removed"] += duration
                counts.update(reasons)
                continue
            if owner == SOURCES[split]:
                used.add(cut)
            seconds["kept"] += duration
            counts["kept"] += 1
            yield {
                "schema_version": "audio-record/1.0",
                "id": ident,
                "task": "ts_asr_interference",
                "audio_slots": [{"name": "primary", "ref": ref}],
                "target": "",
                "language": row["language"],
                "labels": {"reference_kind": "none"},
                "hotwords": [],
                "metadata": row["metadata"],
            }

    write_rows(output / f"records_{split}.jsonl.gz", filtered())
    write_rows(output / f"audio_index_{split}.jsonl.gz", (files[cut] for cut in sorted(used)))
    if counts["listed"] != len(listed):
        raise ValueError(f"Unresolved isolation IDs in {split}")
    (output / f"excluded_{split}.jsonl").write_text(
        "".join(json.dumps(entry) + "\n" for entry in dropped)
    )
    return {
        "source": "@".join(SOURCES[split]), "counts": counts, "removed": len(dropped),
        "files": len(used), "hours": {key: round(value / 3600, 6) for key, value in seconds.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--plan", type=Path, required=True)
    args = parser.parse_args()
    blocked = load_lists(args.root, json.loads(args.plan.read_text()))
    args.output.mkdir(parents=True, exist_ok=True)
    report = {}
    for split in SOURCES:
        report[split] = build_split(args.root, args.output, split, blocked)
        print(split, report[split], flush=True)
    (args.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()

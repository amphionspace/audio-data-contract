"""Build the reviewed GigaSpeech test split from authorized manifests."""

import argparse
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path


def checked(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected input digest for {path.name}")
    return data


def apply_review(supervisions, decisions):
    remaining = decisions.copy()
    seen = set()
    for row in supervisions:
        key = row["id"]
        if key in seen:
            raise ValueError(f"Duplicate supervision {key}")
        seen.add(key)
        if row["duration"] < 0.1:
            continue
        decision = remaining.pop(key, None)
        if decision is not None:
            if (
                hashlib.sha256(row["text"].encode()).hexdigest()
                != decision["text_sha256"]
            ):
                raise ValueError(f"Reference mismatch for {key}")
            action = decision["action"]
            if action == "delete":
                continue
            if action == "relabel":
                text = decision["text"]
                if not text.strip() or text == row["text"]:
                    raise ValueError(f"Invalid replacement for {key}")
                row = {**row, "text": text}
            elif action != "keep":
                raise ValueError(f"Unsupported action for {key}")
        yield row
    if remaining:
        raise ValueError(f"Unmatched review IDs: {sorted(remaining)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--decisions", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = Path(json.loads(args.roots.read_bytes())["aidc_data"])
    source = root / "datasets/gigaspeech/versions/legacy-20260804"
    checked(
        source / "test_rec_0/gigaspeech_recordings_TEST.jsonl.gz",
        "f127f658dab041f4576c960488f76b411d276819970067e10585fc1a57dd3b4e",
    )
    compressed = checked(
        source / "test_sup_0/gigaspeech_supervisions_TEST.jsonl.gz",
        "81d15ea7eaaac91a25bab45a3228f840243328399a1eb00a41f63c8fe8225d3e",
    )
    plan = checked(
        args.decisions,
        "e3a179b3a788058c6211cc2c49e55fd48371c79d2a4ebdc5b9d36a50e48bc01f",
    )
    decisions = json.loads(plan)
    counts = Counter(item["action"] for item in decisions.values())
    if counts != {"keep": 105, "delete": 35, "relabel": 12}:
        raise ValueError("Unexpected review totals")
    rows = map(json.loads, gzip.decompress(compressed).splitlines())
    clean = list(apply_review(rows, decisions))
    if len(clean) != 25341:
        raise ValueError("Unexpected test size")
    data = b"".join(
        (json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode()
        for row in clean
    )
    with args.output.open("xb") as output:
        output.write(data)
    print(
        json.dumps(
            {
                "count": len(clean),
                "empty": sum(not row["text"] for row in clean),
                "samples": sum(round(row["duration"] * 16000) for row in clean),
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
                "review": counts,
            }
        )
    )


if __name__ == "__main__":
    main()

import argparse
import csv
import gzip
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from audio_data_contract import AudioRecord

DATASET = "cicc_wealth"
VERSION = "train-v1-20261228"
SLASH = re.compile(r"[/／∕⁄\\＼⧸]")
HAN_PAIR = re.compile(r"[\u3400-\u9fff]{2}")
FACTORS = {"成长/动量", "价值/质量", "质量/价值"}


def normalize_list(text, hypothesis):
    result = list(text)
    if re.search(r"[=＝÷]", text):
        return None, "formula"
    for mark in SLASH.finditer(text):
        pos = mark.start()
        left, right = text[max(0, pos - 2) : pos], text[pos + 1 : pos + 3]
        if not HAN_PAIR.fullmatch(left) or not HAN_PAIR.fullmatch(right):
            return None, "non_list_or_short_context"
        if (
            left[-1] in "元吨米克升瓦度份股万亿分秒时天日月年及和或"
            or right[0] in "股吨克米升瓦年月日次人户台套件辆份时秒或"
        ):
            return None, "unit_or_connective"
        if left + "/" + right in FACTORS:
            separators = ("、", "，", ",", "")
        else:
            separators = ("、", "，", ",")
        hits = [sep for sep in separators if left + sep + right in hypothesis]
        if len(hits) != 1 or hypothesis.count(left + hits[0] + right) != 1:
            return None, "uncertain_reading"
        result[pos] = (
            "、" if hits[0] in ("、", "") or left + "/" + right in FACTORS else "，"
        )
    return "".join(result), "list"


def read_hypotheses(source_dir, manifest_path):
    with manifest_path.open() as stream:
        required = {
            row["id"] for row in map(json.loads, stream) if SLASH.search(row["text"])
        }
    hypotheses = {}
    for part in sorted((source_dir / "filter/asr_filter").glob("*.jsonl")):
        with part.open() as stream:
            for row in map(json.loads, stream):
                key = row["id"]
                if key in required:
                    if key in hypotheses or row["finish_reason"] != "stop":
                        raise ValueError(key)
                    hypotheses[key] = row["hyp"]
    if required != hypotheses.keys():
        raise ValueError("Missing upstream transcripts")
    return hypotheses


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def dump(data):
    return (json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def read_headers(headers):
    for part in sorted(headers.glob("cw*.tsv")):
        with part.open() as stream:
            for line in stream:
                key, frames, checksum = line.strip().split("\t")
                yield key, int(frames), checksum


def export(source_dir, headers, destination):
    manifest_path = source_dir / "manifest_clean.jsonl"
    vocabulary = source_dir / "text/hotwords.tsv"
    destination.mkdir(parents=True)
    (destination / "records").mkdir()
    (destination / "audio_index").mkdir()
    hypotheses = read_hypotheses(source_dir, manifest_path)
    with vocabulary.open() as stream:
        terms = {
            row["term"]: row
            for row in csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE)
        }
    original = {
        term: row["category"]
        for term, row in terms.items()
        if row["source"] == "test_list_427"
    }
    if len(terms) != 23427 or len(original) != 427:
        raise ValueError("vocabulary changed")
    blocked = {term for term in terms if SLASH.search(term)}
    if len(blocked) != 13 or blocked.intersection(original):
        raise ValueError("check slash terms")
    with (
        vocabulary.open() as source,
        (destination / "hotwords.tsv").open("w") as output,
        (destination / "review-terms.tsv").open("w") as review,
    ):
        header = next(source)
        output.write(header)
        review.write(header)
        for line in source:
            (review if line.split("\t", 1)[0] in blocked else output).write(line)
    excluded = {
        line.split("\t")[0]
        for name in ["rate_drop", "asr_drop"]
        for line in (source_dir / f"filter/{name}.tsv").read_text().splitlines()
        if line and not line.startswith("#")
    }
    used = Counter()
    documents = defaultdict(set)
    voices = Counter()
    priorities = Counter()
    samples = Counter()
    facts = Counter()
    cleanup = Counter()
    reasons = Counter()
    review_frames = 0
    source_counts = Counter()
    mismatches = {}
    previous = ""
    with (
        manifest_path.open() as manifest,
        gzip.GzipFile(
            destination / "records/train.jsonl.gz", "wb", compresslevel=4, mtime=0
        ) as records,
        gzip.GzipFile(
            destination / "audio_index/audio-index.jsonl.gz",
            "wb",
            compresslevel=4,
            mtime=0,
        ) as index,
        (destination / "slash-audit.jsonl").open("wb") as audit_file,
        (destination / "review-ids.txt").open("w") as review_ids,
    ):
        for row, (key, frames, checksum) in zip(
            map(json.loads, manifest), read_headers(headers), strict=True
        ):
            if (
                key != row["id"]
                or key <= previous
                or key in excluded
                or not row["text"].strip()
            ):
                raise ValueError(key)
            previous = key
            if (
                row["audio"] != f"audio/{key[:6]}/{key}.flac"
                or row["sample_rate"] != 16000
                or not 16000 <= frames <= 480000
            ):
                raise ValueError(key)
            duration = frames / 16000
            words = list(dict.fromkeys(row["hotwords"]))
            hard = list(dict.fromkeys(row["hotwords_hard"]))
            if not set(hard) <= set(words) or any(word not in terms for word in words):
                raise ValueError(key)
            priority = row["priority"]
            source_counts[priority] += 1
            script_text = row["text"]
            duplicates = len(row["hotwords"]) - len(words)
            if key in hypotheses:
                after, reason = normalize_list(script_text, hypotheses[key])
                removed = [word for word in words if word in blocked]
                cleanup["affected_records"] += 1
                cleanup["with_slash_terms"] += bool(removed)
                cleanup["slash_term_labels"] += len(removed)
                cleanup["slash_hard_labels"] += len(blocked.intersection(hard))
                audit_file.write(
                    dump(
                        {
                            "id": key,
                            "original": script_text,
                            "upstream_hyp": hypotheses[key],
                            "target": after,
                            "reason": reason,
                            "removed": removed,
                        }
                    )
                )
                if after is None:
                    reasons[reason] += 1
                    review_frames += frames
                    print(key, file=review_ids)
                    continue
                cleanup["normalized_records"] += 1
                row["text"] = after
                words = [word for word in words if word not in blocked]
                hard = [word for word in hard if word not in blocked]
            if (
                SLASH.search(row["text"])
                or blocked.intersection(words)
                or any(word not in row["text"] for word in words)
            ):
                raise ValueError(key)
            priorities[priority] += 1
            samples[priority] += frames
            voices[row["voice"].split(":")[0]] += 1
            facts["with_hotwords"] += bool(words)
            facts["with_hard"] += bool(hard)
            facts["with_427"] += any(word in original for word in words)
            facts["multiple_occurrences_removed"] += duplicates
            facts["literal_mismatch"] += any(word not in row["text"] for word in words)
            used.update(words)
            for word in words:
                if word in original:
                    documents[word].add(row["src"])
            metadata = {
                name: row[name] for name in ["priority", "tier", "src", "seed", "voice"]
            }
            metadata["hotwords_hard"] = hard
            if duration != row["duration_s"]:
                mismatches[key] = (
                    script_text,
                    row["duration_s"],
                    duration,
                    row["seed"],
                )
                metadata["manifest_duration_s"] = row["duration_s"]
            ref = {
                "dataset_id": DATASET,
                "version": VERSION,
                "split": "train",
                "cut_id": key,
                "start": 0.0,
                "duration": duration,
            }
            record = AudioRecord.from_dict(
                {
                    "schema_version": "audio-record/1.0",
                    "id": key,
                    "task": "asr_hotwords",
                    "audio_slots": [
                        {"name": "primary", "purpose": "primary", "ref": ref}
                    ],
                    "language": "zh",
                    "target": row["text"],
                    "hotwords": words,
                    "labels": {"reference_kind": "tts_script"},
                    "metadata": metadata,
                }
            )
            records.write(dump(record.to_dict()))
            index.write(
                dump(
                    {
                        "cut_id": key,
                        "root_alias": "aidc_data",
                        "relative_path": f"{DATASET}/{row['audio']}",
                        "sample_rate": 16000,
                        "channels": 1,
                        "num_frames": frames,
                        "duration": duration,
                    }
                )
            )
            if priorities.total() % 200000 == 0:
                print(priorities.total(), flush=True)
    if source_counts != {0: 102394, 1: 155333, 2: 623700} or len(excluded) != 8070:
        raise ValueError((source_counts, len(excluded)))
    if priorities.total() + reasons.total() != 881427 or cleanup[
        "affected_records"
    ] != len(hypotheses):
        raise ValueError("incomplete output")
    matched = defaultdict(list)
    for part in sorted((source_dir / "manifest_parts").glob("*.jsonl")):
        with part.open() as stream:
            for row in map(json.loads, stream):
                key = row["id"]
                if key in mismatches and row["status"] == "ok":
                    text, _, actual, seed = mismatches[key]
                    if (row["text"], row["duration_s"], row["seed"]) == (
                        text,
                        actual,
                        seed,
                    ):
                        matched[key].append(part.name)
    with (destination / "duration-corrections.tsv").open("w") as stream:
        print("id", "manifest_s", "flac_s", "matching_parts", sep="\t", file=stream)
        for key, (_, before, after, _) in mismatches.items():
            print(
                key,
                before,
                after,
                ",".join(matched.get(key, [])),
                sep="\t",
                file=stream,
            )
    if mismatches.keys() != matched.keys():
        raise ValueError(("unconfirmed audio", len(mismatches), len(matched)))
    coverage = {}
    with (destination / "business-terms.tsv").open("w") as stream:
        print(
            "term",
            "category",
            "train_records",
            "train_documents",
            sep="\t",
            file=stream,
        )
        for term, category in original.items():
            print(
                term, category, used[term], len(documents[term]), sep="\t", file=stream
            )
            counts = coverage.setdefault(category, Counter())
            counts["terms"] += 1
            counts["seen"] += used[term] > 0
            counts["zero"] += used[term] == 0
            counts["one_to_nine"] += 0 < used[term] < 10
            counts["single_document"] += len(documents[term]) == 1
    stats = dict(
        records=priorities.total(),
        duration_hours=round(samples.total() / 57600000, 6),
        duration_basis="FLAC STREAMINFO sample counts at 16 kHz",
        by_priority={
            str(level): {
                "records": priorities[level],
                "duration_hours": round(samples[level] / 57600000, 6),
            }
            for level in sorted(priorities)
        },
        **facts,
    )
    audit = {
        "statistics": stats,
        "vocabulary": len(terms) - len(blocked),
        "observed_terms": len(used),
        "coverage": coverage,
        "slash_cleanup": dict(
            **cleanup,
            excluded_terms=len(blocked),
            review_records=reasons.total(),
            review_hours=round(review_frames / 57600000, 6),
            reasons=reasons,
        ),
        "frames": samples.total(),
        "duration_corrections": len(mismatches),
        "confirmed_by_tts_parts": len(matched),
        "voice_sources": voices,
        "excluded": len(excluded),
        "source_sha256": {
            str(path.relative_to(source_dir)): digest(path)
            for path in [
                manifest_path,
                vocabulary,
                source_dir / "filter/asr_drop.tsv",
                source_dir / "filter/rate_drop.tsv",
                source_dir / "README.md",
                *sorted((source_dir / "filter/asr_filter").glob("*.jsonl")),
            ]
        },
    }
    (destination / "qc.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=2) + "\n"
    )
    print(
        json.dumps(
            {key: value for key, value in audit.items() if key != "source_sha256"},
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--headers", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    export(args.source, args.headers, args.output)

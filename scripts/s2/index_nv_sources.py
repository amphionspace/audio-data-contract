"""Index the upstream Mandarin NV archives in place. Requires Python 3.11+ and soundfile >= 0.13."""

import argparse
import gzip
import hashlib
import io
import json
import re
import tarfile
import unicodedata
import zipfile
from collections import Counter
from pathlib import Path

import soundfile

TAG = re.compile(r"</?(?:laughter|crying|cough)/?>")


def sentences(row):
    return {re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", TAG.sub("", item["text"])).lower())
            for item in row["annotations"]} - {""}


def audio_info(data):
    info = soundfile.info(io.BytesIO(data))
    return {
        "format": info.subtype,
        "sample_rate": info.samplerate,
        "frames": info.frames,
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def emilia(source):
    for path in sorted(source.glob("webdataset-*.tar")):
        with tarfile.open(path, "r|") as archive:
            members = iter(archive)
            for audio in members:
                key = audio.name.removesuffix(".wav")
                info = audio_info(archive.extractfile(audio).read())
                transcript = next(members)
                text = archive.extractfile(transcript).read().decode().strip()
                labels = next(members)
                if (audio.name, transcript.name, labels.name) != (key + ".wav", key + ".txt", key + ".json"):
                    raise ValueError(f"unexpected WebDataset group near {audio.name}")
                tags = json.load(archive.extractfile(labels))["category"].split(",")
                yield "train", dict(id=key, archive=path.name, member=audio.name, offset=audio.offset_data,
                                    size=audio.size, text=text, tags=tags, **info)


def smiip(source):
    splits = {}
    with zipfile.ZipFile(source / "SMIIP_NV_SPK_finetune.zip") as archive:
        for member in archive.infolist():
            path = Path(member.filename)
            if path.suffix != ".wav":
                continue
            if path.stem in splits or path.parent.name not in {"spk_train", "spk_test"}:
                raise ValueError(f"invalid split assignment for {path}")
            splits[path.stem] = path.parent.name, member.CRC, member.file_size

    labels = {}
    with zipfile.ZipFile(source / "SMIIP_NV.zip", metadata_encoding="gbk") as archive:
        for name in archive.namelist():
            if name.endswith("/annotation.txt"):
                for line in archive.read(name).decode("utf-8-sig").splitlines():
                    fields = line.split("\t")
                    if not line.strip():
                        continue
                    key = Path(fields[0]).stem
                    labels.setdefault(key, []).append({"text": fields[1], "timing": fields[2]})
        for member in archive.infolist():
            path = Path(member.filename)
            if path.suffix != ".wav":
                continue
            split, crc, size = splits.pop(path.stem)
            if (crc, size) != (member.CRC, member.file_size):
                raise ValueError(f"audio mismatch for {path}")
            annotations = labels.pop(path.stem, [])
            text = annotations[0]["text"] if annotations else ""
            tags = sorted({tag.strip("</>") for item in annotations for tag in TAG.findall(item["text"])})
            yield split, dict(id=path.stem, archive="SMIIP_NV.zip", member=member.filename,
                              speaker=path.parts[-3], emotion=path.parts[-2], text=text,
                              tags=tags, annotations=annotations, **audio_info(archive.read(member)))
    if splits or labels:
        raise ValueError(f"unmatched split keys: {len(splits)}, annotations: {len(labels)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=["emilia_nv", "smiip_nv"])
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.dataset == "emilia_nv":
        rows, expected = emilia(args.source), {"train": 174179}
    else:
        rows, expected = smiip(args.source), {"spk_train": 14770, "spk_test": 2607}
    groups = {split: [] for split in expected}
    seen = set()
    for split, record in rows:
        if record["id"] in seen:
            raise ValueError(f"duplicate ID {record['id']}")
        seen.add(record["id"])
        groups[split].append(record)
    if {split: len(group) for split, group in groups.items()} != expected:
        raise ValueError("unexpected split sizes")
    args.output.mkdir(parents=True, exist_ok=True)
    if "spk_test" in groups:
        test = groups["spk_test"]
        held = {item["sha256"] for item in test}
        if any(item["sha256"] in held for item in groups["spk_train"]):
            raise ValueError("identical audio in spk_train and spk_test")
        (args.output / "spk_test.txt").write_text("".join(key + "\n" for key in sorted(item["id"] for item in test)))
        test_sentences = {text for item in test for text in sentences(item)}
        exclude = [item["id"] for item in groups["spk_train"]
                   if not item["text"] or sentences(item) & test_sentences]
        (args.output / "spk_train_exclude.txt").write_text("".join(key + "\n" for key in sorted(exclude)))
    report = {}
    for split, group in groups.items():
        with gzip.GzipFile(args.output / f"{split}.jsonl.gz", "wb", mtime=0) as stream:
            for item in group:
                stream.write((json.dumps(item, ensure_ascii=False) + "\n").encode())
        report[split] = {
            "records": len(group),
            "hours": round(sum(item["frames"] / item["sample_rate"] for item in group) / 3600, 3),
            "speakers": len({item["speaker"] for item in group if "speaker" in item}),
            "missing_text": sum(not item["text"] for item in group),
            "formats": Counter(item["format"] for item in group),
            "tags": Counter(tag for item in group for tag in set(item["tags"])),
        }
    (args.output / "report.json").write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    main()

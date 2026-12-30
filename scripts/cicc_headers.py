import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import groupby
from pathlib import Path

import soundfile


def read_header(path):
    with path.open("rb", buffering=0) as stream:
        header = stream.read(42)
    if (
        len(header) != 42
        or header[:4] != b"fLaC"
        or header[4] & 127
        or header[5:8] != b"\x00\x00\x22"
    ):
        raise ValueError(path)
    info = int.from_bytes(header[18:26], "big")
    frames = info & ((1 << 36) - 1)
    if info >> 44 != 16000 or (info >> 41) & 7 or not frames:
        raise ValueError(path)
    return frames, header[26:].hex()


def scan(source, out):
    out.mkdir(exist_ok=True, parents=True)
    with (
        (source / "manifest_clean.jsonl").open() as manifest,
        ThreadPoolExecutor(40) as pool,
    ):
        rows = map(json.loads, manifest)
        for number, (group, batch) in enumerate(
            groupby(rows, key=lambda row: row["id"][:6])
        ):
            if not re.fullmatch(r"cw\d{4}", group):
                raise ValueError(group)
            target = out / (group + ".tsv")
            if target.exists():
                continue
            items = list(batch)
            paths = []
            for row in items:
                name = row["id"]
                if (
                    not re.fullmatch(r"cw\d{7}", name)
                    or row["audio"] != f"audio/{group}/{name}.flac"
                ):
                    raise ValueError(name)
                paths.append(source / row["audio"])
            results = list(pool.map(read_header, paths))
            sample = soundfile.info(paths[0])
            if (sample.samplerate, sample.channels, sample.frames) != (
                16000,
                1,
                results[0][0],
            ):
                raise ValueError(paths[0])
            tmp = target.with_suffix(".tmp")
            with tmp.open("w") as stream:
                for row, (frames, digest) in zip(items, results, strict=True):
                    stream.write(f"{row['id']}\t{frames}\t{digest}\n")
            tmp.replace(target)
            if number % 50 == 0:
                print(number, group, flush=True)


if __name__ == "__main__":
    scan(Path(sys.argv[1]), Path(sys.argv[2]))

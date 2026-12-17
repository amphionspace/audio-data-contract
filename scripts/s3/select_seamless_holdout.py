#!/usr/bin/env python3
"""Pick Seamless Interaction train participants to hold out for the English turn-taking test set.

seamless_interaction@train-label-v1-20261203 was cut from the Seamless dev/test audio and has been trained on (the
D60 audio-tower distill run), so English test items come from the train split instead, held out by participant:
- eligible: participants that never appear in the dev/test audio and have at most MAX_SESSIONS train sessions (so no
  single voice dominates the test set);
- held out: eligible participants in a seeded hash order until there are at least MIN_PARTICIPANTS of them and at
  least MIN_SESSIONS test sessions;
- test sessions: train sessions with a held-out participant and no dev/test participant; test items use only the
  held-out participant's own channel as the user;
- every train session with a held-out participant stays out of training labels (D group), so the test voices are
  never trained on.

Participant numbers are the digits after "_P" in file names (a trailing letter is a recording variant). A number is
unique only within a vendor (the V00..V03 session prefix), so the same number can be different people in different
vendors. Selection and the dev/test check match on the number alone, which is conservative: every person carrying a
held-out number is held out, and a number seen anywhere in dev/test is never eligible. The report also counts people
as (vendor, number). Dev/test participants are read from the member names of every dev/test tar of the source
download (headers only), not from a derived version.

    python -I select_seamless_holdout.py --pairs paired-tracks-20261216.jsonl.gz \
        --devtest-source <seamless>/source/hf-ba9e212ab927 --output-dir <dir>
"""

import argparse
import collections
import gzip
import hashlib
import json
import re
import tarfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import soundfile as sf

MAX_SESSIONS, MIN_PARTICIPANTS, MIN_SESSIONS = 50, 30, 300
PID = re.compile(r"_P(\d+)[A-Za-z]?\.flac$")
MEMBER = re.compile(r"(V\d\d)_S\d+_I\d+_P(\d+)[A-Za-z]?\.")


def tar_people(path):
    with tarfile.open(path, "r:") as archive:
        return {m.groups() for m in map(MEMBER.search, archive.getnames()) if m}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pairs", type=Path, required=True)
    parser.add_argument("--devtest-source", type=Path, required=True)
    parser.add_argument("--roots", default="/workspace/data/registry/roots.json")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    with ThreadPoolExecutor(16) as pool:
        devtest_people = set().union(*pool.map(tar_people, sorted(args.devtest_source.rglob("*.tar"))))
    devtest = {number for _, number in devtest_people}
    sessions = []
    with gzip.open(args.pairs, "rt", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            if row["dataset"] == "seamless_interaction":
                sessions.append((row["session"], [PID.search(p).group(1) for p in row["files"]],
                                 (row["frames"][0], row["files"][0])))
    degree = collections.Counter(p for _, ps, _ in sessions for p in ps)
    eligible = sorted((p for p, n in degree.items() if p not in devtest and n <= MAX_SESSIONS),
                      key=lambda p: hashlib.sha256(f"s3-seamless-holdout\0{p}".encode()).hexdigest())
    held, test = set(), []
    for p in eligible:
        if len(held) >= MIN_PARTICIPANTS and len(test) >= MIN_SESSIONS:
            break
        held.add(p)
        test = [s for s in sessions if set(s[1]) & held and not set(s[1]) & devtest]
    excluded = [s for s in sessions if set(s[1]) & held]
    held_people = {(s.split("_")[0], p) for s, ps, _ in excluded for p in ps if p in held}
    root = Path(json.loads(Path(args.roots).read_text())["seamless_interaction"])
    hours = {s: frames / sf.info(root / path).samplerate / 3600 for s, _, (frames, path) in excluded}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "participants.txt").write_text("".join(p + "\n" for p in sorted(held)))
    (args.output_dir / "test-sessions.tsv").write_text(
        "session\tuser_participants\n"
        + "".join(f"{s}\t{','.join(p for p in ps if p in held)}\n" for s, ps, _ in sorted(test)))
    (args.output_dir / "train-excluded-sessions.txt").write_text("".join(s + "\n" for s, _, _ in sorted(excluded)))
    report = {"devtest_numbers": len(devtest), "devtest_people": len(devtest_people),
              "train_numbers": len(degree),
              "train_numbers_also_in_devtest": len(set(degree) & devtest),
              "held_numbers": len(held), "held_people": len(held_people), "test_sessions": len(test),
              "test_hours": round(sum(hours[s] for s, _, _ in test), 2),
              "train_excluded_sessions": len(excluded),
              "train_excluded_hours": round(sum(hours.values()), 2),
              "params": {"max_sessions": MAX_SESSIONS, "min_participants": MIN_PARTICIPANTS,
                         "min_sessions": MIN_SESSIONS}}
    (args.output_dir / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()

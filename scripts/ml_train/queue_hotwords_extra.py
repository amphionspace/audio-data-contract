#!/usr/bin/env python3
"""Queue hotword pieces for the finals rows of a source that no label file covers yet (th gigaspeech2_th, 12-06).

    queue_hotwords_extra.py LANG SOURCE PRIO

prepare_text_ml.py (run with NO_QUEUE=1 after a rule change) rewrote finals/<lang>/<source>.jsonl.gz; its normal queue step
would renumber and overwrite the pieces that are labelled already. This writes only the missing rows, as pieces numbered
after the last existing one (hotwords/in-<lang>-<source>-NN.jsonl, queue/hotwords/<prio>-<lang>-<source>-NN.args), so
finalize_ml.py's label glob picks them up. Refuses while an existing piece has no label file.
"""

import glob
import gzip
import json
import os
import re
import sys
from pathlib import Path

R = Path("/workspace/workspace/mingdong/data/amphiondata/ml-train-20261203")
PIECE = 300000


def main():
    lang, source, prio = sys.argv[1], sys.argv[2], int(sys.argv[3])
    stem = f"{lang}-{source}"
    inputs = sorted(glob.glob(str(R / f"hotwords/in-{stem}-[0-9][0-9].jsonl")))
    assert inputs, f"no labelled pieces of {stem}"
    labelled = set()
    for path in inputs:
        labels = path.replace("/in-", "/labels-")
        assert os.path.exists(labels), f"{labels} missing: label the existing pieces first"
        with open(labels, encoding="utf-8") as stream:
            labelled.update(json.loads(line)["id"].split(":", 1)[1] for line in stream if line.strip())
    with gzip.open(R / f"finals/{lang}/{source}.jsonl.gz", "rt", encoding="utf-8") as stream:
        finals = [json.loads(line) for line in stream if line.strip()]
    missing = [k for k in finals if k["id"] not in labelled]
    first = max(int(re.search(r"-(\d\d)\.jsonl$", p).group(1)) for p in inputs) + 1
    print(f"{stem}: {len(finals)} finals rows, {len(labelled)} labelled, {len(missing)} to queue from piece {first:02d}")
    for i in range(0, len(missing), PIECE):
        name = f"{stem}-{first + i // PIECE:02d}"
        path = R / f"hotwords/in-{name}.jsonl"
        assert not path.exists(), path
        with open(f"{path}.tmp", "w", encoding="utf-8") as stream:
            stream.writelines(json.dumps({"id": f"{source}:{k['id']}", "text": k["text"], "language": lang},
                                        ensure_ascii=False) + "\n" for k in missing[i:i + PIECE])
        os.replace(f"{path}.tmp", path)
        entry = R / f"queue/hotwords/{prio:02d}-{name}.args"
        Path(f"{entry}.tmp").write_text(f"{path} {R}/hotwords/labels-{name}.jsonl\n")
        os.replace(f"{entry}.tmp", entry)
        print(f"queued {entry.name}: {len(missing[i:i + PIECE])} rows")


if __name__ == "__main__":
    main()

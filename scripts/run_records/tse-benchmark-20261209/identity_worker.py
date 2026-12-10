"""Baseline worker for ae amphion-tse extract: returns the mixture unchanged (SI-SDRi 0 dB, absent level 0 dB)."""
import json
import shutil
import sys

source, target = sys.argv[1], sys.argv[2]
with open(target, "w") as out:
    for line in open(source):
        request = json.loads(line)
        shutil.copyfile(request["mixture"], request["output"])
        out.write(json.dumps({"id": request["id"], "status": "success", "elapsed_seconds": 0.0}) + "\n")

"""Reject new entries in the legacy provenance exemption list, even after removals."""

import sys
from pathlib import Path

from audio_data_contract.provenance import UNDECLARED_FILE, load_undeclared

if __name__ == "__main__":
    baseline, candidate = map(Path, sys.argv[1:])
    if not (baseline / UNDECLARED_FILE).is_file():
        sys.exit(f"Missing baseline {baseline / UNDECLARED_FILE}")
    added = load_undeclared(candidate) - load_undeclared(baseline)
    if added:
        sys.exit(
            f"New entries in {UNDECLARED_FILE} must declare all five provenance fields instead:\n"
            + "\n".join(sorted(added))
        )

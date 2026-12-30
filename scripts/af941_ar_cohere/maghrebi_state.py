"""Manage the local AF-941 Batch-1 placeholder and its frozen preclean input."""

import argparse
import hashlib
import json
import math
import os
from collections import defaultdict
from dataclasses import replace
from pathlib import Path

from audio_data_contract import (
    ArtifactRef,
    DatasetState,
    DownloadState,
    load_catalog,
    load_roots,
    load_state,
    resolve_artifact,
    verify_artifact_file,
    write_state_atomic,
)
from audio_data_contract.roots import resolve_root_path

CATALOG = (
    Path(__file__).resolve().parents[2]
    / "catalog/af941_maghrebi_ar_batch1_20261230.yaml"
)
DATASET = "maghrebi_ar"
VERSION = "ar-cohere-batch1-20261230"


def state_path(batch: Path) -> Path:
    catalog = load_catalog(CATALOG)
    spec = catalog.get(DATASET, VERSION)
    if (
        spec.provenance.get("preparation_status") != "building"
        or spec.provenance.get("ready_for_training") is not False
        or spec.splits
        or len(spec.artifacts) != 1
        or spec.artifacts[0].kind != "dataset-state"
    ):
        raise ValueError("expected a building version with only its dataset-state")
    if not batch.is_absolute() or batch.parts[-4:] != (
        "datasets",
        DATASET,
        "versions",
        VERSION,
    ):
        raise ValueError(
            "AMPHIONDATA_BATCH must be the absolute Batch-1 version directory"
        )
    root = batch.parents[3]
    roots_file = "registry/roots.json" if root == Path("/workspace/data") else "roots.json"
    roots = load_roots(root / roots_file)
    path = resolve_artifact(catalog, DATASET, VERSION, "preparation_state", roots)
    if path != batch / "state.json":
        raise ValueError("AMPHIONDATA_BATCH does not match the registered state path")
    return path


def inspect_candidates(batch: Path, expected: str) -> dict:
    manifest = batch / "candidates.jsonl"
    if manifest.is_symlink() or not manifest.is_file():
        raise ValueError("expected a local candidates.jsonl file")
    digest = hashlib.sha256()
    identifiers = set()
    durations = defaultdict(list)
    with manifest.open("rb") as stream:
        snapshot = os.fstat(stream.fileno())
        for number, raw in enumerate(stream, 1):
            digest.update(raw)
            try:
                row = json.loads(raw.decode("utf-8"))
                if not isinstance(row, dict) or row.get("split") != "train":
                    raise ValueError("expected a train candidate")
                identifier, source, seconds = row["id"], row["source"], row["duration"]
                if (
                    not isinstance(identifier, str)
                    or not identifier.strip()
                    or identifier in identifiers
                ):
                    raise ValueError("empty or duplicate candidate id")
                if not isinstance(source, str) or not source.strip():
                    raise ValueError("missing source")
                if (
                    type(seconds) not in (int, float)
                    or not math.isfinite(seconds)
                    or seconds <= 0
                ):
                    raise ValueError("invalid candidate duration")
                audio = ArtifactRef(
                    identifier, "audio", "batch", row["audio"], sha256=row["sha256"]
                )
                path = resolve_root_path(
                    "batch", audio.relative_path, {"batch": batch}, identifier
                )
                if not audio.sha256 or not path.is_file() or not path.stat().st_size:
                    raise ValueError("expected nonempty batch audio and its SHA256")
                verify_artifact_file(audio, path)
            except (KeyError, ValueError, OSError) as exc:
                raise ValueError(f"candidates.jsonl line {number}: {exc}") from exc
            identifiers.add(identifier)
            durations[source].append(seconds)
        size = stream.tell()
    if not identifiers:
        raise ValueError("empty candidates.jsonl")
    current = manifest.stat()
    if (
        not os.path.samestat(snapshot, current)
        or snapshot.st_mtime_ns != current.st_mtime_ns
    ):
        raise ValueError("candidates.jsonl changed during validation")
    if digest.hexdigest() != expected:
        raise ValueError("candidates.jsonl does not match INPUT_SHA256")
    return {
        "relative_path": manifest.name,
        "sha256": expected,
        "bytes": size,
        "record_count": len(identifiers),
        "duration_hours": math.fsum(map(math.fsum, durations.values())) / 3600,
        "duration_basis": "sum of candidate durations before Cohere relabeling",
        "by_source": {
            source: {
                "record_count": len(values),
                "duration_hours": math.fsum(values) / 3600,
            }
            for source, values in durations.items()
        },
    }


def run(action: str, batch: Path, expected: str | None) -> DatasetState:
    path = state_path(batch)
    if action == "init" and not path.exists():
        state = DatasetState(
            DATASET,
            VERSION,
            DownloadState.PLANNED,
            metadata={
                "task": "AF-941",
                "owner": "mingdong",
                "stage": "building",
                "preparation_status": "building",
                "training_ready": False,
            },
        )
        write_state_atomic(state, path)
        return state

    state = load_state(path)
    if (
        (state.dataset_id, state.version) != (DATASET, VERSION)
        or state.metadata.get("preparation_status") != "building"
        or state.metadata.get("training_ready") is not False
        or state.error is not None
    ):
        raise ValueError("expected the Batch-1 building state with training disabled")
    if action == "update" and not expected:
        raise ValueError("update requires INPUT_SHA256 for the frozen candidates.jsonl")
    if state.state == DownloadState.DOWNLOADED:
        if state.metadata.get("stage") != "preclean_frozen":
            raise ValueError("expected the Batch-1 preclean_frozen stage")
        pinned = state.metadata.get("input_sha256")
        if not pinned or (expected is not None and expected != pinned):
            raise ValueError("INPUT_SHA256 differs from the frozen input")
        if state.artifacts.get("candidates") != inspect_candidates(batch, pinned):
            raise ValueError("frozen candidate statistics differ from state.json")
        return state
    if (
        state.state != DownloadState.PLANNED
        or state.metadata.get("stage") != "building"
        or "candidates" in state.artifacts
        or "input_sha256" in state.metadata
    ):
        raise ValueError("expected the planned Batch-1 placeholder")
    if action != "update":
        if action == "check" and expected is not None:
            raise ValueError("no frozen input registered yet")
        return state

    candidates = inspect_candidates(batch, expected)
    updated = replace(
        state.transition("downloading").transition("downloaded"),
        artifacts={**state.artifacts, "candidates": candidates},
        metadata={
            **state.metadata,
            "stage": "preclean_frozen",
            "input_sha256": expected,
        },
    )
    write_state_atomic(updated, path)
    return updated


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=("init", "update", "check"),
        help="init a missing state, pin INPUT_SHA256 or check without writing",
    )
    args = parser.parse_args()
    try:
        batch = Path(os.environ["AMPHIONDATA_BATCH"])
        state = run(args.action, batch, os.environ.get("INPUT_SHA256"))
    except (KeyError, ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(state.to_dict(), ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()

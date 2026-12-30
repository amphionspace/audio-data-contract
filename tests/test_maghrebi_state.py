import hashlib
import json
import os
import subprocess
import sys
from importlib.resources import files
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from audio_data_contract import load_catalog, load_roots, load_state, resolve_artifact
from audio_data_contract.declarations import read_declarations

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog/af941_maghrebi_ar_batch1_20261230.yaml"
SCRIPT = ROOT / "scripts/af941_ar_cohere/maghrebi_state.py"
DATASET = "maghrebi_ar"
VERSION = "ar-cohere-batch1-20261230"


def validate(name, data):
    schema = files("audio_data_contract").joinpath("schemas", name)
    Draft202012Validator(
        json.loads(schema.read_text()), format_checker=FormatChecker()
    ).validate(data)


def invoke(batch, action, digest=None, *, error=None):
    env = dict(os.environ, AMPHIONDATA_BATCH=str(batch), PYTHONPATH=str(ROOT / "src"))
    env.pop("INPUT_SHA256", None)
    if digest is not None:
        env["INPUT_SHA256"] = digest
    result = subprocess.run(
        [sys.executable, str(SCRIPT), action],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if error:
        assert result.returncode != 0 and error in result.stderr, result
    else:
        assert result.returncode == 0, result.stderr
        assert json.loads(result.stdout) == json.loads(
            (batch / "state.json").read_text()
        )


@pytest.fixture
def batch(tmp_path):
    (tmp_path / "roots.json").write_text(json.dumps({"aidc_data": str(tmp_path)}))
    directory = tmp_path / "datasets" / DATASET / "versions" / VERSION
    invoke(directory, "init")
    return directory


def test_placeholder_resolves_only_a_non_training_state(batch, tmp_path):
    ((_, entry),) = read_declarations(CATALOG)
    validate("dataset-catalog-2.0.json", entry)
    catalog = load_catalog(CATALOG)
    spec = catalog.get(DATASET, VERSION)
    assert spec.languages == ("ar",) and spec.tasks == ("asr",)
    assert not spec.splits and [artifact.kind for artifact in spec.artifacts] == [
        "dataset-state"
    ]
    assert spec.provenance["preparation_status"] == "building"
    assert spec.provenance["allowed_uses"] == ["internal_diagnosis"]
    assert spec.provenance["ready_for_training"] is False
    roots = load_roots(tmp_path / "roots.json")
    path = resolve_artifact(catalog, DATASET, VERSION, "preparation_state", roots)
    assert path == batch / "state.json"
    validate("dataset-state-1.0.json", json.loads(path.read_text()))
    state = load_state(path)
    assert (state.dataset_id, state.version, state.state) == (
        DATASET,
        VERSION,
        "planned",
    )
    assert not state.artifacts and "input_sha256" not in state.metadata
    invoke(batch, "check")
    invoke(batch, "check", "0" * 64, error="no frozen input")


def candidate(batch, **changes):
    payload = b"fixture audio"
    (batch / "clip.wav").write_bytes(payload)
    return {
        "id": "clip",
        "source": "mgb5",
        "duration": 3.6,
        "split": "train",
        "audio": "clip.wav",
        "sha256": hashlib.sha256(payload).hexdigest(),
        **changes,
    }


def manifest(batch, rows):
    raw = b"".join(json.dumps(row).encode() + b"\n" for row in rows)
    (batch / "candidates.jsonl").write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def test_freeze_checks_bytes_and_keeps_training_disabled(batch):
    row = candidate(batch)
    digest = manifest(batch, [row])
    invoke(batch, "update", digest)
    path = batch / "state.json"
    frozen = path.read_bytes()
    validate("dataset-state-1.0.json", json.loads(frozen))
    state = load_state(path)
    assert state.state == "downloaded"
    assert state.metadata["stage"] == "preclean_frozen"
    assert state.metadata["input_sha256"] == digest
    assert state.metadata["preparation_status"] == "building"
    assert state.metadata["training_ready"] is False
    facts = state.artifacts["candidates"]
    assert facts["sha256"] == digest and facts["record_count"] == 1
    assert facts["bytes"] == (batch / "candidates.jsonl").stat().st_size
    assert facts["duration_hours"] == pytest.approx(0.001)
    assert facts["by_source"]["mgb5"]["record_count"] == 1
    invoke(batch, "check", digest)
    invoke(batch, "update", digest)
    invoke(batch, "init")
    assert path.read_bytes() == frozen
    (batch / "clip.wav").write_bytes(b"changed")
    invoke(batch, "check", error="sha256 mismatch")
    changed = manifest(batch, [candidate(batch, id="another")])
    invoke(batch, "update", changed, error="differs from the frozen input")
    invoke(batch, "check", error="INPUT_SHA256")
    assert path.read_bytes() == frozen


def test_invalid_input_leaves_placeholder_untouched(batch, tmp_path):
    path = batch / "state.json"
    original = path.read_bytes()
    row = candidate(batch)
    invoke(batch, "update", error="requires INPUT_SHA256")
    invoke(batch, "update", "0" * 64, error="candidates.jsonl")
    invoke(batch, "update", manifest(batch, []), error="empty candidates")
    invoke(batch, "update", manifest(batch, [row, row]), error="duplicate")
    manifest(batch, [row])
    invoke(batch, "update", "0" * 64, error="INPUT_SHA256")
    for change in (
        {"audio": "../clip.wav"},
        {"duration": 0},
        {"split": "dev"},
        {"sha256": None},
    ):
        invoke(batch, "update", manifest(batch, [{**row, **change}]), error="line 1")
    (tmp_path / "roots.json").write_text(
        json.dumps({"aidc_data": str(tmp_path / "other")})
    )
    invoke(batch, "init", error="does not match")
    assert path.read_bytes() == original


@pytest.mark.parametrize(
    "change",
    [
        {"version": "other"},
        {"state": "prepared"},
        {
            "metadata": {
                "training_ready": True,
                "preparation_status": "building",
                "stage": "building",
            }
        },
    ],
)
def test_update_never_replaces_an_unrelated_or_promoted_state(batch, change):
    path = batch / "state.json"
    current = json.loads(path.read_text())
    path.write_text(json.dumps({**current, **change}))
    original = path.read_bytes()
    invoke(batch, "update", manifest(batch, [candidate(batch)]), error="Batch-1")
    assert path.read_bytes() == original

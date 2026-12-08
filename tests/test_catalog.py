import gzip
import hashlib
import json
import re
from importlib.resources import files
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from audio_data_contract import (
    ArtifactRef,
    DatasetSpec,
    Split,
    load_catalog,
    resolve_artifact,
    resolve_split,
)
from audio_data_contract.catalog import verify_artifact_file
from audio_data_contract.declarations import write_declarations
from audio_data_contract.errors import ContractError, IntegrityError, ResolutionError


def _spec() -> DatasetSpec:
    return DatasetSpec(
        dataset_id="demo",
        version="1.0",
        languages=("en",),
        tasks=("asr",),
        aliases=("demo_alias",),
        artifacts=(
            ArtifactRef(
                name="cuts",
                kind="lhotse-cuts",
                root_alias="managed",
                relative_path="demo/1.0/manifests/lhotse/cuts.jsonl.gz",
            ),
        ),
        splits={"train": Split(artifacts={"cuts": ("cuts",)})},
    )


@pytest.mark.parametrize("suffix", [".yaml", ".yml", ".jsonl"])
def test_catalog_round_trip_and_alias(tmp_path, suffix):
    path = tmp_path / ("catalog" + suffix)
    expected = _spec().to_dict()
    expected["provenance"] = {"date": "2026-09-22", "code": "001", "description": "中文"}
    write_declarations(path, [expected])
    catalog = load_catalog(path)
    assert catalog.get("demo_alias", "1.0").dataset_id == "demo"
    assert catalog.get("demo", "1.0").to_dict() == expected
    assert resolve_artifact(
        catalog, "demo", "1.0", "cuts", {"managed": tmp_path}
    ) == tmp_path / "demo/1.0/manifests/lhotse/cuts.jsonl.gz"


@pytest.mark.parametrize(
    ("split", "message"),
    [
        ({"artifacts": {"cuts": ["cuts", "missing"]}}, "unknown artifact 'missing'"),
        ({"artifacts": {"cuts": []}}, "may not be empty"),
        ({"artifacts": {"cuts": ["cuts"]}, "task": "tts"}, "not a dataset task"),
        ({"cuts_artifacts": ["cuts"]}, "missing required fields"),
        ({"artifacts": {"cuts": ["cuts"]}, "icefall": {}}, "unknown fields"),
    ],
)
def test_split_references_and_fields_are_validated(split, message):
    data = _spec().to_dict()
    data["splits"] = {"train": split}
    with pytest.raises(ContractError, match=message):
        DatasetSpec.from_dict(data)


@pytest.mark.parametrize("summary", ["一" * 31, ["list"]])
def test_summary_is_one_short_line(summary):
    data = _spec().to_dict()
    data["provenance"] = {"summary": summary}
    with pytest.raises(ContractError, match="at most 30"):
        DatasetSpec.from_dict(data)


# Legacy IDs that encode a transform. New processing results must be new versions
# (or Layers/Views) of the source dataset_id, never a new ``<source>_clean`` ID.
LEGACY_TRANSFORM_IDS = {
    "aidatatang_hotwords",
    "aishell2_clean",
    "aishell2_hotwords",
    "aishell3_hotwords",
    "aishell_clean",
    "aishell_hotwords",
    "commonvoice_en_clean",
    "commonvoice_en_hotwords",
    "commonvoice_zh_clean",
    "commonvoice_zh_hotwords",
    "cv_en_noise_audioset_esc_hotwords",
    "cv_en_noise_audioset_traffic_hotwords",
    "cv_en_noise_dns_hotwords",
    "cv_en_noise_musan_music_hotwords",
    "cv_en_noise_musan_noise_hotwords",
    "cv_en_noise_musan_speech_hotwords",
    "cv_en_noise_wham_hotwords",
    "cv_en_rir_rirmega_hotwords",
    "cv_en_rir_slr26_hotwords",
    "cv_en_rir_slr28_real_hotwords",
    "cv_en_rir_slr28_sim_hotwords",
    "cv_zh_noise_audioset_esc_hotwords",
    "cv_zh_noise_audioset_traffic_hotwords",
    "cv_zh_noise_dns_hotwords",
    "cv_zh_noise_musan_music_hotwords",
    "cv_zh_noise_musan_noise_hotwords",
    "cv_zh_noise_musan_speech_hotwords",
    "cv_zh_noise_wham_hotwords",
    "cv_zh_rir_rirmega_hotwords",
    "cv_zh_rir_slr26_hotwords",
    "cv_zh_rir_slr28_real_hotwords",
    "cv_zh_rir_slr28_sim_hotwords",
    "gigaspeech2_id_hotwords",
    "kespeech_clean",
    "kespeech_hotwords",
    "librispeech_test_clean",
    "librispeech_test_clean_hotwords",
    "librispeech_test_other_hotwords",
    "magicdata_hotwords",
    "talcs_hotwords",
    "thchs30_hotwords",
    "ts_asr_hotwords",
    "wenetspeech_clean",
}
TRANSFORM_ID = re.compile(r"_(clean|cleaned|hotwords|punc|punctuated|denoised|filtered)$")


def test_new_dataset_ids_do_not_encode_transforms():
    catalog = load_catalog(Path(__file__).parents[1] / "catalog")
    offending = {
        spec.dataset_id for spec in catalog if TRANSFORM_ID.search(spec.dataset_id)
    } - LEGACY_TRANSFORM_IDS
    assert not offending, (
        f"{sorted(offending)}: dataset_id names the source only; register the processed "
        "result as a new version of the source ID (or a Layer + View), see "
        "docs/reference/data-organization.md"
    )


def test_resolve_split_returns_role_paths_in_order(tmp_path):
    path = tmp_path / "catalog.jsonl"
    path.write_text(json.dumps(_spec().to_dict()) + "\n", encoding="utf-8")
    catalog = load_catalog(path)
    roots = {"managed": tmp_path}
    assert resolve_split(catalog, "demo", "1.0", "train", "cuts", roots) == [
        tmp_path / "demo/1.0/manifests/lhotse/cuts.jsonl.gz"
    ]
    assert resolve_split(catalog, "demo", "1.0", "train", "recordings", roots) == []
    with pytest.raises(ContractError, match="unknown split"):
        resolve_split(catalog, "demo", "1.0", "dev", "cuts", roots)


def test_rejects_absolute_and_parent_paths():
    with pytest.raises(ContractError):
        ArtifactRef("x", "cuts", "root", "/absolute")
    with pytest.raises(ContractError):
        ArtifactRef("x", "cuts", "root", "../escape")


@pytest.mark.parametrize("expected_bytes", [True, 1.5, "1"])
def test_rejects_non_integer_expected_bytes(expected_bytes):
    with pytest.raises(ContractError, match="expected_bytes must be an integer"):
        ArtifactRef("x", "cuts", "root", "file", expected_bytes=expected_bytes)


def test_unknown_schema_field_and_missing_alias_fail(tmp_path):
    data = _spec().to_dict()
    data["surprise"] = True
    with pytest.raises(ContractError, match="unknown fields"):
        DatasetSpec.from_dict(data)
    path = tmp_path / "catalog.jsonl"
    path.write_text(json.dumps(_spec().to_dict()) + "\n", encoding="utf-8")
    with pytest.raises(ResolutionError, match="not configured"):
        resolve_artifact(load_catalog(path), "demo", "1.0", "cuts", {})


def test_json_schemas_are_packaged():
    schemas = files("audio_data_contract").joinpath("schemas")
    assert json.loads(schemas.joinpath("dataset-catalog-2.0.json").read_text())["title"] == "DatasetSpec"
    assert json.loads(schemas.joinpath("audio-record-1.0.json").read_text())["title"] == "AudioRecord"
    assert json.loads(schemas.joinpath("audio-example-1.0.json").read_text())["title"] == "AudioExample"
    assert json.loads(schemas.joinpath("dataset-view-1.0.json").read_text())["title"] == "DatasetViewSpec"
    assert json.loads(schemas.joinpath("dataset-state-1.0.json").read_text())["title"] == "DatasetState"
    for schema in schemas.iterdir():
        if schema.name.endswith(".json"):
            Draft202012Validator.check_schema(json.loads(schema.read_text()))


def test_catalog_directory_loads_all_jsonl_files(tmp_path):
    first = _spec().to_dict()
    second = _spec().to_dict()
    second["dataset_id"] = "second"
    second["aliases"] = []
    (tmp_path / "a.jsonl").write_text(json.dumps(first) + "\n", encoding="utf-8")
    (tmp_path / "b.jsonl").write_text(json.dumps(second) + "\n", encoding="utf-8")
    assert len(load_catalog(tmp_path)) == 2


def test_catalog_directory_loads_yaml_and_legacy_declarations(tmp_path):
    for index, suffix in enumerate((".yaml", ".yml", ".jsonl")):
        row = _spec().to_dict()
        row.update(dataset_id=f"demo{index}", aliases=[])
        write_declarations(tmp_path / (str(index) + suffix), [row])
    assert len(load_catalog(tmp_path)) == 3


@pytest.mark.parametrize("content", [
    "dataset_id: not-a-list\n",
    "- not-an-object\n",
    "- dataset_id: demo\n  dataset_id: duplicate\n",
    "- !!python/object:builtins.object {}\n",
])
def test_yaml_rejects_invalid_shapes_duplicate_keys_and_object_tags(tmp_path, content):
    path = tmp_path / "invalid.yaml"
    path.write_text(content)
    with pytest.raises(ContractError, match="invalid.yaml"):
        load_catalog(path)


def test_yaml_schema_error_reports_declaration_line(tmp_path):
    path = tmp_path / "invalid.yaml"
    row = _spec().to_dict()
    row["unexpected"] = True
    write_declarations(path, [row])
    path.write_text("# data declaration\n" + path.read_text())
    with pytest.raises(ContractError, match=r"invalid.yaml:2:.*unknown fields"):
        load_catalog(path)


def test_canonical_dataset_id_takes_precedence_over_an_alias(tmp_path):
    legacy = _spec().to_dict()
    legacy["dataset_id"] = "common_voice_en"
    legacy["version"] = "legacy"
    legacy["aliases"] = []
    current = _spec().to_dict()
    current["dataset_id"] = "common-voice-en"
    current["version"] = "26.0"
    current["aliases"] = ["common_voice_en"]
    path = tmp_path / "catalog.jsonl"
    path.write_text(
        json.dumps(legacy) + "\n" + json.dumps(current) + "\n",
        encoding="utf-8",
    )
    catalog = load_catalog(path)
    assert catalog.get("common_voice_en", "legacy").dataset_id == "common_voice_en"


def test_verify_artifact_file_checks_size_digest_and_record_count(tmp_path):
    path = tmp_path / "records.jsonl.gz"
    with gzip.open(path, "wt", encoding="utf-8") as stream:
        stream.write('{"id":"one"}\n')
        stream.write('{"id":"two"}\n')
    content = path.read_bytes()
    artifact = ArtifactRef(
        "records",
        "lhotse-supervisions",
        "root",
        "records.jsonl.gz",
        expected_bytes=len(content),
        sha256=hashlib.sha256(content).hexdigest(),
        metadata={"record_count": 2},
    )

    assert verify_artifact_file(artifact, path)["records"] == 2

    path.write_bytes(content[:-4])
    with pytest.raises(IntegrityError, match="byte size mismatch"):
        verify_artifact_file(artifact, path)


@pytest.mark.parametrize("records", [[], [{"reason": "invalid timestamp"}]])
def test_verify_json_array_artifact_counts_items(tmp_path, records):
    path = tmp_path / "excluded-annotations.json"
    path.write_text(json.dumps(records, indent=2) + "\n")
    artifact = ArtifactRef(
        "excluded_annotations", "quality-report", "root", path.name,
        metadata={"record_count": len(records)},
    )
    assert verify_artifact_file(artifact, path)["records"] == len(records)
    path.write_text(json.dumps([*records, {"reason": "extra"}]))
    with pytest.raises(IntegrityError, match="record count mismatch"):
        verify_artifact_file(artifact, path)


def test_verify_artifact_file_rejects_truncated_gzip_without_size_facts(tmp_path):
    path = tmp_path / "records.jsonl.gz"
    with gzip.open(path, "wt", encoding="utf-8") as stream:
        stream.write('{"id":"one"}\n')
    path.write_bytes(path.read_bytes()[:-4])
    artifact = ArtifactRef(
        "records",
        "lhotse-supervisions",
        "root",
        "records.jsonl.gz",
        metadata={"record_count": 1},
    )

    with pytest.raises(IntegrityError, match="cannot be read completely"):
        verify_artifact_file(artifact, path)


def test_verify_artifact_file_rejects_invalid_utf8(tmp_path):
    path = tmp_path / "records.jsonl"
    path.write_bytes(b"\xff\n")
    artifact = ArtifactRef(
        "records",
        "jsonl-metadata",
        "root",
        "records.jsonl",
        metadata={"record_count": 1},
    )

    with pytest.raises(IntegrityError, match="cannot be read completely"):
        verify_artifact_file(artifact, path)


def test_verify_artifact_directory_checks_tree_facts(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    (source / "a.txt").write_text("alpha", encoding="utf-8")
    nested = source / "nested"
    nested.mkdir()
    (nested / "b.txt").write_text("beta", encoding="utf-8")

    tree_digest = hashlib.sha256()
    for relative_path in ("a.txt", "nested/b.txt"):
        content = (source / relative_path).read_bytes()
        tree_digest.update(
            f"{relative_path}\0{len(content)}\0{hashlib.sha256(content).hexdigest()}\n".encode()
        )
    artifact = ArtifactRef(
        "source",
        "source-directory",
        "root",
        "source",
        metadata={
            "file_count": 2,
            "expected_bytes": 9,
            "tree_sha256": tree_digest.hexdigest(),
        },
    )

    result = verify_artifact_file(artifact, source)
    assert result == {
        "bytes": 9,
        "files": 2,
        "tree_sha256": tree_digest.hexdigest(),
    }

    (source / "a.txt").write_text("changed", encoding="utf-8")
    with pytest.raises(IntegrityError, match="byte size mismatch"):
        verify_artifact_file(artifact, source)


@pytest.mark.parametrize(
    ("integrity_fact", "value"),
    [("expected_bytes", 9), ("sha256", "0" * 64)],
)
def test_verify_artifact_directory_rejects_file_integrity_fields(
    tmp_path, integrity_fact, value
):
    source = tmp_path / "source"
    source.mkdir()
    (source / "a.txt").write_text("alpha", encoding="utf-8")
    artifact = ArtifactRef(
        "source",
        "source-directory",
        "root",
        "source",
        **{integrity_fact: value},
    )

    with pytest.raises(IntegrityError, match="directory artifact integrity facts"):
        verify_artifact_file(artifact, source)

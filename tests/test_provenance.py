"""Source declarations (catalog/README.md 来源声明): required fields, rejected claims, the read interface."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from audio_data_contract import load_catalog, provenance_of, reference_kind
from audio_data_contract.catalog import validate_catalog
from audio_data_contract.cli import main
from audio_data_contract.provenance import (
    load_undeclared,
    provenance_problems,
    reference_kind_problems,
)
from audio_data_contract.types import DatasetSpec

CATALOG = Path(__file__).parents[1] / "catalog"
# catalog/provenance-undeclared.txt only shrinks: new versions declare the fields instead of joining the list.
UNDECLARED_CAP = 1751

REAL_HUMAN = {
    "audio_construction": "real_recording",
    "text_source": "human",
    "speaker_source": "corpus_labels",
    "listening": {"status": "none"},
    "allowed_uses": ["train", "model_selection"],
}


def _row(version="v1", dataset_id="demo", splits=None, derived_from=None, **provenance):
    row = {
        "schema_version": "dataset-catalog/2.0",
        "dataset_id": dataset_id,
        "version": version,
        "languages": ["zh"],
        "tasks": ["asr"],
        "artifacts": [
            {"name": "records", "kind": "records", "root_alias": "data", "relative_path": f"{version}/records.jsonl"}
        ],
        "splits": splits or {"test": {"artifacts": {"records": ["records"]}}},
        "provenance": provenance,
    }
    if derived_from:
        row["derived_from"] = derived_from
    return row


def _problems(*rows, undeclared=()):
    return provenance_problems(validate_catalog(DatasetSpec.from_dict(r) for r in rows), undeclared)


def _declared(**changes):
    return {**REAL_HUMAN, **changes}


def test_real_catalog_declarations_pass_and_the_undeclared_list_only_shrinks():
    undeclared = load_undeclared(CATALOG)
    assert provenance_problems(load_catalog(CATALOG), undeclared) == []
    assert len(undeclared) <= UNDECLARED_CAP, (
        "catalog/provenance-undeclared.txt grew: declare the five provenance fields of new versions instead"
    )


def test_known_versions_are_declared():
    catalog = load_catalog(CATALOG)
    scene = provenance_of(catalog, "police_scene_bench", "v1-20261028")
    assert scene.declared and scene.allowed_uses == ("internal_diagnosis",)
    assert set(scene.audio_construction) == {"concatenated", "tts", "simulated_mix"}
    assert provenance_of(catalog, "emilia2", "ar-train-v1-20261128").text_source == ("machine",)


def test_missing_fields_are_rejected_unless_listed_as_undeclared():
    row = _row(**{k: v for k, v in REAL_HUMAN.items() if k != "listening"})
    assert any("missing listening" in p for p in _problems(row))
    assert _problems(_row(), undeclared={"demo@v1"}) == []


def test_undeclared_list_must_match_the_catalog():
    problems = _problems(_row(**REAL_HUMAN), undeclared={"demo@v1", "gone@v0"})
    assert any("demo@v1: declares" in p and "remove it from the list" in p for p in problems)
    assert any("gone@v0: listed" in p for p in problems)


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"audio_construction": "conversation"}, "audio_construction must be"),
        ({"text_source": ["human", "human"]}, "text_source must be"),
        ({"allowed_uses": []}, "allowed_uses must be"),
        ({"listening": "none"}, "listening must be a mapping"),
        ({"listening": {"status": "sampled", "records": ["review.json"]}}, "coverage must be the share"),
        ({"listening": {"status": "sampled", "coverage": 0.1}}, "records must list"),
        ({"listening": {"status": "full", "coverage": 0.5, "records": ["r.json"]}}, "coverage must be 1"),
        ({"listening": {"status": "none", "coverage": 0.2}}, "coverage must be omitted"),
        ({"allowed_uses": ["internal_diagnosis", "train"]}, "internal diagnosis only"),
    ],
)
def test_malformed_fields_are_rejected(changes, message):
    assert any(message in p for p in _problems(_row(**_declared(**changes))))


def test_machine_or_model_text_cannot_become_human():
    for parent_text in ("machine", "model_output", "unknown"):
        parent = _row("v1", **_declared(text_source=parent_text))
        child = _row("v2", derived_from="demo@v1", **_declared(text_source="human_final"))
        assert any("no version it was made from has human text" in p for p in _problems(parent, child))
    # a full listening pass (people transcribed every clip) can make machine text human
    parent = _row("v1", **_declared(text_source="machine"))
    listened = _declared(text_source="human", listening={"status": "full", "records": ["review/answers.json"]})
    assert _problems(parent, _row("v2", derived_from="demo@v1", **listened)) == []
    # an undeclared parent is unknown, not human
    assert any("human text" in p for p in _problems(_row("v1"), _row("v2", derived_from="demo@v1", **REAL_HUMAN),
                                                   undeclared={"demo@v1"}))


def test_tts_audio_text_is_a_script_not_a_transcript():
    row = _row(**_declared(audio_construction="tts", speaker_source="construction"))
    assert any("for TTS audio" in p for p in _problems(row))


def test_concatenated_or_tts_audio_cannot_become_a_real_conversation():
    sources = {
        "concatenated": _declared(audio_construction="concatenated", speaker_source="construction"),
        "tts": _declared(audio_construction="tts", text_source="tts_script", speaker_source="construction"),
        "real_recording": REAL_HUMAN,  # read sentences of a real corpus, joined into a "dialogue"
    }
    for name, declared in sources.items():
        pool = _row("pool", dataset_id=f"src_{name}", **declared)
        dialog = _row(
            "v1", dataset_id="dialog", sources=[f"src_{name}@pool:test"],
            **_declared(audio_construction="real_conversation"),
        )
        assert any("claims real_conversation" in p for p in _problems(pool, dialog)), name
    meeting = _row("v1", dataset_id="meeting", **_declared(audio_construction="real_conversation"))
    windows = _row("v1", dataset_id="windows", sources=["meeting@v1:test"],
                   **_declared(audio_construction="real_conversation"))
    assert _problems(meeting, windows) == []


@pytest.mark.parametrize(
    ("synthetic", "construction", "message"),
    [
        ("full", "real_conversation", "but provenance.synthetic is full"),
        ("none", ["real_recording", "tts"], "but provenance.synthetic is none"),
        ("partial", "real_recording", "synthetic is partial"),
    ],
)
def test_construction_must_agree_with_the_synthetic_marker(synthetic, construction, message):
    row = _row(synthetic=synthetic, **_declared(audio_construction=construction))
    assert any(message in p for p in _problems(row))


def test_partial_synthetic_is_judged_across_splits():
    def splits(*constructions):
        return {f"s{i}": {"artifacts": {"records": ["records"]}, "provenance": {"audio_construction": c}}
                for i, c in enumerate(constructions)}

    mixed = _declared(audio_construction=["real_recording", "simulated_mix"])
    assert _problems(_row(splits=splits(["real_recording", "simulated_mix"], "real_recording"),
                          synthetic="partial", **mixed)) == []
    real = _row(splits=splits("real_recording", "real_recording"), synthetic="partial", **mixed)
    assert any("all real at the version level or in every split" in p for p in _problems(real))
    # read without a split, an all-real version level would hide the noisy split
    hidden = _row(splits={**splits("simulated_mix"), "inherits": {"artifacts": {"records": ["records"]}}},
                  synthetic="partial", **REAL_HUMAN)
    assert any("all real at the version level or in every split" in p for p in _problems(hidden))


def test_fully_synthetic_audio_is_not_for_external_evaluation():
    marked = _row(synthetic="full", **_declared(
        audio_construction="simulated_mix", allowed_uses=["model_selection", "external_evaluation"]))
    built = _row("v2", **_declared(
        audio_construction=["concatenated", "tts"], text_source="tts_script", speaker_source="construction",
        allowed_uses=["external_evaluation"]))
    for row in (marked, built):
        assert any("cannot be used for external_evaluation" in p for p in _problems(row))
    real = _row("v3", synthetic="none", **_declared(allowed_uses=["external_evaluation"]))
    assert _problems(real) == []


def test_provenance_of_reads_splits_and_undeclared_versions():
    splits = {
        "general": {"artifacts": {"records": ["records"]}, "provenance": {"text_source": "machine"}},
        "command": {"artifacts": {"records": ["records"]}},
    }
    catalog = validate_catalog([
        DatasetSpec.from_dict(_row("v1", splits=splits, **REAL_HUMAN)),
        DatasetSpec.from_dict(_row("v0")),
    ])
    assert _problems(_row("v1", splits=splits, **REAL_HUMAN)) == []
    general = provenance_of(catalog, "demo", "v1", "general")
    assert general.text_source == ("machine",) and general.training_risks() == ["machine_text"]
    assert provenance_of(catalog, "demo", "v1", "command").training_risks() == []
    legacy = provenance_of(catalog, "demo", "v0")
    assert not legacy.declared and legacy.text_source == ("unknown",) and legacy.allowed_uses == ()
    assert legacy.training_risks() == [
        "undeclared", "unknown_audio", "unknown_text", "unknown_speaker", "not_for_training"]


def test_record_reference_kind_defaults_to_unknown_and_must_match_text_source():
    assert reference_kind({"labels": {}}) == "unknown"
    assert reference_kind({"labels": {"reference_kind": "human"}}) == "human"
    assert reference_kind({"labels": {"reference_kind": "machine_two_of_three"}}) == "machine"
    assert reference_kind({"labels": {"reference_kind": "machine_official_lexicon_aligned"}}) == "machine"
    catalog = validate_catalog([DatasetSpec.from_dict(_row(**REAL_HUMAN))])
    human = provenance_of(catalog, "demo", "v1", "test")
    records = [{"labels": {"reference_kind": "human"}}, {"labels": {}}, {"labels": {"reference_kind": "asr"}}]
    problems = reference_kind_problems("demo@v1:test", human, records)
    assert any("'asr', which is not a text_source value" in p for p in problems)
    assert any("unknown x2" in p for p in problems)
    assert reference_kind_problems("demo@v1:test", human, records[:1]) == []


def _write_catalog(tmp_path, *rows, undeclared=()):
    catalog = tmp_path / "catalog"
    catalog.mkdir()
    (catalog / "demo.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (catalog / "provenance-undeclared.txt").write_text("# header\n" + "".join(f"{k}\n" for k in undeclared))
    return catalog


@pytest.mark.parametrize(
    ("candidate", "added"),
    [
        (["demo@v1", "demo@v2", "demo@v3"], "demo@v3"),
        (["demo@v1", "demo@v3"], "demo@v3"),
        (["demo@v2"], None),
        (["demo@v2 # legacy", "# comment", "demo@v1"], None),
    ],
)
def test_provenance_exemptions_only_shrink(tmp_path, candidate, added):
    (tmp_path / "provenance-undeclared.txt").write_text("demo@v1\ndemo@v2\n")
    current = _write_catalog(tmp_path, undeclared=candidate)
    script = CATALOG.parent / "scripts" / "check_provenance_exemptions.py"
    result = subprocess.run(
        [sys.executable, script, tmp_path, current], capture_output=True, text=True, check=False
    )
    if added:
        assert result.returncode == 1
        assert result.stderr.splitlines()[1:] == [added]
    else:
        assert result.returncode == 0, result.stderr


def test_validate_catalog_command_rejects_and_reads_the_undeclared_list(tmp_path, capsys):
    catalog = _write_catalog(tmp_path, _row("v1"), _row("v2", **_declared(audio_construction="tts")),
                             undeclared=["demo@v1"])
    assert main(["validate-catalog", str(catalog)]) == 1
    result = json.loads(capsys.readouterr().out)
    assert result["ok"] is False and all(p.startswith("demo@v2") for p in result["problems"])


def test_check_registration_compares_record_reference_kinds(tmp_path, capsys):
    data = tmp_path / "data"
    (data / "v1").mkdir(parents=True)
    with (data / "v1" / "records.jsonl").open("w") as stream:
        stream.write(json.dumps({"id": "a", "labels": {"reference_kind": "human"}}) + "\n")
        stream.write(json.dumps({"id": "b", "labels": {}}) + "\n")
    catalog = _write_catalog(tmp_path, _row("v1", **REAL_HUMAN))
    roots = tmp_path / "roots.json"
    roots.write_text(json.dumps({"data": str(data)}))
    assert main(["check-registration", str(catalog), "demo", "v1", "--roots", str(roots)]) == 1
    problems = json.loads(capsys.readouterr().out)["problems"]
    assert problems == [
        ("demo@v1:test: records carry reference kinds unknown x1 (a missing labels.reference_kind counts as "
         "unknown) but text_source declares ['human']")
    ]

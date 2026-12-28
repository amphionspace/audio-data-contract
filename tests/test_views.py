import json
from pathlib import Path

import pytest

from audio_data_contract import load_catalog, load_view_catalog, resolve_view
from audio_data_contract.cli import main
from audio_data_contract.declarations import write_declarations
from audio_data_contract.errors import ContractError

ROOT = Path(__file__).parents[1]


def _write_catalog(path):
    source = {
        "schema_version": "dataset-catalog/2.0",
        "dataset_id": "demo",
        "version": "source-1",
        "languages": ["en"],
        "tasks": ["asr"],
        "artifacts": [],
        "splits": {},
    }
    result = {
        **source,
        "dataset_id": "demo_hotwords",
        "version": "hotwords-1",
        "derived_from": "demo",
    }
    write_declarations(path, [source, result])


def _view(result_id="demo_hotwords"):
    return {
        "schema_version": "dataset-view/1.0",
        "view_id": "demo/hotwords",
        "version": "v1",
        "source": {"dataset_id": "demo", "version": "source-1"},
        "transforms": [
            {
                "name": "hotwords",
                "version": "v1",
                "kind": "annotate",
                "writes": ["hotwords"],
            }
        ],
        "result": {"dataset_id": result_id, "version": "hotwords-1"},
        "materialization": "full",
        "lineage_status": "exact",
    }


@pytest.mark.parametrize("suffix", [".yaml", ".yml", ".jsonl"])
def test_view_catalog_resolves_materialized_dataset(tmp_path, suffix):
    catalog_path = tmp_path / ("catalog" + suffix)
    views_path = tmp_path / ("views" + suffix)
    _write_catalog(catalog_path)
    write_declarations(views_path, [_view()])

    datasets = load_catalog(catalog_path)
    views = load_view_catalog(views_path, datasets)
    result = resolve_view(views, datasets, "demo/hotwords", "v1")

    assert result.key == "demo_hotwords@hotwords-1"
    assert views.get("demo/hotwords").transforms[0].writes == ("hotwords",)


def test_view_catalog_rejects_missing_dataset_reference(tmp_path):
    catalog_path = tmp_path / "catalog.jsonl"
    views_path = tmp_path / "views.jsonl"
    _write_catalog(catalog_path)
    views_path.write_text(json.dumps(_view("missing")) + "\n", encoding="utf-8")

    with pytest.raises(ContractError, match="unknown dataset"):
        load_view_catalog(views_path, load_catalog(catalog_path))


def test_exact_view_rejects_cross_dataset_result_without_lineage(tmp_path):
    catalog_path = tmp_path / "catalog.jsonl"
    views_path = tmp_path / "views.jsonl"
    _write_catalog(catalog_path)
    records = [json.loads(line) for line in catalog_path.read_text().splitlines()]
    records[1].pop("derived_from")
    catalog_path.write_text(
        "".join(json.dumps(record) + "\n" for record in records), encoding="utf-8"
    )
    views_path.write_text(json.dumps(_view()) + "\n", encoding="utf-8")

    with pytest.raises(ContractError, match="result derives from None"):
        load_view_catalog(views_path, load_catalog(catalog_path))


def test_exact_view_allows_same_dataset_version_change_without_lineage(tmp_path):
    catalog_path = tmp_path / "catalog.jsonl"
    views_path = tmp_path / "views.jsonl"
    _write_catalog(catalog_path)
    records = [json.loads(line) for line in catalog_path.read_text().splitlines()]
    records[1]["dataset_id"] = "demo"
    records[1].pop("derived_from")
    catalog_path.write_text(
        "".join(json.dumps(record) + "\n" for record in records), encoding="utf-8"
    )
    view = _view("demo")
    views_path.write_text(json.dumps(view) + "\n", encoding="utf-8")

    assert len(load_view_catalog(views_path, load_catalog(catalog_path))) == 1


def test_view_rejects_undeclared_field_conflict(tmp_path):
    catalog_path = tmp_path / "catalog.jsonl"
    views_path = tmp_path / "views.jsonl"
    _write_catalog(catalog_path)
    view = _view()
    view["transforms"].append(
        {
            "name": "second-hotword-pass",
            "version": "v2",
            "kind": "annotate",
            "writes": ["hotwords"],
        }
    )
    views_path.write_text(json.dumps(view) + "\n", encoding="utf-8")

    with pytest.raises(ContractError, match="declare an override"):
        load_view_catalog(views_path, load_catalog(catalog_path))


def test_roots_example_declares_every_catalog_root_alias():
    """roots.example.json is the documented alias list; a gap breaks resolve on a new host."""
    catalog = load_catalog(ROOT / "catalog")
    used = {artifact.root_alias for spec in catalog for artifact in spec.artifacts}
    declared = set(json.loads((ROOT / "roots.example.json").read_text(encoding="utf-8")))

    missing = used - declared
    assert not missing, f"roots.example.json is missing: {sorted(missing)}"


def test_registered_local_views_are_valid_and_resolvable(capsys):
    datasets = load_catalog(ROOT / "catalog")
    views = load_view_catalog(ROOT / "views", datasets)

    assert len(views) == 140
    cicc_view = views.get("cicc_wealth/asr-hotwords", "train-v1-20261228")
    assert cicc_view.source.version == "source-20261227"
    assert cicc_view.lineage_status == "exact"
    cicc = resolve_view(views, datasets, cicc_view.view_id, cicc_view.version)
    assert cicc.key == "cicc_wealth@train-v1-20261228"
    assert set(cicc.splits) == {"train"}
    assert cicc.artifact("record_index").metadata["rows"] == 863547
    assert cicc.artifact("vocabulary").metadata["term_count"] == 23414
    assert cicc.artifact("business_terms").metadata["term_count"] == 427
    assert cicc.artifact("eval_overlap").metadata["record_count"] == 1
    for language in ("zh", "en"):
        view_id = f"common_voice_{language}/hotword-retrieval"
        version = "retrieval-v1-20261221"
        view = views.get(view_id, version)
        assert view.lineage_status == "exact"
        assert view.source.dataset_id == f"commonvoice_{language}_hotwords"
        assert view.source.version == "hotwords-v1-20260805"
        result = resolve_view(views, datasets, view_id, version)
        assert result.key == f"common_voice_{language}@{version}"
        assert set(result.splits) == {"train", "dev"}
        assert result.split("train").provenance["allowed_uses"] == ["train"]
        assert result.split("dev").provenance["allowed_uses"] == ["model_selection"]
        for split in result.splits.values():
            assert split.artifacts["records_lance"] == ("record_index",)
        assert result.artifact("record_index").metadata["rows"] == sum(
            split.statistics["record_count"] for split in result.splits.values()
        )
    assert all(view.materialization == "full" for view in views)
    americas = resolve_view(views, datasets, "common_voice_es/americas", "americas-v1-20261103")
    assert americas.key == "common_voice_es@americas-v1-20261103"
    hotwords = resolve_view(views, datasets, "aishell2/hotwords", "hotwords-v1-20261102")
    assert hotwords.key == "aishell2@hotwords-v1-20261102"
    assert views.get("aishell2/hotwords", "hotwords-v1-20261102").source.version == "train-punc-v1-20261102"
    allspk = resolve_view(views, datasets, "magicdata_ramc/allspk-asr", "allspk-asr-v1-20261103")
    assert allspk.key == "magicdata_ramc@allspk-asr-v1-20261103"
    assert views.get("magicdata_ramc/allspk-asr", "allspk-asr-v1-20261103").source.version == "punc-written-v1-20261029"
    pairs = resolve_view(views, datasets, "aishell4/allspk-ts", "allspk-ts-v1-20261104")
    assert pairs.key == "aishell4@allspk-ts-v1-20261104"
    assert views.get("aishell4/allspk-ts", "allspk-ts-v1-20261104").source.version == "allspk-asr-v1-20261103"
    labels = resolve_view(
        views, datasets, "ts_asr_benchmark/hotword-labels", "v4-hotword-labels-20261102"
    )
    assert labels.key == "ts_asr_benchmark@v4-hotword-labels-20261102"
    similar = resolve_view(
        views, datasets, "aishell4_meeting_sot/similar-voice", "similar-voice-v1-20261014"
    )
    assert similar.key == "aishell4_meeting_sot@similar-voice-v1-20261014"
    assert (
        resolve_view(views, datasets, "wenetspeech/clean", "v1-20260805").dataset_id
        == "wenetspeech_clean"
    )
    current = resolve_view(views, datasets, "wenetspeech/clean", "v3-20260828")
    assert current.key == "wenetspeech_clean@clean-v3-20260828"
    assert views.get("wenetspeech/clean", "v3-20260828").lineage_status == "exact"
    weak = resolve_view(views, datasets, "wenetspeech/clean", "weak-v1-20260904")
    assert weak.key == "wenetspeech@clean-weak-v1-20260904"
    assert views.get("wenetspeech/clean", "weak-v1-20260904").lineage_status == "exact"

    for dataset_id, flavor in (
        ("librimix", "960-current"), ("librimix", "960-legacy"),
        ("aishellmix", "pack3-current"), ("aishellmix", "original"),
    ):
        view_id = f"{dataset_id}/{flavor}/target-asr"
        version = f"{flavor}-audio-record-20260910"
        result = resolve_view(views, datasets, view_id, version)
        assert result.key == f"{dataset_id}@{version}"
        assert views.get(view_id, version).lineage_status == "exact"

    for dataset_id in ("cnceleb1", "cnceleb2", "3dspeaker", "hi_mia", "chime6"):
        view_id = f"{dataset_id}/speaker"
        version = "speaker-records-v1-20260912"
        result = resolve_view(views, datasets, view_id, version)
        assert result.key == f"{dataset_id}@{version}"
        assert result.provenance["preparation_status"] == "ready"
        assert views.get(view_id, version).lineage_status == "exact"

    assert main(["validate-views", str(ROOT / "views"), str(ROOT / "catalog")]) == 0
    assert json.loads(capsys.readouterr().out) == {"views": 140}

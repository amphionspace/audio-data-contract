import json
from pathlib import Path

from audio_data_contract import load_catalog

CATALOG = Path(__file__).parents[1] / "catalog"


def test_ko_compact_panel_keeps_equal_arms_and_mirror():
    version = "ko-v1-20261228"
    spec = load_catalog(CATALOG).get("ts_asr_crosslingual", version)
    ledger = json.loads((CATALOG / "backups/ab-datasets.json").read_text())
    assert ledger["datasets"][f"ts_asr_crosslingual@{version}"]["alias"] == "ts_asr_crosslingual"
    assert spec.artifact("audio-index").metadata["record_count"] == 200
    assert len(spec.splits) == 10
    for scene in ("solo", "k1", "k2", "abs1", "abs2"):
        same, cross = [spec.splits[f"cvmini-{scene}-{arm}"] for arm in ("same", "cross")]
        assert same.statistics == cross.statistics
        assert same.statistics["records"] == 10


def test_revised_splits_keep_parent_index_and_mirror():
    catalog = load_catalog(CATALOG)
    ledger = json.loads((CATALOG / "backups/ab-datasets.json").read_text())
    versions = {
        "zh-paired-v2-20261228": 1182,
        "zh-paired-audit-v2-20261228": 392,
        "en-paired-audit-v2-20261228": 578,
        "en-paired-base-v2-20261228": 390,
        "ar-paired-audit-v2-20261228": 234,
        "es-paired-base-v2-20261228": 708,
        "id-paired-audit-v2-20261228": 238,
        "ja-paired-base-v2-20261228": 476,
        "th-paired-audit-v2-20261228": 476,
        "meeting-xrec-v6-20261228": 3110,
    }
    for version, expected in versions.items():
        meeting = version.startswith("meeting-")
        dataset = "ts_asr_real" if meeting else "ts_asr_crosslingual"
        revised = catalog.get(dataset, version)
        assert ledger["datasets"][f"{dataset}@{version}"]["alias"] == dataset
        assert revised.provenance["allowed_uses"] == ["model_selection"]
        sources = revised.provenance["sources"]
        assert {source.split(":")[1] for source in sources} == set(revised.splits)
        total = 0
        for source in sources:
            parent_ref, name = source.split(":")
            parent = catalog.get(*parent_ref.split("@"))
            assert revised.artifact("audio-index").sha256 == parent.artifact("audio-index").sha256
            split = revised.splits[name]
            count = split.statistics["records"]
            assert count == revised.artifact(*split.artifacts["records"]).metadata["record_count"]
            if meeting:
                assert count == parent.splits[name].statistics["records"] - 1
            else:
                assert count <= parent.splits[name].statistics["records"]
                if name.endswith("-same"):
                    control = revised.splits[name.removesuffix("-same") + "-cross"]
                    assert split.statistics == control.statistics
            total += count
        assert total == expected

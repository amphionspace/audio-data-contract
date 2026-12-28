import json
import runpy
from pathlib import Path
from types import SimpleNamespace

import pytest

SCRIPTS = Path(__file__).parents[1] / "scripts/ts_benchmark"
panel = runpy.run_path(str(SCRIPTS / "compact_ko.py"))


def test_training_target_and_unverified_clip_block_release(tmp_path, monkeypatch):
    source = tmp_path / "datasets/ts_asr_crosslingual/source/pools"
    blocked = source / "ar-v1-20261127/ts-training-targets.json"
    checks = source / "ko-v1-20261203/cv-bilingual-identity.json"
    for path in (blocked, checks):
        path.parent.mkdir(parents=True)
    recipe = {
        "pools": {
            "cv_ko": {"sources": [{"manifest": {"alias": "aidc_data", "path": "ko"}}]}
        }
    }
    speakers = {"cv_bilingual:one": [], "cv_bilingual:two": []}
    pools = {name: {"speakers": speakers} for name in ("cv_ko", "cv_en")}
    clip = {"speaker": "one", "id": "test", "split": "dev"}
    isolate = panel["isolate"]
    monkeypatch.setitem(
        isolate.__globals__,
        "read_rows",
        lambda path: [clip] if path.name == "ko" else [],
    )
    for exclusions, cosine in [(["one"], 0.9), ([], 0.49)]:
        blocked.write_text(json.dumps(exclusions))
        checks.write_text(
            json.dumps(
                {"speakers": {"one": {"kept": True, "cosine": {"test": cosine}}}}
            )
        )
        with pytest.raises(ValueError, match="training speaker or unverified"):
            isolate(recipe, {"aidc_data": tmp_path}, pools)
    monkeypatch.setitem(isolate.__globals__, "read_rows", lambda path: [clip])
    with pytest.raises(ValueError, match="Korean train overlap"):
        isolate(recipe, {"aidc_data": tmp_path}, pools)


def test_balancing_discards_repeated_text_and_unmatched_attempts():
    splits = [
        {"name": f"solo-{arm}", "n": 10, "params": {"kind": "pos"}}
        for arm in ("same", "cross")
    ]

    def draw(recipe, split, pools, similarity):
        for index, text in enumerate(["skip", "first", "first", *map(str, range(10))]):
            target = SimpleNamespace(
                role="target", items=[(SimpleNamespace(text=text), 0)]
            )
            yield {
                "target_speaker": index % 2,
                "tracks": [target],
                "index": index,
                "attempt": int(not index and split["name"].endswith("cross")),
            }

    paired = panel["plan_pairs"]({}, splits, {}, draw)
    for arm in paired.values():
        assert [sample["index"] for sample in arm] == [1, *range(3, 11), 12]
        assert sum(sample["target_speaker"] for sample in arm) == 5
        assert not {0, 2} & {sample["index"] for sample in arm}


def test_release_rejects_mismatched_audio_and_enrollment_leakage():
    groups = {scene: {"identical_mixtures": 10, "speakers": 2} for scene in range(5)}
    results = [
        {
            "split": "cvmini-solo-same",
            "entries": [{"sha256": str(index)}],
            "metadata": {
                "target_utts": [{"id": index}] if index < 30 else [],
                "enrollment_utt": {"id": 100},
            },
        }
        for index in range(50)
    ]
    verify = panel["verify"]
    verify({"groups": groups}, results)
    groups[0]["identical_mixtures"] = 9
    with pytest.raises(ValueError, match="identical mixtures"):
        verify({"groups": groups}, results)
    groups[0]["identical_mixtures"] = 10
    results[-1]["metadata"]["enrollment_extra_utts"] = [{"id": 0}]
    with pytest.raises(ValueError, match="enrollment leakage"):
        verify({"groups": groups}, results)

from audio_data_contract import DatasetSpec
from audio_data_contract.build import build_gaps, build_problems

BUILD = {
    "repo": "https://example.invalid/adc.git",
    "commit": "a" * 40,
    "script": "scripts/ts_robust/build_ts_scene_pool.py",
    "command": "python scripts/ts_robust/build_ts_scene_pool.py --seed 7",
    "seed": 7,
    "determinism": "statistical",
}


def spec(sources=("aishell2:legacy-20260804",), **provenance):
    if sources:
        provenance["sources"] = list(sources)
    return DatasetSpec(
        dataset_id="demo_pool", version="v1", languages=("zh",), tasks=("ts_asr",),
        artifacts=(), splits={}, provenance=provenance,
    )


def test_derived_version_without_build_is_a_gap():
    assert build_gaps(spec()) and not build_problems(spec())
    assert not build_gaps(spec(sources=()))


def test_complete_build_passes_and_null_seed_is_allowed():
    assert build_problems(spec(build=BUILD)) == [] and not build_gaps(spec(build=BUILD))
    assert build_problems(spec(build={**BUILD, "seed": None})) == []
    assert build_problems(spec(build={**BUILD, "origin": "reconstructed", "evidence": ["abc123 登记"]})) == []


def test_malformed_build_is_reported():
    bad = {**BUILD, "commit": "abc", "determinism": "maybe", "params_file": {"path": "p"}, "origin": "guess",
           "evidence": "one string"}
    del bad["seed"]
    problems = "\n".join(build_problems(spec(build=bad)))
    for field in ("commit", "seed", "determinism", "params_file", "origin", "evidence"):
        assert f"provenance.build.{field}" in problems

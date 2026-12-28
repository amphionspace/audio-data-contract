import runpy
from pathlib import Path

import pytest

pytest.importorskip("soundfile")
pytest.importorskip("yaml")
pytest.importorskip("scipy")


@pytest.fixture
def builder(monkeypatch):
    folder = Path(__file__).resolve().parents[1] / "scripts/hotword_bench"
    monkeypatch.syspath_prepend(str(folder))
    return runpy.run_path(str(folder / "build_negative.py"))


def test_only_explicitly_empty_labels_with_exact_references(builder):
    check = builder["empty_label"]
    sup = {"id": "sample", "text": "hello"}
    label = {"source_id": "sample", "text": "hello", "hotwords": [], "extracted": []}
    assert check(sup, label)
    for field in ["hotwords", "extracted"]:
        assert not check(sup, {**label, field: ["hello"]})
        assert not check(
            sup, {key: value for key, value in label.items() if key != field}
        )
    for field in ["text", "source_id"]:
        with pytest.raises(ValueError, match="disagree"):
            check(sup, {**label, field: "other"})


def test_training_overlap_includes_original_and_clean_text(builder, tmp_path):
    import json

    row = {
        "id": "train",
        "recording_id": "recording",
        "speaker": "speaker",
        "text": "Clean.",
        "custom": {"source_text": "Raw!"},
    }
    path = tmp_path / "common_voice_test"
    path.write_text(json.dumps(row))
    assert builder["train_exclusions"](tmp_path, [path.name], {"raw", "clean"}) == (
        {"train", "recording"},
        {"speaker"},
        {"raw", "clean"},
    )


def test_frozen_vocabulary_filters_unprompted_terms_too(builder):
    pytest.importorskip("amphion_eval.native.hotword_bench")
    words = ["東京", "横浜", "大阪"]
    freeze = builder["freeze"]
    expected = builder["digest"](sorted(words))
    prompt, clean = freeze(words, "ja", 42, 1, expected)
    assert len(prompt) == 1 and prompt == freeze(words[::-1], "ja", 42, 1, expected)[0]
    assert clean("こんにちは") and not clean("！")
    assert not any(clean(f"{word}です") for word in words)
    with pytest.raises(ValueError, match="vocabulary"):
        freeze(words[:-1], "ja", 42, 1, expected)

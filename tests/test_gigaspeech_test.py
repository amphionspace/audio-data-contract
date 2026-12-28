import hashlib
import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "gigaspeech_test",
    Path(__file__).resolve().parents[1] / "scripts/eval_audit/gigaspeech_test.py",
)
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


def decision(action, original, **fields):
    return {
        "action": action,
        "text_sha256": hashlib.sha256(original.encode()).hexdigest(),
        **fields,
    }


def test_review_preserves_order_boundaries_unreviewed_rows_and_silence():
    rows = [
        {"id": "short", "duration": 0.099, "text": ""},
        {"id": "silent", "duration": 0.1, "text": ""},
        {"id": "drop", "duration": 1, "text": "extra"},
        {"id": "fix", "start": 4, "duration": 2, "text": "old", "channel": 0},
        {"id": "other", "duration": 1, "text": "unchanged"},
    ]
    plan = {
        "fix": decision("relabel", "old", text="new"),
        "silent": decision("keep", ""),
        "drop": decision("delete", "extra"),
    }
    assert list(builder.apply_review(rows, plan)) == [
        rows[1],
        {**rows[3], "text": "new"},
        rows[4],
    ]
    assert rows[3]["text"] == "old"


def test_review_rejects_stale_or_ambiguous_input():
    row = {"id": "cut", "duration": 1, "text": "original"}
    with pytest.raises(ValueError, match="Duplicate"):
        list(builder.apply_review([row, row], {}))
    with pytest.raises(ValueError, match="Reference mismatch"):
        list(builder.apply_review([row], {"cut": decision("delete", "wrong")}))
    with pytest.raises(ValueError, match="Unmatched"):
        list(builder.apply_review([row], {"other": decision("keep", "original")}))
    with pytest.raises(ValueError, match="Unsupported"):
        list(builder.apply_review([row], {"cut": decision("hold", "original")}))

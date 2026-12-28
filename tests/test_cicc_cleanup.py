import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "scripts/cicc_register.py"
SPEC = importlib.util.spec_from_file_location("cicc_register", SCRIPT)
cleanup = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(cleanup)


def test_factor_list_keeps_script_words():
    target, reason = cleanup.normalize_list(
        "分析价值/质量、成长/动量四项。",
        "分析了价值、质量、成长、动量四项。",
    )
    assert reason == "list"
    assert target == "分析价值、质量、成长、动量四项。"


@pytest.mark.parametrize(
    "text",
    ["17.79元/股", "估值P/E", "2026/12/28", "净值=金额/数量", "成长/动量与年费/户"],
)
def test_ambiguous_readings_stay_out_of_train(text):
    assert cleanup.normalize_list(text, text.replace("/", "、"))[0] is None


def test_no_speculative_join_or_inserted_word():
    assert cleanup.normalize_list("甲方／乙方", "甲方乙方")[0] is None
    assert cleanup.normalize_list("甲方／乙方", "甲方或乙方")[0] is None
    assert cleanup.normalize_list("甲方／乙方", "甲方、乙方")[0] == "甲方、乙方"

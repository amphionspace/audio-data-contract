import runpy
import sys
from pathlib import Path

import pytest

pytest.importorskip("soundfile")
pytest.importorskip("yaml")
REPO = Path(__file__).resolve().parents[1]
build = runpy.run_path(str(REPO / "scripts/hotword_bench/build.py"))
common = runpy.run_path(str(REPO / "scripts/hotword_bench/common.py"))
RECIPE = {"seed": 1, "list_size": 6, "confusables_per_word": 2}


def run_script(name):
    """Run a hotword_bench script that imports its sibling build.py by name.

    ts_benchmark and ts_real also have a build.py; whichever one an earlier test
    left in sys.modules would be imported instead.
    """
    previous = sys.modules.pop("build", None)
    try:
        return runpy.run_path(str(REPO / "scripts/hotword_bench" / name))
    finally:
        sys.modules.pop("build", None)
        if previous is not None:
            sys.modules["build"] = previous


def item(text, gold, split="cv_zh", language="zh", **extra):
    return {"split": split, "id": "u1", "text": text, "gold": gold, "language": language, **extra}


def test_longest_hotword_wins_and_english_needs_whole_words():
    assert common["occurrences"]("搜狐娱乐报道搜狐", ["搜狐", "搜狐娱乐"], "zh") == ["搜狐娱乐", "搜狐"]
    assert common["occurrences"]("i met joe keaton", ["joe", "kea"], "en") == ["joe"]


def test_k50_holds_gold_confusables_and_random_words_without_reference_words():
    pool = ["上海", "北京", "广州", "深圳", "杭州", "南京", "苏州", "刘燕"]
    lists, kinds = build["build_lists"](
        item("我叫刘燕住在上海", ["刘燕"]), pool, {"刘燕": ["柳岩", "刘艳", "刘雁"]}, RECIPE
    )
    k50, no_gold = lists["k50"], lists["k50_no_gold"]
    assert len(k50) == len(no_gold) == 6 and "刘燕" in k50 and "刘燕" not in no_gold
    assert {"柳岩", "刘艳"} <= set(k50) and "刘雁" not in k50  # at most two per word
    assert "上海" not in k50 + no_gold  # spoken in the reference
    assert kinds["柳岩"] == "confusable" and all(kinds[w] for w in no_gold)
    again, _ = build["build_lists"](
        item("我叫刘燕住在上海", ["刘燕"]), pool, {"刘燕": ["柳岩", "刘艳", "刘雁"]}, RECIPE
    )
    assert again == lists


def test_too_many_confusables_keep_one_per_gold_word_first():
    confusables = {"甲乙": ["甲一", "甲二"], "丙丁": ["丙一", "丙二"], "戊己": ["戊一", "戊二"]}
    recipe = {**RECIPE, "list_size": 6}
    lists, _ = build["build_lists"](item("甲乙丙丁戊己", ["甲乙", "丙丁", "戊己"]), [], confusables, recipe)
    assert {"甲一", "丙一", "戊一"} <= set(lists["k50"]) and len(lists["k50"]) == 6


def test_librispeech_keeps_official_lists_and_adds_a_no_gold_list():
    upstream = {"n100": ["fir"] + [f"w{i}" for i in range(100)], "n1000": ["fir"]}
    pool = [f"x{i}" for i in range(5000)]
    lists, _ = build["build_lists"](
        item("a nice fir tree", ["fir"], split="librispeech_test_clean", language="en", lists=upstream),
        pool, {}, RECIPE,
    )
    assert lists["n100"] == upstream["n100"] and lists["gold"] == ["fir"]
    assert len(lists["n100_no_gold"]) == 100 and "fir" not in lists["n100_no_gold"]


def test_pool_lists_rank_sound_alikes_and_keep_reference_words_out():
    pytest.importorskip("pypinyin")
    pool_mod = run_script("pool.py")
    recipe = {"seed": 1, "list_size": 4, "confusables_per_word": 2}
    record = {"id": "u1", "target": "我叫刘燕住在上海", "hotwords": ["刘燕"],
              "metadata": {"bias_lists": {"gold": ["刘燕"], "k50": [], "k50_no_gold": []}}}
    library = ["上海", "留言", "柳树", "北京", "广州", "深圳"]
    pool, own = pool_mod["tenant_pool"]([record], library, {"刘燕": ["柳岩", "刘艳"]}, 2)
    lists, kinds = pool_mod["tenant_lists"]((recipe, [record], pool, own, {"刘燕": ["柳岩", "刘艳"]}))["u1"]
    assert set(lists) == {"gold", "pool50", "pool50_no_gold"}
    assert len(lists["pool50"]) == len(lists["pool50_no_gold"]) == 4
    assert "刘燕" in lists["pool50"] and "刘燕" not in lists["pool50_no_gold"]
    assert {"柳岩", "刘艳", "留言"} <= set(lists["pool50_no_gold"])  # same pinyin as the gold word
    assert "上海" not in lists["pool50"] + lists["pool50_no_gold"]  # spoken in the reference
    assert kinds["柳岩"] == "confusable" and kinds["留言"] == "base"


def test_annotation_context_and_reviewer_wins():
    annotate = run_script("annotate.py")
    assert annotate["context"]("今天我们去郑州看刘燕", "刘燕", 3) == "…郑州看刘燕"
    assert annotate["context"]("I met Joe today", "joe", 20) == "I met Joe today"
    labels = [{"k": "a", "type": "person"}, {"k": "b", "type": "place"},
              {"k": "c", "type": None}, {"k": "d", "type": "work"}, {"k": "e", "type": None}]
    reviews = [{"k": "a", "type": "person"}, {"k": "b", "type": "organization"},
               {"k": "c", "type": "term"}, {"k": "d", "type": None}, {"k": "e", "type": None}]
    types, stats = annotate["final"](labels, reviews, lambda r: r["k"], "type")
    assert types == {"a": "person", "b": "organization", "c": "term", "d": "work"}
    assert stats == {"agreed": 1, "changed": 1, "reviewer_only": 1, "unreviewed": 1, "unlabeled": 1}
    with pytest.raises(ValueError):
        annotate["final"](labels, reviews[:2], lambda r: r["k"], "type")


def test_es_train_confusables_skip_spellings_and_words_in_the_text():
    script = run_script("build_es_train_confusables.py")
    variant_key, pick = script["variant_key"], script["pick"]
    assert variant_key("Cataluña") == variant_key("Catalunya")
    assert variant_key("Monte Verde") == variant_key("Monteverde")
    assert variant_key("Sara") == variant_key("Sarah")
    assert variant_key("España") == variant_key("espana")
    assert variant_key("Cuevas") != variant_key("Cueva")
    mined = {
        "Cataluña": [{"confusable": c} for c in ("Catalunya", "catalana", "Catalá", "Catalina")],
        "Cuevas": [{"confusable": c} for c in ("Cueva", "Nuevas", "Cubas")],
    }
    drops = {"spelling_variant": 0, "in_text": 0, "spelling_variant_examples": []}
    chosen = pick(["Cataluña", "Cuevas"], "En Cataluña viven los Cuevas y las nuevas.", mined, 2, "es", drops)
    assert chosen == ["catalana", "Catalá", "Cueva", "Cubas"]
    assert (drops["spelling_variant"], drops["in_text"]) == (1, 1)


def ml_rules():
    """build_ml.py patches the build_es module it imports; drop both afterwards so later tests import them afresh."""
    previous = {name: sys.modules.pop(name, None) for name in ("build", "build_es")}
    try:
        return runpy.run_path(str(REPO / "scripts/hotword_bench/build_ml.py"))
    finally:
        for name, module in previous.items():
            sys.modules.pop(name, None)
            if module is not None:
                sys.modules[name] = module


def same_word(script, language, a, b):
    script["configure"](language)
    pa, pb = (script["strip_accents"](common["normalize"](w)) for w in (a, b))
    return pa == pb or script["is_variant"](pa, pb)


def test_ml_variants_are_other_forms_of_the_gold_word():
    script = ml_rules()
    assert same_word(script, "ru", "Москва", "Москве") and same_word(script, "ru", "Ёлкин", "Елкин")
    assert not same_word(script, "ru", "Мария", "Марина")
    assert same_word(script, "ko", "서울", "서울에서") and same_word(script, "ko", "서울 대학교", "서울대학교")
    assert not same_word(script, "ko", "삼성전자", "삼성전기")
    assert same_word(script, "id", "Jakarta", "Jakartanya") and same_word(script, "id", "Soekarno", "Sukarno")
    assert not same_word(script, "id", "Surabaya", "Surabaja")
    assert same_word(script, "th", "กรุงเทพ", "กรุงเทพมหานคร")
    assert not same_word(script, "th", "สมชาย", "สมชัย")


def test_ml_reading_keys_merge_sounds_that_are_easy_to_mishear():
    script = ml_rules()
    key = script["reading_key"]
    script["configure"]("ru")
    assert key("Москва") == "маскфа" and key("Газпром") == "каспрам"
    script["configure"]("ko")
    assert key("김철수") == "kiMceoLsu"
    script["configure"]("id")
    assert key("Fatimah") == key("Patimah")
    script["configure"]("th")
    assert key("สมชาย") == key("สมชัย") and key("ทักษิณ") == key("ทักษิน")


def test_ml_japanese_homophones_stay_confusable_but_spellings_do_not():
    pytest.importorskip("fugashi")
    pytest.importorskip("unidic_lite")
    script = ml_rules()
    assert same_word(script, "ja", "東京", "とうきょう") and same_word(script, "ja", "取り扱い", "取扱い")
    assert same_word(script, "ja", "大阪", "大阪府")
    assert not same_word(script, "ja", "橋", "箸")
    assert script["reading_key"]("橋") == script["reading_key"]("箸")


def gsb_vd():
    pytest.importorskip("pypinyin")
    pytest.importorskip("rapidfuzz")
    previous = {name: sys.modules.pop(name, None) for name in ("build", "build_es", "pool")}
    try:
        return runpy.run_path(str(REPO / "scripts/hotword_bench/build_gsb_vd.py"))
    finally:
        for name, module in previous.items():
            sys.modules.pop(name, None)
            if module is not None:
                sys.modules[name] = module


def test_gsb_vd_windows_break_at_long_gaps_and_30_seconds():
    script = gsb_vd()
    spec = {"max_gap": 2.0, "max_seconds": 30.0}
    segments = [{"begin": b, "end": e} for b, e in [(0, 10), (11, 20), (21.5, 29), (29.5, 35), (40, 45), (45, 50)]]
    spans = [[(s["begin"], s["end"]) for s in w] for w in script["windows"]({"segments": segments}, spec)]
    assert spans == [[(0, 10), (11, 20), (21.5, 29)], [(29.5, 35)], [(40, 45), (45, 50)]]
    assert script["unique"](["AI", "A I", "ai", "YouTube", "You Tube"]) == ["AI", "YouTube"]


def test_gsb_vd_lists_retrieve_near_words_and_skip_spelled_letters():
    script = gsb_vd()
    words = ["CRISPR Cas Thirteen", "Cas Nine", "C nine", "CRISPR system", "H", "E R T", "You Tube",
             "latent viral genomes", "whole genomes", "Paris", "ledger", "cardiology", "tax law", "violin"]
    entries = [script["en_features"](w) for w in words]
    script["G"].update({"en": (entries, [e[1] for e in entries], {w: w for w in words}), "seed": 1, "list_size": 6})
    item = {"split": "gsb_vd_en", "id": "u1", "language": "en", "gold": ["Cas Nine", "YouTube"],
            "text": "CRISPR Cas Thirteen and Cas Nine systems target viral genomes on YouTube."}
    _, _, lists, kinds = script["item_lists"](item)
    assert len(lists["pool50"]) == len(lists["pool50_no_gold"]) == 6
    assert set(lists["gold"]) == {"Cas Nine", "YouTube"} <= set(lists["pool50"])
    assert {"C nine", "CRISPR system", "whole genomes"} <= {w for w, k in kinds.items() if k == "retrieved"}
    for word in ("CRISPR Cas Thirteen", "You Tube"):  # spoken in the reference / another spelling of a gold word
        assert word not in lists["pool50"] + lists["pool50_no_gold"]
    assert kinds.get("H") != "retrieved" and kinds.get("E R T") != "retrieved"

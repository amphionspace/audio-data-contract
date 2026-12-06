#!/usr/bin/env python3
"""Catalog entries <dataset>@<lang>-train-v1-20261203 of the ru/ja/ko/id/th plain-ASR training versions, as
../pt-train-20261129/scripts/register_pt.py: from finalize/<lang>/<source>.json (QC passed, real labels) and
eval-isolation/<lang>/<source>.json (run on the same supervisions file). Writes each version's state.json and, when the
isolation matched rows (or lid-probe/<lang>/<dataset>.exclude.txt exists, a reviewed list of non-<lang> speech), the
train_exclude_records list exclude-records.txt next to the supervisions. Entries go to CATALOG_DIR/<lang>_train_v1.yaml,
replacing the same (dataset_id, version) there or appended; a key registered in the registry or in another catalog file
stops the run (registered versions are immutable: a fix is a new version plus provenance.retired on the old one).
The licence is the parent's (derived_from) as registered, so the parent must be in CATALOG_DIR.

    PYTHONPATH=<adc worktree>/src python register_ml.py CATALOG_DIR LANG [SOURCE ...] [--dry-run DIR]
--dry-run DIR reads DIR/run, writes under DIR/data and only into a catalog dir inside DIR.
"""

import argparse
import ast
import datetime
import json
import os
import sys
from pathlib import Path

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finalize_ml import EMILIA, SOURCES, R, sha256
from ml_eval_isolation import OWN
from prepare_text_ml import LABEL_STYLE, SCRIPTS

D = Path("/workspace/data")
REGISTRY = Path("/workspace/data/registry/catalog")
NAME = {"ru": "俄语", "ja": "日语", "ko": "韩语", "id": "印尼语", "th": "泰语"}
FLEURS = {"ru": "ru_ru", "ja": "ja_jp", "ko": "ko_kr", "id": "id_id", "th": "th_th"}


def build_rate():
    """build_emilia_ml.RATE below 1 (ru / th take every usable row); read, not imported (it needs soundfile, scipy)."""
    tree = ast.parse((R / "scripts/build_emilia_ml.py").read_text(encoding="utf-8"))
    node = next(n for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "RATE")
    return {k: v for k, v in ast.literal_eval(node.value).items() if v < 1}


RATE = build_rate()  # yodas_ja is sampled at RATE["ja"] too (build_manifests_ml.py)
PILOT_QWEN = {"ru": "82.1%", "ja": "76.6%", "ko": "78.3%", "th": "63.3%"}  # Emilia2 label == Qwen3-ASR after normalisation
RUN_SCRIPTS = ["ml_eval_text.py", "clean.sh", "prepare_text_ml.py", "node_hotwords_ml.sh", "label_hotwords.py", "finalize_ml.py",
               "ml_lid_probe.py", "ml_eval_isolation.py", "register_ml.py"]
TEXT_RULE = {
    "ru": "清洗输入的原文（标点、大小写照原样），整理成书面形式但不改词：去掉零宽字符，标点前不留空格，首字母大写，句末没有 . ? ! … 时补句号",
    "id": "清洗输入的原文（标点、大小写照原样），整理成书面形式但不改词：去掉零宽字符，标点前不留空格，首字母大写，句末没有 . ? ! … 时补句号",
    "ko": "清洗输入的原文（标点照原样），整理成书面形式但不改词：去掉零宽字符，标点前不留空格，句末没有 . ? ! … 时补句号",
    "ja": "清洗输入的原文（标点照原样），整理成书面形式但不改词：去掉零宽字符，句末没有 。？！…（及半角 ? ! .）时补「。」（句末的逗号类先去掉）",
    "th": "清洗输入的原文，只去掉零宽字符、合并空格；元音 ำ 统一写成单个字符 U+0E33（原文常拆成 U+0E4D + U+0E32，中间可夹声调符号，prepare_text_ml.th_canon）；泰文句末不用标点，所以不补句号",
}
TEXT_RULE_EN = {
    "ru": "clean input text in written form (finalize_ml.written): zero-width chars removed, no space before , ; : . ? !, first "
          "letter upper case, final . when no final . ? ! …",
    "id": "same as ru", "ko": "clean input text in written form (finalize_ml.written): zero-width chars removed, no space before "
                              ", ; : . ? !, final . when no final . ? ! …",
    "ja": "clean input text in written form (finalize_ml.written): zero-width chars removed, final 。 when no final 。．.？?！!…‥ "
          "(trailing 、，,;；:： dropped first)",
    "th": "clean input text, zero-width chars removed and spaces collapsed; SARA AM written as U+0E33 (decomposed U+0E4D [tone] U+0E32 recomposed, prepare_text_ml.th_canon); no final mark (Thai has none)",
}


def head(lang, source, rep):
    ln, c = NAME[lang], rep["counts"]
    if source == "emilia2":
        sample = f"；按录音以同一比例 {RATE[lang]} 抽取（{ln}第一版约 5,000 h，打散抽，不取前 N 小时）" if lang in RATE else "，可用行全取"
        return (f"Emilia2 {ln}训练版本：emilia2@tts-unified-v0.1 中 language = '{lang}' 的行（tts-asr-rules/v1 读取），重采样为 16 kHz FLAC"
                f"（scripts/build_emilia_ml.py）{sample}。文本是 Emilia2 自带的机器转写，与 Qwen3-ASR-1.7B 的输出高度一致"
                f"（试跑 1,500 条规整后完全相同 {PILOT_QWEN[lang]}），实质是 Qwen3-ASR 的伪标签，宜单独定权重；双引擎里只有 whisper 是独立的校验。")
    if source == "emilia":
        return (f"Emilia（原版）{ln}训练版本：emilia@tts-unified-v0.1 中 language = '{lang}' 的行，重采样为 16 kHz FLAC"
                f"（scripts/build_emilia_ml.py），按源文件以同一比例 {RATE[lang]} 抽取。文本是 Emilia 自带的转写，两个引擎都是独立核对。")
    if source == "emilia_yodas":
        return (f"Emilia-YODAS {ln}训练版本：emilia_yodas@tts-unified-v0.1 中 language = '{lang}' 的行，重采样为 16 kHz FLAC"
                f"（scripts/build_emilia_ml.py），按视频以同一比例 {RATE[lang]} 抽取。文本出自 YouTube 字幕，两个引擎都是独立核对。")
    if source.startswith("common_voice_") and lang in ("id", "th"):
        return (f"Common Voice 17.0 {ln} train 训练版本（{SOURCES[lang][source]} 的 train.tsv，mp3 原件从 train 音频包里原样取出，"
                "不重新编码；scripts/build_hf_ml.py）。文本是 CV 的朗读提示句。")
    if source.startswith("fleurs_") and lang in ("id", "th"):
        return (f"FLEURS {FLEURS[lang]} train 训练版本（{SOURCES[lang][source]} 的 train.tsv，朗读维基句，wav 原件从 train 音频包里原样取出；"
                "scripts/build_hf_ml.py）。文本是原始转写。")
    if source.startswith("common_voice_"):
        return (f"Common Voice 24.0 {ln} train 训练版本（common_voice_{lang}@legacy，音频为 mp3 原件，不复制；scripts/build_manifests_ml.py）。"
                "文本是 CV 的朗读提示句。")
    if source.startswith("fleurs_"):
        return (f"FLEURS {FLEURS[lang]} train 训练版本（fleurs_{lang}@legacy，朗读维基句，音频不复制；scripts/build_manifests_ml.py）。"
                "文本是原始转写。")
    if source == "yodas_ja":
        return (f"YODAS 日语（YouTube 字幕）训练版本（yodas_ja@legacy，音频不复制），按视频以同一比例 {RATE['ja']} 抽取（scripts/build_manifests_ml.py）；"
                f"清洗拒掉 {sum(v for k, v in c.items() if k.startswith('dropped: clean reject')):,} 行，主要是字幕与语音对不上。")
    label = (f"原标注小写、没有标点{'、数字写成词' if source.startswith('gigaspeech2') else ''}，不是书面文本："
             "只留 Qwen3-ASR-1.7B 输出与标注按清洗规整后完全一致的行（per_engine_cer 0），文本用 Qwen 的书面输出（有标点和大小写），"
             + ("泰语另认一种一致：NFKC、小写、泰文数字转阿拉伯数字、去掉标点空格后两边相同（prepare_text_ml.th_same）。GigaSpeech 2 原标注把 ำ 拆成两个字符，清洗的规整不合并，含 ำ 的句子几乎都被判不一致；12-06 加这条后多保留约 89.5 万行。" if lang == "th" else "")
             + f"原标注存 custom.label_text（未保留 {c.get('dropped: qwen differs from label', 0):,} 行，以后需要时可按 Qwen CER 放宽补回）。")
    if source == "rulibrispeech_ru":
        return "RuLibriSpeech train 训练版本（俄语有声书朗读，rulibrispeech_ru@legacy，音频不复制；scripts/build_manifests_ml.py）。" + label
    if source == "gigaspeech2_id":
        return "GigaSpeech 2 印尼语 train 训练版本（gigaspeech2_id@local-20260805，音频不复制；scripts/build_manifests_ml.py）。" + label
    if source == "opendatalab_multilingual":
        return ("OpenDataLab 泰语训练版本（opendatalab_multilingual@computer-2-20261009 的 th，12-03 从 COS 恢复；音频不复制，"
                "清单指向源 WAV；scripts/build_odl_th.py）。没有说话人标签，custom 保留 pjwk 内容类别和 SNR。")
    if source == "gigaspeech2_th":
        return ("GigaSpeech 2 泰语 train 训练版本（gigaspeech2_th@hf-8dc0d0e502b7）：全部 193 个训练包的精修转写段（train_refined，"
                "9,899,171 段 / 10,392 h；只在 train_raw 里的段不用），转为 16 kHz FLAC（scripts/build_gs2_th.py）。12-03 先按约 5,000 h 封顶"
                "（按固定种子打散的前 94 包），12-04 用户决定用全量。" + label)
    raise KeyError(source)


LICENSE_FALLBACK = {"yodas_ja": ["cc-by-3.0"]}  # as yodas_ar / yodas_granary_es_pt were registered (YODAS card)


def licence(catalog, derived_from):
    """The parent's licence; else the one every other registered version of the dataset gives (CV hf-*: cc0-1.0, FLEURS:
    cc-by-4.0, GigaSpeech 2: apache-2.0); else LICENSE_FALLBACK; else "not stated", as emilia2@pt-train-v2 was registered."""
    dataset, ver = derived_from.split("@")
    parent = catalog.get(dataset, ver)
    found = parent.provenance.get("license")
    if not found:
        others = {json.dumps(s.provenance.get("license")) for s in catalog if s.dataset_id == dataset and s.provenance.get("license")
                  and s.provenance.get("preparation_status") != "building" and "train-v" not in s.version}
        found = json.loads(others.pop()) if len(others) == 1 else LICENSE_FALLBACK.get(dataset)
    found = found or [f"not stated ({derived_from} records no license)"]
    return found if isinstance(found, list) else [found]


def speaker_label(source):
    if source == "emilia2":
        return ("speaker 是 Emilia2 的说话人标签 emilia2:<录音>:<录音>_spkN，来自单个约 1 分钟片段内的说话人分离，同一人在每个片段里都是新标签，"
                "跨片段身份未知；TS 用法按声纹分组")
    if source == "emilia":
        return "speaker 是 Emilia 的源文件标签 emilia:<语种>_B<批>_S<源>，一个源文件（节目）一个标签，可能多人"
    if source == "emilia_yodas":
        return "speaker 是 emilia_yodas:<语种>_<视频>_SPEAKER_NN，视频内的说话人分离标签，跨视频身份未知"
    if source.startswith("common_voice_"):
        return "speaker 是 Common Voice client_id，真实说话人，跨句一致（CV 匿名录音每次会话会换 ID，同一人可能有多个 ID）"
    if source == "yodas_ja":
        return "没有说话人标签（speaker 为空）；recording_id 前 11 位是 YouTube 视频 ID，一个视频可能有多人"
    return "没有说话人标签（speaker 为空）"


def artifact(name, kind, path, root, **metadata):
    out = {"name": name, "kind": kind, "root_alias": "aidc_data", "relative_path": os.path.relpath(path, root),
           "expected_bytes": os.path.getsize(path), "sha256": sha256(path)}
    assert not out["relative_path"].startswith(".."), (path, root)
    if metadata:
        out["metadata"] = metadata
    return out


def exclude_list(lang, source, fin, iso, run, root):
    """train_exclude_records artifact from the isolation matches (+ a reviewed LID list), or None."""
    dataset, ver = fin["dataset"], fin["version"]
    prefix = f"{dataset}@{ver}:train:"
    with open(iso["matches"], encoding="utf-8") as stream:
        hits = [json.loads(line) for line in stream if line.strip()]
    ids = {h["id"] for h in hits}
    lid_path = run / f"lid-probe/{lang}/{dataset}.exclude.txt"
    lid = set()
    if lid_path.exists():
        lid = {i if i.startswith(prefix) else prefix + i for i in lid_path.read_text().split()}
    if not ids and not lid:
        return None, 0, 0
    vdir = Path(fin["files"]["supervisions"]["file"]).parent
    path = vdir / "exclude-records.txt"
    with open(path, "w", encoding="utf-8") as stream:
        stream.writelines(i + "\n" for i in sorted(ids | lid))
    top = "、".join(f"{k}（{v}）" for k, v in list(iso["by_eval"].items())[:3])
    kind, own = OWN[lang]
    text = (f"训练时的 exclude_records 名单（{len(ids | lid)} 条），版本里不删。评测隔离 {len(ids)} 条：文本与{NAME[lang]}测试参考句相同的训练记录，"
            f"规则同 open-audio-llm PR #175（NFKC、小写、去掉所有非文字字符含空格后整句相同；参考句按 PR #175 自身规则或"
            f"{f'至少 {own} 个词' if kind == 'words' else f'规整后至少 {own} 个字'}计入），测试侧为 {lang}-eval-v1-20261203 各评测源、CV 17.0 test、"
            f"多语种榜 v2 切片、{lang}-v1-20261203 各评测集的目标句，以及 amphion-eval 内置评测集（2026-11-28）；命中最多：{top or '无'}。")
    if lid:
        text += f"语种抽检 {len(lid)} 条：非{NAME[lang]}语音（run_dir lid-probe/{lang}/{dataset}.exclude.txt，人工核对过）。"
    text += f"ID 写法 {prefix}<supervision id>。见 run_dir scripts/ml_eval_isolation.py 与 eval-isolation/{lang}/{source}.json"
    return artifact("train_exclude_records", "record-id-list", path, root, record_count=len(ids | lid), description=text), len(ids), len(lid)


def entry(lang, source, fin, iso, catalog, run, root):
    dataset, ver = fin["dataset"], fin["version"]
    c = fin["counts"]
    license_ = licence(catalog, fin["derived_from"])
    sup = fin["files"]["supervisions"]["file"]
    rec = fin["files"]["recordings"]["file"]
    assert sha256(sup) == fin["files"]["supervisions"]["sha256"], f"{sup} changed after finalize"
    assert sha256(rec) == fin["files"]["recordings"]["sha256"], f"{rec} changed after finalize"
    excl, n_iso, _ = exclude_list(lang, source, fin, iso, run, root)
    dropped = {k.split(": ", 1)[1] if k.startswith("dropped: ") else k: v for k, v in c.items()
               if k.startswith(("dropped: ", "dropped after finals: "))}
    kind, own = OWN[lang]
    common = {"engines": ["Qwen3-ASR-1.7B", "whisper-large-v3"], "language": lang, "clean_pass_only": True,
              "filter_rules": "consensus-v9", "duration_seconds": [0.3, 30.0],
              "too_short_rows": "consensus-v9 passes reason too_short without an engine check; kept only when a valid engine "
                                "reads the label exactly (per_engine_cer 0); CV / FLEURS read prompts keep the others with "
                                "custom.short_unverified = true; label-style sources already need Qwen == label",
              "event_annotations": "bracketed event words (laughter, applause, music ...; finalize_ml.EVENT_WORDS) and music "
                                   "symbols removed from the text; rows left with only event words dropped"
                                   + ("; YouTube subtitle rows with any bracket or music symbol dropped" if source == "yodas_ja" else ""),
              "eval_exclusion": f"{lang} eval sentences (ml_eval_text.eval_sentences: NFKC + lower case + no P/S/Z characters; "
                                f"{'>= 6 characters' if lang in ('ja', 'th') else '>= 3 words'}) and eval speakers "
                                f"(ml-benchmarks-20261203/eval-speakers/{lang}.txt)",
              "eval_isolation": f"open-audio-llm PR #175 norm; a reference counts by PR #175's rule or {kind} >= {own}; "
                                "matches -> train_exclude_records",
              "text_filter": f"rows with letters outside {sorted(SCRIPTS[lang])} dropped (prepare_text_ml.other_script)",
              "text": TEXT_RULE_EN[lang] if source not in LABEL_STYLE else
                      "Qwen3-ASR-1.7B written output where it equals the label after the clean normalisation (per_engine_cer 0)"
                      + ("; th also when equal after NFKC, lower case, Thai digits as ASCII, no P/Z/C characters (prepare_text_ml.th_same)" if lang == "th" else "") + "; " + TEXT_RULE_EN[lang],
              "hotwords": "Qwen3.8-27B, amphiondata extract_hotword prompt, 12 rows per request, no review; kept when the word "
                          f"occurs in the final text ({'NFKC substring without spaces' if lang in ('ja', 'ko', 'th') else 'whole word, case-insensitive'}, "
                          "as AmphionEval scores it); custom.hotwords"}
    if source in EMILIA:
        common.update({"source_rules": "tts-asr-rules/v1 (audio_data_contract.tts_lance.apply_asr_rules)",
                       "audio": "resampled to 16 kHz FLAC PCM_16", **({"sampling_rate_of_usable_hours": RATE[lang]} if lang in RATE else {})})
    if source == "yodas_ja":
        common["sampling_rate_of_usable_hours"] = RATE["ja"]
    stats = {"records": fin["records"], "duration_hours": fin["hours"], "duration_basis": "sum of supervision durations of the kept rows",
             "source_records": fin["source_records"], "source_hours": fin["source_hours"], "dropped_records": dropped,
             "rows_with_hotwords": c.get("rows with hotwords", 0), "hotwords": c.get("hotwords", 0)}
    speaker = speaker_label(source)
    if fin["speakers"]:
        stats.update({"speakers": fin["speakers"], "speakers_with_6_rows_1_8s": fin["speakers_with_6_rows_1_8s"]})
        speaker += f"。共 {fin['speakers']:,} 个标签，其中 1–8 秒的句子 ≥6 句的 {fin['speakers_with_6_rows_1_8s']:,} 个"
    isolation = (f"评测隔离（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）命中 {n_iso} 条，列入 train_exclude_records"
                 if n_iso else "评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中")
    description = (f"{head(lang, source, fin)}Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。"
                   f"训练文本：{TEXT_RULE[lang]}（finalize_ml.written）。去掉与{NAME[lang]}评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；"
                   f"{'至少 6 个字' if lang in ('ja', 'th') else '至少 3 个词'}，scripts/ml_eval_text.py）、评测说话人（CV dev/test"
                   f"{'，以及 Zeroth-Korean 全部说话人' if lang == 'ko' else ''}）和含本语种文字、拉丁字母以外文字的行。"
                   f"清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的"
                   f"{'；朗读提示句里没有引擎认得的保留并标 custom.short_unverified = true（' + format(c.get('too_short rows kept unverified (read prompt)', 0), ',') + ' 句）' if source.startswith(('common_voice_', 'fleurs_')) else '（去掉 ' + format(c.get('dropped: too short, no engine reads the label', 0), ',') + ' 句）'}。"
                   f"去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉"
                   f"{'；不带括号直接写出的笑声（ㅋㅋ、Ха-ха、hahaha 等）整行去掉（' + format(c['dropped: laughter written out'], ',') + ' 句）' if c.get('dropped: laughter written out') else ''}"
                   f"{'；YouTube 字幕里带括号或 ♪ 的行（说话人名、[音楽]、（笑）等）整行去掉（' + format(c.get('dropped: subtitle bracket or music symbol (yodas_ja)', 0), ',') + ' 句）' if source == 'yodas_ja' else ''}。"
                   f"保留 {fin['records']:,} 句 / {fin['hours']} h（源 {fin['source_records']:,} 句 / {fin['source_hours']} h）。"
                   f"custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），"
                   f"{'按 NFKC 后去空格的子串' if lang in ('ja', 'ko', 'th') else '按整词'}在文本里出现才保留（{c.get('rows with hotwords', 0):,} 句有），"
                   f"custom.hotword_labeling 记标注时的文本与模型原始抽取。{isolation}。"
                   f"多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 "
                   f"finalize/{lang}/{source}.json。")
    state = Path(sup).parent / "state.json"
    with open(state, "w", encoding="utf-8") as stream:
        json.dump({"schema_version": "dataset-state/1.0", "dataset_id": dataset, "version": ver, "state": "prepared",
                   "updated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "error": None,
                   "metadata": {"stage": f"done: clean + training text + hotwords + QC + eval isolation; catalog entry {ver}",
                                "owner": "mingdong", "run_dir": str(R), "source": fin["derived_from"]}},
                  stream, ensure_ascii=False, indent=1)
    n_rec = fin["files"]["recordings"]["records"]  # None for the reused (unfiltered) Emilia manifest
    artifacts = [artifact("train_recordings", "lhotse-recordings", rec, root, **({"record_count": n_rec} if n_rec else {})),
                 artifact("train_supervisions", "lhotse-supervisions", sup, root, record_count=fin["records"],
                          pass_count=fin["records"], rows_with_hotwords=c.get("rows with hotwords", 0)),
                 {"name": "preparation_state", "kind": "dataset-state", "root_alias": "aidc_data",
                  "relative_path": os.path.relpath(state, root)}]
    split_artifacts = {"recordings": ["train_recordings"], "supervisions": ["train_supervisions"], "preparation_state": ["preparation_state"]}
    if excl:
        artifacts.append(excl)
        split_artifacts["exclude_records"] = ["train_exclude_records"]
    if source in EMILIA:
        scripts = RUN_SCRIPTS + ["build_emilia_ml.py", "queue_clean.py"]
    elif source == "gigaspeech2_th":
        scripts = RUN_SCRIPTS + ["build_gs2_th.py", "queue_clean.py"]
        common["audio"] = "train_refined segments of all 193 train archives (9,899,171 segments, 10,392 h), wav -> 16 kHz FLAC PCM_16"
    elif source == "opendatalab_multilingual":
        scripts = RUN_SCRIPTS + ["build_odl_th.py", "queue_clean.py"]
        common["audio"] = "source WAVs of opendatalab_multilingual th (16 kHz mono), not copied"
    elif lang in ("id", "th") and source.startswith(("common_voice_", "fleurs_")):
        scripts = RUN_SCRIPTS + ["build_hf_ml.py"]
    else:
        scripts = RUN_SCRIPTS + ["build_manifests_ml.py"]
    return {
        "schema_version": "dataset-catalog/2.0", "dataset_id": dataset, "version": ver, "languages": [lang], "tasks": ["asr"],
        "aliases": [], "derived_from": fin["derived_from"], "artifacts": artifacts,
        "splits": {"train": {"artifacts": split_artifacts, "statistics": stats}},
        "recipe_parameters": common,
        "provenance": {"summary": f"{NAME[lang]}普通识别训练 v1（清洗 + 热词）", "dataset_family": dataset,
                       "preparation_status": "prepared", "owner": "mingdong", "description": description, "speaker_label": speaker,
                       "source": fin["derived_from"], "license": license_, "run_dir": str(R),
                       "scripts": [f"{R}/scripts/{s}" for s in scripts]},
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("catalog_dir", type=Path)
    ap.add_argument("lang", choices=sorted(SOURCES))
    ap.add_argument("sources", nargs="*")
    ap.add_argument("--dry-run", type=Path)
    args = ap.parse_args()
    from audio_data_contract import load_catalog
    from audio_data_contract.catalog import validate_catalog
    from audio_data_contract.types import DatasetSpec

    run = args.dry_run / "run" if args.dry_run else R
    root = args.dry_run / "data" if args.dry_run else D
    if args.dry_run:
        assert args.catalog_dir.resolve().is_relative_to(args.dry_run.resolve()), "dry run writes only into a catalog dir inside DIR"
    sources = args.sources or [s for s in SOURCES[args.lang] if (run / f"finalize/{args.lang}/{s}.json").exists()]
    pending = [s for s in SOURCES[args.lang] if s not in sources]
    if pending:
        print(f"not in this registration (no finalize report or not named): {pending}", flush=True)
    catalog = load_catalog(args.catalog_dir)
    target = args.catalog_dir / f"{args.lang}_train_v1.yaml"
    registry = load_catalog(REGISTRY) if REGISTRY.exists() else None
    new = []
    for source in sources:
        fin = json.loads((run / f"finalize/{args.lang}/{source}.json").read_text())
        iso = json.loads((run / f"eval-isolation/{args.lang}/{source}.json").read_text())
        assert fin["qc_passed"], f"{source}: QC failed"
        assert fin["dry_run"] == bool(args.dry_run), f"{source}: finalize dry_run={fin['dry_run']}"
        assert args.dry_run or fin["labels"] != "stub", f"{source}: stub labels"
        assert iso["supervisions_sha256"] == fin["files"]["supervisions"]["sha256"] and iso["records"] == fin["records"], \
            f"{source}: eval isolation ran on another file; re-run ml_eval_isolation.py"
        key = f"{fin['dataset']}@{fin['version']}"
        if registry is not None:
            assert key not in {s.key for s in registry}, f"{key} is registered: make a new version and retire this one"
        new.append(entry(args.lang, source, fin, iso, catalog, run, root))
    validate_catalog([DatasetSpec.from_dict(e) for e in new])
    keys = {(e["dataset_id"], e["version"]) for e in new}
    others = [s.key for s in catalog if (s.dataset_id, s.version) in keys]
    head_line, entries = f"# {NAME[args.lang]}普通识别训练 v1（{args.lang}-train-v1-20261203），run_dir scripts/register_ml.py\n", []
    if target.exists():
        with open(target, encoding="utf-8") as stream:
            head_line = stream.readline()
            entries = yaml.safe_load(stream) or []
    mine = {(e["dataset_id"], e["version"]) for e in entries}
    clash = [k for k in others if tuple(k.split("@")) not in mine]
    assert not clash, f"already declared in another catalog file: {clash}"
    entries = [e for e in entries if (e["dataset_id"], e["version"]) not in keys] + new
    with open(f"{target}.tmp", "w", encoding="utf-8") as stream:
        stream.write(head_line)
        dumper = type("NoAlias", (yaml.SafeDumper,), {"ignore_aliases": lambda self, data: True})
        yaml.dump(entries, stream, Dumper=dumper, allow_unicode=True, sort_keys=False, width=120)
    os.replace(f"{target}.tmp", target)
    load_catalog(args.catalog_dir)
    print(f"{len(entries)} entries in {target}: {', '.join(sources)} @ {args.lang}-train-v1-20261203")


if __name__ == "__main__":
    main()

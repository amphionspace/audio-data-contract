#!/usr/bin/env python3
"""Build the final training-text version v5 (text-final-v5): rule 4 of docs/reference/training-text.md redone with
zhen-fix-en-v2, English the speaker said but the label wrote as Chinese goes back to English. Only wenetspeech_clean.

The edits are planned in the zhen-fix run dir (``wenet/scripts/plan_v2.py`` -> ``plan/patches_v2.jsonl``): Qwen3-ASR-1.7B
with Chinese forced writes the English, and the pair (label span, English) passes the read-speech control (an estimated
wrong-change rate of at most 10%). Rows zhen-fix-en-v1 already changed are in the finals; the rows v2 adds are mapped onto
the final-v4 text: the k-th occurrence of the label span in the planned original text is the k-th in the final text (the
row is skipped when the counts differ), then rules 5 and 7 (letters, spaces) run again on the new text. Rule 9 (numbers)
turns a Chinese numeral next to the new English into digits, right for model names (Model三 -> Model3, 一千五百cc ->
1500cc) and wrong for counts and idioms (两两PK, Peter一身粥, PK三局); every row where it changes the text is decided
in --rule9-review (written by the executor after reading each one), and an undecided row stops the build. A row whose
final-v4 text is not a fixed point of rules 5, 7 and 9 is skipped. The final-v4 text goes to ``custom.zhen_fix``; every
other field, the recordings and the audio stay.

Writes <root>/datasets/wenetspeech_clean/versions/<VERSION>/{text/train_supervisions_punc_0.jsonl.gz,
evidence/patches.jsonl, state.json} and the catalog entry to --out-yaml. The record index is built afterwards with
``audio-data-contract build-record-index --register``.

    python -I scripts/text_final/build_v5.py --catalog catalog --patches <run_dir>/plan/patches_v2.jsonl \
        --rule9-review <run_dir>/plan/v5_rule9_review.json --out-yaml catalog/text_final_v5.yaml [--placeholder]
"""

from __future__ import annotations

import argparse
import copy
import gzip
import hashlib
import importlib.util
import io
import json
import os
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from ruamel.yaml import YAML


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parents[1] / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


text_final = _load("text_final_build", "text_final/build.py")
build_v2 = _load("text_final_build_v2", "text_final/build_v2.py")
zh_numbers = _load("zh_numbers", "text_final/zh_numbers.py")
dump = _load("text_final_build_v4", "text_final/build_v4.py").dump
DATASET = "wenetspeech_clean"
START = "train-punc-v1-20261102-final-v4-20261127"
VERSION = "train-punc-v1-20261102-final-v5-20261201"
ARTIFACT = "train_supervisions_punc_0"
RULES = "zhen-fix-en-v2"
SPEC = "docs/reference/training-text.md（v5）"
RUN_DIR = "/workspace/workspace/mingdong/data/amphiondata/zhen-fix-20261117/wenet"
EVIDENCE_FIELDS = (
    "id", "label", "kind", "op", "ref_span", "english", "from", "to", "qwen", "qwen_zh", "whisper", "firered",
    "v1_action", "v1_reason", "read_hits", "read_english", "wenet_N", "wenet_Q", "f", "err", "action", "reason",
    "final_from", "final_to", "final_skip",
)


def norm(text: str) -> str:
    """Rules 5, 7 and 9 as the finals apply them: letters joined, spaces, Arabic numerals."""
    return zh_numbers.convert(build_v2.fix(text))[0]


def plan_final(p: dict, final: str, review: dict) -> tuple[str | None, str | None]:
    """(new final text, None) or (None, skip reason) for one v2 row."""
    src, dst, span = p["from"], p["to"], p["ref_span"]
    at = len(os.path.commonprefix([src, dst]))
    tail = len(src) - at - len(span)
    if src[at : at + len(span)] != span or tail < 0 or dst[len(dst) - tail :] != src[at + len(span) :]:
        return None, "edit_not_found"
    english = dst[at : len(dst) - tail]
    if src.count(span) != final.count(span):
        return None, "span_count_differs"
    if norm(final) != final:
        return None, "final_not_fixed_point"
    k, q = src[:at].count(span), -1
    for _ in range(k + 1):
        q = final.index(span, q + 1)
    new = build_v2.fix(final[:q] + english + final[q + len(span) :])
    numbered = zh_numbers.convert(new)[0]
    if numbered == new:
        return new, None
    decided = review.get(p["id"])
    if decided is None or (decided["without_rule9"], decided["rule9"]) != (new, numbered):
        raise SystemExit(f"rule 9 changes {p['id']} ({numbered}); decide it in --rule9-review")
    return decided[decided["use"]], None


def rewrite(src: Path, dst: Path, patches: dict, review: dict, n: Counter) -> dict:
    """Apply the planned rows to the final-v4 supervisions deterministically; fills final_from/to/skip in patches."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    with gzip.open(src, "rt", encoding="utf-8") as f, gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as gz:
        for line in f:
            n["records"] += 1
            at = line.find('"id": "')
            sid = line[at + 7 : line.index('"', at + 7)] if at >= 0 else json.loads(line)["id"]
            p = patches.get(sid)
            if p is not None:
                row = json.loads(line)
                old = row["text"]
                new, skip = plan_final(p, old, review)
                p["final_from"], p["final_to"], p["final_skip"] = old, new, skip
                if skip:
                    n[f"skip_{skip}"] += 1
                else:
                    row["text"] = new
                    row["custom"] = {
                        **(row.get("custom") or {}),
                        "zhen_fix": {"original_text": old, "rules": RULES, "op": p["op"], "english": p["english"]},
                    }
                    n["changed_records"] += 1
                    line = json.dumps(row, ensure_ascii=False) + "\n"
            gz.write(line.encode("utf-8"))
    missing = [k for k, p in patches.items() if "final_skip" not in p]
    if missing:
        raise SystemExit(f"{len(missing)} planned rows are not in {src}, e.g. {missing[:3]}")
    data = buf.getvalue()
    dst.write_bytes(data)
    return {"expected_bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", type=Path, required=True)
    ap.add_argument("--root", type=Path, default=Path("/workspace/data"))
    ap.add_argument("--patches", type=Path, required=True)
    ap.add_argument("--rule9-review", type=Path, help="per-row rule 9 decisions (required unless --placeholder)")
    ap.add_argument("--out-yaml", type=Path, required=True)
    ap.add_argument("--placeholder", action="store_true", help="reserve the version: state.json and catalog entry only")
    args = ap.parse_args()
    base = None
    for path in sorted(args.catalog.glob("text_final_v*.yaml")):
        for e in YAML(typ="safe").load(path.read_text()) or []:
            if (e.get("dataset_id"), str(e.get("version"))) == (DATASET, START):
                base = e
    if base is None:
        raise SystemExit(f"{DATASET}@{START} is not in the catalog")
    now = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    vdir = Path("datasets") / DATASET / "versions" / VERSION
    state = vdir / "state.json"
    (args.root / vdir).mkdir(parents=True, exist_ok=True)
    head = (
        f"# 训练文本终版 v5（text-final-v5）：规则 4 英文写回改用 {RULES}，只有 wenetspeech_clean，规范见 {SPEC}。\n"
        "# 生成脚本 scripts/text_final/build_v5.py。\n"
    )
    if args.placeholder:
        (args.root / state).write_text(json.dumps({
            "schema_version": "dataset-state/1.0", "dataset_id": DATASET, "version": VERSION, "state": "planned",
            "updated_at": now, "error": None,
            "metadata": {"stage": "building", "owner": "mingdong", "source": f"{DATASET}@{START}", "rules": RULES,
                         "spec": SPEC, "run_dir": RUN_DIR},
        }, ensure_ascii=False, indent=2) + "\n")
        entry = {
            "schema_version": "dataset-catalog/2.0", "dataset_id": DATASET, "version": VERSION,
            "languages": base.get("languages"), "tasks": base.get("tasks"), "aliases": [],
            "derived_from": f"{DATASET}@{START}",
            "artifacts": [{"name": "preparation_state", "kind": "dataset-state", "root_alias": "aidc_data",
                           "relative_path": str(state)}],
            "splits": {"train": {"artifacts": {"preparation_state": ["preparation_state"]},
                                 "provenance": {"preparation_status": "building"}}},
            "provenance": {
                "preparation_status": "building", "owner": "mingdong",
                "description": (
                    f"{DATASET}@train-punc-v1-20261102 的训练文本终版 v5：在 {DATASET}@{START} 上按 {RULES} "
                    "补改说话人说英文、标注写成汉字的句子（规则 4）。构建中。"
                ),
                "source": f"{DATASET}@{START}", "method": "text-final-v5", "rules": RULES, "run_dir": RUN_DIR,
            },
        }
        dump(args.out_yaml, [entry], head + "# 占位，构建中。\n")
        print(f"reserved {DATASET}@{VERSION}")
        return

    planned = [json.loads(line) for line in args.patches.read_text().splitlines()]
    patches = {r["id"]: r for r in planned if r["action"] == "apply" and r["v1_action"] != "apply"}
    e = copy.deepcopy(base)
    arts = {a["name"]: a for a in e["artifacts"]}
    sup = arts[ARTIFACT]
    n = Counter()
    review = json.loads(args.rule9_review.read_text())["rows"]
    res = rewrite(args.root / sup["relative_path"], args.root / vdir / "text" / f"{ARTIFACT}.jsonl.gz", patches, review, n)
    n["rule9_numbers"] = sum(v["use"] == "rule9" for k, v in review.items() if not patches[k]["final_skip"])
    n["rule9_kept_numerals"] = sum(v["use"] != "rule9" for k, v in review.items() if not patches[k]["final_skip"])
    print(dict(n), flush=True)
    sup["relative_path"] = str(vdir / "text" / f"{ARTIFACT}.jsonl.gz")
    sup["expected_bytes"], sup["sha256"] = res["expected_bytes"], res["sha256"]

    evidence = args.root / vdir / "evidence" / "patches.jsonl"
    evidence.parent.mkdir(parents=True, exist_ok=True)
    evidence.write_text("".join(
        json.dumps({k: r.get(k) for k in EVIDENCE_FIELDS}, ensure_ascii=False) + "\n" for r in planned
    ))
    data = evidence.read_bytes()
    v1 = sum(r["v1_action"] == "apply" for r in planned)
    reasons = Counter(r["reason"] for r in planned if r["action"] != "apply")
    skips = {k[len("skip_"):]: v for k, v in n.items() if k.startswith("skip_")}
    e["artifacts"] = [a for a in e["artifacts"] if a.get("kind") not in ("lance-record-index", "dataset-state")
                      and a["name"] != "zhen_fix_patches"]
    e["artifacts"].insert(0, {"name": "preparation_state", "kind": "dataset-state", "root_alias": "aidc_data",
                              "relative_path": str(state)})
    e["artifacts"].append({
        "name": "zhen_fix_patches", "kind": "jsonl-metadata", "root_alias": "aidc_data",
        "relative_path": str(vdir / "evidence" / "patches.jsonl"),
        "expected_bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
        "metadata": {
            "record_count": len(planned),
            "description": (
                "全部候选的逐条处理（zhen-fix-en-v1 和 v2）：标注原文、改后文本、替换或插入、标注片段和英文、Qwen3-ASR（自动语种、"
                "强制中文）、whisper-large-v3、FireRedASR2-AED 的转写、v1 的处理和原因、朗读语料对照（命中次数、写成英文次数）、"
                "WenetSpeech 全量里含该片段的条数 N 和 Qwen 写出该英文的条数 Q、估计改错率、v2 的处理和原因、终版 v4 原文和改后文本"
            ),
        },
    })
    for s in (e.get("splits") or {}).values():
        for role in ("records_lance", "preparation_state"):
            (s.get("artifacts") or {}).pop(role, None)
        (s.get("provenance") or {}).pop("preparation_status", None)
        if ARTIFACT in ((s.get("artifacts") or {}).get("supervisions") or []):
            s.setdefault("statistics", {})["zhen_fix_v2_changed_records"] = n["changed_records"]
    what = (
        f"重做规则 4（英文写回，{RULES}）：v1 已改 {v1:,} 条，本版再改 {n['changed_records']:,} 条"
        + (f"（片段里的数字已被 v4 改写、定位不到的 {sum(skips.values())} 条跳过）" if skips else "")
        + f"；新英文旁的汉字数字 {n['rule9_numbers'] + n['rule9_kept_numerals']} 处逐条判定，{n['rule9_numbers']} 处改阿拉伯数字"
        f"（Model3、1500cc），{n['rule9_kept_numerals']} 处保留汉字（两两PK、PK三局）"
    )
    (args.root / state).write_text(json.dumps({
        "schema_version": "dataset-state/1.0", "dataset_id": DATASET, "version": VERSION, "state": "prepared",
        "updated_at": now, "error": None,
        "metadata": {"stage": "built", "owner": "mingdong", "source": f"{DATASET}@{START}", "rules": RULES,
                     "changes": dict(n), "not_changed": dict(reasons), "spec": SPEC, "run_dir": RUN_DIR},
    }, ensure_ascii=False, indent=2) + "\n")
    e["version"] = VERSION
    e["derived_from"] = f"{DATASET}@{START}"
    e["recipe_parameters"] = {
        "spec": SPEC,
        "start": f"{DATASET}@{START}",
        "rounds": what,
        "unchanged": "其余文本、录音清单、音频和 dev/test 划分，引用起点版本的产物",
    }
    prov = {k: v for k, v in (e.get("provenance") or {}).items()
            if k not in text_final.DROP_PROVENANCE and k != "record_correction"}
    prov.update({
        "snapshot_date": now[:10],
        "description": (
            f"{DATASET}@train-punc-v1-20261102 的训练文本终版 v5：在 {DATASET}@{START} 上{what}，按 audio-data-contract "
            f"{SPEC}。v2 不再要求 whisper-large-v3 也听出英文，也不再一律保留通行译名：人工听审 30 条里 Qwen3-ASR-1.7B（强制中文）"
            "写出英文的 28 条人都听成英文（whisper 只对 17 条）；朗读语料（AISHELL-2、MagicData 等，朗读人照汉字念）里 Qwen3-ASR "
            "很少把中文念法写成英文（大卫 1/164、推特 0/54、谷歌 1/1,205）。按每一对（标注片段, 英文）估计改错率，不超过 10% 才改；"
            "哈喽、歪歪、扣扣这类本身照英文发音的词，朗读时也有 30%～80% 被写成英文，不改。原文本存进 custom.zhen_fix；"
            "其余字段、录音清单和音频照旧，引用起点版本的产物。"
        ),
        "source": f"{DATASET}@{START}",
        "method": "text-final-v5",
        "rules": RULES,
        "changed_records": v1 + n["changed_records"],
        "owner": "mingdong",
        "run_dir": RUN_DIR,
        "build_script": "scripts/text_final/build_v5.py",
    })
    e["provenance"] = prov
    dump(args.out_yaml, [e], head)


if __name__ == "__main__":
    main()

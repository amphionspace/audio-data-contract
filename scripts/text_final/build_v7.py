#!/usr/bin/env python3
"""Build the final training-text version v7 (text-final-v7): rule 10 of docs/reference/training-text.md, the rewrites
of the WenetSpeech content review queue (amphiondata ``triage``, content-triage-v2). Only wenetspeech_clean.

The edits are planned in the run dir (``final-v7/plan_inputs.py`` -> punctuation student -> ``make_patches.py`` ->
``patches.jsonl``): for every rewrite of ``wenetspeech_clean@clean-v3-triage-v1-20261214`` whose final-v6 text is still
the label plus rules 1, 5, 7 and 9, the rewritten label is punctuated again by the rule 1 student (punc-student-v1) and
passed through rules 5, 7 and 9. A row is applied only when its final-v6 text is the planned ``final_from`` and the
new text is a fixed point of rules 5, 7 and 9; anything else stops the build. The final-v6 text goes to
``custom.content_triage``; every other field, the recordings and the audio stay.

Writes <root>/datasets/wenetspeech_clean/versions/<VERSION>/{text/train_supervisions_punc_0.jsonl.gz,
evidence/patches.jsonl, state.json} and the catalog entry to --out-yaml. The record index is built afterwards with
``audio-data-contract build-record-index --register``.

    python -I scripts/text_final/build_v7.py --catalog catalog --patches <run_dir>/final-v7/patches.jsonl \
        --out-yaml catalog/text_final_v7.yaml --build-commit <commit> [--placeholder]
"""

from __future__ import annotations

import argparse
import copy
import gzip
import hashlib
import importlib.util
import io
import json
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
START = "train-punc-v1-20261102-final-v6-20261201"
VERSION = "train-punc-v1-20261102-final-v7-20261214"
TRIAGE = "wenetspeech_clean@clean-v3-triage-v1-20261214"
ARTIFACT = "train_supervisions_punc_0"
RULES = "content-triage-v2"
SPEC = "docs/reference/training-text.md（v7）"
RUN_DIR = "/workspace/workspace/mingdong/data/amphiondata/cleaning-audio-judge-20261212/final-v7"
# The rewritten text comes from the triage version (declared); final-v6 predates the declarations.
DECLARED = {
    "audio_construction": "real_recording",
    "text_source": "machine",
    "speaker_source": "none",
    "listening": {
        "status": "sampled",
        "coverage": 0.000002,
        "records": [
            "/workspace/workspace/mingdong/data/amphiondata/cleaning-audio-judge-20261212/human/compare-20261214.jsonl"
        ],
    },
    "allowed_uses": ["train"],
}
EVIDENCE_FIELDS = (
    "id", "class", "edits", "original_text", "candidate_text", "rewrite_text", "label", "student", "final_from",
    "final_to", "action", "reason",
)


def norm(text: str) -> str:
    """Rules 5, 7 and 9 as the finals apply them: letters joined, spaces, Arabic numerals."""
    return zh_numbers.convert(build_v2.fix(text))[0]


def rewrite(src: Path, dst: Path, patches: dict, n: Counter) -> dict:
    """Apply the planned rows to the final-v6 supervisions deterministically."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    seen = set()
    with gzip.open(src, "rt", encoding="utf-8") as f, gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as gz:
        for line in f:
            n["records"] += 1
            at = line.find('"id": "')
            sid = line[at + 7 : line.index('"', at + 7)] if at >= 0 else json.loads(line)["id"]
            p = patches.get(sid)
            if p is not None:
                row = json.loads(line)
                old, new = row["text"], p["final_to"]
                if old != p["final_from"]:
                    raise SystemExit(f"{sid}: final-v6 text is not the planned final_from")
                if norm(new) != new:
                    raise SystemExit(f"{sid}: planned text is not a fixed point of rules 5, 7 and 9")
                seen.add(sid)
                row["text"] = new
                row["custom"] = {
                    **(row.get("custom") or {}),
                    "content_triage": {"original_text": old, "rules": RULES, "class": p["class"]},
                }
                n["changed_records"] += 1
                line = json.dumps(row, ensure_ascii=False) + "\n"
            gz.write(line.encode("utf-8"))
    missing = set(patches) - seen
    if missing:
        raise SystemExit(f"{len(missing)} planned rows are not in {src}, e.g. {sorted(missing)[:3]}")
    data = buf.getvalue()
    dst.write_bytes(data)
    return {"expected_bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", type=Path, required=True)
    ap.add_argument("--root", type=Path, default=Path("/workspace/data"))
    ap.add_argument("--patches", type=Path, help="planned rows (required unless --placeholder)")
    ap.add_argument("--out-yaml", type=Path, required=True)
    ap.add_argument("--placeholder", action="store_true", help="reserve the version: state.json and catalog entry only")
    ap.add_argument("--build-commit", required=True, help="pushed audio-data-contract commit holding this script")
    args = ap.parse_args()
    build = {
        "repo": "https://github.com/amphionspace/audio-data-contract",
        "commit": args.build_commit,
        "script": "scripts/text_final/build_v7.py",
        "command": (
            "python -I scripts/text_final/build_v7.py --catalog catalog --patches "
            "<run_dir>/patches.jsonl --out-yaml catalog/text_final_v7.yaml --build-commit <commit>"
        ),
        "seed": None,
        "determinism": "exact",
        "note": (
            "给定 patches.jsonl 逐字节确定；patches 由运行目录 plan_inputs.py、标点学生（punc-student-v1，vLLM）和 "
            "make_patches.py 生成，学生推理不保证逐字节复现。"
        ),
    }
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
        f"# 训练文本终版 v7（text-final-v7）：规则 10 复核队列改写（{RULES}），只有 wenetspeech_clean，规范见 {SPEC}。\n"
        "# 生成脚本 scripts/text_final/build_v7.py。\n"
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
                    f"{DATASET}@train-punc-v1-20261102 的训练文本终版 v7：在 {DATASET}@{START} 上按 {RULES} "
                    f"写入复核队列的改写（规则 10，改写见 {TRIAGE}）。构建中。"
                ),
                "source": f"{DATASET}@{START}", "sources": [TRIAGE], "method": "text-final-v7", "rules": RULES,
                "run_dir": RUN_DIR, "build": build, **DECLARED,
            },
        }
        dump(args.out_yaml, [entry], head + "# 占位，构建中。\n")
        print(f"reserved {DATASET}@{VERSION}")
        return

    planned = [json.loads(line) for line in args.patches.read_text().splitlines()]
    patches = {r["id"]: r for r in planned if r["action"] == "apply"}
    e = copy.deepcopy(base)
    arts = {a["name"]: a for a in e["artifacts"]}
    sup = arts[ARTIFACT]
    n = Counter()
    res = rewrite(args.root / sup["relative_path"], args.root / vdir / "text" / f"{ARTIFACT}.jsonl.gz", patches, n)
    print(dict(n), flush=True)
    sup["relative_path"] = str(vdir / "text" / f"{ARTIFACT}.jsonl.gz")
    sup["expected_bytes"], sup["sha256"] = res["expected_bytes"], res["sha256"]

    evidence = args.root / vdir / "evidence" / "patches.jsonl"
    evidence.parent.mkdir(parents=True, exist_ok=True)
    evidence.write_text("".join(
        json.dumps({k: r.get(k) for k in EVIDENCE_FIELDS}, ensure_ascii=False) + "\n" for r in planned
    ))
    data = evidence.read_bytes()
    skipped = Counter(r["reason"] for r in planned if r["action"] != "apply")
    # the v6 eval-isolation list carries v6-prefixed record IDs; v7 gets its own after check_text.py
    e["artifacts"] = [a for a in e["artifacts"] if a.get("kind") not in ("lance-record-index", "dataset-state")
                      and a["name"] not in ("triage_patches", "train_exclude_records")]
    e["artifacts"].insert(0, {"name": "preparation_state", "kind": "dataset-state", "root_alias": "aidc_data",
                              "relative_path": str(state)})
    e["artifacts"].append({
        "name": "triage_patches", "kind": "jsonl-metadata", "root_alias": "aidc_data",
        "relative_path": str(vdir / "evidence" / "patches.jsonl"),
        "expected_bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
        "metadata": {
            "record_count": len(planned),
            "description": (
                f"{TRIAGE} 的改写在终版里的逐条处理：差异类别和明细、原标注、候选、实际改写文本（同音字保留原标注）、"
                "给标点学生的无标点文本和学生输出、终版 v6 原文和 v7 文本、处理（apply/skip）和跳过原因"
            ),
        },
    })
    for s in (e.get("splits") or {}).values():
        for role in ("records_lance", "preparation_state", "exclude_records"):
            (s.get("artifacts") or {}).pop(role, None)
        (s.get("provenance") or {}).pop("preparation_status", None)
        if ARTIFACT in ((s.get("artifacts") or {}).get("supervisions") or []):
            s.setdefault("statistics", {})["triage_v7_changed_records"] = n["changed_records"]
    what = (
        f"规则 10（复核队列改写，{RULES}）：{TRIAGE} 的改写有 {len(planned):,} 条在终版里，"
        f"改 {n['changed_records']:,} 条"
        + (f"（跳过 {sum(skipped.values()):,} 条：" + "、".join(f"{k} {v}" for k, v in skipped.most_common()) + "）"
           if skipped else "")
    )
    (args.root / state).write_text(json.dumps({
        "schema_version": "dataset-state/1.0", "dataset_id": DATASET, "version": VERSION, "state": "prepared",
        "updated_at": now, "error": None,
        "metadata": {"stage": "built", "owner": "mingdong", "source": f"{DATASET}@{START}", "rules": RULES,
                     "changes": dict(n), "not_changed": dict(skipped), "spec": SPEC, "run_dir": RUN_DIR},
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
            if k not in text_final.DROP_PROVENANCE and k not in ("record_correction", "eval_isolation")}
    prov.update({
        "snapshot_date": now[:10],
        "description": (
            f"{DATASET}@train-punc-v1-20261102 的训练文本终版 v7：在 {DATASET}@{START} 上{what}，按 audio-data-contract "
            f"{SPEC}。清洗时两个引擎一致、但和原标注不同的复核队列，按 amphiondata triage 规则只改开头结尾的字、虚词和语气词，"
            "且两个额外引擎（paraformer-zh、SenseVoiceSmall）都更接近候选；只差同音字的位置保留原标注的字。改写后的文本按规则 1 "
            "用标点学生模型重新加书面化标点（提示同当初加标点时的 Qwen3-ASR 转写），再做规则 5、7、9。"
            "终版 v6 文本已被规则 3、4 改过、或数字写法和 v6 不同的行跳过。原文本存进 custom.content_triage；"
            "其余字段、录音清单和音频照旧，引用起点版本的产物。"
        ),
        "source": f"{DATASET}@{START}",
        "sources": [TRIAGE],
        "method": "text-final-v7",
        "rules": RULES,
        "changed_records": n["changed_records"],
        "owner": "mingdong",
        "run_dir": RUN_DIR,
        "build_script": "scripts/text_final/build_v7.py",
        "build": build,
        **DECLARED,
    })
    e["provenance"] = prov
    dump(args.out_yaml, [e], head)


if __name__ == "__main__":
    main()

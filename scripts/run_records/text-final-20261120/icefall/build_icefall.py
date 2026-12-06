#!/usr/bin/env python3
"""Build the final training-text versions (text-final-v1) of the icefall view: one
``<dataset>@icefall-20260908-final-v1-20261120`` per icefall ASR dataset (version icefall-20260908, task asr), so icefall
switches every dataset by changing one version string.

icefall trains on its own unpunctuated text, so the final keeps that text and applies the fixes of
docs/reference/training-text.md that change words:

- wenetspeech: icefall's L_clean is the start of the wenetspeech_clean chain (wenetspeech_clean@clean-v3-20260828). In
  the two clean supervision files, segments the wenetspeech_clean final dropped are dropped (clean-v3-pass filter,
  ctxclean eval recordings and quarantine windows), and a segment whose final text differs from icefall's text once
  punctuation, spaces and case are ignored takes the final text (说字写法, 英文写回): without punctuation in
  clean_no_punc_supervisions, as is in the punctuated clean_supervisions.
- every dataset: rule zhen-fix-v1 (space-separated capitals joined, K T V -> KTV) on the train text.

Dev/test splits, recordings and text files the rules leave unchanged are referenced in place; a changed file is
written to ``<final version>/text/<artifact>.jsonl.gz``.

    python -I scripts/text_final/build_icefall.py --catalog catalog \
        --out-yaml catalog/text_final_v1_icefall.yaml --review-dir <run_dir>/icefall/review [--placeholder]
"""

from __future__ import annotations

import argparse
import copy
import gzip
import hashlib
import importlib.util
import json
import os
import re
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

from ruamel.yaml import YAML


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(
        name, Path(__file__).resolve().parents[1] / rel
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


zhen_fix = _load("zhen_fix_build", "zhen_fix/build.py")
text_final = _load("text_final_build", "text_final/build.py")
SUFFIX, SPEC, RUN_DIR = text_final.SUFFIX, text_final.SPEC, text_final.RUN_DIR

VIEW = "icefall-20260908"
FINAL = f"{VIEW}-{SUFFIX}"
TEXT_ROLES = (
    "supervisions",
    "punctuated_supervisions",
    "cuts",
    "punctuated_cuts",
    "clean_supervisions",
    "clean_no_punc_supervisions",
)
TEXT_KINDS = ("lhotse-supervisions", "lhotse-cuts")
PORT_ROLES = ("clean_supervisions", "clean_no_punc_supervisions")
# the wenetspeech_clean final, and the chain versions its dropped segments are told apart by
WS_FINAL = ("wenetspeech_clean", f"train-punc-v1-20261102-{SUFFIX}")
WS_PASS = ("wenetspeech_clean", "clean-v3-pass-20261027")
WS_PUNC = ("wenetspeech_clean", "train-punc-v1-20261102")
WS_EXCLUDE = (
    "datasets/context_correction_clean_zh/versions/v1-20261110/wenetspeech_clean/"
    "exclude-records-wenetspeech_clean@train-punc-v1-20261102.txt"
)
DROP_REASONS = {
    "clean_v3_pass_filter": "clean-v3-pass 过滤",
    "train_punc_v1": "train-punc-v1 未收录",
    "ctxclean_eval_recording": "ctxclean 去掉的评测录音",
    "ctxclean_quarantine": "ctxclean 隔离窗口",
    "other": "其他",
}
PUNCT = re.compile(r"[，。？！、：；“”‘’《》〈〉（）【】…—,.?!;:\"()\[\]]")
LATIN = r"[A-Za-z0-9']"
REVIEW = 40


def plain(text: str) -> str:
    """Text with punctuation, spaces and case ignored, to tell a word change from a punctuation difference."""
    return re.sub(r"\s+", "", PUNCT.sub("", text)).casefold()


def unpunctuated(text: str) -> str:
    """A final (punctuated) text in icefall's L_clean style: no punctuation, a space only between two Latin words."""
    out = re.sub(r"\s+", " ", PUNCT.sub(" ", text)).strip()
    return re.sub(rf" (?!{LATIN})|(?<!{LATIN}) ", "", out)


def path_of(a: dict, roots: dict) -> Path:
    return Path(roots[a.get("root_alias", "aidc_data")]) / a["relative_path"]


def read_catalog(path: Path, skip: Path | None = None) -> dict:
    out = {}
    for p in sorted(path.glob("*.yaml")):
        if skip and p.resolve() == skip.resolve():
            continue
        for e in YAML(typ="safe").load(p.read_text()) or []:
            if isinstance(e, dict) and "dataset_id" in e:
                out[(e["dataset_id"], str(e["version"]))] = e
    return out


def relocate(entry: dict, deployed: dict | None, roots: dict) -> None:
    """Point artifacts whose catalog path does not resolve here at the deployed catalog's relocated path."""
    moved = {a["name"]: a for a in (deployed or {}).get("artifacts", [])}
    for a in entry["artifacts"]:
        if "relative_path" not in a or path_of(a, roots).exists():
            continue
        m = moved.get(a["name"])
        if m and "relative_path" in m and path_of(m, roots).exists():
            a["root_alias"], a["relative_path"] = (
                m.get("root_alias", "aidc_data"),
                m["relative_path"],
            )
            for k in ("expected_bytes", "sha256"):
                a.pop(k, None)
                if k in m:
                    a[k] = m[k]


def train_text(entry: dict) -> list[tuple[str, str]]:
    """(role, artifact) for the text artifacts of the train splits."""
    arts = {a["name"]: a for a in entry["artifacts"]}
    out = []
    for split, s in (entry.get("splits") or {}).items():
        if not split.startswith("train"):
            continue
        for role, names in (s.get("artifacts") or {}).items():
            if role not in TEXT_ROLES:
                continue
            for n in names:
                if arts.get(n, {}).get("kind") in TEXT_KINDS and (role, n) not in out:
                    out.append((role, n))
    return out


def train_sup(entry: dict, roots: dict) -> Path:
    arts = {a["name"]: a for a in entry["artifacts"]}
    names = [
        n
        for g in entry["splits"]["train"]["artifacts"].values()
        for n in g
        if arts.get(n, {}).get("kind") == "lhotse-supervisions"
    ]
    assert len(names) == 1, (entry["dataset_id"], entry["version"], names)
    return path_of(arts[names[0]], roots)


class WenetPort:
    """What the wenetspeech_clean final changed relative to its start (icefall's L_clean), keyed by segment id."""

    def __init__(self, entries: dict, roots: dict, root: Path):
        self.final, self.final_recs = {}, set()
        with gzip.open(train_sup(entries[WS_FINAL], roots), "rt", encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                self.final[r["id"]] = r["text"]
                self.final_recs.add(r["recording_id"])
        self.passed = self._ids(train_sup(entries[WS_PASS], roots))
        self.punc = self._ids(train_sup(entries[WS_PUNC], roots))
        prefix = "wenetspeech_clean@train-punc-v1-20261102:train:"
        with (root / WS_EXCLUDE).open() as f:
            self.ctx_removed = {
                line.strip()[len(prefix) :] for line in f if line.startswith(prefix)
            }
        print(
            f"wenet port: final {len(self.final):,} pass {len(self.passed):,} "
            f"punc {len(self.punc):,} ctx_removed {len(self.ctx_removed):,}",
            flush=True,
        )

    @staticmethod
    def _ids(path: Path) -> set:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            return {json.loads(line)["id"] for line in f}

    def drop_reason(self, row: dict) -> str | None:
        sid = row["id"]
        if sid in self.final:
            return None
        if sid not in self.passed:
            return "clean_v3_pass_filter"
        if sid not in self.punc:
            return "train_punc_v1"
        if sid in self.ctx_removed:
            # ctxclean drops eval recordings whole; a quarantine window leaves the rest of its recording
            if row["recording_id"] in self.final_recs:
                return "ctxclean_quarantine"
            return "ctxclean_eval_recording"
        return "other"


def process(src: Path, dst: Path, kind: str, role: str, port: WenetPort | None) -> dict:
    """Rewrite one train text file. dst is kept only when a row changed or was dropped."""
    tmp = dst.with_name(dst.name + ".tmp")
    tmp.parent.mkdir(parents=True, exist_ok=True)
    n, review = Counter(), {"port": [], "zhen-fix-v1": []}
    with gzip.open(src, "rt", encoding="utf-8") as f, tmp.open("wb") as raw:
        gz = gzip.GzipFile(fileobj=raw, mode="wb", mtime=0)
        for line in f:
            row = json.loads(line)
            n["records"] += 1
            changed = False
            if port is not None and role in PORT_ROLES:
                reason = port.drop_reason(row)
                if reason:
                    n[f"dropped_{reason}"] += 1
                    continue
                new = port.final[row["id"]]
                if plain(new) != plain(row["text"]):
                    old = row["text"]
                    row["text"] = new if role == "clean_supervisions" else unpunctuated(new)
                    row["custom"] = {
                        **(row.get("custom") or {}),
                        "text_final": {"original_text": old, "from": "@".join(WS_FINAL)},
                    }
                    n["ported"] += 1
                    changed = True
                    if len(review["port"]) < REVIEW:
                        review["port"].append({"id": row["id"], "from": old, "to": row["text"]})
            for s in (row.get("supervisions") or []) if kind == "lhotse-cuts" else [row]:
                old = s.get("text")
                new = zhen_fix.fix(old)
                if new != old:
                    s["text"] = new
                    s["custom"] = {
                        **(s.get("custom") or {}),
                        "zhen_fix": {"original_text": old, "rules": zhen_fix.RULES},
                    }
                    n["r1_changed"] += 1
                    changed = True
                    if len(review["zhen-fix-v1"]) < REVIEW:
                        review["zhen-fix-v1"].append({"id": s.get("id"), "from": old, "to": new})
            if changed:
                n["changed_records"] += 1
                line = json.dumps(row, ensure_ascii=False) + "\n"
            gz.write(line.encode("utf-8"))
        gz.close()
    n["kept_records"] = n["records"] - sum(v for k, v in n.items() if k.startswith("dropped_"))
    out = {"counts": dict(n), "review": review}
    if n["kept_records"] == n["records"] and not n["changed_records"]:
        tmp.unlink()
        return out
    os.replace(tmp, dst)
    h = hashlib.sha256()
    with dst.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return {**out, "expected_bytes": dst.stat().st_size, "sha256": h.hexdigest()}


def state_file(root: Path, ds: str, state: str, stage: str, now: str, **meta) -> str:
    rel = Path("datasets") / ds / "versions" / FINAL / "state.json"
    (root / rel).parent.mkdir(parents=True, exist_ok=True)
    body = {
        "schema_version": "dataset-state/1.0",
        "dataset_id": ds,
        "version": FINAL,
        "state": state,
        "updated_at": now,
        "error": None,
        "metadata": {
            "stage": stage,
            "owner": "mingdong",
            "source": f"{ds}@{VIEW}",
            "spec": SPEC,
            "run_dir": RUN_DIR,
            **meta,
        },
    }
    (root / rel).write_text(json.dumps(body, ensure_ascii=False, indent=2) + "\n")
    return str(rel)


def dump(path: Path, entries: list, head: str) -> None:
    yaml = YAML()
    yaml.width = 4096
    with path.open("w") as w:
        w.write(head)
        yaml.dump(entries, w)


def reserve(args, entries: dict, targets: list, now: str) -> None:
    out = []
    for ds, _ in targets:
        base = entries[(ds, VIEW)]
        rel = state_file(args.root, ds, "planned", "building", now)
        out.append(
            {
                "schema_version": "dataset-catalog/2.0",
                "dataset_id": ds,
                "version": FINAL,
                "languages": base.get("languages"),
                "tasks": base.get("tasks"),
                "aliases": [],
                "derived_from": f"{ds}@{VIEW}",
                "artifacts": [
                    {
                        "name": "preparation_state",
                        "kind": "dataset-state",
                        "root_alias": "aidc_data",
                        "relative_path": rel,
                    }
                ],
                "splits": {
                    "train": {
                        "artifacts": {"preparation_state": ["preparation_state"]},
                        "provenance": {"preparation_status": "building"},
                    }
                },
                "provenance": {
                    "preparation_status": "building",
                    "owner": "mingdong",
                    "description": (
                        f"{ds}@{VIEW}（icefall 训练视图）的训练文本终版，按 audio-data-contract {SPEC} "
                        "应用改动字词的修正，保持 icefall 原来的无标点写法。构建中。"
                    ),
                    "source": f"{ds}@{VIEW}",
                    "method": "text-final-v1-icefall",
                    "run_dir": RUN_DIR,
                },
            }
        )
    dump(
        args.out_yaml,
        out,
        f"# 训练文本终版（text-final-v1）的 icefall 视图：icefall-20260908 的每个 ASR 数据集一个终版，规范见 {SPEC}。占位，构建中。\n",
    )
    print(f"reserved {len(out)} versions", flush=True)


def describe(ds: str, totals: Counter) -> str:
    parts = []
    if totals["ported"] or any(totals[f"dropped_{k}"] for k in DROP_REASONS):
        dropped = "、".join(
            f"{label} {totals[f'dropped_{k}']:,}"
            for k, label in DROP_REASONS.items()
            if totals[f"dropped_{k}"]
        )
        parts.append(
            f"两份 clean 文本迁入 {'@'.join(WS_FINAL)} 的字词改动（说字写法、英文写回）{totals['ported']:,} 条，"
            f"去掉终版删掉的分段（{dropped or '无'}）"
        )
    if totals["r1_changed"]:
        parts.append(f"拆开的大写字母连写（zhen-fix-v1）{totals['r1_changed']:,} 条")
    return "；".join(parts) if parts else "各条规则对本数据的训练文本都没有改动"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", type=Path, required=True)
    ap.add_argument("--root", type=Path, default=Path("/workspace/data"))
    ap.add_argument("--roots", type=Path, default=Path("/workspace/data/registry/roots.json"))
    ap.add_argument(
        "--registry-catalog",
        type=Path,
        default=Path("/workspace/data/registry/catalog"),
        help="deployed catalog; its relocated paths are used where a repo path does not resolve here",
    )
    ap.add_argument("--out-yaml", type=Path, required=True)
    ap.add_argument("--review-dir", type=Path, required=True)
    ap.add_argument("--placeholder", action="store_true", help="only reserve the versions (state.json, building)")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    roots = json.loads(args.roots.read_text())
    entries = read_catalog(args.catalog, skip=args.out_yaml)
    deployed = read_catalog(args.registry_catalog)
    view = sorted(
        k for k, e in entries.items() if k[1] == VIEW and "asr" in (e.get("tasks") or [])
    )
    # icefall reads the deployed catalog: a final for a dataset it does not see there would add a dataset on switching
    targets = [k for k in view if k in deployed]
    print(f"{len(targets)} icefall datasets; not deployed, skipped: {sorted(set(view) - set(targets))}", flush=True)
    now = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    if args.placeholder:
        reserve(args, entries, targets, now)
        return
    args.review_dir.mkdir(parents=True, exist_ok=True)

    finals, jobs, wenet = {}, {}, []
    with ProcessPoolExecutor(args.workers) as pool:  # forked before the large wenetspeech tables are loaded
        for ds, _ in targets:
            e = copy.deepcopy(entries[(ds, VIEW)])
            relocate(e, deployed.get((ds, VIEW)), roots)
            finals[ds] = e
            arts = {a["name"]: a for a in e["artifacts"]}
            for role, name in train_text(e):
                src = path_of(arts[name], roots)
                dst = args.root / "datasets" / ds / "versions" / FINAL / "text" / f"{name}.jsonl.gz"
                job = (src, dst, arts[name]["kind"], role)
                if ds == "wenetspeech" and role in PORT_ROLES:
                    wenet.append((ds, name, job))
                else:
                    jobs[(ds, name)] = pool.submit(process, *job, None)
        results = {}
        if wenet:
            port = WenetPort(entries, roots, args.root)
            for ds, name, job in wenet:
                results[(ds, name)] = process(*job, port)
                print(ds, name, results[(ds, name)]["counts"], flush=True)
            del port
        for key, fut in jobs.items():
            results[key] = fut.result()
            print(*key, results[key]["counts"], flush=True)

    out, summary = [], {}
    for ds, _ in targets:
        e = finals[ds]
        arts = {a["name"]: a for a in e["artifacts"]}
        totals, files, review = Counter(), {}, {}
        for (d, name), res in results.items():
            if d != ds:
                continue
            files[name] = res["counts"]
            totals.update({k: v for k, v in res["counts"].items() if k != "records" and k != "kept_records"})
            for rule, rows in res["review"].items():
                review.setdefault(rule, []).extend(rows)
            if "sha256" in res:
                a = arts[name]
                a["root_alias"] = "aidc_data"
                a["relative_path"] = f"datasets/{ds}/versions/{FINAL}/text/{name}.jsonl.gz"
                a["expected_bytes"], a["sha256"] = res["expected_bytes"], res["sha256"]
                a.setdefault("metadata", {})["record_count"] = res["counts"]["kept_records"]
        changed = sorted(n for n, c in files.items() if c.get("changed_records") or c["kept_records"] != c["records"])
        e["artifacts"] = [a for a in e["artifacts"] if a.get("kind") not in ("lance-record-index", "dataset-state")]
        for split, s in (e.get("splits") or {}).items():
            names = {n for g in (s.get("artifacts") or {}).values() for n in g}
            hit = {n: files[n] for n in names if n in files}
            if split.startswith("train") and any(n in changed for n in hit):
                s.setdefault("statistics", {})["final_text"] = {
                    n: {k: v for k, v in c.items() if v} for n, c in sorted(hit.items()) if n in changed
                }
        rel = state_file(
            args.root, ds, "prepared", "built", now, train_text_changed=changed, files=files
        )
        e["artifacts"].insert(
            0, {"name": "preparation_state", "kind": "dataset-state", "root_alias": "aidc_data", "relative_path": rel}
        )
        what = describe(ds, totals)
        e["version"] = FINAL
        e["derived_from"] = f"{ds}@{VIEW}"
        e["recipe_parameters"] = {
            "spec": SPEC,
            "start": f"{ds}@{VIEW}",
            "rounds": what,
            "text_style": "保持 icefall 原来的写法（无标点；wenetspeech 的 clean_supervisions 带标点）",
            "unchanged": "规则没有改动的文本文件、录音清单、音频和 dev/test 划分，引用原版本的产物",
        }
        prov = {k: v for k, v in (e.get("provenance") or {}).items() if k not in zhen_fix.DROP_PROVENANCE}
        prov.update(
            {
                "snapshot_date": now[:10],
                "description": (
                    f"{ds}@{VIEW}（icefall 训练视图）的训练文本终版，按 audio-data-contract {SPEC} 应用改动字词的修正，"
                    f"保持 icefall 原来的写法：{what}。其余字段、录音清单、音频和 dev/test 划分照旧，引用原版本的产物。"
                ),
                "source": f"{ds}@{VIEW}",
                "method": "text-final-v1-icefall",
                "owner": "mingdong",
                "run_dir": RUN_DIR,
                "build_script": "scripts/text_final/build_icefall.py",
            }
        )
        e["provenance"] = prov
        out.append(e)
        summary[f"{ds}@{FINAL}"] = {"train_text_changed": changed, "totals": dict(totals), "files": files}
        (args.review_dir / f"{ds}@{FINAL}.json").write_text(json.dumps(review, ensure_ascii=False, indent=1) + "\n")
    dump(
        args.out_yaml,
        out,
        f"# 训练文本终版（text-final-v1）的 icefall 视图：icefall-20260908 的每个 ASR 数据集一个终版，规范见 {SPEC}。\n"
        "# 生成脚本 scripts/text_final/build_icefall.py；保持 icefall 的写法，只补改动字词的修正。\n",
    )
    (args.review_dir / "build-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()

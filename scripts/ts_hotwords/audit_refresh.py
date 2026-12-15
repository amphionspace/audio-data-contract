#!/usr/bin/env python3
"""ts_asr_hotwords v2-20261210 / es-, pt-, ar-v2-20261210: the v1 sets on the audited TS benchmark samples.

The v1 sets copied records of ts_asr_benchmark and its companion datasets (v4-20261022 / en-v1-20261031 / es-v1-20261110
/ pt-v1-20261117 / ar-v1-20261127 and the matching noise, farfield, shortseg, handover, nearshort versions). The 12-10
audit (*-audit-20261210, scripts/ts_benchmark/build.py --exclude) redrew the samples built on defective sources and
re-mixed enroll-quiet; the hotword sets inherited the old samples. Here every v1 record is compared with the same
record of the audit version (mixture and enrollment audio by sha256, the record apart from version fields and the
audit's new target_segments / target_silence labels):
- same, or a split the audit did not rebuild: the record is kept as it was (only its refs name the new version);
- enroll (only the enrollment audio changed): audio refs and source_record point at the audit version; target,
  hotwords and bias lists are unchanged;
- redrawn: the audit record replaces it, under the same id, with hotwords, bias lists and hotword_case recomputed as
  build_eval_set.py does, the random words drawn from random.Random("ts-hotwords-audit:<lang>:<split>:<id>"). Its
  target_segments / target_silence labels are dropped, as the other records have none. It is kept whatever its
  hotword_case, so record ids and counts stay those of v1.
Transcripts of redrawn records without a label are labelled first with label_hotwords.py (same model and review
pass); those rows are stored with each version as hotword-labels-audit.jsonl. changes.jsonl lists every replaced
record. Audio is not copied: index rows point at the source files.

    python scripts/ts_hotwords/audit_refresh.py --roots /workspace/data/registry/roots.json \
        --labels eval-hotwords.jsonl eval-hotwords-real.jsonl <es/pt/ar v1 hotword-labels*.jsonl> \
        --new-labels labels-new.jsonl

The 12-11 audit of the ru / ja / ko / id / th sets (*-audit-20261211) uses the same refresh:
    ... --audit audit-20261211 --versions ru-v1-20261203:ru-v2-20261211 ja-v1-20261203:ja-v2-20261211 ...
A source split the audit did not rebuild is taken from *-enroll-fix-20261209 when that version has it (the v1 sets
of those languages predate the 12-09 enrollment fix of enroll-short1 / enroll-lead_silence / stress-office).
"""
from __future__ import annotations

import argparse
import copy
import gzip
import importlib.util
import json
import random
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = _load("ts_hotwords_build_eval_set", HERE / "build_eval_set.py")
quarantine = _load("meeting_quarantine", HERE.parent / "ts_real" / "meeting_quarantine.py")
REPO = quarantine.REPO
DATASET_ID = "ts_asr_hotwords"
AUDIT = "audit-20261210"
VERSIONS = (("v1-20261102", "v2-20261210"), ("es-v1-20261111", "es-v2-20261210"),
            ("pt-v1-20261117", "pt-v2-20261210"), ("ar-v1-20261127", "ar-v2-20261210"))
NEW_LABELS = "hotword-labels-audit.jsonl"


def read_jsonl(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def strip(record):
    record = copy.deepcopy(record)
    for slot in record["audio_slots"]:
        slot["ref"].pop("version")
    for key in ("target_segments", "target_silence"):
        record["labels"].pop(key, None)
    return record


class Sources:
    """Records, audio indexes and catalog splits of the source and audit versions, loaded on first use."""

    def __init__(self, roots):
        self.roots, self.records, self.index, self.splits = roots, {}, {}, {}

    def audit_of(self, dataset, version, split):
        """The version that replaces ``split`` of ``version``: the audit version, else the 12-09 enrollment fix."""
        stem = version.rsplit("-", 1)[0]
        if dataset not in self.splits:
            self.splits[dataset] = {s["version"]: set(s["splits"])
                                    for s in yaml.safe_load((REPO / "catalog" / f"{dataset}.yaml").read_text())}
        for candidate in (f"{stem}-{AUDIT}", f"{stem}-enroll-fix-20261209"):
            if split in self.splits[dataset].get(candidate, ()):
                return candidate
        return None

    def record(self, dataset, version, split, rid):
        key = (dataset, version, split)
        if key not in self.records:
            path = Path(self.roots[dataset]) / "versions" / version / "records" / f"{split}.jsonl.gz"
            self.records[key] = {r["id"]: r for r in read_jsonl(path)}
        return self.records[key][rid]

    def index_row(self, dataset, version, cut_id):
        if (dataset, version) not in self.index:
            path = Path(self.roots[dataset]) / "versions" / version / "audio-index.jsonl.gz"
            self.index[dataset, version] = {r["cut_id"]: r for r in read_jsonl(path)}
        return self.index[dataset, version][cut_id]


def change(sources, dataset, base, audit, old, new):
    sha = {}
    for version, record in ((base, old), (audit, new)):
        sha[version] = {s["name"]: sources.index_row(dataset, version, s["ref"]["cut_id"])["sha256"]
                        for s in record["audio_slots"]}
    mixture = sha[base]["mixture"] == sha[audit]["mixture"]
    enrollment = sha[base]["enrollment"] == sha[audit]["enrollment"]
    same = strip(old) == strip(new)
    return "same" if mixture and enrollment and same else "enroll" if mixture and same else "redrawn"


def point_slots(record, source_record, lang, dataset, audit, version, split, sources, index):
    """Refs of ``record`` (a hotwords record) to the audit version's audio of ``source_record``."""
    for slot, src in zip(record["audio_slots"], source_record["audio_slots"], strict=True):
        assert slot["name"] == src["name"], (slot["name"], src["name"])
        cut_id = f"{lang}:{dataset}:{src['ref']['cut_id']}"
        row = {**sources.index_row(dataset, audit, src["ref"]["cut_id"]), "cut_id": cut_id}
        slot["ref"] = {**slot["ref"], "cut_id": cut_id, "duration": src["ref"]["duration"], "version": version,
                       "split": split, "dataset_id": DATASET_ID}
        add_index(index, row)


def add_index(index, row):
    if index.setdefault(row["cut_id"], row) != row:
        raise ValueError(f"two audio files under one cut id: {row['cut_id']}")


def refresh(old_version, version, langs, sources, labels, language, new_labels, data_root):
    """Write ``version`` from ``old_version`` (languages ``langs``); returns its manifest."""
    old_dir, out = data_root / "versions" / old_version, data_root / "versions" / version
    old_index = {r["cut_id"]: r for r in read_jsonl(old_dir / "audio-index.jsonl.gz")}
    pools = {lang: sorted({w for t, ws in labels.items() for w in ws if language[t] == lang}) for lang in langs}
    index, changes, used_labels, manifest = {}, [], {}, {"source": old_version, "counts": {}, "changes": Counter()}
    for path in sorted((old_dir / "records").glob("*.jsonl.gz")):
        split = path.name.removesuffix(".jsonl.gz")
        rows = []
        for record in read_jsonl(path):
            lang = record["id"].split(":", 1)[0]
            source, split_name, prefixed = record["metadata"]["source_record"].split(":", 2)
            dataset, base = source.split("@")
            rid = prefixed.removeprefix(f"{lang}:")  # build_eval_set recorded the prefixed id
            audit = sources.audit_of(dataset, base, split_name)
            kind = "not_rebuilt"
            if audit:
                old = sources.record(dataset, base, split_name, rid)
                new = sources.record(dataset, audit, split_name, rid)
                kind = change(sources, dataset, base, audit, old, new)
            manifest["changes"][kind] += 1
            if kind in ("same", "not_rebuilt"):
                for slot in record["audio_slots"]:
                    slot["ref"]["version"] = version
                    add_index(index, old_index[slot["ref"]["cut_id"]])
            elif kind == "enroll":
                point_slots(record, new, lang, dataset, audit, version, split, sources, index)
                record["metadata"]["source_record"] = f"{dataset}@{audit}:{split_name}:{record['id']}"
            else:
                fresh = copy.deepcopy(new)
                for key in ("target_segments", "target_silence"):
                    fresh["labels"].pop(key, None)
                target = (fresh.get("target") or "").strip()
                others = builder.other_texts(fresh)
                for text in ([target] if target else []) + others:
                    if text in new_labels:
                        used_labels[text] = new_labels[text]
                gold, interferer, case = builder.hotword_case(target, others, labels)
                rng = random.Random(f"ts-hotwords-audit:{lang}:{split_name}:{rid}")
                builder.add_hotwords(fresh, lang, f"{dataset}@{audit}:{split_name}", target, others, gold,
                                     interferer, case, labels, pools[lang], rng)
                assert fresh["id"] == record["id"], (fresh["id"], record["id"])
                fresh["labels"]["source_split"] = record["labels"]["source_split"]
                point_slots(fresh, new, lang, dataset, audit, version, split, sources, index)
                changes.append({"id": record["id"], "split": split, "change": "redrawn",
                                "hotword_case": [record["labels"]["hotword_case"], case],
                                "source_record": fresh["metadata"]["source_record"]})
                record = fresh
            if kind == "enroll":
                changes.append({"id": record["id"], "split": split, "change": "enroll",
                                "source_record": record["metadata"]["source_record"]})
            rows.append(record)
        builder_path = out / "records" / path.name
        quarantine._synth().write_jsonl_gz(builder_path, rows)
        manifest["counts"][split] = {"records": len(rows), **Counter(r["labels"]["hotword_case"] for r in rows)}
    quarantine._synth().write_jsonl_gz(out / "audio-index.jsonl.gz", [index[c] for c in sorted(index)])
    with open(out / "changes.jsonl", "w", encoding="utf-8") as stream:
        stream.writelines(json.dumps(c, ensure_ascii=False) + "\n" for c in changes)
    with open(out / NEW_LABELS, "w", encoding="utf-8") as stream:
        stream.writelines(json.dumps(used_labels[t], ensure_ascii=False) + "\n" for t in sorted(used_labels))
    manifest["changes"] = dict(manifest["changes"])
    manifest["audio_index"] = {"rows": len(index)}
    return manifest


def declaration(old_spec, version, manifest, out):
    synth = quarantine._synth()
    rel = f"datasets/{DATASET_ID}/versions/{version}"

    def artifact(name, kind, path, count=None):
        entry = {"name": name, "kind": kind, "root_alias": "aidc_data", "relative_path": f"{rel}/{path}",
                 "sha256": synth.sha256_file(out / path)}
        if count is not None:
            entry["metadata"] = {"record_count": count}
        entry["expected_bytes"] = (out / path).stat().st_size
        return entry

    artifacts = [{"name": "preparation_state", "kind": "dataset-state", "root_alias": "aidc_data",
                  "relative_path": f"{rel}/state.json"},
                 artifact("audio-index", "audio-index", "audio-index.jsonl.gz", manifest["audio_index"]["rows"])]
    splits = {}
    for split, counts in manifest["counts"].items():
        artifacts.append(artifact(f"{split}-records", "audio-records", f"records/{split}.jsonl.gz", counts["records"]))
        decl = copy.deepcopy(old_spec["splits"][split])
        decl["statistics"] = {"records": counts["records"],
                              "hotword_case": {k: v for k, v in counts.items() if k != "records"}}
        splits[split] = decl
    artifacts.append(artifact("hotword-labels-audit", "metadata", NEW_LABELS))
    artifacts.append(artifact("changes", "metadata", "changes.jsonl"))
    ch = manifest["changes"]
    provenance = {k: v for k, v in old_spec["provenance"].items() if k not in ("superseded_by", "description", "audit")}
    provenance.update({
        "audit": f"{rel}/state.json",
        "source": f"{DATASET_ID}@{old_spec['version']}，源样本换成 *-{AUDIT} 质检版本",
        "description": (
            f"{DATASET_ID}@{old_spec['version']} 换上 {AUDIT[-4:-2]}-{AUDIT[-2:]} 质检修正后的 TS 样本：源版本里用到缺陷源数据的样本已在 "
            f"*-{AUDIT} 重抽（同 ID），enroll-quiet 的注册已重混。逐条与质检版本比对："
            f"重抽的 {ch.get('redrawn', 0)} 条换成质检版本的样本，热词、偏置词表和 hotword_case 按 build_eval_set.py 重算"
            "（随机词用按记录 ID 播种的随机数，新句子先用同一模型与复核补标热词，见 hotword-labels-audit.jsonl）；"
            f"只换了注册音的 {ch.get('enroll', 0)} 条只改音频指向，热词不变；其余 "
            f"{ch.get('same', 0) + ch.get('not_rebuilt', 0)} 条与 {old_spec['version']} 相同（只有版本字段不同）。"
            "记录 ID 与条数不变，逐条改动见 changes.jsonl。生成脚本 scripts/ts_hotwords/audit_refresh.py。"),
    })
    return {"schema_version": "dataset-catalog/2.0", "dataset_id": DATASET_ID, "version": version,
            "languages": old_spec["languages"], "tasks": old_spec["tasks"], "aliases": [], "artifacts": artifacts,
            "splits": splits, "provenance": provenance,
            "recipe_parameters": {**old_spec.get("recipe_parameters", {}),
                                  "refresh": "scripts/ts_hotwords/audit_refresh.py"}}


def main():
    global AUDIT
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--roots", type=Path, required=True)
    parser.add_argument("--labels", nargs="+", required=True, help="label files of the v1 builds")
    parser.add_argument("--new-labels", type=Path, required=True, help="label_hotwords.py output for new texts")
    parser.add_argument("--audit", default=AUDIT, help="suffix of the audit versions (default %(default)s)")
    parser.add_argument("--versions", nargs="+", metavar="OLD:NEW",
                        default=[f"{old}:{new}" for old, new in VERSIONS])
    parser.add_argument("--no-register", action="store_true")
    args = parser.parse_args()
    AUDIT = args.audit
    roots = json.loads(args.roots.read_text())
    data_root = Path(roots["aidc_data"]) / "datasets" / DATASET_ID
    labels, language = {}, {}
    for path in [*args.labels, args.new_labels]:
        for row in read_jsonl(path):
            labels.setdefault(row["text"], row["hotwords"])
            language.setdefault(row["text"], row.get("language") or (
                "zh" if any("一" <= c <= "鿿" for c in row["text"]) else "en"))
    new_labels = {r["text"]: r for r in read_jsonl(args.new_labels)}
    specs = {s["version"]: s for s in yaml.safe_load((REPO / "catalog" / f"{DATASET_ID}.yaml").read_text())}
    sources = Sources(roots)
    declarations, report = [], {}
    for old_version, version in (v.split(":") for v in args.versions):
        out = data_root / "versions" / version
        if out.exists():
            raise FileExistsError(f"refusing to replace {out}")
        langs = specs[old_version]["languages"]
        manifest = refresh(old_version, version, langs, sources, labels, language,
                           {t: r for t, r in new_labels.items() if language[t] in langs}, data_root)
        declarations.append((old_version, declaration(specs[old_version], version, manifest, out)))
        (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n")
        state = {"schema_version": "dataset-state/1.0", "dataset_id": DATASET_ID, "version": version,
                 "state": "prepared", "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 "error": None,
                 "metadata": {"owner": "mingdong", "source": f"{DATASET_ID}@{old_version} + *-{AUDIT}",
                              "method": "scripts/ts_hotwords/audit_refresh.py", **manifest}}
        (out / "state.json").write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n")
        report[version] = {"changes": manifest["changes"], "counts": manifest["counts"]}
        print(version, json.dumps(report[version], ensure_ascii=False), flush=True)
    if args.no_register:
        return
    quarantine.DATASET_ID = DATASET_ID
    for old_version, decl in declarations:
        quarantine.register(old_version, decl["version"], decl)
        print("registered", decl["version"], flush=True)


if __name__ == "__main__":
    main()

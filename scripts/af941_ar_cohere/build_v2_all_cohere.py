#!/usr/bin/env python3
"""Build V2 Dialect-Preserving (tau=-0.3) Cohere Transcribe 2.0 Arabic versions for:
  1) All 6 rest sources (common_voice_ar, fleurs_ar, mgb2, yodas_ar, masc, opendatalab_multilingual)
     -> <dataset>@ar-teacher-cohere-20261230v2 (with formal include-hotwords-train.txt & state.json)
  2) Full Emilia2 Arabic (merging all 4 completed Cohere label waves: step3 + ts + next3000h + tail)
     -> emilia2@ar-teacher-cohere-full-20261230v2 (with formal state.json)

Strict QC: non-empty, hit_eos, lp_p10 >= -0.3, ctc_cover <= 4.0, ar-v1, ar-4/ar-5,
dual eval isolation, and common_voice_ar@ar-holdout-v1-20261228 exclusion.
"""
from __future__ import annotations

import argparse
import collections
import datetime
import gzip
import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

DEFAULT_DATA_ROOT = Path("/workspace/data")
DEFAULT_REST_DIR = Path("/workspace/data/ae-runs/ar-opensource-1217/rest")
DEFAULT_STEP3_DIR = Path("/workspace/data/ae-runs/ar-opensource-1217/step3")
DEFAULT_HOLDOUT_DIR = Path("/workspace/data/datasets/common_voice_ar/versions/ar-holdout-v1-20261228")
DEFAULT_SCRIPTS = Path("/workspace/workspace/mingdong/data/amphiondata/ar-train-20261128/scripts")
DEFAULT_AMPHION_EVAL_SRC = Path("/workspace/workspace/mingdong/repo/amphion-eval/src")

TAU, CTC_COVER_MAX = -0.3, 4.0
TAG = "20261230v2"
TEACHER = {
    "model": "CohereLabs/cohere-transcribe-2.0",
    "decoding": "greedy, language=ar forced, transformers 5.27.1, bf16, 16 kHz mono",
    "tau_lp_p10": TAU,
    "ctc_cover_max": CTC_COVER_MAX,
}


def load_mod(scripts_dir: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, scripts_dir / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def jsonl_gz(path: Path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def load_lines(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    return {line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()}


def load_cv_holdout_keys(holdout_dir: Path) -> set[str]:
    keys = load_lines(holdout_dir / "recordings.txt") | load_lines(holdout_dir / "masks/sentence-recordings.txt")
    for line in load_lines(holdout_dir / "masks/ar-train-v1-20261128.txt"):
        keys.add(line.rsplit(":", 1)[-1])
    return keys


def qc_filter(lab: dict, art, bm, ei, eval_sentences, long_refs, why: collections.Counter):
    t = lab.get("text") or ""
    if not t:
        why["empty"] += 1
        return None
    if not lab.get("hit_eos"):
        why["no_eos"] += 1
        return None
    if lab.get("lp_p10") is None or lab["lp_p10"] < TAU:
        why["low_confidence"] += 1
        return None
    if lab.get("ctc_cover") is None or lab["ctc_cover"] > CTC_COVER_MAX:
        why["ctc_cover"] += 1
        return None
    text, rules = art.ar_v1(t)
    if not text:
        why["empty_after_norm"] += 1
        return None
    if art.persian_letters(text):
        why["ar-4"] += 1
        return None
    if art.other_script_letters(text):
        why["ar-5"] += 1
        return None
    if bm.norm(text) in eval_sentences or ei.norm(text) in long_refs:
        why["eval_sentence"] += 1
        return None
    return text, sorted(rules), lab


def write_state(ver_dir: Path, dataset_id: str, version: str, source: str, output: dict) -> None:
    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    state = {
        "schema_version": "dataset-state/1.0",
        "dataset_id": dataset_id,
        "version": version,
        "state": "prepared",
        "updated_at": now_iso,
        "error": None,
        "metadata": {
            "stage": f"done: AF-941 V2 Cohere Transcribe 2.0 (tau={TAU}) relabel of {source}",
            "owner": "mingdong",
            "source": source,
            "rule": (
                f"Cohere Transcribe 2.0 relabel: non-empty, hit_eos, lp_p10 >= {TAU}, "
                f"ctc_cover <= {CTC_COVER_MAX}, ar-v1, drop ar-4/ar-5, dual eval isolation, "
                "common_voice_ar@ar-holdout-v1-20261228 excluded"
            ),
        },
        "output": output,
    }
    (ver_dir / "state.json").write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_rest_v2(
    args: argparse.Namespace,
    art,
    bm,
    ei,
    eval_sentences,
    long_refs,
    contains_fn,
    cv_holdouts: set[str],
):
    t0 = time.time()
    meta = json.loads((args.rest_dir / "rest-v1.meta.json").read_text(encoding="utf-8"))
    labels = collections.defaultdict(dict)
    for p in sorted((args.rest_dir / "labels").glob("shard-*-of-*.jsonl")):
        with p.open("r", encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                ds, sid = r["id"].split(":", 1)
                labels[ds][sid] = r

    only = set(args.only) if args.only else None
    summary = {}
    for ds, src in meta["sources"].items():
        if only is not None and ds not in only:
            continue
        out_ver = f"ar-teacher-cohere-{TAG}"
        out_dir = args.data_root / "datasets" / ds / "versions" / out_ver
        if (out_dir / "build.json").exists() and not args.overwrite:
            print(f"[rest-v2] skip existing {ds}@{out_ver}", flush=True)
            summary[ds] = json.loads((out_dir / "build.json").read_text(encoding="utf-8"))
            continue

        why, keep = collections.Counter(), {}
        for sid, lab in labels[ds].items():
            if ds == "common_voice_ar" and sid in cv_holdouts:
                why["holdout_20261228"] += 1
                continue
            res = qc_filter(lab, art, bm, ei, eval_sentences, long_refs, why)
            if res is not None:
                keep[sid] = res

        parent = Path(src["supervisions"]).parent
        sup_name = Path(src["supervisions"]).name
        rec_name = sup_name.replace("_supervisions_", "_recordings_")
        out_dir.mkdir(parents=True, exist_ok=True)

        rec_ids, hours, n, same_text = set(), 0.0, 0, 0
        hw_cnt = collections.Counter()
        hw_record_ids = []
        with gzip.open(out_dir / sup_name, "wt", encoding="utf-8") as sup_f:
            for sup in jsonl_gz(parent / sup_name):
                if ds == "common_voice_ar" and (sup["id"] in cv_holdouts or sup["recording_id"] in cv_holdouts):
                    continue
                k = keep.get(sup["id"])
                if k is None:
                    continue
                text, rules, lab = k
                custom = dict(sup.get("custom") or {})
                words = list(custom.get("hotwords") or [])
                kept_hw = [h for h in words if contains_fn(text, h, "ar")]
                coh_custom = {
                    **custom,
                    "original_text": sup["text"],
                    "teacher": {
                        **TEACHER,
                        "raw_text": lab["text"],
                        "ar_v1_rules": rules,
                        "lp_p10": lab["lp_p10"],
                        "lp_mean": lab["lp_mean"],
                        "ctc_cover": lab["ctc_cover"],
                        "ctc_label_lp": lab.get("ctc_label_lp"),
                    },
                }
                if kept_hw != words:
                    coh_custom["original_hotwords"] = words
                    if kept_hw:
                        coh_custom["hotwords"] = kept_hw
                    else:
                        coh_custom.pop("hotwords", None)
                if kept_hw:
                    hw_cnt["rows_with_hotwords"] += 1
                    hw_cnt["hotwords"] += len(kept_hw)
                    hw_record_ids.append(f"{ds}@{out_ver}:train:{sup['id']}")
                if words and kept_hw != words:
                    hw_cnt["rows_losing_hotwords"] += 1
                same_text += text == sup["text"]
                coh = {**sup, "text": text, "custom": coh_custom}
                sup_f.write(json.dumps(coh, ensure_ascii=False) + "\n")
                rec_ids.add(sup["recording_id"])
                hours += sup["duration"]
                n += 1
        assert n == len(keep), (ds, n, len(keep))

        m = 0
        with gzip.open(out_dir / rec_name, "wt", encoding="utf-8") as rec_f:
            for rec in jsonl_gz(parent / rec_name):
                if rec["id"] in rec_ids:
                    rec_f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    m += 1
        assert m == len(rec_ids), (ds, m, len(rec_ids))

        hw_path = out_dir / "include-hotwords-train.txt"
        hw_path.write_text("\n".join(hw_record_ids) + ("\n" if hw_record_ids else ""), encoding="utf-8")

        files = {
            f.name: {"bytes": f.stat().st_size, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()}
            for f in sorted(out_dir.glob("*.jsonl.gz"))
        }
        files[hw_path.name] = {
            "bytes": hw_path.stat().st_size,
            "sha256": hashlib.sha256(hw_path.read_bytes()).hexdigest(),
        }
        info = {
            "version": out_ver,
            "derived_from": f"{ds}@{src['version']}",
            "arm": "cohere",
            "rows": n,
            "hours": round(hours / 3600.0, 3),
            "recordings": m,
            "source_rows": src["rows"],
            "source_hours": src["hours"],
            "dropped": dict(why),
            "text_unchanged_rows": same_text,
            "rule": {"tau_lp_p10": TAU, "ctc_cover_max": CTC_COVER_MAX},
            "rows_with_hotwords": hw_cnt["rows_with_hotwords"],
            "hotwords": hw_cnt["hotwords"],
            "rows_losing_hotwords": hw_cnt["rows_losing_hotwords"],
            "files": files,
        }
        (out_dir / "build.json").write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        write_state(
            out_dir,
            ds,
            out_ver,
            f"{ds}@{src['version']}",
            {
                "records": n,
                "hours": info["hours"],
                "rows_with_hotwords": hw_cnt["rows_with_hotwords"],
                "recordings": str(out_dir / rec_name),
                "supervisions": str(out_dir / sup_name),
                "hotwords_include_records": str(hw_path),
                "sha256": files[sup_name]["sha256"],
            },
        )
        summary[ds] = info
        print(
            f"[rest-v2] {ds}@{out_ver}: rows={n:,}/{src['rows']:,} ({n * 100 / src['rows']:.1f}%) "
            f"hours={info['hours']:.1f}h hw_rows={hw_cnt['rows_with_hotwords']:,} dropped={dict(why)}",
            flush=True,
        )
    print(f"[rest-v2] DONE in {time.time() - t0:.1f}s", flush=True)
    return summary


def build_emilia2_full_v2(args: argparse.Namespace, art, bm, ei, eval_sentences, long_refs):
    t0 = time.time()
    out_ver = f"ar-teacher-cohere-full-{TAG}"
    out_dir = args.data_root / "datasets/emilia2/versions" / out_ver
    if (out_dir / "build.json").exists() and not args.overwrite:
        print(f"[emilia2-v2] skip existing emilia2@{out_ver}", flush=True)
        return json.loads((out_dir / "build.json").read_text(encoding="utf-8"))

    src_dir = args.data_root / "datasets/emilia2/versions/ar-train-v1-20261128"
    excl_path = args.data_root / "ts-overlap-20261119/task43-stage2-a07/excl-r7/emilia2@ar-train-v1-20261128--78fad90c5f-r7.txt"
    excluded = set(excl_path.read_text(encoding="utf-8").split())

    shard_files = sorted((args.step3_dir / "labels").glob("shard-*-of-*.jsonl"))
    for extra in args.emilia2_label_dirs:
        shard_files.extend(sorted(Path(extra).glob("shard-*-of-*.jsonl")))

    print(f"[emilia2-v2] streaming {len(shard_files)} Cohere label shards...", flush=True)
    why = collections.Counter()
    keep = {}
    seen = 0
    for p in shard_files:
        with p.open("r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                seen += 1
                sid = r["id"].split(":", 1)[1]
                if sid in keep:
                    continue
                res = qc_filter(r, art, bm, ei, eval_sentences, long_refs, why)
                if res is not None:
                    text, _, lab = res
                    keep[sid] = (text, lab["lp_p10"], lab.get("ctc_cover"))

    out_dir.mkdir(parents=True, exist_ok=True)
    sup_name = "emilia2-ar_supervisions_train.jsonl.gz"
    rec_name = "emilia2-ar_recordings_train.jsonl.gz"
    rec_ids = set()
    hours = 0.0
    n = 0
    same_text = 0
    with gzip.open(out_dir / sup_name, "wt", encoding="utf-8") as sup_f:
        for sup in jsonl_gz(src_dir / sup_name):
            sid = sup["id"]
            k = keep.get(sid)
            if k is None:
                continue
            rid = f"emilia2@ar-train-v1-20261128:train:{sid}"
            if rid in excluded:
                why["r7_excluded"] += 1
                continue
            if ((sup.get("custom") or {}).get("clean") or {}).get("pass") is not True:
                why["not_clean_pass"] += 1
                continue
            text, lp_p10, ctc_cover = k
            custom = dict(sup.get("custom") or {})
            custom.pop("hotwords", None)
            coh = {
                **sup,
                "text": text,
                "custom": {
                    **custom,
                    "original_text": sup["text"],
                    "teacher": {"model": "cohere-transcribe-2.0", "lp_p10": lp_p10, "ctc_cover": ctc_cover},
                },
            }
            same_text += text == sup["text"]
            sup_f.write(json.dumps(coh, ensure_ascii=False) + "\n")
            rec_ids.add(sup["recording_id"])
            hours += sup["duration"]
            n += 1

    m = 0
    with gzip.open(out_dir / rec_name, "wt", encoding="utf-8") as rec_f:
        for rec in jsonl_gz(src_dir / rec_name):
            if rec["id"] in rec_ids:
                rec_f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                m += 1
    assert m == len(rec_ids), (m, len(rec_ids))

    files = {
        f.name: {"bytes": f.stat().st_size, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()}
        for f in sorted(out_dir.glob("*.jsonl.gz"))
    }
    info = {
        "version": out_ver,
        "derived_from": "emilia2@ar-train-v1-20261128",
        "arm": "cohere",
        "rows": n,
        "hours": round(hours / 3600.0, 3),
        "recordings": m,
        "seen_labels": seen,
        "dropped": dict(why),
        "text_unchanged_rows": same_text,
        "rule": {"tau_lp_p10": TAU, "ctc_cover_max": CTC_COVER_MAX},
        "files": files,
    }
    (out_dir / "build.json").write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_state(
        out_dir,
        "emilia2",
        out_ver,
        "emilia2@ar-train-v1-20261128",
        {
            "records": n,
            "hours": info["hours"],
            "recordings": str(out_dir / rec_name),
            "supervisions": str(out_dir / sup_name),
            "sha256": files[sup_name]["sha256"],
        },
    )
    print(f"[emilia2-v2] DONE emilia2@{out_ver}: rows={n:,} hours={info['hours']:.1f}h in {time.time() - t0:.1f}s", flush=True)
    return info


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-root", type=Path, default=DEFAULT_DATA_ROOT)
    ap.add_argument("--rest-dir", type=Path, default=DEFAULT_REST_DIR)
    ap.add_argument("--step3-dir", type=Path, default=DEFAULT_STEP3_DIR)
    ap.add_argument("--holdout-dir", type=Path, default=DEFAULT_HOLDOUT_DIR)
    ap.add_argument("--scripts-dir", type=Path, default=DEFAULT_SCRIPTS)
    ap.add_argument("--amphion-eval-src", type=Path, default=DEFAULT_AMPHION_EVAL_SRC)
    ap.add_argument("--emilia2-label-dir", dest="emilia2_label_dirs", action="append", default=[])
    ap.add_argument("--only", nargs="*", default=None, help="Optional subset of dataset_ids to build")
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()

    sys.path.insert(0, str(args.amphion_eval_src))
    from amphion_eval.integrations.open_audio_llm.scoring import contains

    art = load_mod(args.scripts_dir, "ar_text")
    bm = load_mod(args.scripts_dir, "build_manifests")
    ei = load_mod(args.scripts_dir, "eval_isolation")
    eval_sentences = bm.eval_sets()[0]
    long_refs = {ei.norm(t) for texts in ei.test_sets().values() for t in texts if len(t.split()) >= ei.MIN_WORDS} - {""}
    cv_holdouts = load_cv_holdout_keys(args.holdout_dir)

    only = set(args.only) if args.only else None
    if only is None or (only - {"emilia2"}):
        build_rest_v2(args, art, bm, ei, eval_sentences, long_refs, contains, cv_holdouts)
    if only is None or "emilia2" in only:
        build_emilia2_full_v2(args, art, bm, ei, eval_sentences, long_refs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

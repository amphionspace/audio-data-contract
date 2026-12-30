#!/usr/bin/env python3
"""Build Cohere Transcribe 2.0 synchronized versions of all 6 Arabic ts_scene_pool versions
and asr_babble_speech_pool@ar-v1-20261129 (AF-941: eliminates AF-1150 ordinary-vs-TS label conflict).

Rules:
  - Cohere text non-empty, hit_eos, lp_p10 >= tau (-0.3 for V2), ctc_cover <= 4.0
  - ar_v1 normalized text passes ar-4 (no Persian letters) and ar-5 (no other-script letters)
  - Dual eval isolation + common_voice_ar@ar-holdout-v1-20261228 full exclusion (both per-pool
    masks and recordings.txt / sentence-recordings.txt across all audio slots & metadata)
  - Preserves original safety exclusions (eval-isolation, cv-enroll-mismatch-r7,
    short-answer-r5b, babble-intelligible)
  - Updates target, metadata.scene.targets[].text, filters hotwords via AmphionEval contains(..., "ar"),
    stamps labels.reference_kind ("machine" for positive, "none" for absent/negative),
    optionally subsamples absent/negative records to preserve exact parent pos/neg ratio,
    and writes build.json + state.json directly into each version directory.
"""
from __future__ import annotations

import argparse
import collections
import datetime
import gzip
import hashlib
import importlib.util
import json
import random
import re
import shutil
import sys
from pathlib import Path

DEFAULT_DATA_ROOT = Path("/workspace/data")
DEFAULT_REST_LABELS = Path("/workspace/data/ae-runs/ar-opensource-1217/rest/labels")
DEFAULT_STEP3_LABELS = Path("/workspace/data/ae-runs/ar-opensource-1217/step3/labels")
DEFAULT_HOLDOUT_DIR = Path("/workspace/data/datasets/common_voice_ar/versions/ar-holdout-v1-20261228")
DEFAULT_SCRIPTS = Path("/workspace/workspace/mingdong/data/amphiondata/ar-train-20261128/scripts")
DEFAULT_AMPHION_EVAL_SRC = Path("/workspace/workspace/mingdong/repo/amphion-eval/src")

TAU, CTC_COVER_MAX = -0.3, 4.0
CV_KEY_RE = re.compile(r"common_voice_ar_[0-9]+")

TS_POOLS = [
    (
        "ts_scene_pool",
        "ar-1spk-v1-20261129",
        "ar-1spk-v1-20261129-cohere-{date}",
        "ts-overlap-20261119/task43-stage2-a07/excl-r8/ts_scene_pool@ar-1spk-v1-20261129--748c621d8e-r8.txt",
        True,
    ),
    (
        "ts_scene_pool",
        "ar-alt-twins-20261129-punchw-20261129",
        "ar-alt-twins-20261129-cohere-{date}",
        "ts-overlap-20261119/task43-stage2-a07/excl-r8/ts_scene_pool@ar-alt-twins-20261129-punchw-20261129--3c062022f5-r8.txt",
        False,
    ),
    (
        "ts_scene_pool",
        "ar-handover-20261129-punchw-20261129",
        "ar-handover-20261129-cohere-{date}",
        "ts-overlap-20261119/task43-stage2-a07/excl-r8/ts_scene_pool@ar-handover-20261129-punchw-20261129--a3aae3e8cb-r8.txt",
        False,
    ),
    (
        "ts_scene_pool",
        "ar-hard-20261129-punchw-20261129",
        "ar-hard-20261129-cohere-{date}",
        "ts-overlap-20261119/task43-stage2-a07/excl-r8/ts_scene_pool@ar-hard-20261129-punchw-20261129--dd0ba9dae9-r8.txt",
        False,
    ),
    (
        "ts_scene_pool",
        "ar-near-20261129-punchw-20261129",
        "ar-near-20261129-cohere-{date}",
        "ts-overlap-20261119/task43-stage2-a07/excl-r8/ts_scene_pool@ar-near-20261129-punchw-20261129--86bbd0b418-r8.txt",
        False,
    ),
    (
        "ts_scene_pool",
        "ar-solo-20261129-punchw-20261129",
        "ar-solo-20261129-cohere-{date}",
        "ts-overlap-20261119/task43-stage2-a07/excl-r8/ts_scene_pool@ar-solo-20261129-punchw-20261129--28ff11a5c3-r8.txt",
        False,
    ),
    (
        "asr_babble_speech_pool",
        "ar-v1-20261129",
        "ar-v1-20261129-cohere-{date}",
        "ts-overlap-20261119/task43-stage2-a07/excl-r4/asr_babble_speech_pool@ar-v1-20261129-exclude-r4.txt",
        True,
    ),
]

SAFETY_EXCL_FILES = [
    "exclude-records-eval-isolation.txt",
    "exclude-records-cv-enroll-mismatch-r7.txt",
    "exclude-records-short-answer-r5b.txt",
    "exclude-records-babble-intelligible.txt",
]


def load_mod(scripts_dir: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, scripts_dir / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_excl(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    return {line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()}


def load_cohere_labels(
    rest_labels: Path,
    step3_labels: Path,
    extra_emilia_dirs: list[Path],
    art,
    bm,
    ei,
    eval_sentences,
    long_refs,
    dry: bool,
    tau: float,
):
    """Load and QC-filter Cohere labels for common_voice_ar and emilia2."""
    kept = {}
    stats = collections.Counter()

    def ingest_file(path: Path, allowed_prefixes: tuple[str, ...], allow_partial_tail: bool = False):
        with path.open("r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    if dry or allow_partial_tail:
                        continue
                    raise
                cid = r["id"]
                if not cid.startswith(allowed_prefixes):
                    continue
                stats["seen"] += 1
                if cid.startswith("common_voice_ar:"):
                    stats["cv_seen"] += 1
                t = r.get("text") or ""
                if not t:
                    stats["drop:empty"] += 1
                    continue
                if not r.get("hit_eos"):
                    stats["drop:no_eos"] += 1
                    continue
                if r.get("lp_p10") is None or r["lp_p10"] < tau:
                    stats["drop:low_conf"] += 1
                    continue
                if r.get("ctc_cover") is None or r["ctc_cover"] > CTC_COVER_MAX:
                    stats["drop:ctc_cover"] += 1
                    continue
                text, _rules = art.ar_v1(t)
                if not text:
                    stats["drop:empty_after_norm"] += 1
                    continue
                if art.persian_letters(text):
                    stats["drop:ar4"] += 1
                    continue
                if art.other_script_letters(text):
                    stats["drop:ar5"] += 1
                    continue
                if bm.norm(text) in eval_sentences or ei.norm(text) in long_refs:
                    stats["drop:eval_sentence"] += 1
                    continue
                kept[cid] = (text, r["lp_p10"], r.get("ctc_cover"))
                stats["kept"] += 1

    for p in sorted(rest_labels.glob("shard-*-of-*.jsonl")):
        ingest_file(p, ("common_voice_ar:",), allow_partial_tail=True)
    assert stats["cv_seen"] == 32350, f"Expected all 32350 CV rows, got {stats['cv_seen']}"
    for p in sorted(step3_labels.glob("shard-*-of-*.jsonl")):
        ingest_file(p, ("emilia2:",))
    for d in extra_emilia_dirs:
        for p in sorted(d.glob("shard-*-of-*.jsonl")):
            ingest_file(p, ("emilia2:",))

    return kept, dict(stats)


def hits_cv_holdout(rec: dict, cv_holdout_keys: set[str]) -> bool:
    blob = json.dumps(
        [rec.get("id"), rec.get("audio_slots"), rec.get("metadata")],
        ensure_ascii=False,
    )
    return any(key in cv_holdout_keys for key in CV_KEY_RE.findall(blob))


def write_state(ver_dir: Path, ds: str, ver: str, parent_ver: str, cnt: dict, rec_sha: str, tau: float) -> None:
    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    state = {
        "schema_version": "dataset-state/1.0",
        "dataset_id": ds,
        "version": ver,
        "state": "prepared",
        "updated_at": now_iso,
        "error": None,
        "metadata": {
            "stage": f"done: AF-941 V2 Cohere Transcribe 2.0 (tau={tau}, ratio-matched, holdout-excluded) sync of {ds}@{parent_ver}",
            "owner": "mingdong",
            "source": f"{ds}@{parent_ver}",
            "rule": (
                f"Cohere Transcribe 2.0 relabel: non-empty, hit_eos, lp_p10 >= {tau}, "
                f"ctc_cover <= {CTC_COVER_MAX}, ar-v1, drop ar-4/ar-5, dual eval isolation, "
                "common_voice_ar@ar-holdout-v1-20261228 excluded"
            ),
        },
        "output": {
            "records": cnt["kept_pos"] + cnt["kept_neg"],
            "kept_pos": cnt["kept_pos"],
            "kept_neg": cnt["kept_neg"],
            "records_path": str(ver_dir / "records_ar.jsonl.gz"),
            "sha256": rec_sha,
        },
    }
    (ver_dir / "state.json").write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("date")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--strict-r8", action="store_true")
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--tau", type=float, default=TAU)
    ap.add_argument(
        "--match-pos-neg-ratio",
        action="store_true",
        help="Subsample absent/negative TS records to preserve exact parent pos/neg ratio.",
    )
    ap.add_argument("--data-root", type=Path, default=DEFAULT_DATA_ROOT)
    ap.add_argument("--rest-labels", type=Path, default=DEFAULT_REST_LABELS)
    ap.add_argument("--step3-labels", type=Path, default=DEFAULT_STEP3_LABELS)
    ap.add_argument("--ts-emilia-labels", dest="extra_emilia_dirs", type=Path, action="append", default=[])
    ap.add_argument("--holdout-dir", type=Path, default=DEFAULT_HOLDOUT_DIR)
    ap.add_argument("--scripts-dir", type=Path, default=DEFAULT_SCRIPTS)
    ap.add_argument("--amphion-eval-src", type=Path, default=DEFAULT_AMPHION_EVAL_SRC)
    args = ap.parse_args()

    sys.path.insert(0, str(args.amphion_eval_src))
    from amphion_eval.integrations.open_audio_llm.scoring import contains

    date, dry, strict_r8, tau = args.date, args.dry_run, args.strict_r8, args.tau
    art = load_mod(args.scripts_dir, "ar_text")
    bm = load_mod(args.scripts_dir, "build_manifests")
    ei = load_mod(args.scripts_dir, "eval_isolation")
    eval_sentences = bm.eval_sets()[0]
    long_refs = {ei.norm(t) for texts in ei.test_sets().values() for t in texts if len(t.split()) >= ei.MIN_WORDS} - {""}

    cv_holdout_keys = load_excl(args.holdout_dir / "recordings.txt") | load_excl(
        args.holdout_dir / "masks/sentence-recordings.txt"
    )
    kept_labels, lab_stats = load_cohere_labels(
        args.rest_labels,
        args.step3_labels,
        args.extra_emilia_dirs,
        art,
        bm,
        ei,
        eval_sentences,
        long_refs,
        dry,
        tau,
    )
    print(f"Loaded Cohere QC-kept labels (tau={tau}): {len(kept_labels):,} ({lab_stats})", flush=True)

    for ds, parent_ver, out_tmpl, r8_rel, copy_audio_index in TS_POOLS:
        parent_dir = args.data_root / "datasets" / ds / "versions" / parent_ver
        out_ver = out_tmpl.format(date=date)
        out_dir = args.data_root / "datasets" / ds / "versions" / out_ver

        excl = set()
        if strict_r8:
            excl |= load_excl(args.data_root / r8_rel)
        else:
            for fn in SAFETY_EXCL_FILES:
                excl |= load_excl(parent_dir / fn)

        holdout_mask = load_excl(args.holdout_dir / "masks" / f"{parent_ver}.exclude.txt")

        cnt = collections.Counter()
        kept_pos_recs = []
        kept_neg_recs = []
        orig_pos = orig_neg = 0

        with gzip.open(parent_dir / "records_ar.jsonl.gz", "rt", encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                cnt["total"] += 1
                is_pos = bool((r.get("labels") or {}).get("target_present", True))
                if is_pos:
                    orig_pos += 1
                else:
                    orig_neg += 1
                if r["id"] in excl:
                    cnt["drop:excluded"] += 1
                    continue
                if r["id"] in holdout_mask or hits_cv_holdout(r, cv_holdout_keys):
                    cnt["drop:holdout_20261228"] += 1
                    continue

                if not is_pos:
                    neg_rec = {**r, "labels": {**(r.get("labels") or {}), "reference_kind": "none"}}
                    kept_neg_recs.append(neg_rec)
                    continue

                md = r.get("metadata") or {}
                sc = md.get("scene") or {}
                tlist = sc.get("targets") or []
                old_target = r.get("target") or ""

                if ds == "asr_babble_speech_pool":
                    cid = md.get("source_group") or ""
                    hit = kept_labels.get(cid)
                    if hit is None:
                        cnt["drop:cohere_qc_or_missing"] += 1
                        continue
                    new_target = hit[0]
                elif tlist:
                    new_turns = []
                    ok = True
                    for t in tlist:
                        cid = t.get("cut_id") or ""
                        hit = kept_labels.get(cid)
                        if hit is None:
                            ok = False
                            break
                        new_turns.append({**t, "original_text": t.get("text"), "text": hit[0]})
                    if not ok:
                        cnt["drop:cohere_qc_or_missing"] += 1
                        continue
                    new_target = " ".join(t["text"].strip() for t in new_turns if t["text"].strip())
                    sc = {**sc, "targets": new_turns}
                    md = {**md, "scene": sc}
                else:
                    sds = (md.get("source_dataset") or "").split("@")[0]
                    srid = md.get("source_record_id") or ""
                    cid = f"{sds}:{srid}"
                    hit = kept_labels.get(cid)
                    if hit is None:
                        cnt["drop:cohere_qc_or_missing"] += 1
                        continue
                    new_target = hit[0]

                if not new_target or bm.norm(new_target) in eval_sentences or ei.norm(new_target) in long_refs:
                    cnt["drop:eval_sentence_joined"] += 1
                    continue

                old_hw = list(r.get("hotwords") or [])
                new_hw = [h for h in old_hw if contains(new_target, h, "ar")]
                if old_hw:
                    cnt["pos_with_old_hw"] += 1
                    cnt["old_hw_total"] += len(old_hw)
                    cnt["new_hw_total"] += len(new_hw)
                    if new_hw != old_hw:
                        cnt["pos_losing_hw"] += 1

                if new_target != old_target:
                    cnt["pos_text_changed"] += 1
                else:
                    cnt["pos_text_same"] += 1

                new_rec = {
                    **r,
                    "target": new_target,
                    "labels": {**(r.get("labels") or {}), "reference_kind": "machine"},
                    "hotwords": new_hw,
                    "metadata": {
                        **md,
                        "original_target": old_target,
                        "cohere_teacher": "cohere-transcribe-2.0",
                        "cohere_tau": tau,
                    },
                }
                if new_hw != old_hw:
                    new_rec["metadata"]["original_hotwords"] = old_hw
                kept_pos_recs.append(new_rec)

        if args.match_pos_neg_ratio and orig_pos > 0 and orig_neg > 0 and kept_neg_recs:
            target_neg = min(len(kept_neg_recs), max(1, round(len(kept_pos_recs) * orig_neg / orig_pos)))
            if target_neg < len(kept_neg_recs):
                rng = random.Random(f"af941-neg-ratio:{ds}:{parent_ver}:{date}")
                chosen_idx = set(rng.sample(range(len(kept_neg_recs)), target_neg))
                cnt["drop:neg_ratio_match"] = len(kept_neg_recs) - target_neg
                kept_neg_recs = [r for idx, r in enumerate(kept_neg_recs) if idx in chosen_idx]

        cnt["kept_pos"] = len(kept_pos_recs)
        cnt["kept_neg"] = len(kept_neg_recs)
        cnt["orig_pos_pct"] = round(orig_pos * 100.0 / max(orig_pos + orig_neg, 1), 2)
        cnt["new_pos_pct"] = round(len(kept_pos_recs) * 100.0 / max(len(kept_pos_recs) + len(kept_neg_recs), 1), 2)

        if not dry:
            out_dir.mkdir(parents=True, exist_ok=args.overwrite)
            if copy_audio_index and (parent_dir / "audio_index_ar.jsonl.gz").exists():
                shutil.copy2(parent_dir / "audio_index_ar.jsonl.gz", out_dir / "audio_index_ar.jsonl.gz")
            rec_path = out_dir / "records_ar.jsonl.gz"
            with gzip.open(rec_path, "wt", encoding="utf-8") as out_f:
                for rec in kept_pos_recs:
                    out_f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                for rec in kept_neg_recs:
                    out_f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            files = {
                fn.name: {"bytes": fn.stat().st_size, "sha256": hashlib.sha256(fn.read_bytes()).hexdigest()}
                for fn in sorted(out_dir.glob("*.jsonl.gz"))
            }
            (out_dir / "build.json").write_text(
                json.dumps(
                    {
                        "dataset_id": ds,
                        "version": out_ver,
                        "derived_from": f"{ds}@{parent_ver}",
                        "tau": tau,
                        "match_pos_neg_ratio": args.match_pos_neg_ratio,
                        "strict_r8": strict_r8,
                        "stats": dict(cnt),
                        "files": files,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            write_state(out_dir, ds, out_ver, parent_ver, dict(cnt), files["records_ar.jsonl.gz"]["sha256"], tau)

        print(
            f"  {ds}@{parent_ver} -> {out_ver}: kept_pos={cnt['kept_pos']:,} kept_neg={cnt['kept_neg']:,} "
            f"(pos% {cnt['orig_pos_pct']}->{cnt['new_pos_pct']}) "
            f"drop_holdout={cnt['drop:holdout_20261228']:,} drop_qc={cnt['drop:cohere_qc_or_missing']:,} "
            f"drop_neg={cnt['drop:neg_ratio_match']:,}",
            flush=True,
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

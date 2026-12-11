#!/usr/bin/env python3
"""QC report of TSE benchmark v3 (scheme §9): per-source per-threshold pass rates, synthetic self-check and
distributions per cell, real-scene selection, and the human listening records (listen/<lang>/records.csv).

    python qc_report.py --out ../release/QC.md
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

V = Path(__file__).resolve().parents[1]
CLASSES = ["overlap_high", "overlap_mid", "overlap_low", "turns"]
CONDS = ["clean", "enroll_degraded", "mixture_degraded", "both_degraded"]
GATES = [("ovl", "DNSMOS OVL"), ("sig", "DNSMOS SIG"), ("nisqa", "NISQA"), ("sim_pre", "SIM 处理前后"),
         ("sim_same", "同人 SIM"), ("err", "CER/WER"), ("err_worsen", "SE 后恶化")]
TIER = {"direct": "直接用", "screen": "只筛选", "screen_se": "筛选 + SE"}
LISTEN = ["target_clear (Y/N)", "enroll_same_speaker (Y/N)", "reference_clean (Y/N/NA)", "artifact (Y/N)"]
BAD = {"artifact (Y/N)": "Y"}  # answer that marks a problem; N for the other columns


def q(xs, p=(10, 50, 90), nd=2):
    xs = [x for x in xs if x is not None]
    return " / ".join(f"{v:.{nd}f}" for v in np.percentile(xs, p)) if xs else "—"


def manifest(name):
    return [json.loads(x) for x in open(V / "release" / name / "manifest.jsonl")]


def screening():
    d = json.loads((V / "screen/keep/summary.json").read_text())
    t = d["thresholds"]
    out = ["## 1. 源语句筛选（§6）", "",
           f"门槛：DNSMOS OVL ≥{t['ovl']}、SIG ≥{t['sig']}；NISQA 英文 ≥{t['nisqa']}、中文 ≥{t['nisqa_zh']}；"
           f"SIM 处理前后余弦 ≥{t['sim_pre']}；同人 SIM（对该人其他合格语句质心的余弦）≥{t['sim_same']}；"
           f"CER/WER ≤{t['err']:.0%}；SE 后恶化 ≤{t['err_worsen'] * 100:.0f} 个百分点；全量通过率 <{t['min_pass']:.0%} 的来源弃用。"
           "下表每个门槛列是单项通过率（只看这一项），最后是全部门槛同时通过的比例。", "",
           "| 来源 | 档 | 筛选条数 | " + " | ".join(g[1] for g in GATES) + " | 全部通过 | 保留说话人 | 结论 |",
           "|---|---|---|" + "---|" * len(GATES) + "---|---|---|"]
    for name, s in sorted(d["sources"].items()):
        fr = Counter(s["fail_reasons"])
        fr["sim_same"] += fr.pop("sim_same_alone", 0)
        cells = []
        for k, _ in GATES:
            na = k in ("sim_pre", "err_worsen") and s["tier"] != "screen_se"
            cells.append("—" if na else f"{1 - fr[k] / s['rows']:.0%}")
        out.append(f"| {name} | {TIER.get(s['tier'], s['tier'])} | {s['rows']:,} | " + " | ".join(cells)
                   + f" | **{s['pass_rate']:.0%}** | {s['speakers_kept']} | {'弃用' if s['dropped_source'] else '用'} |")
    e = d["emilia2_identities"]
    out += ["", f"Emilia2 身份合并（声纹余弦 ≥{t['merge']}）：{e['speakers']} 个标签合成 {e['merged_groups']} 组，"
                f"最大一组 {e['largest_group']} 个（`screen/keep/speaker-map.json`）。"]
    return out


def synthetic(lang):
    name = f"syn-{lang}"
    chk = json.loads((V / "release" / name / "check.json").read_text())
    rs = manifest(name)
    out = [f"\n### {'中文' if lang == 'zh' else '英文'}（`release/{name}`）", "",
           f"逐条自检：{chk['records']} 条，未通过 {chk['fails']} 条；目标语句重复使用 {chk['reused_target_utterances']} 次。"
           "分位数为 P10 / P50 / P90。", "",
           "| 类别 | 底样本 | 重叠率 | 目标占比 | 混合时长 s | SIR dB | 注册时长 s | 人数 | 话轮数 | 目标来源 |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for cls in CLASSES:
        b = [r for r in rs if r["class"] == cls and r["condition"] == "clean"]
        corp = Counter(next(u["corpus"] for u in r["utterances"] if u["role"] == "target") for r in b)
        out.append(f"| {cls} | {len(b)} | {q([r['overlap_ratio'] for r in b])} | {q([r['target_share'] for r in b])} | "
                   f"{q([r['mixture_seconds'] for r in b], nd=1)} | {q([r['sir_db'] for r in b], nd=1)} | "
                   f"{q([r['enroll_seconds'] for r in b], nd=1)} | "
                   f"{dict(sorted(Counter(r['n_speakers'] for r in b).items()))} | "
                   f"{q([r['turns'] for r in b], nd=0) if cls == 'turns' else '—'} | "
                   + "、".join(f"{k} {v}" for k, v in sorted(corp.items())) + " |")
    mix = [r for r in rs if r["mixture_degraded"]]
    enr = [r for r in rs if r["enroll_degraded"]]
    rt = [r["room"] for r in mix if r["room"]]
    rel = [abs(x["rt60_measured"] - x["rt60"]) / x["rt60"] for x in rt]
    noise = Counter(r["noise"]["type"] if isinstance(r["noise"], dict) else r["noise"] for r in mix)
    out += ["", "| 劣化项 | 混合音（mixture_degraded、both_degraded） | 注册段（enroll_degraded、both_degraded） |",
            "|---|---|---|",
            f"| 条数 | {len(mix)} | {len(enr)} |",
            f"| SNR dB | {q([r['snr_db'] for r in mix], nd=1)} | {q([r['enroll_snr_db'] for r in enr], nd=1)} |",
            f"| 设定 RT60 s | {q([x['rt60'] for x in rt])} | {q([r['enroll_room']['rt60'] for r in enr if r['enroll_room']])} |",
            f"| 实测 RT60 相对偏差 | {q(rel, (50, 90))}（P50 / P90） | — |",
            f"| 噪声类型 | {'、'.join(f'{k} {v}' for k, v in sorted(noise.items()))} | — |"]
    peaks = [r["check"]["peak"] for r in rs]
    out += ["", f"峰值缩放：{sum(r['peak_scale'] < 1 for r in rs)} 条被缩小，混合音峰值最大 {max(peaks):.3f}。"]
    return out


def real():
    out = ["## 3. 真实场景（`release/real-{zh,en}`）", ""]
    for lang in ("zh", "en"):
        rep = json.loads((V / "release" / f"real-{lang}" / "select-report.json").read_text())
        rs = [r for r in manifest(f"real-{lang}") if r["condition"] == "original"]
        ep = dict(rep["enrollment_pass"])
        passed = ep.pop("pass")
        out += [f"### {'中文' if lang == 'zh' else '英文'}", "",
                f"- 候选窗口 {rep['windows_main']}，剔除："
                + "、".join(f"{k} {v}" for k, v in rep["dropped"].items()) + f"；可用 {rep['usable']}。",
                f"- 注册候选通过 {passed} 段；未通过原因（可多项）："
                + "、".join(f"{k} {v}" for k, v in sorted(ep.items(), key=lambda x: -x[1])) + "。",
                "- 选用：" + "、".join(f"{k} {v}" for k, v in rep["picked_by_source"].items())
                + f"；每目标 ≤{rep['max_per_target']} 个窗口；记录 {rep['records']} 条（原始、注册劣化各一半）。"]
        if any(r.get("known_overlap") for r in rs):
            out.append(f"- 标注 `known_overlap`（与训练数据重合）的窗口：{sum(bool(r.get('known_overlap')) for r in rs)}。")
        out += ["", "| 来源 | 窗口 | 重叠率 | 目标占比 | 时长 s | 话轮数 | 人数 | 注册时长 s |", "|---|---|---|---|---|---|---|---|"]
        by = defaultdict(list)
        for r in rs:
            by[r["source"]].append(r)
        for src, b in sorted(by.items()):
            out.append(f"| {src} | {len(b)} | {q([r['overlap_ratio'] for r in b])} | {q([r['target_share'] for r in b])} | "
                       f"{q([r['mixture_seconds'] for r in b], nd=1)} | {q([r['turns'] for r in b], nd=0)} | "
                       f"{q([r['n_speakers'] for r in b], nd=0)} | {q([r['enroll_seconds'] for r in b], nd=1)} |")
        out.append("")
    return out


def listening():
    out = ["## 4. 人工抽听（每格 20 条）", "",
           "抽听包 `listen/{zh,en}/index.html`，记录表 `listen/{zh,en}/records.csv`；每格 20 条，同一类别的 4 种条件用不同的底样本。", "",
           "| 语言 | 抽听条数 | 已听 | " + " | ".join(c.split(" ")[0] + " = " + BAD.get(c, "N") for c in LISTEN) + " |",
           "|---|---|---|" + "---|" * len(LISTEN)]
    notes = []
    for lang in ("zh", "en"):
        rows = list(csv.DictReader(open(V / "listen" / lang / "records.csv", encoding="utf-8-sig")))
        done = [r for r in rows if any((r.get(c) or "").strip() for c in LISTEN)]
        bad = [sum((r.get(c) or "").strip().upper() == BAD.get(c, "N") for r in done) for c in LISTEN]
        out.append(f"| {lang} | {len(rows)} | {len(done)} | " + " | ".join(map(str, bad)) + " |")
        notes += [f"- {r['id']}：{r['note']}" for r in done if (r.get("note") or "").strip()]
    if notes:
        out += ["", "听审备注：", *notes]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    lines = ["# TSE benchmark v3 质检报告", "",
             "由 `gen/qc_report.py` 从筛选结果、清单和抽听记录生成。构建做法见 `PROTOCOL.md`。", ""]
    lines += screening()
    lines += ["", "## 2. 合成部分"]
    for lang in ("zh", "en"):
        lines += synthetic(lang)
    lines += [""] + real() + listening()
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Baseline results of TSE benchmark v3 in one markdown file (eval/runs/<set>-<system>/report.json).

Tables per language: synthetic by class (mean over the 4 conditions) and by condition (mean over the 4 classes),
real by condition, each per system, plus the macro (mean over cells) row per system.

    python summarize.py --out ../eval/RESULTS.md
    python summarize.py --syn-suffix=-r2 --out ../eval/RESULTS.md     # v3.1 synthetic sets (eval/runs/syn-<lang>-r2-<system>)
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

V = Path(__file__).resolve().parents[1]
SYSTEMS = ["mixture", "wesep", "ltr560"]
NAMES = {"mixture": "原始混合音", "wesep": "WeSep", "ltr560": "LTR-STSE（560 ms）"}
SYN_COLS = [("err", "CER/WER↓"), ("derr", "dCER/dWER↓"), ("speechbert", "SpeechBERT↑"), ("sim_wespeaker", "SIM-WeSp↑"),
            ("sim_wavlm", "SIM-WavLM↑"), ("ovl", "DNSMOS OVL↑"), ("nisqa", "NISQA↑"), ("sil_energy_db", "静默段能量 dB↓")]
REAL_COLS = [("err", "CER/WER↓"), ("sim_wespeaker", "SIM-WeSp（对注册）↑"), ("sim_wavlm", "SIM-WavLM↑"),
             ("ovl", "DNSMOS OVL↑"), ("nisqa", "NISQA↑"), ("sil_vad_frac", "静默段检出语音比例↓"),
             ("sil_energy_db", "静默段能量 dB↓")]


def norm(cell):
    c = dict(cell)
    c["err"] = c.get("cer", c.get("wer"))
    c["derr"] = c.get("dcer", c.get("dwer"))
    return c


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def fmt(x):
    return "—" if x is None else f"{x:.3f}" if abs(x) < 10 else f"{x:.1f}"


def table(title, cols, rows):
    out = [f"\n**{title}**\n", "| 系统 | 分组 | " + " | ".join(c[1] for c in cols) + " |",
           "|---|---|" + "---|" * len(cols)]
    for sysname, group, cell in rows:
        out.append(f"| {NAMES[sysname]} | {group} | " + " | ".join(fmt(cell.get(k)) for k, _ in cols) + " |")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--syn-suffix", default="")
    args = ap.parse_args()
    lines = [f"# TSE benchmark {'v3.1' if args.syn_suffix else 'v3'} 基线结果", "",
             "指标对齐 LTR `evaluation/evaluate.py`；CER/WER、dCER/dWER 为每格按字/词合计，其余为每条平均；“合计”= 各格不加权平均。"
             "SIM-WeSp 为 WeSpeaker ResNet221 余弦（LTR 打印的是 (cos+1)/2）。合成部分 SIM 对照干净参考，真实部分对照注册段。"
             "中文 SpeechBERT 用 chinese-hubert-base。LTR-STSE、WeSep 都是英文训练的模型。"]
    for lang in ("zh", "en"):
        lines.append(f"\n## {'中文' if lang == 'zh' else '英文'}")
        by_class, by_cond, macro, real = [], [], [], []
        for s in SYSTEMS:
            p = V / "eval/runs" / f"syn-{lang}{args.syn_suffix}-{s}" / "report.json"
            if p.exists():
                d = json.loads(p.read_text())
                cells = {k: norm(v) for k, v in d["cells"].items()}
                groups_cls, groups_cond = defaultdict(list), defaultdict(list)
                for k, v in cells.items():
                    _, cls, cond = k.split("|")
                    groups_cls[cls].append(v)
                    groups_cond[cond].append(v)
                keys = {k for k, _ in SYN_COLS}
                for cls in ("overlap_high", "overlap_mid", "overlap_low", "turns"):
                    by_class.append((s, cls, {k: mean([c.get(k) for c in groups_cls[cls]]) for k in keys}))
                for cond in ("clean", "enroll_degraded", "mixture_degraded", "both_degraded"):
                    by_cond.append((s, cond, {k: mean([c.get(k) for c in groups_cond[cond]]) for k in keys}))
                macro.append((s, "合计（16 格）", {k: mean([c.get(k) for c in cells.values()]) for k in keys}))
            p = V / "eval/runs" / f"real-{lang}-{s}" / "report.json"
            if p.exists():
                d = json.loads(p.read_text())
                cells = {k: norm(v) for k, v in d["cells"].items()}
                for k, v in sorted(cells.items()):
                    real.append((s, k.split("|")[-1], v))
        lines += table("合成：合计", SYN_COLS, macro)
        lines += table("合成：按类别（4 种条件平均）", SYN_COLS, sorted(by_class, key=lambda r: (r[1], SYSTEMS.index(r[0]))))
        lines += table("合成：按条件（4 类平均）", SYN_COLS, sorted(by_cond, key=lambda r: (r[1], SYSTEMS.index(r[0]))))
        lines += table("真实：按条件", REAL_COLS, sorted(real, key=lambda r: (r[1], SYSTEMS.index(r[0]))))
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()

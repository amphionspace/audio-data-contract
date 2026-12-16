#!/usr/bin/env python3
"""QC report of TSE benchmark v3 (scheme §9): per-source per-threshold pass rates, synthetic self-check and
distributions per cell, real-scene selection, and the listening checks (listen/auto by gen/listen_auto.py,
listen/codex by gen/codex_listen.py).

    python qc_report.py --syn-suffix=-r2 --out ../release/QC.md     # v3.1 synthetic sets
    python qc_report.py --title v4 --syn-suffix=-v4 --real-suffix=-v4 --out ../release/QC.md
"""

from __future__ import annotations

import argparse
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


def synthetic(lang, suffix):
    name = f"syn-{lang}{suffix}"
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
            f"| 声源到麦克风距离 m | {q([d for x in rt for d in x['distances']], nd=2)}（所有说话人） | "
            f"{q([r['enroll_room']['distances'][0] for r in enr if r['enroll_room']], nd=2)} |",
            f"| 设定 RT60 s | {q([x['rt60'] for x in rt])} | {q([r['enroll_room']['rt60'] for r in enr if r['enroll_room']])} |",
            f"| 实测 RT60 相对偏差 | {q(rel, (50, 90))}（P50 / P90） | — |",
            f"| 噪声类型 | {'、'.join(f'{k} {v}' for k, v in sorted(noise.items()))} | — |"]
    peaks = [r["check"]["peak"] for r in rs]
    out += ["", f"峰值缩放：{sum(r['peak_scale'] < 1 for r in rs)} 条被缩小，混合音峰值最大 {max(peaks):.3f}。"]
    return out


def real(suffix):
    out = [f"## 3. 真实场景（`release/real-{{zh,en}}{suffix}`）", ""]
    for lang in ("zh", "en"):
        rep = json.loads((V / "release" / f"real-{lang}" / "select-report.json").read_text())
        deg = [r for r in manifest(f"real-{lang}{suffix}") if r["condition"] == "enroll_degraded"]
        rs = [r for r in manifest(f"real-{lang}{suffix}") if r["condition"] == "original"]
        ep = dict(rep["enrollment_pass"])
        passed = ep.pop("pass")
        out += [f"### {'中文' if lang == 'zh' else '英文'}", "",
                f"- 候选窗口 {rep['windows_main']}，剔除："
                + "、".join(f"{k} {v}" for k, v in rep["dropped"].items()) + f"；可用 {rep['usable']}。",
                f"- 注册候选通过 {passed} 段；未通过原因（可多项）："
                + "、".join(f"{k} {v}" for k, v in sorted(ep.items(), key=lambda x: -x[1])) + "。",
                "- 选用：" + "、".join(f"{k} {v}" for k, v in rep["picked_by_source"].items())
                + f"；每目标 ≤{rep['max_per_target']} 个窗口；记录 {rep['records']} 条（原始、注册劣化各一半）。"]
        out.append(f"- 注册劣化：SNR {q([r['enroll_snr_db'] for r in deg], nd=1)} dB，声源距离 "
                   f"{q([r['enroll_room']['distances'][0] for r in deg], nd=2)} m，设定 RT60 "
                   f"{q([r['enroll_room']['rt60'] for r in deg])} s（P10 / P50 / P90）。")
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
    out = ["## 4. 抽听", "",
           "方案要求每格 20 条人工抽听。12-14 用户决定改为模型听，且只听少量：先对抽听包（每格 20 条，共 720 条）做自动检查，"
           "再每格挑自动检查最可疑的 1 条（36 条）加 2 条盲测对照，交给 gpt-6.3-astra 听（`gen/codex_listen.py`，"
           "一次给混合音、注册段和参考）。4.1、4.2 是在 v3 上做的，发现的问题按 4.3 复核并在 v3.1 中替换。", "",
           "### 4.1 自动检查（`gen/listen_auto.py`，720 条）", "",
           "注册段与目标的 WeSpeaker 余弦只在目标说话的时段上算（合成对照参考，真实对照混合音）。参考的 ASR 错误率对照转写。", "",
           "| 语言 | 部分 | 条件 | 条数 | 余弦 P10 / P50 | 余弦 <0.5（合成）/ <0.3（真实） | 参考 ASR 错误率 >0.2 |",
           "|---|---|---|---|---|---|---|"]
    auto = [json.loads(x) for x in open(V / "listen/auto/auto.jsonl")]
    for lang in ("zh", "en"):
        for part in ("syn", "real"):
            for cond in CONDS + ["original"]:
                b = [r for r in auto if r["lang"] == lang and r["set"].startswith(part) and r["cell"].endswith("/" + cond)]
                if not b:
                    continue
                k = "cos_enroll_ref" if part == "syn" else "cos_enroll_mix"
                low = sum(f in r["flags"] for r in b for f in ("enroll_ref_cos", "enroll_mix_cos"))
                out.append(f"| {lang} | {part} | {cond} | {len(b)} | {q([r[k] for r in b], (10, 50))} | {low} | "
                           f"{sum('ref_err' in r['flags'] for r in b) if part == 'syn' else '—'} |")
    ans = [json.loads(x) for x in open(V / "listen/codex/answers.jsonl")]
    keys = ["target_clear", "enroll_same_speaker", "reference_clean", "artifact"]
    out += ["", f"### 4.2 模型抽听（{sum(a['kind'] == 'pick' for a in ans)} 条 + {sum(a['kind'] == 'control' for a in ans)} 条对照）", "",
            "| 条目 | 能听出目标内容 | 注册段同一人 | 参考干净完整 | 制作瑕疵 | 模型备注 |", "|---|---|---|---|---|---|"]
    for a in ans:
        try:
            j = json.loads(a["answer"][a["answer"].index("{"):a["answer"].rindex("}") + 1])
        except ValueError:
            j = {"note": a["answer"][:200]}
        label = a["key"] + (f"（对照，应为 {a['expect']}）" if a["kind"] == "control" else "")
        cells = [str(j.get(k, "")) + (f"（{j.get('artifact_where')}）" if k == "artifact" and j.get("artifact_where") else "")
                 for k in keys]
        out.append(f"| {label} | " + " | ".join(cells) + f" | {str(j.get('note', '')).replace('|', '/')} |")
    ver = json.loads((V / "listen/verify/summary.json").read_text())
    new = V / "listen/verify-r2/summary.json"
    ver2 = json.loads(new.read_text()) if new.exists() else None
    out += ["", "### 4.3 对模型所报问题的自动复核（`gen/listen_verify.py`，全部 1,200 个合成底样本）", "",
            "模型对照题里“混合音当参考”报出来了，“换成另一人的注册段”没报出来（两人都是女声）：它判断是否同一人不可靠，同一人以 WeSpeaker 为准；"
            "它报的“参考里夹着别人的声音”“结尾突然断”用下面两项自动检查复核。", "",
            f"**第二个人声**（DiariZen；除主说话人外的人声合计 ≥0.5 s）：v3 有 {ver['flagged']} 个底样本被标出（每个底样本对应 4 种条件），"
            "清单 `listen/verify/second-voice.jsonl`；按格："
            + "、".join(f"{k} {v}" for k, v in sorted(ver["flagged_by_cell"].items())) + "（每格 150）。"]
    if ver2 is not None:
        out += ["", f"v3.1（`release/syn-*-r2`）把这些底样本换成同一来源的其他语句重新生成（`gen/build.py replan`，种子 `20261211-r2`）："
                "先用同样的检查复核替换样本，仍有第二个人声的再换（共 4 轮；第 3 轮起先对全部 Emilia2-short 候选语句跑 DiariZen，"
                "剔除中文 51 条、英文 84 条），替换记录 `release/syn-*-r2/replan-log.jsonl`。"
                f"v3.1 全部 1,200 个底样本复核后被标出 {ver2['flagged']} 个。"]
    out += ["", "| 语言 / 音频 / 来源 | v3 条数 | v3 有第二个人声 |" + (" v3.1 条数 | v3.1 有第二个人声 |" if ver2 else ""),
            "|---|---|---|" + ("---|---|" if ver2 else "")]
    for k in sorted(set(ver["second_voice"]) | set((ver2 or {}).get("second_voice", {}))):
        v = ver["second_voice"].get(k, {"n": 0, "second_voice": 0})
        row = f"| {k} | {v['n']} | {v['second_voice']}（{v['second_voice'] / max(v['n'], 1):.0%}） |"
        if ver2:
            w = ver2["second_voice"].get(k, {"n": 0, "second_voice": 0})
            row += f" {w['n']} | {w['second_voice']} |"
        out.append(row)
    tail = (ver2 or ver)["abrupt_end"]
    out += ["", f"**结尾仍在说话**（{'v3.1；' if ver2 else ''}结尾淡出前 50 ms 的电平距语音电平不到 15 dB）："
            "Emilia2 的切分贴着语音结尾，方案不许补静音，保留为已知情况。", "",
            "| 语言 / 音频 / 来源 | 条数 | 结尾仍在说话 |", "|---|---|---|"]
    for k, v in tail.items():
        out.append(f"| {k} | {v['n']} | {v['ends_in_speech']}（{v['ends_in_speech'] / v['n']:.0%}） |")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--syn-suffix", default="")
    ap.add_argument("--real-suffix", default="")
    ap.add_argument("--title", default="v3")
    args = ap.parse_args()
    lines = [f"# TSE benchmark {args.title} 质检报告", "",
             "由 `gen/qc_report.py` 从筛选结果、清单和抽听记录生成。构建做法见 `PROTOCOL.md`。", ""]
    lines += screening()
    lines += ["", "## 2. 合成部分"]
    for lang in ("zh", "en"):
        lines += synthetic(lang, args.syn_suffix)
    lines += [""] + real(args.real_suffix) + listening()
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()

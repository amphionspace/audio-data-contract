#!/usr/bin/env python3
"""Compare the gpt-6.3 listener (answers.jsonl) with the objective metrics of the same candidates (metrics/<lang>-<cand>).

Per window: the model's ranking vs the ranking by error rate (CER zh / WER en against the human or two-ASR transcript,
lower is better); top-1 agreement, Spearman correlation, and the per-candidate mean metrics. Writes summary.json and
prints a markdown table.
"""

import json
import re
from collections import defaultdict
from pathlib import Path

P = Path(__file__).resolve().parent
CANDS = ["wesep", "ltr", "sep_tgt", "sep_dfn", "dfn_wesep", "sep_other"]


def metrics():
    m = {}
    for d in (P / "metrics").iterdir():
        lang, cand = d.name.split("-", 1)
        for line in open(d / "per_item.jsonl"):
            r = json.loads(line)
            m[(r["id"], cand)] = {"err": r.get("cer", r.get("wer")), "sim": r["sim_wespeaker"], "ovl": r["ovl"]}
    return m


def spearman(a, b):
    n = len(a)
    ra, rb = {x: i for i, x in enumerate(a)}, {x: i for i, x in enumerate(b)}
    return 1 - 6 * sum((ra[x] - rb[x]) ** 2 for x in a) / (n * (n * n - 1))


def main():
    m = metrics()
    rows, by_cand = [], defaultdict(lambda: defaultdict(list))
    for line in open(P / "answers.jsonl"):
        r = json.loads(line)
        a = json.loads(re.search(r"\{.*\}", r["answer"], re.S).group(0))
        order = r["order"]
        model_rank = [order[int(k) - 1] for k in a["ranking"]]
        obj_rank = sorted(CANDS, key=lambda c: (m[(r["id"], c)]["err"], -m[(r["id"], c)]["sim"]))
        items = {order[int(k) - 1]: v for k, v in a["items"].items()}
        rows.append({"key": r["key"], "model_rank": model_rank, "err_rank": obj_rank,
                     "top1_same": model_rank[0] == obj_rank[0], "spearman": round(spearman(model_rank, obj_rank), 2),
                     "model_top_err": round(m[(r["id"], model_rank[0])]["err"], 3),
                     "best_err": round(m[(r["id"], obj_rank[0])]["err"], 3),
                     "usable": [order[int(k) - 1] for k in a.get("usable_as_reference", [])],
                     "sep_other_speaker": items["sep_other"]["speaker"], "usage": r["usage"]})
        if r["repeat"] == 0:
            for c in CANDS:
                for k, v in m[(r["id"], c)].items():
                    by_cand[c][k].append(v)
                by_cand[c]["model_pos"].append(model_rank.index(c) + 1)
    first = [x for x in rows if x["key"].endswith("#0")]
    summary = {"windows": len(first), "calls": len(rows),
               "top1_same": sum(x["top1_same"] for x in first),
               "spearman_mean": round(sum(x["spearman"] for x in first) / len(first), 2),
               "repeat_identical": [x["model_rank"] == y["model_rank"] for x in rows if not x["key"].endswith("#0")
                                    for y in first if y["key"].split("#")[0] == x["key"].split("#")[0]],
               "input_tokens_mean": round(sum(x["usage"]["input_tokens"] for x in rows) / len(rows)),
               "output_tokens_mean": round(sum(x["usage"]["output_tokens"] for x in rows) / len(rows)),
               "per_candidate": {c: {k: round(sum(v) / len(v), 3) for k, v in d.items()} for c, d in by_cand.items()},
               "rows": rows}
    (P / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    print("| 窗口 | 模型排名（好→差） | 按 CER/WER 排名 | 首选相同 | Spearman | 模型首选的错误率 / 最低错误率 | 可作参考 |")
    print("|---|---|---|---|---|---|---|")
    for x in first:
        print(f"| {x['key'].split('-original')[0]} | {' > '.join(x['model_rank'])} | {' > '.join(x['err_rank'])} | "
              f"{'是' if x['top1_same'] else '否'} | {x['spearman']} | {x['model_top_err']} / {x['best_err']} | "
              f"{'、'.join(x['usable']) or '无'} |")
    print()
    print("| 候选 | 错误率均值 | SIM-WeSp（对注册） | DNSMOS OVL | 模型排名均值 |")
    print("|---|---|---|---|---|")
    for c in CANDS:
        d = summary["per_candidate"][c]
        print(f"| {c} | {d['err']} | {d['sim']} | {d['ovl']} | {d['model_pos']} |")
    print()
    print(json.dumps({k: v for k, v in summary.items() if k not in ("rows", "per_candidate")}, ensure_ascii=False))


if __name__ == "__main__":
    main()

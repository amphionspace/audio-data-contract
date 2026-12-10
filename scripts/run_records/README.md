# 构建运行记录

这里原样保存几次数据构建当时在运行目录里写的脚本和说明（不含数据和日志），作为 `provenance.build` 的证据：哪个版本用什么命令、什么参数造的。这些文件只作记录，不维护、不保证在当前代码上能直接运行；正式脚本在 `scripts/` 的各主题目录下。

| 目录 | 内容 | 来源 |
|---|---|---|
| `text-final-20261120/` | 训练文本终版 v1–v4 的规则、重建脚本和说明 | `amphiondata/text-final-20261120` |
| `ar-ts-train-20261129/` | 阿拉伯语目标说话人素材池（场景、单人、干扰人、背景人声）的构建命令和登记脚本 | `amphiondata/ar-ts-train-20261129` |
| `es-data-20261108/` | 西班牙语训练数据（热词置信度、素材池）的构建说明 | `amphiondata/es-data-20261108` |
| `ts-real-overlap-20261209/` | 真实重叠成对 TS 训练样本（duplexconv、seamless_interaction）的选窗、注册、负样本、评测隔离脚本和说明 | `amphiondata/ts-real-overlap-20261209` |
| `tse-benchmark-20261209/` | TSE 评测集 tse_benchmark：TS-ASR 评测集的盘点、真实录音窗口的挑选与登记、合成部分的构建命令与质检 | `amphiondata/tse-benchmark-20261209` |

2026-12-05 为 Flow「训练配方」回填 `provenance.build` 时收入。

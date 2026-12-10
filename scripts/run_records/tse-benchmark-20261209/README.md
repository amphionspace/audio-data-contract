# TSE benchmark（AF-630，2026-12-09 起）

基于 ts-asr-benchmark 构建目标说话人提取（TSE）评测集。Flow：AF-630（项目 模型算法）。截止 12-16。

## 现状盘点（12-09）

基线是最新的中文 `asr/ts-asr-benchmark@v18-20261208`（340 个划分）和英文对照 `open-audio-llm/ts-asr-benchmark-en@v1-20261031`（220 个划分）。任务描述里写的 v15 已过时。

| | 记录 | 不同混合音 | 目标在场 | 合成 / 真实 |
|---|---|---|---|---|
| zh v18 | 142,753 | 54,560 | 74,876 | 合成 26,600；真实会议、通话 116,104（多为整场会议逐段）；业务反馈 49 |
| en v1 | 23,021 | 17,229 | 12,421 | 合成 21,720；真实只有 1,301（AMI、CHiME-6、NOTSOFAR、DiPCo、ICSI） |

- 合成部分由 `audio-data-contract/scripts/ts_benchmark` 按固定种子生成：先给每段话做 RMS 归一，再乘增益、可选过 RIR，叠加后加噪声，整段峰值归一到 0.5，最后加底噪。目标那一轨可以按同样的缩放单独渲染出来，所以合成数据可以有和混合音逐点对齐的干净目标。
- 带混响的合成场景很少，而且是成对设计：房间面板的 `sim_small/sim_medium/sim_large/real/dns5_sim` 用的是同一批场景。按“同一批语句、同一时间安排”去重后，每种房间只剩约 54 个场景，互斥分类后不够用。室外（只有交通噪声）每种语言 175 个。
- 目标说话人有一部分来自手机录音池（KeSpeech、MagicData、AISHELL-2、CS-Dialogue），本身不一定干净，不适合做 SI-SDR 的参考。
- 真实会议没有逐间的房间参数：AliMeeting 只说 13 间会议室、8–55 m²；AISHELL-4 是 10 间会议室，7×3×3 到 15×7×3 m。
- 现有 RIR 池的 RT60（Schroeder T20 外推，`inventory/rir-rt60.tsv`）中位数：sim_small 0.18 s，sim_medium 0.74 s，sim_large 1.84 s；real（SLR28 实测）0.32–3.83 s，跨度很大。

产物：`inventory/records.jsonl.gz`（每条记录的标签），`concurrency.jsonl.gz`（每条记录同时说话人数、重叠秒数），`candidates.jsonl.gz`（初步环境类别和是否合格），`splits.tsv`。

## 结论（12-09）

已生成 `tse_benchmark` 的 3 个版本，都还没登记：

| 版本 | 内容 | 条数 |
|---|---|---|
| `v1-20261209` | 中文合成 | 2,000 |
| `en-v1-20261209` | 英文合成 | 2,050 |
| `real-v1-20261209` | 中英文真实录音 | 947 |

- 分类、参数、构建规则和质检见 `repo/adc-tse-bench/docs/datasets/tse-benchmark.md`（分支 `feat/tse-benchmark`）。
- 登记说明在 `select/catalog-*.yaml`，已和现有 catalog 一起通过 `validate_catalog`。

**与草案不同的地方**
- 房间响应没有用 SLR28，改为按 RealSSA 表 11 的房间尺寸和 RT60 用 pyroomacoustics 现算，同一样本的所有人在同一个房间。原因是 SLR28 的小房间 RT60 中位只有 0.18 s，符合 RealSSA 中房间尺寸和混响的只有 15 间，而且没有逐间参数可以控制。
- 第一轮生成时，有 1/3 到 45% 的目标在场样本和别的样本共用目标语句。已加 `unique_target_utterances` 后重新生成，现在重复为 0。

**流程**
- `scripts/inventory.py` → `concurrency.py` → `candidates.py`：盘点 v18 和 en v1 的每条记录。
- `select_real.py` → `register_real.py`：挑选并写出真实录音版本。
- `build_syn.sh`：合成部分全量生成（不登记）。
- `catalog_entry.py`：从磁盘上的结果补出登记说明。
- `qc_syn.py`：质检，结果在 `qc/*.json`。
- `eval_set.py`：生成 amphion-eval 评测集 `tse/tse-benchmark`、`tse/tse-benchmark-en` 的数据配置。
- `identity_worker.py`：`ae amphion-tse extract` 的对照 worker，原样返回混合音。

## v2（12-10）：注册音频去掉每句首尾静音

**结论**：合成部分出 `v2-20261210`（中文 2,000 条）和 `en-v2-20261210`（英文 2,050 条），只换注册音频，混合音和目标参考与 v1 逐字节相同。评测集升到 `tse/tse-benchmark@v2-20261210`、`tse/tse-benchmark-en@v2-20261210`。真实录音部分不变（注册人声 8.4–9.4 秒）。

- **原因**：VCTK 每句前后约 1.2 秒静音。v1 英文 10 秒注册里人声中位只有 5.9 秒，一半样本前 5 秒不到 3 秒人声。
- **效果**：英文人声中位升到 7.9 秒，前 5 秒不到 3 秒人声的从 1,045 条降到 43 条；中文从 7.3 秒升到 8.0 秒。
- **门限**：每句按“底噪以上 8 dB”找首尾，两侧各留 0.15 秒。对照 silero VAD，平均只切掉 2–30 ms 人声。

**流程**
- `trim_probe.py`：在目标池里抽句子，对比去静音的门限和余量。
- `build.py` 按新 recipe 全量生成，带 `--no-register`。
- `compare_v1.py`：和 v1 逐文件对比 sha256。
- `enroll_vad.py`：统计注册音频里的人声。
- `catalog_entry.py`：补出登记说明。
- `eval_set.py`：生成评测集配置。

**状态**：2026-12-09 确定先在自建 benchmark 上开展。登记见 audio-data-contract PR #437（v1）、#440（v2）；评测接入见 amphion-eval 分支 `feat/tse-extraction`（`ae amphion-tse extract`），v2 评测集见分支 `feat/tse-benchmark-v2`。

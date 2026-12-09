# 公开目标说话人 ASR 评测集（LibriSpeechMix、LibriMix）

按论文通用测法登记的两套英文 TS-ASR 评测集，用来和公开方法直接对比。只用于评测，不进训练。生成脚本 `scripts/public_ts_asr/build.py`，AmphionEval 评测集 `asr/public-ts-asr-en`。

| 数据集 | split | 混音 | 目标条数 | 注册音频 |
|---|---|---|---|---|
| `librispeechmix@official-test-v1-20261209` | `test-clean-1mix` / `2mix` / `3mix` | 官方列表 2,620 段/每种，部分重叠 | 2,620 / 5,240 / 7,860 | 官方 `speaker_profile`：同一人另 2 句，中间 0.5 秒静音 |
| `librimix_test@speakerbeam-v1-20261209` | `libri2mix-test` / `libri3mix-test` | 官方 3,000 段/每种，16 kHz、max、mix_clean，完全重叠 | 6,000 / 9,000 | BUT SpeakerBeam `map_mixture2enrollment`：同一人在另一段混音里的源信号 |

## 测法

- 每段混音里每个说话人轮流当目标，一条记录一个目标；只和这个目标的参考比，其他人的词算插入错误，按全集累计词错率（TS-WER）。和 CONF-TSASR、TCP、小米 CocktailASR 等论文一致。
- 参考文本是 LibriSpeech 原文（大写、无标点）。AmphionEval 英文按 Whisper `EnglishTextNormalizer` 规范化后算词错率。
- 数据里存完整的注册音频，评测按客户端口径截取前 N 秒（评测集写 `enroll_seconds: 5`）。论文多用 7.5–15 秒，比较时要注明。

## 来源与生成

| 上游 | 提交 | 用到的文件 | 许可 |
|---|---|---|---|
| [NaoyukiKanda/LibriSpeechMix](https://github.com/NaoyukiKanda/LibriSpeechMix) | `869aa26` | `list/test-clean-{1,2,3}mix.jsonl` | MIT |
| [JorisCos/LibriMix](https://github.com/JorisCos/LibriMix) | `b898ca3` | `metadata/Libri{2,3}Mix/libri{2,3}mix_test-clean.csv` | MIT |
| [BUTSpeechFIT/speakerbeam](https://github.com/BUTSpeechFIT/speakerbeam) | `91af02c` | `egs/libri{2,3}mix/data/wav8k/min/test/map_mixture2enrollment` | BUT/NTT Software Evaluation License：仅限内部测试与评估，不得对外分发 |

原样保存在各数据集的 `source/<版本>/lists/`，sha256 见 catalog 的 `provenance.upstream`。音频来自 LibriSpeech test-clean（CC BY 4.0）。

- LibriSpeechMix 按官方 `utils/mix_wavs.py`：float64 读取，按 `int(delay × 16000)` 前补零，末尾补零对齐后直接相加，写 16 位 WAV。
- LibriMix 按官方 `create_librimix_from_metadata.py` 的 16 kHz、max、mix_clean 配方：float32 读取、乘增益、末尾补零、相加。6,000 段混音与本机已有的官方生成逐样本相同。SpeakerBeam 的列表本是 8 kHz min 的，注册 ID（`s1/<混音 ID>`）与采样率、模式无关，这里取同一配方下 16 kHz max 的源信号。
- SpeakerBeam 的 Libri2Mix 列表里有 71 条注册句与目标句是同一句 LibriSpeech（来自另一段混音、增益不同），照原样保留，记录里 `labels.enroll_same_utterance=true`。

## 不收的变体

- Libri2Mix 带噪版（mix_both，WHAM!）：只有 2023–2024 年少数论文报。
- Huang 等的 15 秒 Libri-Light 注册列表：Huang 2023、Ma 2024、Maeda 2025 用。LLM 类 TS-ASR 论文（TCP、SQ-Whisper）用的是 SpeakerBeam 列表。
- LibriCSS：没有注册式 TS-ASR 的通用测法。

## 论文数字

均已核对原文表格。LSM 指 LibriSpeechMix test-clean，单位 WER %。

| 论文（首次提交） | 注册 | LSM 1mix | LSM 2mix | LSM 3mix | Libri2Mix | Libri3Mix |
|---|---|---|---|---|---|---|
| Kanda 等，Transformer SA-ASR（[arXiv 2104.02128](https://arxiv.org/abs/2104.02128)，2021-04） | 官方 profile；SA-WER，任务不同，仅作参考 | 3.9 | 6.4 | 8.5 | — | — |
| Zhang 等，CONF-TSASR（[arXiv 2308.05218](https://arxiv.org/abs/2308.05218)，2023-08） | 官方 profile 2 句 15 秒 / 1 句 7.5 秒 | — | 5.4 / 6.3 | 7.6 / 9.0 | — | — |
| Meng 等，Whisper-SS-TTI large（[arXiv 2407.09817](https://arxiv.org/abs/2407.09817)，2024-07） | 自取 3 秒，非官方列表 | — | 6.99 | 11.4 | 7.97 | 21.97 |
| Maeda 等，TS-ASR-AD 960h（Interspeech 2025） | LSM 用官方 profile 第 1 句；LibriMix 用 Huang 列表截 5 秒（460h 模型） | 2.75 | 6.61 | 13.17 | 6.61 | 14.81 |
| TCP，CoT+RL（[arXiv 2509.15612](https://arxiv.org/abs/2509.15612)，2025-09） | SpeakerBeam 列表 | — | — | — | 4.84 | 12.23 |
| 小米 CocktailASR-1（[arXiv 2609.11274](https://arxiv.org/abs/2609.11274)，2026-09） | 参考音频 1–4 秒，测试用的列表未写明 | — | 2.90 | 4.91 | 4.11 | 12.29 |
| **AmphionASR-1.7B 正式版 `ar-r7-confgate-20261205`**（AmphionEval `run-20261209T142748Z-49bab80b`，2026-12-09） | 本表的官方列表，取前 5 秒 | **2.24** | **3.59** | **8.17** | **3.89** | **10.31** |

小米报告同一张表里，Qwen3-ASR-1.7B（不能指定说话人）是 Libri2Mix 68.75、Libri3Mix 106.04、LSM 2mix 92.17、LSM 3mix 160.82。

AmphionASR 一行用 vLLM 0.18、贪心解码、不开 MTP，与模型档案的评测条件相同。30,720 条全部有输出，整条漏识率依次为 0.69% / 1.03% / 1.50% / 1.22% / 2.12%。论文模型直接输出 LibriSpeech 格式，我们的模型输出带标点和大小写的文本。改用只转小写、去标点的简单规范化，各列高 0.12–0.16 个点，和论文的相对位置不变。

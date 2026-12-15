# tse_benchmark v3 / v3.1 / v4（AF-630，2026-12-11 / 12-14 / 12-15）

按李煦 12-11 定稿方案（`scheme-lixu-20261211.md`）从源语料重建的 TSE 评测集，取代按房间分类的 v1/v2。构建协议、参数、和方案不一样的地方及原因见 `PROTOCOL.md`。

| 版本 | 内容 | 条数 |
|---|---|---|
| `tse_benchmark@v4-20261215` | 中文合成：大 / 中 / 小重叠、轮次交替 4 类 × 干净、注册劣化、混合劣化、双劣化 4 种条件（16 个划分） | 2,400 |
| `tse_benchmark@en-v4-20261215` | 英文合成，同上 | 2,400 |
| `tse_benchmark@real-v4-20261215` | 中英真实轮次对话 × 原始、注册劣化（4 个划分），无参考目标 | 600 |

- v4（12-15）取代 v3.1 和 `real-v3-20261211`：按李煦 12-14 的要求把劣化调轻（声源到麦克风距离 ≤2 m、噪声 SNR 0–20 dB，其他不变），样本内容不变，合成干净条件、真实原始条件与上一版逐字节相同（`PROTOCOL.md` 第 6 节）。中文基线仍用英文训练的 LTR-STSE、WeSep（没有开源中文 TSE 模型），结果表已注明。
- 逐点复现（`PROTOCOL.md` 第 7 节）：用清单 + 房间响应文件 + 脚本重新生成的 v4 音频与发布的逐字节相同（`gen/repro_check.py`）；gpuRIR 的混响尾部不受种子控制，所以房间响应要随清单一起给。源音频里 Emilia2、babble、VCTK 池、SE 输出不能只靠公开语料逐点复现，开源时要附上这些派生音频（运行目录 `repro/sources.md`）。
- v3.1（12-14）取代合成部分 `v3-20261211`、`en-v3-20261211`：抽听后用 DiariZen 复核，中文 21 个、英文 38 个底样本的参考或注册段里有第二个人声（几乎都来自 Emilia2-short），换成同一来源、复核干净的语句重新生成，其余与 v3 逐字节相同（见 `PROTOCOL.md` 第 5 节、`QC.md` 第 4 节）。真实部分不变。
- 合成样本带三个音频槽：`enrollment`、`mixture`、`target_direct`（直达声对齐的干声参考，与混合音同尺度）。真实样本只有前两个。
- 合成源语句：中文 AISHELL-3、AISHELL-2 test（SE）、Emilia2-short / long；英文 VCTK、LibriSpeech test-clean、test-other（SE）、Emilia2-short / long。AISHELL-1 test、MagicData、KeSpeech、CS-Dialogue 英文筛选通过率 <30%，按方案弃用。
- 交付包在运行目录 `release/`（`README.md` 总表、`SHA256SUMS`、`speakers/` 测试说话人清单）。Emilia2 说话人来自训练数据，训练侧需按 `release/speakers/emilia2-episodes.tsv` 排除这些节目。
- 英文真实部分有 16 个 AMI dev 窗口（记录 `labels.known_overlap`），AMI dev 会议出现在 b1/beta ASR 训练数据中。

## 流程（运行目录 `data/amphiondata/tse-benchmark-v3-20261211`）

| 步骤 | 脚本 |
|---|---|
| 源语料清单 | `sources/registered.py`、`emilia_short.py`、`emilia_long.py` |
| 抽待筛语句、100 条/来源校准子集 | `gen/select_screen.py` |
| SE + 打分（DNSMOS、NISQA、ASR、WeSpeaker） | `gen/run_screen.py` → `tools/se.py`、`tools/screen.py` |
| 门槛、Emilia2 身份合并 | `gen/apply_screen.py`（`--nisqa-zh 2.6`） |
| 语句特征（VAD、LUFS、注册裁静音） | `gen/prep_pool.py` |
| 噪声池 | `gen/noise_pool.py` |
| 合成：规划 → gpuRIR → 渲染 → 自检 | `gen/build.py`（`gen/run_full.sh`），种子 20261211 |
| 真实窗口、注册候选、diarization、ASR 一致、漏音 | `real/*.py`、`real/*.sh` |
| 真实终选与注册劣化渲染 | `gen/real_build.py` |
| 登记 | `gen/register_v3.py` |
| 评测（对齐 LTR）、基线、抽听包 | `eval/evaluate_tse.py`、`gen/run_eval.sh`、`gen/run_baselines.sh`、`gen/listen_pack.py` |
| 基线推理（LTR-STSE 560 ms、WeSep） | `baselines/run_ltr.py`、`baselines/run_wesep.py`（环境见 `baselines/README.md`） |
| 基线结果表 | `gen/summarize.py` → `RESULTS.md` |
| 质检报告、说话人清单 | `gen/qc_report.py` → `QC.md`；`gen/speaker_lists.py` → 运行目录 `release/speakers/` |
| 抽听（12-14：自动检查 720 条 + 模型听每格 1 条）与复核 | `gen/listen_auto.py`、`gen/codex_listen.py`、`gen/listen_verify.py`（DiariZen：`real/diarize.py`） |
| v3.1：替换含第二个人声的底样本、登记（相同文件引用 v3） | `gen/build.py replan`（种子 `20261211-r2`）、`gen/register_v3.py --reuse-version` |
| v4：劣化调轻（合成重摆声源、SNR +5 dB；真实注册劣化重做） | `gen/build.py regrade`（种子 `20261215`）、`gen/real_regrade.py` |
| v4 基线（只跑变化的条目，其余沿用 v3.1） | `gen/eval_prep_v4.py`、`eval/run_v4.sh` |
| 逐点复现验证、源音频审计 | `gen/repro_check.py`；`repro/`（`sources.md` 及测试脚本） |
| AF-630 第 3 点小试：gpt-6.3 能否处理 / 核验真实会议分离 | `pilot33/pilot.py`、`pilot33/README.md` |

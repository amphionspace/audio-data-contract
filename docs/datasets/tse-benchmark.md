# 目标说话人提取（TSE）评测集 tse_benchmark

目标说话人提取（TSE）的评测集：输入混合音和注册音频，输出目标说话人的声音。由 ts-asr-benchmark 的生成器、说话人池和真实录音构建（Flow AF-630）。只用于评测，不进训练。

## 分类

每条样本按目标说话人所处的声学环境只归一类（`labels.group`，同 `labels.scene`）。前四个房间类的参数取自 RealSSA-Sim（Falcon，arXiv 2610.32749，表 11）；“近讲”是另加的，因为手机、耳麦近讲是我们数据和产品里最多的场景。

| 类别 | 说明 | 合成参数 | 真实录音 |
|---|---|---|---|
| `near` 近讲 | 手机、耳麦或贴近麦克风说话，几乎没有混响；干扰人也在近处；背景是室内噪声 | 不过房间响应；MUSAN 噪声 / FSD50K 事件声，SNR 10–20 dB；干扰人比目标低 0–6 dB | zh：RAMC 手机通话、AliMeeting 耳麦混音；en：ICSI 耳麦混音 |
| `small` 小房间 | 会议室、办公室，混响时间约 0.3–0.6 s，所有人都在 1.5 m 内 | 4–6 × 3–5 × 2.5–3 m；MUSAN 噪声 / FSD50K 事件声，SNR 5–15 dB；干扰人低 2–5 dB | zh：AliMeeting、AISHELL-4；en：AMI、NOTSOFAR-1 |
| `medium` 中房间 | 客厅、厨房、餐厅等，混响约 0.5–0.9 s，开始有远处人声 | 8–15 × 8–12 × 3–4 m，说话人 1.0–2.5 m；背景人声 / MUSAN 音乐，SNR 5–10 dB；干扰人低 2–8 dB | en：CHiME-6、DiPCo 家庭聚餐；zh 没有 |
| `large` 大房间 | 食堂、大厅、教室，混响 ≥1 s，远处人声多 | 20–40 × 15–30 × 4–8 m，RT60 1.0–2.0 s，说话人 1.0–3.0 m；背景人声 / FSD50K 人群声，SNR 2–8 dB；干扰人低 2–8 dB | 无 |
| `outdoor` 室外 | 街道、公园，几乎没有混响，环境噪声大 | 50 × 50 × 20 m、吸声 0.99；说话人 1.0–4.0 m；交通噪声，SNR −2–5 dB；干扰人低 2–15 dB | 无 |

- 真实会议室统一归“小房间”，对应 RealSSA 的 small meeting。AISHELL-4 最大的会议室约 105 m²，超出这一档，但语料没有逐间的房间参数，没法再细分。
- 噪声大小不单独成类，见 `labels.snr_db`。

## 版本

| 版本 | 内容 | 干净目标 |
|---|---|---|
| `v1-20261209` | 中文合成 | 有：`target_reverb`、`target_direct` |
| `en-v1-20261209` | 英文合成 | 有 |
| `real-v1-20261209` | 中英文真实录音（沿用 ts_asr_real / ts_asr_nearfar 的音频和转写） | 无 |

每类、每种语言约 400 条目标在场（`kind: pos`）和 100 条目标缺席（`kind: neg`）样本，真实录音不够的部分用合成补齐。

## 构建规则

- **同一房间**：一条合成样本里，目标和所有干扰人都在同一个房间。
  - 房间大小、RT60、麦克风高度（1.2–1.8 m）、说话人高度（1.0–1.9 m）和距离按上表抽取。
  - 房间响应在渲染时用镜像源法（pyroomacoustics）计算，并按目标那条响应的实测 RT60（Schroeder T20 外推）校准到计划值的 ±10%。
  - 实测值见 `labels.rt60_s`；房间、麦克风和各人位置见 `metadata.room`。
- **重叠段最多 2 人同时说话**（`max_talkers: 2`）。会造成第 3 人同时说话的干扰人语句整句去掉；背景人声（babble、人群声）不算说话人。不重叠的地方可以有更多人轮流说。
- **目标说话人**：只取干净录音，zh 用 AISHELL-3、AISHELL-1 test，en 用 VCTK、LibriSpeech test-clean。干扰人取全部测试池（zh 另含 KeSpeech、MagicData、AISHELL-2；en 另含 LibriSpeech test-other、CS-Dialogue）。
- **不重复**：每段混合音只出现一次；同一句目标语句只进一条样本（`unique_target_utterances`，抽到用过的语句就重抽）。
- **注册音频**：存同一说话人 10 秒干净语音（客户端取前 5 秒），不用混合音里的语句，带与混合音同一类的底噪。
- **干净目标参考**（目标在场的合成样本）：
  - `target_reverb`：经房间响应的目标，与混合音里的目标逐点相同（同样的增益和整段缩放），不含噪声和底噪；
  - `target_direct`：同一目标只保留直达声，时延与缩放同上；
  - 近讲类两份相同，都是干声。
- **真实录音**的挑选规则：
  - 只留注册来自同一视角（远场配远场、耳麦配耳麦）、不含他人声的原始变体；
  - 目标在场的窗口目标语音 ≥2 秒；任意时刻最多 2 人同时说话（按标注语句边界）；
  - 同一录音里选中的时间段互不重叠，所以同一段话不会以近讲和远场各出现一次；
  - 中文每个目标说话人每类最多 8 条。英文语料只有 8–16 位测试说话人，不设上限。

## 质检（2026-12-09）

| 类别 | zh 合成 在场 / 缺席 | en 合成 在场 / 缺席 | 实测 RT60（p10 / 中位 / p90，s） | 目标距离中位（m） | 输入 SI-SDR 中位（对 target_reverb，dB） |
|---|---|---|---|---|---|
| near | 200 / 50 | 300 / 76 | — | — | 0.7（zh）/ 1.0（en） |
| small | 200 / 50 | 224 / 52 | 0.32 / 0.48 / 0.59 | 0.93 | 0.3 / 0.4 |
| medium | 400 / 100 | 326 / 72 | 0.54 / 0.67 / 0.83 | 1.70 | 1.2 / 1.0 |
| large | 400 / 100 | 400 / 100 | 1.08 / 1.45 / 1.86 | 2.0 | −0.1 / −0.1 |
| outdoor | 400 / 100 | 400 / 100 | 约 0.01 | 2.4 | −1.1 / −1.2 |

- 两个合成版本都没有重复的混合音，目标语句没有重复使用；所有样本任意时刻最多 2 人同时说话。
- 只放目标时，混合音与 `target_reverb` 逐点相同；混合音减去 `target_reverb` 后，剩余部分与目标的相关系数 <0.005。
- 用改动后的代码按原有配方（`recipe.yaml`）重新生成 5 个划分，结果与改动前的代码逐字节相同（20/20）。
- 真实录音 947 条：混合音没有重复，音频索引里的 1,624 个文件都在。
- 真实录音的目标在场 / 缺席：
  - zh：near 200 / 50，small 200 / 50；
  - en：near 97 / 24，small 176 / 48，medium 74 / 28。

## 评测

amphion-eval 登记为 `tse/tse-benchmark@v1-20261209`（中文）和 `tse/tse-benchmark-en@v1-20261209`（英文），用 `ae amphion-tse extract` 评测（worker 协议和指标见 amphion-eval 的 `docs/amphion_tse.md`）：

- 合成样本全部收录：目标在场算输出对 `target_reverb` / `target_direct` 的 SI-SDR 和比混合音的提高（SI-SDRi）；目标缺席算输出相对混合音的电平（dB）和压到 −20 dB 以下的比例。
- 真实录音只收目标缺席的切片（中文 100 条、英文 100 条）。目标在场的真实录音没有干净目标，要接下游识别才能评，暂不收。
- 原样返回混合音的对照：SI-SDRi 0 dB，目标缺席电平 0 dB。

## 构建命令

```bash
# 合成部分（zh / en），需要 pyroomacoustics
uv run --extra preparation --with pyroomacoustics --with pyyaml python scripts/ts_benchmark/build.py \
    --recipe scripts/ts_benchmark/recipe-tse.yaml --roots /workspace/data/registry/roots.json --workers 28 \
    --noise-cache /workspace/data/datasets/ts_asr_benchmark/source/v4-20261022/noise \
    --rir-cache /workspace/data/datasets/ts_asr_benchmark/source/v4-20261022/rir
# 英文：recipe-tse-en.yaml，--noise-cache 换成 ts_asr_benchmark/source/en-v1-20261031/noise
```

真实录音部分的挑选和登记脚本见 `scripts/run_records/tse-benchmark-20261209/`。

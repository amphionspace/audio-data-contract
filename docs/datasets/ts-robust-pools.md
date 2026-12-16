# 目标说话人训练的素材池

训练目标说话人 ASR（TS-ASR）时，在线混合需要「别人的声音」「没有人声的声音」「多句场景」和「真实噪声、房间响应」。这些素材登记为下面五份数据。它们只用于训练；评测用 [ts_asr_benchmark](ts-benchmark.md)，两边的说话人和噪声互不重叠（见最后一节）。

| 数据 | 版本 | 内容 | 规模 |
| --- | --- | --- | --- |
| `ts_interference_pool` | `v3-20261018`（`v2-20261016` 同内容读 m4a；`v1-20261015` 为首版） | 干扰人：单人语音片段，按偏移取自源文件；Emilia2 片段读 Lance | zh 32 万条 389 h、en 20 万条 268 h |
| `ts_nonspeech_pool` | `v1-20261016` | 没有人声的噪声和音乐，转写为空 | 4.8 万条 65.7 h |
| `ts_scene_pool` | `v2-20261016`；`hard-20261016`；`multi-20261017` | 多句场景：alternate / burst / short；相近声音版；目标说多句的并行版（full，含缺席孪生） | v2：zh 15 万条、en 10 万条；hard：zh 4 万条、en 2.5 万条；multi：zh 12 万条、en 4 万条 |
| `ts_real_train` | `v1-20261017`；`v2-20261018`；`en-v1-20261101`（ami 24,054、icsi 3,416、notsofar 2,372、dipco 432 条，及 `-utts`） | 真实会议窗口（训练划分），在场与缺席成对。v1 按 1 / 2 / 3+ 人分档；v2 以目标为锚开窗、按重叠比例分档，带窗口内每句的时间戳 | v1：9.1 万条（alimeeting 2.5 万、aishell4 3.0 万、ramc 3.7 万）；v2：8.4 万条（alimeeting 4.2 万、aishell4 3.0 万、ramc 1.2 万） |
| `babble_noise_train` | `v1-20261017` | 合成背景人声（babble）训练划分，可作噪声或空目标 | zh、en 各 2,600 条，30 秒 |
| `dns5_noise_train` | `v1-20261016` | DNS5 的 AudioSet 和 Freesound 噪声，以及模拟房间响应 | 见下 |
| `audioset_road_traffic` | `legacy-20260804` | 道路交通噪声（早已登记，这里只说明用法） | 10.9 万条 299 h |

训练配置里的用法见 open-audio-llm 的 `train-data-v3-scene.yaml`（`interference_sources`、`nonspeech_sources`、`noise_sources`、`rir_sources` 和 `ts_scene_pool` 的 `online_mix`）。

## 格式

前三份是 `records` + `audio_index`：记录里的片段指向源文件的一段（`cut_id`、`start`、`duration`），不复制音频；`audio_index` 给出源文件位置。三份都建了 Lance 记录索引（`record_index`，映射 1.2），`check-registration --require-record-index` 通过。`dns5_noise_train` 是 Lhotse 录音清单，音频是登记目录下的 FLAC / WAV。

## ts_interference_pool

在线混合里叠加的「别人」。片段 1–15 s，按来源限量：

| 来源 | 限量 | 条数 |
| --- | --- | --- |
| Emilia2 short（zh / en） | 每个源视频 ≤15 条，不测质量 | 15 万 / 10 万 |
| KeSpeech | 每人 ≤40 条 | 9 万 |
| WenetSpeech youtube / podcast | 每个来源 ≤10 条 | 各 4 万 |
| Common Voice en | 每人 ≤20 条 | 5 万 |
| GigaSpeech | 每个来源 ≤10 条 | 5 万 |

- 排除 AISHELL-2 和 LibriSpeech：AISHELLMix、LibriMix 的目标说话人来自这两个语料，干扰人再取它们会让目标和干扰人出现在同一说话人里。
- 质量门槛只留 `voiced_ratio ≥ 0.5` 和响度 ≥ −50 dBFS（Emilia2 不测）；`loudness_dbfs`、`clip_ratio`、`voiced_ratio` 写在记录 `metadata`，进了 Lance 索引的质量列。
- `speaker` 只有 KeSpeech 和 Common Voice 有真实标签；其余来源用 `source_group`（源视频或来源分组）近似同一人。

`v3-20261018` 与 v2 是同一批记录、同样的记录 ID，只改 Emilia2 short 片段的读法：v2 指向 `emilia2/m4a-128k/.../<short ID>_spk<N>.m4a`，每次都要起 ffmpeg 解码；v3 指向 `emilia2@tts-unified-v0.1`（Lance）里同一条 standalone short（按上游 short ID，即 Lance `source_key`，并核对文件名），记录的 `ref` 是 `emilia2 / tts-unified-v0.1 / train / <sample_id>`，`metadata` 加 `duration` 和原 `source_cut_id`。Lance 表里存的是同一个 FFmpeg 7.0.2 的完整解码（FLAC PCM16、原采样率），抽查 40 条与 m4a 解码的 SNR ≥ 66.7 dB。Lance 中缺失 1 条 zh 片段，已去掉（`report.json`）。v3 只有 `records` + `audio_index`（其余来源的源文件），没有建 Lance 记录索引；训练端按记录读池，不用它。读取需要 open-audio-llm 的干扰人池支持指向 Lance 发布的记录。另外，v2 的 `audio_index` 把这批单声道 m4a 记成 2 声道（取自文件头），训练按均值下混，不影响结果。

## ts_nonspeech_pool

转写为空（`task = asr`，`target = ""`）的噪声和音乐片段，用于让普通 ASR 在没有人声时输出空。来源 MUSAN 噪声和音乐各 2.4 万条，时长在 0.3–26 s 之间对数均匀。电平在训练时抽取（配置里 `nonspeech: {level_dbfs: [...]}`）。

不含 WHAM：它录自咖啡馆和酒吧，里面有听得出内容的人声，不能当作「没有人声」。

### S2 划分（s2-split-20261216 无语音、s2-split-20261215 远讲）

`ts_nonspeech_pool@s2-split-20261216` 和 `asr_distant_talk_pool@s2-split-20261215` 给 AmphionLive 下一代 S2 用（Flow AF-795 / AF-894）。每个声源一个训练划分、一个留出划分，留出供 G2 按声源分层判误输出和误拒识。无语音新版在 `s2-split-20261215` 基础上加回中文背景人声，其他声源划分不变。配方只选一个版本，已排除清理名单中的记录。

| 声源 | 训练 | 留出 | 清理 |
|---|---|---|---|
| MUSAN 噪声 `musan_noise_*` | 21,541 条 / 24.9 h | 552 条 / 92 个文件 | 去掉两个引擎听出字的 13 段及其 2 个文件 |
| MUSAN 纯器乐 `musan_music_*` | 13,786 条 / 21.9 h | 516 条 / 43 个文件 | 只用没被任何名单标过的文件：去掉含可懂唱词片段的 232 个文件、整文件判为有成句人声的 182 个文件 |
| 英文背景人声 `babble_en_*` | 10,378 条 / 16.3 h | 596 条 / 300 段渲染 | 去掉引擎听出词的 466 段 |
| 中文背景人声 `babble_zh_*` | 8,229 条 / 12.5 h | 560 条 / 295 段渲染 | 去掉引擎听出词的 2,854 段 |
| 人声事件 `events_*` | 2,331 条 / 3.2 h | 259 条 / 72 个上传者 | 已过双引擎检查 |
| 听得清的远处说话 `text_zh_*` / `text_en_*`（目标是原转写） | 3,993 条 / 11.3 h、447 条 / 1.2 h | 456 条 / 32 个场次、107 条 / 2 个会议 | 两个引擎都接近原转写 |

- 留出按来源组划分（MUSAN 文件、背景人声渲染、Freesound 上传者、RAMC 场次、ICSI 会议），同一组不会同时出现在训练和留出里。按种子哈希顺序取组，直到覆盖该声源 10% 的记录；无语音的留出超过 500 条时每组等量截断，被截掉的记录两边都不用。
- 事件留出组的上传者在 `fsd50k@single-event-train-20261215` 里还有 749 条，名单是 `exclude-fsd50k-single-event-train.txt`，S2 事件题训练用 `exclude_records` 排除。
- 没有声明全局 `provenance.holdout`：这些留出只供 S2 选模，声明后会让以后所有声明同一来源键的训练自动丢掉这些组。
- 不含数字静音和底噪，训练时生成。
- 中文背景人声来自 `babble_noise_train@v2-20261024` 的 AISHELL-2 和 KeSpeech 训练录音。3,000 段渲染均混有 KeSpeech，其 [许可第 2 条](https://github.com/KeSpeech/KeSpeech/blob/main/dataset_license.md) 写明 “you have no rights to make Adaptations on this datasets”。
- 其他无语音源包括 MUSAN CC BY 4.0、FSD50K CC0 / CC BY 3.0、LibriSpeech CC BY 4.0、SLR28 Apache 2.0。远讲中文来自 MagicData-RAMC（CC BY-NC-ND 4.0），**仅研究用途**，渲染结果只能内部使用。

## ts_scene_pool

每条记录给出一个场景里的全部语句，加载时只负责放到时间线上，混响、电平、噪声底仍在训练时随机。三种模式对应评测集的同名时机：

| 模式 | 做法 |
| --- | --- |
| `alternate` | 目标说 1–2 句，与 2–6 个其他说话人轮流，句间 0.2–1 s，互不重叠 |
| `burst` | 1–6 个其他说话人各连续说 2–4 句（间隔 0–0.5 s），目标夹在中间 |
| `short` | 0.8–2.5 s 的短目标（英文 ≤3.5 s），夹在 1–5 个其他说话人的话里 |

- 说话人来自带真实说话人标签的语料，经 Lance 记录索引按说话人取多句：zh 目标为 AISHELL-2，其他说话人为 AISHELL-2 和 KeSpeech；en 目标为 LibriSpeech，其他说话人为 LibriSpeech 和 Common Voice。均取 train 划分。
- 其他说话人彼此不同，也不同于目标；注册音频是目标说话人的另一句。
- 场景总长有上限（alternate 30 s、burst 22 s、short 14 s，含间隔），超出的重抽。`metadata.scene` 里是 `mode`、`targets`（含文本）、`enrollment`、`interferers`；`target` 是目标语句按时间顺序拼接的文本，中文直接拼，英文用空格。
- 实测（训练加载器抽样）：burst、short 的目标重叠率中位 1.0，alternate 中位 0。

### 相近声音版（hard-20261016）

对应评测集的 `abs-hard`（目标缺席但有相近的声音）和目标在场时有相近声音干扰。每条记录里其他说话人的第一位是目标的相近说话人，取自说话人向量余弦最近邻的前 10 名之一（按排名挑，不设阈值：不同语料的最佳阈值差到 0.33–0.60，固定阈值会在各语料里选出不同的东西）。

- `absent`（约 55%）：注册音频是 A，场景里只有相近的 B 和其他人，转写为空，`labels.target_present = false`；几何是 alternate 或 burst。
- `present`（约 45%）：目标 A 说话，相近的 B 同时在场，几何是 alternate、burst 或 short。
- 说话人向量用 ERes2NetV2：每个说话人取 4 句 2–8 s 的语句的归一化向量均值。候选包含目标语料外的 KeSpeech（随机 6000 位）和 Common Voice en（随机 6000 位）。最近邻表和向量在 `datasets/ts_scene_pool/source/speaker-neighbors-20261016/`（`neighbors.json`、`embeddings.npz`、`report.json`），生成脚本 `scripts/ts_robust/speaker_neighbors.py`。
- 最相近一位的余弦中位数：zh 0.69（p10–p90：0.62–0.77），en 0.74（0.67–0.79）。这是 ERes2NetV2 的尺度，评测集的 `hard_cosine`（0.53）用的是 ECAPA，两个数不能直接比。
- `labels.hard_cosine` 记录该相近说话人与目标的余弦。

### 多句目标版（multi-20261017）

对应评测集 ts_asr_benchmark 的基础场景：目标说 2–5 句，其他说话人（1–4 个）各自按自己的节奏说话，目标的几句被别人的话打断或盖住。checkpoint-7000 在这类评测样本上删除率从约 10% 涨到 26%–34%，而训练的场景池里目标说两句的样本只占约 1.3%（见 open-audio-llm 的 `docs/experiments/2026-10-17-ts-v7-data/plan.md`）。

| 项 | 做法 |
| --- | --- |
| 模式 | `full`：并行轨道，目标和每个其他说话人各一条，起点在加载时随机错开；记录里写 `target_gap` 和 `interferers[].gap`（说话人自己两句之间的停顿范围，秒） |
| 目标句数 | 2 / 3 / 4 / 5 句，概率 0.4 / 0.3 / 0.2 / 0.1；每句 1.5–9 秒；参考文本是各句按时间顺序拼接 |
| 其他说话人 | 1 / 2 / 3 / 4 个，概率 0.3 / 0.3 / 0.25 / 0.15；每人的轨道长度约为目标轨道的 0.7–1.3 倍，最多 6 句 |
| 停顿 | 四档：0.2–1 s（两档权重）、1–3 s、2.5–6 s，和评测集的发言间隙一致；每个说话人各抽一档 |
| 场景长度 | 以最大停顿计不超过 32 s；实际窗口 p50 约 15 s，p90 约 24 s |
| 缺席孪生 | 约 26% 的记录是孪生：同一批语句和停顿，目标的语句变成另一个干扰人的，注册人换成场景外的另一位（一半取目标的近邻声音，一半随机），转写为空；孪生对共用 `labels.pair`，`labels.twin_enrollment` 为 `near` 或 `random` |
| 说话人与语料 | 同 v2：zh 目标取 AISHELL-2，其他说话人取 AISHELL-2 与 KeSpeech；en 目标取 LibriSpeech，其他取 LibriSpeech 与 Common Voice；均为 train 划分 |
| 规模 | zh 12 万条（含孪生 3.1 万）、en 4 万条（含孪生 1.0 万） |

加载需要训练端支持 `full` 模式（open-audio-llm PR #60）：`build_scene` 按记录里的停顿范围拼接，`scene_seconds` 用同样的上界给采样器估长度。生成命令：

    python build_ts_scene_pool.py --output-dir DIR --version multi-20261017 --multi --neighbors FILE --zh 120000 --en 40000

### 英文口音目标版（cvaccent-* / csd-*，2026-11-01）

10.28 版本在英文目标说话人评测集（ts-asr-benchmark-en）上，VCTK 带口音的目标有 13.8% 被判成缺席（苏格兰、爱尔兰、加拿大口音约 20%，短目标 27%），LibriSpeech 目标只有 1.8%；CS-Dialogue（中国人说英语）词错率 44.6%。训练里的英文目标 63% 是 LibriSpeech 有声书朗读。这两组场景池换上带口音的英文目标，场景做法与 MagicData 系列一致（多句带孪生、轮流带孪生、相近声音、交接），另加短句单人版（solo）：

| 系列 | 目标说话人 | 其他说话人 |
| --- | --- | --- |
| `cvaccent-*` | Common Voice 英文 train 中填写了口音的说话人（至少 6 句 1–8 秒），按口音组抽取：每组占比为说话人数的平方根，单组不超过 15%（按人数美国 52%、英格兰 16%）。文本、清洗通过标记和口音取自双引擎清洗清单（`common_voice_en@icefall-20260908` 的 `clean_supervisions`，见 [cv-en-cleaning.md](cv-en-cleaning.md)），未通过的句子不用 | 一半同一批口音说话人，一半 LibriSpeech |
| `csd-*` | CS-Dialogue 英文 train 的 140 位说话人；含 `<NPS/>`（旁人说话）或 `**`（听不清）的句子不用，其余标签（`<FIL/>` 等）去掉，与评测集一致 | 一半 CS-Dialogue，Common Voice 口音说话人与 LibriSpeech 各四分之一 |

- 口音组：Common Voice 的预设选项（美国、英格兰、苏格兰、爱尔兰、威尔士、加拿大、澳新、南亚、南部非洲、加勒比、东南亚、香港）加少量含义明确的自填答案（如 Northern Irish）；只有自填答案的归 `other`（多为德、俄、波兰等非母语口音）；同时填了两个组的说话人不用。CS-Dialogue 说话人记为 `mandarin_l1`。
- `labels.accent` 记录注册人的口音组；孪生样本的注册人与目标同语料、按同样的口音占比抽取，注册音频的语料和口音都不能用来区分在场与缺席。
- 相近声音：`speaker_neighbors.py --en-accents` 对全部口音说话人和 CS-Dialogue 说话人求 ERes2NetV2 最近邻，候选限于该池会抽到的语料（cvaccent：LibriSpeech、Common Voice；csd：再加 CS-Dialogue）。
- 与评测集互不重叠：三份语料的 dev / test 说话人在生成时剔除（`HELD_OUT_SPEAKERS`，按说话人 ID 核对过 train 与 dev / test 没有共同说话人）；不使用 VCTK。`qc_ts_scene_pool.py` 逐条核对说话人、语句、音频范围和文本。

## dns5_noise_train

DNS5 噪声包里的 AudioSet 和 Freesound 噪声（16 kHz 单声道 FLAC，≤30 s，RMS 归一到 −30 dBFS，与评测集的噪声同样处理），以及模拟房间响应。split：

| split | 内容 |
| --- | --- |
| `audioset`、`freesound` | 全部噪声片段 |
| `stationary` | 电平稳定（0.5 s 帧电平标准差 <3 dB 且无突出事件）的片段，适合做噪声底 |
| `rir` | `impulse_responses_000` 里的模拟房间响应，保留原电平 |

录音的 `custom` 记录 `stationary`、`level_std_db`、`peak_over_median_db`。提取脚本 `scripts/ts_robust/prepare_training_noise.py`，按流式读取，不解压整个压缩包。

## ts_real_train

评测集 ts_asr_real 的真实对话窗口用官方测试划分；这里用同样的方法在 **train 划分**上切窗口：AliMeeting 远场（`alimeeting_sdm@icefall-20260908`）、AISHELL-4（`aishell4@icefall-20260908`）、MagicData-RAMC 手机通话（`magicdata_ramc@icefall-20260908`）。8–22 秒、由完整语句组成，窗口之间不重叠，说话人数分 `1spk`、`2spk`、`3plus` 三档，每个语料每档最多 1 万个窗口（`labels.bucket`）。

- 每个窗口一对样本，音频相同：目标在场（窗口里说话不少于 1 秒的一位，注册取窗口外同一录音的另一句，3–6 秒）和目标缺席（同一录音里没在窗口说话的另一人；没有则取其他录音，`labels.absent_source` 记录是哪一种）。同一对共用 `labels.pair`。
- 为什么另做：现有的会议 `train_neg`（`turn-taking-20261014`）窗口里总有 2–3 个说话人，没有「窗口里只有另一个人在说话」的样本，而评测的真实缺席误输出最高的正是 1 人窗口（AISHELL-4：checkpoint-7000 为 26%）；它们还把 8 路麦克风取平均，评测读第 0 声道。
- 声道：每个槽位的引用写 `channel: 0`，加载器只读第 0 声道，与评测一致；音频索引里的 `channels` 是文件真实声道数。
- 记录是长录音上的片段，不复制音频；规模：alimeeting 2.5 万条（含 1 人窗口 1,395 个）、aishell4 3.0 万条（2,618 个）、ramc 3.7 万条（8,324 个）。ramc 是两人通话，2 人窗口里没有缺席的人，缺席样本取其他通话的说话人。
- 与评测互不重叠：评测用官方测试划分的录音，这里用 train 划分。生成脚本 `scripts/ts_robust/build_ts_real_train.py`。

**`v2-20261018`（`--recipe v2`）：重叠窗口。** v1 的窗口要求所有人的语句完整，重叠多的段落几乎都切不进来；v2 改用 ts_asr_real `overlap-v1-20261017` 的开窗方法，用于训练个人 VAD 这类需要逐帧标签、要见到重叠的模型。

- 以目标为锚：窗口从目标某句前 0–4 秒开到其后 8–22 秒（不超过 26 秒），目标的语句完整，别人的语句截到窗口边界（`window_utts` 里标 `clipped`）。
- 按目标语音被别人盖住的比例分档（`labels.overlap_bucket`）：`o0` ≤5%、`o20` 5–20%、`o50` 20–50%、`o100` >50%。每档配额：alimeeting 3,000 / 4,000 / 6,000 / 8,000，aishell4 各 4,000（`o100` 只凑到 2,959，与已选窗口重叠过半的窗口被跳过），ramc 只有 `o0` 6,000（标注没有重叠）。
- `metadata.window_utts`：窗口内每句的说话人、相对窗口起点的起止和文本，格式同 ts_asr_real，可直接生成逐帧的目标 / 他人活动标签。
- 去掉含 dev / test 说话人的录音（ramc 14 段，alimeeting、aishell4 没有），评测和选模的说话人不进训练。
- 其余同 v1：成对样本、注册取同一录音窗口外的另一句、`channel: 0`、不复制音频。

**`en-v1-20261101`：英文真实会议窗口。** 英文评测 ts_asr_real `en-v2-20261031` 的真实缺席误输出远高于中文，而训练里英文真实录音的缺席样本很少。这一版用英文评测的读取和清洗规则（`scripts/ts_real/english.py`），在评测不用的划分上按 v1 的方法切窗口。

- 来源（一个语料一个划分）：`ami`：`ami_sdm@icefall-20260908` train，单远场麦 Array1-01；`notsofar`：`notsofar_sdm@icefall-20260908` train 与 dev（240825.1_train、_dev1），每场会议随机取一台单通道设备；`dipco`：`dipco@zenodo-8122551-20261023` dev（S02、S04、S05、S09、S10），远场设备通道 1，时间轴按近讲麦对齐到远场文件；`icsi`：`icsi@modelscope-argmaxinc-20261025` 中 lhotse train 划分的会议，官方近讲耳麦混音（镜像把音频存在 parquet 里，写成 WAV 放在 `source/en-v1-20261101/icsi/`）。
- 与评测互不重叠：评测用的 AMI test、NOTSOFAR-1 eval、DiPCo eval、ICSI test（Bmr013、Bmr018、Bro021）以及 AMI dev、ICSI dev（Bmr021、Bns001）的会议都不用；含这些划分说话人的录音也去掉（ICSI 说话人跨会议重复，只剩 11 场 Bed 会议；AMI、NOTSOFAR、DiPCo 本来就不重叠）。检查结果写在 `report.json` 的 `heldout`。
- 不含 CHiME-6：评测按每句所在房间取该房间的参考阵列，房间信息只在 dev / eval 的标注里有，train 标注没有，窗口对不上听得见说话人的阵列（CHiME-6 train 已经通过 `chime6@turn-taking-20261014` 进入训练）。
- 窗口同 v1：8–22 秒、由完整语句组成、窗口之间不重叠，按说话人数分 `1spk`、`2spk`、`3plus`，用尽所有可用窗口（不设配额）。目标在窗口内各句须都有完整转写（含听不清、外语、被消音、数字朗读的语句算作有人说话，但不作目标、不作注册），且去掉语气词后还有词；参考文本为目标各句按时间顺序用空格拼接，保留原标注的大小写（AMI 为全大写，与现有 AMI 训练集一致）。
- 注册同 v1：窗口外同一录音的另一句，3–6 秒，被他人重叠不超过 20%，前 5 秒内他人说话少于 0.3 秒。缺席样本先取同一录音里没在窗口说话的人；没有时取其他录音的说话人，且此人不在窗口里说话（英文语料的说话人编号跨会议重复）。
- 声纹核对：每条注册都过英文评测的声纹核对（`scripts/ts_real/voice_check.py`，WeSpeaker ECAPA-TDNN512-LM）——注册与本人在该录音其他语句的平均声纹比与其他每个人都更像（NOTSOFAR、DiPCo 用近讲麦之和，其余用记录所读的通道）；不过的换一句（`metadata.enrollment_replaced`），换不到就丢掉这一对，结果在 `metadata.enroll_voice_check`。没有沿用 v3 按分位数定阈值的做法：远场多人窗口里正负两组余弦重叠很大，那样会丢掉 AMI 27%、NOTSOFAR 46% 的样本对，远多于人工标注的错标。
- 记录自带 `metadata.window_utts`（窗口内每句的说话人、相对起止、文本，无转写的语句标 `excluded`）与 `metadata.target_speaker`，`-utts` 版按 `keep` 复核派生。生成脚本 `scripts/ts_robust/build_ts_real_train_en.py`。

## babble_noise_train

`babble_noise_synth` 的 zh、en 训练划分（每种语言 2,600 条，每条 30 秒，5–20 位说话人同时说话）。原数据集只登记了源目录和 manifest，训练加载器读不了，这里写成 Lhotse 录音清单，可以放进 `noise_sources`（叠加在目标说话人场景上）或 `nonspeech_sources`（空目标）。评测的 babble 来自 dev / test 说话人，与训练说话人互不重叠。脚本 `scripts/ts_robust/register_babble_noise.py`。

## 与评测集互不重叠

- **说话人**：评测集的说话人只来自各语料的官方 test 划分（AISHELL-1/3 test、KeSpeech test、MagicData test、AISHELL-2 test）；这里的目标说话人和其他说话人取 train 划分。
- **DNS5 噪声**：评测集取每个压缩包里最先出现的 80 个可用片段；训练跳过它们（按评测集 `noise/manifest.json` 的片段 ID 排除）。
- **DNS5 房间响应**：评测集取文件名哈希最小的 300 个；训练取哈希排序之后的，按同一个键排序，因此划分是精确的。
- **道路交通噪声**：评测集从整个 `audioset_road_traffic` 随机抽片段，没有单独划出训练部分，所以训练和评测可能用到同一条交通录音。这是噪声类型的重叠，不是说话人或语句的重叠；评测每条样本只抽一段，用到的录音只占整个池的一小部分。

## 生成脚本

`scripts/ts_robust/`：`build_interference_pool.py`、`build_interference_pool_v3.py`、`build_nonspeech_pool.py`、`build_ts_scene_pool.py`、`qc_ts_scene_pool.py`（登记前检查场景池）、`speaker_neighbors.py`、`prepare_training_noise.py`、`register_training_noise.py`、`register_records_pool.py`（把 `records` + `audio_index` 版本写成声明）、`build_ts_real_train.py`、`register_babble_noise.py`。登记后用 `build-record-index --register` 建索引。S2 划分的脚本是 `scripts/s2/build_nonspeech_split.py`。

# 数据版本明细

[数据总览](data-overview.md)中每个数据集的展开：各已登记版本的时长、口径、COS 地址和说明。

- 时长单位为小时。不同版本、子集和标注片段可能重叠，不相加为总量。
- 口径：已登记为各顶层划分时长之和或发布方总时长；估算为名义时长；部分划分为只有部分划分登记了时长；过滤前不能当作清洗后时长；参考表数字未核实当前文件与划分覆盖。
- 已被合并版本取代（`superseded_by`）的旧版本不再列出，仍可按原 ID 和版本解析。
- 任务是各版本能力的并集，具体版本和划分以链接内声明为准。标点、热词和文件哈希校验都不能单独证明做过内容清洗。

COS 列：

- 快照 20260914：`cos://amphion-audio-backup-1373259071/audio-data-contract/v1/full-catalog-20260914/`
- 快照 20260918：`cos://amphion-audio-backup-1373259071/audio-data-contract/v1/batches/dingqiao-meeting-20260918/`
- 快照 20260921：`cos://amphion-audio-backup-1373259071/audio-data-contract/v1/batches/police-v6-acceptance-205-20260921/`
- 快照内的文件按内容去重分批存放，要用 [cos_restore.py](../guides/cos-restore.md) 按版本取回；快照只表示该版本纳入了这次同步，文件是否已上传以 `locate` 结果为准。
- 其他地址是桶内目录，可直接 `ab pull`（备份桶 = `amphion-audio-backup-1373259071`、TTS 桶 = `amphion-tts-data-1373259071`）。标“原始数据”的是登记版本所依据的原始文件，取回后还要按来源说明处理。
- 没有：仓库里没有 COS 记录；“部分版本：”表示只有部分版本有。

## 英文数据

### afrispeech_dialog

非洲口音英语双人对话（含模拟问诊）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [afrispeech_dialog@hf-1beaa0501f76](../../catalog/afrispeech_dialog.yaml#L1) | 7.0 | 已登记 | 没有 |

- `afrispeech_dialog@hf-1beaa0501f76`：Intron Health 的 AfriSpeech-Dialog v1（NAACL 2025）：尼日利亚、肯尼亚和南非说话人的英语双人自由对话，20 段模拟医患问诊、 29 段一般话题讨论，共 49 段、7.0 小时（卡片写 50 段，仓库实际 49 段）。远程录制，环境各异，44.1 kHz 单声道 WAV； 口音覆盖豪萨、斯瓦希里、伊索科、约鲁巴、塞索托等 11 种母语背景，说话人多为 19–40 岁。metadata.csv 里每段是一整篇 按 Speaker 1/2 分轮次的人工转写（医疗 1,568 轮、一般话题 883 轮），大多穿插 hh:mm:ss 时间点，但没有逐句起止时间， 做 ASR 训练或带说话人识别评测前需要先强制对齐。适合非洲口音英语对话识别和医疗问诊场景评测。CC BY-NC-SA 4.0

### ami_ihm

AMI 英文会议的近讲耳麦版

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ami_ihm@hf-edinburghcstr-20261023](../../catalog/ami_ihm.yaml#L1) | 95.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ami_ihm/` |
| [ami_ihm@hf-edinburghcstr-20261023-dev-v1-20261129](../../catalog/aline_board_dev_v1.yaml#L1) | — | 未登记 | 没有 |
| [ami_ihm@hf-edinburghcstr-20261023-final-v3-20261125](../../catalog/text_final_v3.yaml#L439) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ami_ihm/` |
| [ami_ihm@hf-edinburghcstr-20261023-final-v3-20261125-kd-pool-v2-20261130](../../catalog/aline_kd_pool_v2.yaml#L57) | — | 未登记 | 没有 |
| [ami_ihm@hf-edinburghcstr-20261023-final-v3-20261125-kd-pool-v2-20261130-musci-kd-v2-20261130](../../catalog/aline_musci_kd_v2.yaml#L80) | — | 未登记 | 没有 |
| [ami_ihm@hf-edinburghcstr-20261023-final-v3-20261125-musci-kd-v1-20261127](../../catalog/aline_musci_kd_v1.yaml#L67) | — | 未登记 | 没有 |

- `ami_ihm@hf-edinburghcstr-20261023`：AMI 会议语料的近讲耳麦（IHM）版本：英文 16 kHz 单声道，按 Kaldi AMI s5 切句、文本大写归一化，带会议、说话人和耳麦编号。train / dev / test 分别 108502、13098、12643 句，共 95.5 小时，会议划分与 Kaldi full-corpus-ASR 一致。本机已有 AMI 单远场麦克风版 `ami_sdm`，可与这份近讲版对照近场和远场
- `ami_ihm@hf-edinburghcstr-20261023-dev-v1-20261129`：AMI IHM 的 validation（Kaldi 划分，18 场会议：ES2011a-d、IB4001-4004、IB4010-4011、IS1008a-d、TS3004a-d），作英文榜单（Open ASR Leaderboard ami-cleaned）的开发集；榜单测试会议 EN2002a-d、ES2004a-d、IS1009a-d、TS3003a-d 都不在里面。0.5 秒以下的段（多是 mm/yeah 这类应答）不收
- `ami_ihm@hf-edinburghcstr-20261023-final-v3-20261125`：AMI 会议近讲耳麦 train 的训练文本终版，直接按训练文本规范 v3 建，供 open-audio-llm A 线（英文榜单版）训练。Kaldi s5 的全大写无标点文本经 en-v1 学生模型补标点和大小写（规则 2），输出改了词的按原词只补句末标点；词、口语重复和语气词都保留。dev、test 会议不在 train 里（Kaldi 划分）。不足 0.5 秒的段（22,081 条、1.95 h，几乎都是 yeah、mm-hmm 这类单字附和）不收；0.5 秒以上的单字附和仍有 1.3 万条。wav 从 parquet 原样落盘（32 位浮点，16 kHz）
- `ami_ihm@hf-edinburghcstr-20261023-final-v3-20261125-kd-pool-v2-20261130`：A 线伪标注第二批的标注池：ami_ihm@hf-edinburghcstr-20261023-final-v3-20261125，排除数据侧全量污染核查名单和第一批已标注的条目，文本、录音和音频不变
- `ami_ihm@hf-edinburghcstr-20261023-final-v3-20261125-kd-pool-v2-20261130-musci-kd-v2-20261130`：A 线序列级蒸馏第二批：ami_ihm@hf-edinburghcstr-20261023-final-v3-20261125-kd-pool-v2-20261130 标注池，目标换成 Musci 的贪心解码（与参考的榜单归一化 WER > 0.3 的丢弃，按 A 线去重清单排除），音频不变
- `ami_ihm@hf-edinburghcstr-20261023-final-v3-20261125-musci-kd-v1-20261127`：A 线序列级蒸馏：ami_ihm@hf-edinburghcstr-20261023-final-v3-20261125 的随机子集，目标换成 Musci 的贪心解码（与参考的榜单归一化 WER > 0.3 的丢弃，按 A 线去重清单排除），音频不变
- 含派生版本（与源数据可能重叠）

### apollo_telephony

阿波罗任务真实空地通话（8 kHz）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [apollo_telephony@hf-b9d3a68a9faa](../../catalog/apollo_telephony.yaml#L1) | 38.4 | 已登记 | 没有 |

- `apollo_telephony@hf-b9d3a68a9faa`：NASA 阿波罗任务中任务控制中心和空地之间的真实通话录音，取自 Fearless Steps Challenge 第 4 期 ASR track 2（原始音频来自 NASA 公开档案， 由德州大学达拉斯分校 CRSS 整理和人工转写）。这一份是第三方（BrunoHays）的处理版：统一成 8 kHz 单声道（卡片写 Ogg/Opus，实际内嵌的是 16 位 PCM WAV），沿用上游 train / dev 划分， 共 48,068 段、38.39 小时，段长多为几秒。转写是上游的人工转写，全大写，字母和数字按航天口令逐个拼读（如 ONE ZERO、NINER）， 只把 [unk] 改成 <unintelligible>（4,810 行）；original_transcription 列保留上游原文。窄带、背景噪声明显，说话人是 1960 年代的美国宇航员和任务控制员。 Fearless Steps 原始语料不在本仓库，这份按 CC BY 4.0 发布

### apptek_callcenter

英文多口音客服长对话评测（AppTek）

语言：en · 任务：语音识别、带说话人标注的语音识别、说话人分段与归属

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [apptek_callcenter@hf-b98967d9946f](../../catalog/apptek_callcenter.yaml#L1) | 151.1 | 已登记 | 没有 |

- `apptek_callcenter@hf-b98967d9946f`：AppTek 2026 年发布的英文呼叫中心长对话评测集，873 通电话、合并后 151.1 小时（发布方统计语音 128.6 小时），每通 5–15 分钟， 14 个口音组（澳、加、中、英格兰、苏格兰、威尔士、爱尔兰、印度、墨西哥、新加坡、美国非裔、美国通用、美国南方、南非）， 16 个服务领域，坐席和客户两人对话，在受控条件下录制。两种配置：test 把每通电话拆成两条单声道音轨，各有一整段逐字参考文本 （保留 (um) 等语气词和 ~ 标出的断词），发布方建议用 Silero VAD 切段后按 Whisper 规范化算 WER，附 score.py； diarization 把双方合成一个文件，给出带说话人、角色、性别的时间戳分段（94,679 段），可评测说话人日志和带说话人的转写。 两种配置是同一批电话，test 登记为 diarization 的子划分，不重复计时。仓库中部分 metadata.jsonl 因镜像返回不实的 gzip 压缩头， 改用 curl 下载并按上游 git 哈希校验。CC BY-SA 4.0

### asvspoof2015

ASVspoof 2015 欺骗检测语料（伪造检测）

语言：en · 任务：deepfake_detection

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [asvspoof2015@datashare-10283-853](../../catalog/asvspoof2015.yaml#L1) | 232.9 | 已登记 | 没有 |

- `asvspoof2015@datashare-10283-853`：ASVspoof 2015（第一届自动说话人验证欺骗与对抗挑战）：英文朗读真人录音和 10 种语音合成 / 语音转换攻击（S1–S10）。按官方 CM 协议分三个划分：train 16,375 条（真人 3,750，S1–S5 伪造 12,625，25 位说话人）、dev 53,372 条（真人 3,497，S1–S5 伪造 49,875）、eval 193,404 条（真人 9,404，S1–S10 伪造 184,000，S6–S10 是 train 里没有的攻击），全部 16 kHz 单声道 wav、共 232.93 小时；labels.attack 为 S1–S10 或 bonafide。另有 28,780 个只用于说话人验证注册的文件不在 CM 协议里，没有生成记录，留在 source 目录。三个划分都不在本地鉴伪评测集里，两边音频哈希没有重合。官方协议 protocol.tar.gz、readme 和文件说明存在 record/。许可按上传方记录为 CC BY 4.0（DataShare 记录 10283/853），使用时署名。 经 COS 暂存目录 incoming/majunjie/20261210-deepfake/ 入库（AF-642，马浚杰从官方源下载上传，每个文件上传后读回比对 SHA256；开发机拉取后逐个文件对照上传清单 partial-batch-*.json 的 SHA256 和字节数核对）

### asvspoof2019_la

ASVspoof 2019 逻辑访问训练集（伪造检测）

语言：en · 任务：deepfake_detection

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [asvspoof2019_la@datashare-10283-3336](../../catalog/asvspoof2019_la.yaml#L1) | 24.2 | 已登记 | 没有 |

- `asvspoof2019_la@datashare-10283-3336`：ASVspoof 2019 逻辑访问（LA）赛道的训练集：VCTK 说话人的英文朗读，真人 2,580 条，伪造 22,800 条（A01–A06 六种 TTS / 语音转换系统各 3,800 条），共 25,380 条 16 kHz flac、24.15 小时、20 位说话人。标签取官方协议 ASVspoof2019.LA.cm.train.trn.txt（labels.attack 为 A01–A06 或 bonafide）。只收 train，dev 和 eval 没有下载；eval 已在 speech_deepfake_bench（asvspoof2019-la 划分）里做评测，两边音频哈希没有重合。官方 dev / eval 协议文件随包保留在 LA/ASVspoof2019_LA_cm_protocols/。ODC-By 1.0，使用时署名。 经 COS 暂存目录 incoming/majunjie/20261210-deepfake/ 入库（AF-642，马浚杰从官方源下载上传，每个文件上传后读回比对 SHA256；开发机拉取后逐个文件对照上传清单 partial-batch-*.json 的 SHA256 和字节数核对）

### asvspoof5

ASVspoof 5 训练集（伪造检测）

语言：en · 任务：deepfake_detection

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [asvspoof5@zenodo-14498691](../../catalog/asvspoof5.yaml#L1) | 604.0 | 已登记 | 没有 |

- `asvspoof5@zenodo-14498691`：ASVspoof 5（2024）的训练集 flac_T：Multilingual LibriSpeech 英文部分的众包朗读录音，以及 8 种 TTS / 语音转换攻击（A01–A08）生成的伪造语音。182,357 条 16 kHz flac、603.96 小时、400 位说话人，真人 18,797、伪造 163,560（每种攻击 20,445）。标签取官方协议 ASVspoof5.train.tsv（labels.attack 为 A01–A08 或 bonafide，labels.gender 为说话人性别）。只收 train，dev（flac_D）和 eval（flac_E）没有下载；eval 已在 speech_deepfake_bench（asvspoof5-eval 划分）里做评测，两边音频哈希没有重合。协议包 ASVspoof5_protocols.tar.gz、官方 README 和 LICENSE 存在 record/。ODC-By 1.0，使用时署名。 经 COS 暂存目录 incoming/majunjie/20261210-deepfake/ 入库（AF-642，马浚杰从官方源下载上传，每个文件上传后读回比对 SHA256；开发机拉取后逐个文件对照上传清单 partial-batch-*.json 的 SHA256 和字节数核对）

### audioset_esc_test

AudioSet 背景声场景描述评测集

语言：en · 任务：背景声场景描述

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [audioset_esc_test@eval-20260804](../../catalog/open_audio_eval.yaml#L1404) | 6.8 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/audioset_esc_test/` |

- 当前仅登记评测入口

### chime4

四种噪声环境的英文朗读评测集（CHiME-4）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [chime4@hf-prummn-20261023](../../catalog/chime4.yaml#L1) | 10.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/chime4/` |
| [chime4@isolated-1ch-20261026](../../catalog/chime4.yaml#L160) | 4.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/chime4/` |

- `chime4@hf-prummn-20261023`：CHiME-4 评测数据：WSJ0 句子在公交（BUS）、咖啡馆（CAF）、步行街（PED）、街道（STR）四种噪声环境下用 6 麦平板录制（real）或模拟（simu），英文 16 kHz 单声道 16 bit。这里有 dev（dt05）和 eval（et05）的 1 通道、2 通道 track 音频与全部转写，共 5920 条、10.09 小时，每组 4 个说话人；常用 1 通道 track 的 et05_real 报 WER。没有训练音频（tr05）、6 通道 track、背景噪声和 embedded 连续录音，这些属于完整 CHiME-3（LDC2017S24），公开渠道拿不到，只能评测
- `chime4@isolated-1ch-20261026`：CHiME-4 真实录音 1 通道 track 的评测清单：dev（dt05_real，1,640 条）和 eval（et05_real，1,320 条），公交 / 咖啡馆 / 步行街 / 街道四种环境，每组 4 个说话人，英文 16 kHz。音频是 hf-prummn-20261023 解包目录里的 isolated_1ch_track 原文件（不复制），参考文本取每条的 .trn（挑战赛官方规范化文本：大写，缩写拼成 N. E. C.）。只能评测：训练音频 tr05 属于完整 CHiME-3（LDC），公开渠道没有；常用 et05_real 报单通道 WER

### chime6

家庭聚会英文对话，多通道远场重叠（CHiME-6）

语言：en · 任务：语音识别、重叠语音检测、带说话人标注的语音识别、说话人分段与归属、目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [chime6@meeting-windows-v1-20261008](../../catalog/diarization_raw_real-meetings.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/chime6/` |
| [chime6@openslr-150-source-20260911](../../catalog/chime6.yaml#L1) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/chime6/` |
| [chime6@speaker-records-v1-20260912](../../catalog/chime6.yaml#L150) | 56.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/chime6/` |
| [chime6@turn-taking-20261014](../../catalog/amphionasr_v4.yaml#L1365) | 174.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/chime6/` |
| [chime6@turn-taking-20261014-final-v1-20261120](../../catalog/text_final_v1.yaml#L1450) | 174.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/chime6/` |

- `chime6@meeting-windows-v1-20261008`：CHiME-6 真实会议的说话人归属 ASR 窗口（aligned_utterance_timestamps_v1）：人工标注的说话人和时间，mean of the 4 channels of array U01；转写为官方文字原样，只去空白，保留 [noise]、[laughs]、[inaudible] 标记。按 30 / 120 / 300 / 600 s 切窗，每个 split 的 records 一行一个窗口，turns 在 metadata。训练集上整窗目标超过上下文的 113 个窗口和空转写的 4 个窗口列在 train_excluded_windows（导出时已丢弃，不在 records 里）。标注更正 annotation_corrections：eval S21 第 1959 行开始晚于结束，强制对齐不可靠，整行排除，复核对齐结果在 test_correction_alignments。音频是 U01 阵列 4 路的平均（16 kHz 单声道），源数据集里没有，已按原字节复制 20 个文件到本版本 audio/ 下，由 *-audio-index 引用。没有清洗通过标记，也没有伪造。脚本 scripts/diarization_raw_labels/register_raw_labels.py
- `chime6@openslr-150-source-20260911`：家庭聚会中的多通道远场和重叠语音；包含音频、官方转写、房间布局和许可文件。 官方转写原包保留尾随字节问题；标注入口使用解压内容不变、通过 CRC 校验的修复归档
- `chime6@speaker-records-v1-20260912`：已解包、实测音频头并生成通用说话人记录；保留官方划分和标注
- `chime6@turn-taking-20261014`：会议 turn-taking。整句拼成 2/3 人混合窗，时长 0.5～30 秒。注册音是窗外另一句，1～30 秒。有近场时远场:近场 = 3:1
- `chime6@turn-taking-20261014-final-v1-20261120`：chime6@turn-taking-20261014（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 chime6@turn-taking-20261014；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）

### common_voice_en

Common Voice 英语众包朗读；含清洗、热词、加噪版

语言：en · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [common_voice_en@ac-a1-sft-v1-20261224](../../catalog/cv_hotword_ac_a1.yaml#L94) | 7.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_en/` |
| [common_voice_en@ac-m1-stable-v1-20261226](../../catalog/cv_hotword_ac_m1.yaml#L113) | 0.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_en/` |
| [common_voice_en@hf-8262c16bf297](../../catalog/multilingual_asr_sources.yaml#L200) | 27.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_en/` |
| [common_voice_en@hotwords-v1-20261102](../../catalog/hotwords_v1_20261102.yaml#L184) | 469.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_en/` |
| [common_voice_en@icefall-20260908](../../catalog/icefall_runtime.yaml#L311) | 1,862.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_en/` |
| [common_voice_en@legacy-20260804](../../catalog/icefall_base.yaml#L263) | 1,862.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_en/` |
| [common_voice_en@punc-teacher-v1-20261102](../../catalog/punc_teacher_v1.yaml#L951) | 39.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_en/` |
| [common_voice_en@punc-written-en-v1-20261102](../../catalog/en_punc_written_v1.yaml#L122) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_en/` |
| [common_voice_en@retrieval-labels-dev-v2-20261227](../../catalog/cv_hotword_labels_en_dev.yaml#L1) | 84.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_en/` |
| [common_voice_en@retrieval-labels-train-v2-20261227](../../catalog/cv_hotword_labels_en_train.yaml#L1) | 1,717.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_en/` |
| [common_voice_en@retrieval-v1-20261221](../../catalog/cv_hotword_retrieval.yaml#L133) | 1,801.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_en/` |
| [common_voice_en@train-punc-v1-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L2021) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_en/` |
| [common_voice_en@utility-adoption-v1-20261227](../../catalog/cv_hotword_utility_adoption.yaml#L40) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_en/` |
| [common_voice_en@utility-jev4-v1-20261223](../../catalog/cv_hotword_utility_jev4.yaml#L46) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_en/` |
| [common_voice_en@utility-marginal-v1-20261226](../../catalog/cv_hotword_utility_marginal.yaml#L46) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_en/` |
| [common_voice_en@utility-marginal-v2-20261226](../../catalog/cv_hotword_utility_marginal_en_v2.yaml#L1) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_en/` |
| [common_voice_en@utility-pilot-v1-20261221](../../catalog/cv_hotword_utility_pilot.yaml#L42) | — | 未登记 | 没有 |
| [common_voice_en@utility-top50-v1-20261221](../../catalog/cv_hotword_utility_top50.yaml#L53) | — | 未登记 | 没有 |
| [commonvoice_en@eval-20260804](../../catalog/open_audio_eval.yaml#L280) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/commonvoice_en/` |
| [commonvoice_en_clean@clean-v1-20260805](../../catalog/local_lhotse_derived.yaml#L311) | 1,835.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/commonvoice_en_clean/` |
| [commonvoice_en_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L350) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/commonvoice_en_hotwords/` |
| [commonvoice_en_hotwords@hotwords-v1-20260805](../../catalog/local_lhotse_derived.yaml#L414) | 1,835.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/commonvoice_en_hotwords/` |
| [cv_en_noise_audioset_esc@eval-20260804](../../catalog/open_audio_eval.yaml#L1718) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_noise_audioset_esc/` |
| [cv_en_noise_audioset_esc_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2422) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_noise_audioset_esc_hotwords/` |
| [cv_en_noise_audioset_traffic@eval-20260804](../../catalog/open_audio_eval.yaml#L1686) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_noise_audioset_traffic/` |
| [cv_en_noise_audioset_traffic_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2390) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_noise_audioset_traffic_hotwords/` |
| [cv_en_noise_dns@eval-20260804](../../catalog/open_audio_eval.yaml#L1654) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_noise_dns/` |
| [cv_en_noise_dns_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2358) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_noise_dns_hotwords/` |
| [cv_en_noise_musan_music@eval-20260804](../../catalog/open_audio_eval.yaml#L1590) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_noise_musan_music/` |
| [cv_en_noise_musan_music_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2294) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_noise_musan_music_hotwords/` |
| [cv_en_noise_musan_noise@eval-20260804](../../catalog/open_audio_eval.yaml#L1558) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_noise_musan_noise/` |
| [cv_en_noise_musan_noise_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2262) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_noise_musan_noise_hotwords/` |
| [cv_en_noise_musan_speech@eval-20260804](../../catalog/open_audio_eval.yaml#L1622) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_noise_musan_speech/` |
| [cv_en_noise_musan_speech_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2326) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_noise_musan_speech_hotwords/` |
| [cv_en_noise_wham@eval-20260804](../../catalog/open_audio_eval.yaml#L1750) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_noise_wham/` |
| [cv_en_noise_wham_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2454) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_noise_wham_hotwords/` |
| [cv_en_rir_rirmega@eval-20260804](../../catalog/open_audio_eval.yaml#L1526) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_rir_rirmega/` |
| [cv_en_rir_rirmega_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2230) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_rir_rirmega_hotwords/` |
| [cv_en_rir_slr26@eval-20260804](../../catalog/open_audio_eval.yaml#L1430) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_rir_slr26/` |
| [cv_en_rir_slr26_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2134) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_rir_slr26_hotwords/` |
| [cv_en_rir_slr28_real@eval-20260804](../../catalog/open_audio_eval.yaml#L1494) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_rir_slr28_real/` |
| [cv_en_rir_slr28_real_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2198) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_rir_slr28_real_hotwords/` |
| [cv_en_rir_slr28_sim@eval-20260804](../../catalog/open_audio_eval.yaml#L1462) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_rir_slr28_sim/` |
| [cv_en_rir_slr28_sim_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2166) | 27.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_en_rir_slr28_sim_hotwords/` |
| [common_voice_en@legacy-20260804](../../catalog/icefall_base.yaml#L263) | 1,854.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_en/` |

- `common_voice_en@ac-a1-sft-v1-20261224`：A+C 方案的 A1 联合监督训练数据。每条录音保留普通 ASR、Gemma 真实召回、等长度 donor 干扰列表、单候选真实干预和单候选 donor 干预。音频引用 retrieval-v1 的父版本，热词列表 固定写入 audio-record metadata.prompt_hotwords
- `common_voice_en@ac-m1-stable-v1-20261226`：仅使用 train。af980-a1-r7 两轮 ae 的空提示、真实列表、等长干扰列表三组错误数均逐句一致且至少一组与空提示不同。每段录音保留三种提示和原始转写，时长按三次计
- `common_voice_en@hf-8262c16bf297`：Common Voice 17.0 en 的非官方 HF 镜像（官方 Mozilla 仓库需要授权），只下载了 test，与 common_voice_pt@hf-8262c16bf297 同一修订
- `common_voice_en@hotwords-v1-20261102`：common_voice_en@train-punc-v1-20261102 中被 TS 场景池（open-audio-llm 训练配方 train-data-v7set30）用作目标或干扰语音的句子，带热词标注：custom.hotwords 是这句里说到的热词，按本行文本的写法（英文按整词匹配、不分大小写，所有格算同一个词；本行文本里找不到的词去掉）；custom.hotword_labeling 记标注来源、标注时看到的文本和模型原始抽取。314807 句里 144126 句有热词，其中 137676 句复用 hw_sft@hw-20261014 的已有标注。只含标过的句子，文本与父版本相同；录音沿用父版本，不复制音频。脚本 scripts/ts_hotwords/register_hotwords.py，标注工具 scripts/ts_hotwords/label_hotwords.py
- `common_voice_en@punc-teacher-v1-20261102`：common_voice_en@legacy-20260804 的 train 监督片段里的 Qwen3.8-27B 老师给 25000 句加的英文标点（24624 句去掉标点后与输入一致，ok=true）：custom.punctuation_teacher 记输出 text、ok 和模型看到的无标点输入 input。这批句子用来微调 Qwen3-4B 学生，抽样见 amphiondata scripts/punctuation/build_teacher_set_en.py。只含这些句子，text 与父版本相同，不是标点后的文本；录音沿用父版本，不复制音频。中间产物，供复现和比较学生，不直接用于训练。脚本 scripts/punctuation/register_punc_intermediates.py
- `common_voice_en@punc-written-en-v1-20261102`：common_voice_en@legacy-20260804 训练集原标注加英文书面化标点并恢复大小写（规范 en-v1，amphiondata written_punctuation_en）：Qwen3.8-27B 给 10 万条加标点，蒸馏到 Qwen3-4B 学生（LoRA）跑全量，不带听音提示。只插 , . ? ! ; : 和改大小写，转小写去标点后与原标注逐词一致；模型改了词的条目退回原标注只加句号；代词 I 统一大写，首字母大写，每条以 . ? ! 结尾。文件与源 supervisions 条数、顺序相同，只换 text；导出后逐条回读核对
- `common_voice_en@retrieval-labels-dev-v2-20261227`：AF-980 词表内热词机器补标。沿用父版本 dev 全部录音、转写、说话人和原标注。只追加两个模型均选中的词。无人工听审
- `common_voice_en@retrieval-labels-train-v2-20261227`：AF-980 词表内热词机器补标。沿用父版本 train 全部录音、转写、说话人和原标注。只追加两个模型均选中的词。无人工听审
- `common_voice_en@retrieval-v1-20261221`：AF-980。只取 Common Voice 英文热词版 train，保留无标注热词的句子。按说话人切分，去掉与双语原始 test 及已知评测参考重合的样本，dev 不含与 train 同句的样本。详见 docs/datasets/cv-hotword-retrieval.md
- `common_voice_en@train-punc-v1-20261102-final-v1-20261120`：common_voice_en@train-punc-v1-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 common_voice_en@train-punc-v1-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `common_voice_en@utility-adoption-v1-20261227`：AF-980 C12 英文，按训练 ID 关联父版。masks 按子集 0 至 15 排列，仅含首词的提案参与训练。相对单独首词，两轮都增错且追加词两轮都写入，参考及两轮对照均缺失时对应位置 1。最低位为首词
- `common_voice_en@utility-jev4-v1-20261223`：AF-980 训练集上的四个候选与跨说话人替换实验，见 docs/datasets/cv-hotword-utility-jev4.md
- `common_voice_en@utility-marginal-v1-20261226`：AF-980 训练录音四词保序子集两次回放。trials 按种子 9801、9802 和掩码 0 至 15 排列，最低位为首词。仅供训练
- `common_voice_en@utility-marginal-v2-20261226`：AF-980 C5 英文训练干预。保留 v1 的 319 条，从已登记 train 新增 1536 位说话人各一条，按规范化句子去重。四词的 16 个保序子集在 A0 上回放两轮，按种子 9801、9802 和掩码 0 至 15 排列。仅供训练
- `common_voice_en@utility-pilot-v1-20261221`：AF-980 英文训练标签试跑。仅保存原训练 ID、漏词、近音词及对照词的教师信号，详见 docs/datasets/cv-hotword-utility-pilot.md
- `common_voice_en@utility-top50-v1-20261221`：AF-980 训练集 Gemma v3 前 50 词与教师效用标签，见 docs/datasets/cv-hotword-utility-top50.md
- `commonvoice_en_clean@clean-v1-20260805`：Qwen3-ASR-1.7B + whisper-large-v3 双引擎筛选；train 需过滤 1,127 条失败记录；test 清单尚未应用筛选结果
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`common_voice_en@train-punc-v1-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_en/`）

### coraal

非裔美国英语社会语言学访谈（CORAAL）

语言：en · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [coraal@uoregon-2023.06](../../catalog/coraal.yaml#L1) | 160.9 | 已登记 | 没有 |

- `coraal@uoregon-2023.06`：俄勒冈大学 Corpus of Regional African American Language v2023.06：8 个地区组件、271 段社会语言学访谈录音、160.9 小时、226 位说话人， 44.1 kHz 单声道 WAV，录音年代从 1966 到 2019 年。每段有带时间戳和说话人的人工逐句转写（textfiles、Praat TextGrid、ELAN 三种格式）， 元数据表给出说话人性别、年龄组、出生年份、受教育程度、职业等社会背景。真实的长篇自然对话，包含方言语法和发音，是检验英语 ASR 在非标准口音和老旧录音上表现的常用长音频评测（Open ASR Leaderboard 的长音频项也用到它），也可用于训练。官方没有公布哈希， 下载时对每个压缩包做了完整 gzip 校验。官方文件清单里 LES、VLD 两个元数据文件的链接写错了版本号，已改用实际的 *_metadata_2021.07.txt；VLD 元数据里的 VLD_se0_ag2_f_01_2 实际音频名为 VLD_se0_ag3_f_01_2。CC BY-NC-SA 4.0

### crema_d

英文表演情绪语音（CREMA-D）

语言：en · 任务：语音情感识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [crema_d@github-1658cd34](../../catalog/crema_d.yaml#L1) | — | 未登记 | 没有 |
| [crema_d@ser-split-20261215](../../catalog/crema_d.yaml#L91) | 5.3 | 已登记 | 没有 |

- `crema_d@github-1658cd34`：CREMA-D：91 位演员（男 48、女 43，20–74 岁，多族裔）用六种情绪（生气、厌恶、害怕、高兴、中性、悲伤）和四档强度读 12 句固定的话，共 7,442 段，16 kHz 单声道 WAV； 每段有众包评分（只听声音、只看画面、音画同看），summaryTable.csv 给出多数票和平均强度。只下载了 AudioWAV 和元数据，没有下载视频和 MP3
- `crema_d@ser-split-20261215`：AmphionLive 下一代 S2 的英文情绪训练集和 G3 表演类留出说话人测试集（Flow AF-795、AF-894，需求单第 3 项）。target 和 labels.emotion 是演员被要求表演的情绪，labels.emotion4 映射 S2 的四类（neutral、happy、angry、sad），厌恶和害怕为 null；labels.speaker 是演员编号，另带性别、年龄、族裔、句子和强度；metadata.voice_vote 是众包只听声音时的多数票，可用来挑出听感和表演 标签不一致的片段（训练 2416 / 4989、测试 1147 / 2452 条一致）。测试划分：男女各 15 位演员，按种子哈希顺序取，共 30 位、2452 条； 其余 61 位训练、4989 条；两边都含全部六种情绪，四类共 3285 / 1614 条。provenance.holdout 声明测试演员，任何训练读到这些演员的 CREMA-D 记录都会被去掉。12 句话在训练和测试里都出现（每句都有全部情绪），文字不泄露情绪。去掉时长不在 0.5–10 秒内的片段（README 说 1076_MTI_SAD_XX 没有声音），名单见 report.json。 与本地 6 个情绪评测集（Emotion1200、IEMOCAP、MELD、MSP-Podcast、BIIC-Podcast、M3ED）来源不同，没有重叠
- 含派生版本（与源数据可能重叠）

### cs_dialogue_en

CS-Dialogue 对话中的纯英文语句

语言：en · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [cs_dialogue_en@hotwords-v1-20261102](../../catalog/hotwords_v1_20261102.yaml#L329) | 4.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/cs_dialogue_en/` |
| [cs_dialogue_en@icefall-20260908](../../catalog/icefall_runtime.yaml#L2118) | 26.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cs_dialogue_en/` |
| [cs_dialogue_en@legacy-20260804](../../catalog/icefall_base.yaml#L1715) | 26.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cs_dialogue_en/` |

- `cs_dialogue_en@hotwords-v1-20261102`：cs_dialogue_en@legacy-20260804 中被 TS 场景池（open-audio-llm 训练配方 train-data-v7set30）用作目标或干扰语音的句子，带热词标注：custom.hotwords 是这句里说到的热词，按本行文本的写法（英文按整词匹配、不分大小写，所有格算同一个词；本行文本里找不到的词去掉）；custom.hotword_labeling 记标注来源、标注时看到的文本和模型原始抽取。4330 句里 260 句有热词。只含标过的句子，文本与父版本相同；录音沿用父版本，不复制音频。脚本 scripts/ts_hotwords/register_hotwords.py，标注工具 scripts/ts_hotwords/label_hotwords.py
- 含派生版本（与源数据可能重叠）

### datahive_en_conversations

美式英语熟人双声道通话（DataHive 公开样本）

语言：en · 任务：语音识别、带说话人标注的语音识别、说话人分段与归属

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [datahive_en_conversations@hf-4406150157ea](../../catalog/datahive_en_conversations.yaml#L1) | 5.0 | 已登记 | 没有 |
| [datahive_en_conversations@train-label-v1-20261201](../../catalog/datahive_en_conversations.yaml#L60) | 2.7 | 已登记 | 没有 |

- `datahive_en_conversations@hf-4406150157ea`：DataHive 用自家 Hive Calls 手机 App 收集的北美英语自然通话：参与者给自己认识的亲友打电话，不给脚本也不指定话题，2026-10-28 至 11-28 录制。公开样本 36 场、5 小时 1 分 31 秒、63 位说话人（18–30 岁 17 人、31–45 岁 28 人、46 岁以上 18 人），单场 3–25 分钟；每个文件是整通电话，主叫在左声道、被叫在右声道，两路按同一时间轴对齐，Ogg Opus 约 128 kbps，除个人信息打码音外没有降噪或响度处理，适合全双工对话、话轮和重叠研究。每场附 JSONL 元数据：话题、年龄段、话轮速率、停顿、重叠比例、带时间戳的机器转写（不是人工转写）和打码位置。完整 100 小时（356 场、399 人）需发邮件申请，不在本登记范围内。样本 CC BY 4.0
- `datahive_en_conversations@train-label-v1-20261201`：DataHive 英文熟人通话公开样本（36 通、5.03 h，主叫左声道、被叫右声道）。说话人按声道定；在两声道都没人说话的停顿（≥0.3 秒）处切 30–120 秒窗口，每个声道只取本人发言片段（上游时间前后各留 0.2 秒）拼起来用 Qwen3-ASR-1.7B 转写，与上游机器转写按 whisper 规整器统一写法后比，窗口内总编辑数 / 参照词数 ≤30% 的整窗保留。被拒 6 窗多为上游漏句或写错（抽看 6 条约 4 条）。上游把短附和语认成俄语、印地语、日语、中文等写法的 20 窗整窗去掉。文本按训练文本规范规则 2 的标点集合做确定性规整，词不改。停顿太少切不出窗口的约 1.6 h 没有用上。音频为两声道相加的单声道混音
- 含派生版本（与源数据可能重叠）

### dfadd

DFADD 扩散与流匹配 TTS 伪造训练集

语言：en · 任务：deepfake_detection

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [dfadd@hf-dfc1eeab3cb0](../../catalog/dfadd.yaml#L1) | 213.3 | 已登记 | 没有 |

- `dfadd@hf-dfc1eeab3cb0`：DFADD（Du et al., IEEE SLT 2024）：用 5 种扩散 / 流匹配 TTS（GradTTS、MatchaTTS、NaturalSpeech 2、P-Flow、StyleTTS 2）合成 VCTK 说话人语句的伪造语音，真人侧是 VCTK 原始录音。这里只收作者划分的 train：真人 42,965 条（home/isjwdu/Work/Dataset/DFADD/DATASET_VCTK_BONAFIDE/train，wav），伪造 157,500 条（每个系统约 31,500 条 flac），共 200,465 条 16 kHz、213.33 小时、106 位说话人；标签按目录定，labels.generator 为系统名或 bonafide。valid / test 没有下载，各系统的 train/valid/test 列表随包保留；test 已在 speech_deepfake_bench（dfadd 划分）里做评测，两边音频哈希没有重合。Hugging Face 仓库 main 最后修改于 2025-04-07，上传方 12-11 下载的 main 即 dfc1eeab3cb0。数据卡许可 MIT，真人录音来自 VCTK（CC BY 4.0）。来源键 vctk:pXXX_YYY 或 vctk:s5_YYY 与真人录音编号对应。 经 COS 暂存目录 incoming/majunjie/20261210-deepfake/ 入库（AF-642，马浚杰从官方源下载上传，每个文件上传后读回比对 SHA256；开发机拉取后逐个文件对照上传清单 partial-batch-*.json 的 SHA256 和字节数核对）。 评测隔离：按语料原始语句编号（LibriTTS、VCTK、AISHELL-1/3、LJSpeech）和 speech_deepfake_bench 比对，源语句被评测集用到的记录登记为 bench-overlap-<划分> 名单（codecfake 196,439），记录仍留在 train，要报某个评测集的盲测成绩时用对应名单作 exclude_records

### dipco

家庭晚宴英文对话，近讲与远场阵列（DiPCo）

语言：en · 任务：语音识别、带说话人标注的语音识别、说话人分段与归属

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [dipco@modelscope-benjamin-paine-20261023](../../catalog/dipco.yaml#L1) | 6.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/dipco/` |
| [dipco@zenodo-8122551-20261023](../../catalog/dipco.yaml#L82) | 5.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/dipco/` |

- `dipco@modelscope-benjamin-paine-20261023`：DiPCo 晚宴语料：每场 4 人在家庭餐桌边自然聊天，英文 16 kHz。每人一个近讲麦克风，另有 5 台 7 麦阵列设备（U01–U05）放在房间不同位置。dev、eval 各 5 场、16 个说话人，共 7078 句、6.5 小时语音。这一版按句切好：split-channel 每句存近讲 + 35 个远场通道（25.5 万行），mixed-channel 把每台设备 7 个通道取平均（4.2 万行）；每行带 会话、说话人、设备、通道、离设备距离、性别、母语和转写。parquet 的 train/test 就是官方 dev/eval，没有训练集。有重叠语音，远场通道互相之间也有重复，统计时长时只算一遍
- `dipco@zenodo-8122551-20261023`：DiPCo 晚宴语料官方完整整场版：10 场，每场 4 个近讲麦克风 + 5 台设备 × 7 个通道 = 39 个单声道 16 kHz WAV，共 390 个文件，加官方 JSON 转写（每句带说话人、性别、母语、近讲和各设备上的起止时间）。dev、eval 各 5 场、16 个说话人，共 7078 句，会话总长 5.3 小时。用于长音频的说话人日志和多人 ASR；按句评测用已切好的 `dipco@modelscope-benjamin-paine-20261023`

### disfluencyspeech

—

语言：en · 任务：语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [disfluencyspeech@tts-unified-v0.1](../../catalog/tts_unified.yaml#L86) | 9.5 | 已登记 | 没有 |

- `disfluencyspeech@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等

### duplex_cue

英语双人自然对话分轨（Duplex Cue）

语言：en · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [duplex_cue@hf-a9c305ca39a8](../../catalog/duplex_cue.yaml#L1) | 2.0 | 已登记 | 没有 |
| [duplex_cue@train-label-v1-20261210](../../catalog/duplex_cue.yaml#L62) | 1.8 | 已登记 | 没有 |

- `duplex_cue@hf-a9c305ca39a8`：Besimple AI 发布的话轮转换评测集的公开部分：8 段不给脚本的英语双人自然闲聊，每段约 15 分钟，共 2 小时 0 分 6 秒、12 位化名说话人， 话题有电影、摄影、科技、节日、复古游戏等。每段有两人各自的分轨（track_0/1.wav）和混音（mix.wav），均为 48 kHz； 另有用 ElevenLabs Voice Changer 把一方换成固定音色的合成版本（speech_altered/，24 kHz），不是真实录音。 逐词带时间的转写由 ElevenLabs Scribe v2 自动生成，不是人工转写；另有插话提示的人工标注和 15 条评测题。 论文全量 80 段，这里只放出 8 段。参与者录音前签署了服务条款和数据使用协议，卡片要求不得识别说话人或克隆声音。数据 CC BY-NC 4.0，代码另有许可
- `duplex_cue@train-label-v1-20261210`：Duplex Cue 公开的 8 段英语双人自然闲聊（每段约 15 分钟），每人一条 48 kHz 音轨（track_0/1.wav），上游是 ElevenLabs Scribe 自动转写（不是人工）。speech_altered/ 和 track_N.<音色>.wav 是变声合成，不用。做法同 seamless：两人都不说话的停顿处切 30–120 秒窗口，每条音轨只取本人发言片段拼接后用 Qwen3-ASR-1.7B 转写比对，窗口总编辑数 / 参照词数 ≤15% 保留：59 窗 / 1.75 h。其余 7 段对话所有窗口都在 9.3% 以下；conversation_052 的 8 个窗口全在 21–42%，两轨互相串音、上游把对方的话写进本人轨，整段去掉（0.25 h）。说话人按音轨定。文本按规则 2 标点集合确定性规整。这是话轮转换评测集的公开部分，本库评测集里没有它。CC BY-NC 4.0；卡片要求不得识别说话人或克隆声音。评测隔离：同句检查和包含检查（≥13 词连续相同或 6–12 词整句包含）都是 0 条
- 含派生版本（与源数据可能重叠）

### earnings21

英文上市公司财报电话会议（Earnings-21）

语言：en · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [earnings21@github-c05ab6fd8b4b](../../catalog/earnings.yaml#L1) | 39.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/earnings21/` |
| [earnings21@github-c05ab6fd8b4b-final-v3-20261125](../../catalog/text_final_v3.yaml#L345) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/earnings21/` |

- `earnings21@github-c05ab6fd8b4b`：Rev 发布的真实财报电话会议长音频评测集：44 场、39.3 小时，覆盖 9 个行业，共 466 位说话人（主持人、高管、分析师），带电话和会议软件 的各种采样率和压缩。transcripts/nlp_references 是逐词的人工转写，带说话人编号、标点、大小写和实体标签（数字、日期、机构名等）， 另有归一化规则、wer_tags、说话人 RTTM 和实体偏置词表（bias_lists），可做长音频识别、带说话人的识别、数字和实体识别评测。 仓库里各家商用 ASR 的输出（earnings21/output）不属于数据本身，未下载。CC BY-SA 4.0
- `earnings21@github-c05ab6fd8b4b-final-v3-20261125`：Earnings-21 财报电话会议（44 场）切成不超过 30 秒的短句，只作 test，直接按训练文本规范 v3 建，供 open-audio-llm A 线（英文榜单版）评测。文本用 nlp_references 的书面写法（大小写、标点、实体原样），口语重复和 uh/um 保留。参考转写没有时间：whisper-large-v3 按 30 秒窗口识别、Qwen3-ForcedAligner 打时间作锚点，在锚点处的停顿把会议切成不超过 60 秒的块，再用 Qwen3-ForcedAligner 对齐每块的参考转写（earnings21_align.py），可对齐的词全部有时间。切句规则与 Earnings-22 相同；不按 whisper 丢段，每段的 whisper-large-v3 WER 记在 metadata.whisper_wer（> 0.5 的 420 段，约三到五成是 whisper 自己的错）。音频转成 16 kHz 单声道 FLAC
- 含派生版本（与源数据可能重叠）

### earnings22

多国口音英文财报电话会议（Earnings-22）

语言：en · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [earnings22@github-c05ab6fd8b4b](../../catalog/earnings.yaml#L66) | 119.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/earnings22/` |
| [earnings22@github-c05ab6fd8b4b-final-v3-20261125](../../catalog/text_final_v3.yaml#L200) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/earnings22/` |
| [earnings22@github-c05ab6fd8b4b-final-v3-20261125-musci-kd-v1-20261127](../../catalog/aline_musci_kd_v1.yaml#L230) | — | 未登记 | 没有 |
| [earnings22@github-c05ab6fd8b4b-final-v3-20261125-turnwin-v1-20261129](../../catalog/aline_turn_taking_v1.yaml#L1) | — | 未登记 | 没有 |

- `earnings22@github-c05ab6fd8b4b`：Rev 发布的带口音英文真实财报电话会议评测集：125 场、119.9 小时，公司来自 27 个国家，metadata.csv 按语言背景分组（西葡 31 场、 亚洲 28、英语 26、其他罗曼语 13、日耳曼语 12、斯拉夫语 10、非洲 5）。transcripts 下有逐词人工转写（带说话人编号、标点、大小写和 实体标签）、强制对齐版本和归一化规则；subset10 另给 10 场的非逐字转写，其余 subset10 条目是指向主目录的符号链接，未重复下载。 用于口音、长音频和实体识别的真实场景评测。CC BY-SA 4.0
- `earnings22@github-c05ab6fd8b4b-final-v3-20261125`：Earnings-22 财报电话会议切成不超过 30 秒的短句，直接按训练文本规范 v3 建，供 open-audio-llm A 线（英文榜单版）训练。文本用 nlp_references 的书面写法（大小写、标点、MTN/2019/31st 这类实体原样），时间取 force_aligned_nlp_references，两表按单元匹配；口语重复和 uh/um 保留。排除 Open ASR 榜单测试用的 6 场（4468919、4471586、4474955、4475604、4482968、4483046），另按口音组各取 1 场共 4 场作 dev。音频转成 16 kHz 单声道 FLAC
- `earnings22@github-c05ab6fd8b4b-final-v3-20261125-musci-kd-v1-20261127`：A 线序列级蒸馏：earnings22@github-c05ab6fd8b4b-final-v3-20261125 的随机子集，目标换成 Musci 的贪心解码（与参考的榜单归一化 WER > 0.3 的丢弃，按 A 线去重清单排除），音频不变
- `earnings22@github-c05ab6fd8b4b-final-v3-20261125-turnwin-v1-20261129`：榜单 Earnings22-Cleaned-AA-chunked 的测试片段是跨说话人的 ≤30 秒块（中位数 24.4 秒），而 final-v3 的 train 每段只有一个说话人（中位数 13 秒）。本版本在每场会议内按时间顺序把相邻段合成窗口，只保留含 ≥2 个说话人的窗口。目标是各段 final-v3 文本按时间顺序用空格连接（不改写），音频是会议 FLAC 从第一段起点到最后一段终点
- 含派生版本（与源数据可能重叠）

### earnings25

美股财报电话会议英语（Earnings25）

语言：en · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [earnings25@zenodo-18762168](../../catalog/earnings25.yaml#L1) | 543.8 | 已登记 | 没有 |

- `earnings25@zenodo-18762168`：Bloomberg 发布的金融领域 ASR 评测集（Interspeech 2026），全部是真实的上市公司财报电话会议录音，包括高管陈述和分析师问答， 有大量财务术语和数字。testset-full 是 514 场完整会议（标普 500 成分公司，主要为 2025 年第四季度，482 场来自美国，其余来自 11 个国家，覆盖 284 个行业），共 497.9 小时，单声道 MP3，采样率 11.025–44.1 kHz 不等；每场带整场转写、说话人姓名和角色， 以及 563,646 个带说话人编号的时间片段。testset-segmented 是从 2025 年全年美国公司会议中按行业分层抽取的 290 段 5–10 分钟 片段，共 45.9 小时，16 kHz 单声道 MP3（README 写 WAV，实际是 MP3），只有段级转写；其中 14 段与 testset-full 出自同一场会议， 重叠很少，两部分都计入总时长。转写是财经编辑稿而非逐字稿，含 (Operator Instructions)、(Multiple Speakers)、 (Technical Difficulty) 等编辑标记，评测前需过滤；时间戳由 NeMo CTC 强制对齐得到，不是人工标注。转写、标注和元数据为 CC BY 4.0；论文说明再分发的音频仍受原内容提供方条款约束，使用者需自行确认

### easycom

AR 眼镜嘈杂餐厅多人对话（EasyCom）

语言：en · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [easycom@github-v1.0.0](../../catalog/easycom.yaml#L1) | 6.6 | 已登记 | 没有 |

- `easycom@github-v1.0.0`：Meta Reality Labs 的 EasyCom：嘈杂餐厅环境下围桌进行的英语自然对话（自我介绍、点餐、游戏等任务），一人佩戴带 6 麦克风 阵列和广角摄像头的 AR 眼镜，其余参与者各戴近讲麦克风，周围扬声器播放餐厅噪声，有一名服务员参与。Main 是 12 场会话、 323 个 1 分钟片段，眼镜阵列音频共 5.30 小时（6 通道 48 kHz 32 位整型，含 2 个入耳双耳麦），近讲音频按参与者分文件 （753 个，单通道 48 kHz 32 位浮点，实际采样率约 48,008.6 Hz，各会话略有差异）；人工转写 6,981 句，带说话人编号 （每场 1–7 号，按角色或座位分配，不能跨会话当作同一人，共 52 个会话-参与者组合）、起止时间（按 20 fps 视频帧计）和说话对象， 转写含 [L] 笑声、[H] 犹豫、[U] 听不清等标记；另有头部位姿、人脸框、视频和参与者照片。Extra 是 3 场有小问题的会话、 77 个片段、1.28 小时，没有转写。官方 v1.0.0 发布是 33 个分卷 tar.gz，使用前需按顺序拼接后解压（约 70.8 GB，其中视频 45 GB）。15 个转写 JSON 不是合法 UTF-8，读取时需按 Latin-1 或 cp1252 解码。CC BY-NC 4.0

### edacc

多国口音英语自然对话（EdAcc）

语言：en · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [edacc@datashare-v1.0](../../catalog/edacc.yaml#L1) | 35.6 | 已登记 | 没有 |

- `edacc@datashare-v1.0`：爱丁堡大学的 Edinburgh International Accents of English Corpus V1.0：朋友之间的视频通话双人对话，共 122 位说话人，口音覆盖多种 一语和二语英语，76 个录音、35.6 小时，32 kHz 单声道。官方只划分 dev（36 个录音、62 人）和 test（40 个录音、60 人），用作评测； Kaldi 风格的 segments、text、utt2spk 和 stm（共 19,137 段人工转写，带 <laugh>、<overlap> 等标记），linguistic_background.csv 是每位说话人的语言背景。说话人还各朗读了一段控制文本，在 stm 里标为 IGNORE_TIME_SEGMENT_IN_SCORING，评分时要排除。 dev/conv.list 里的 EDACC-C33_P2 和 EDACC-C46 与实际文件不符（音频是 C33_P1、C46_P1、C46_P2），以 segments 引用的录音为准。 DataShare 上的旧记录（hdl 10283/4836）已标为被取代并撤回，本条取的是 2025-04 的 V1.0；HF 上 edinburghcstr/edacc 是更早的转存。 CC BY-SA 4.0

### emilia2_en_dialogue_diarize

Emilia2 英文对话的说话人日志伪标签

语言：en · 任务：语音识别、diarization、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [emilia2_en_dialogue_diarize@moss-transcribe-diarize-0.9B](../../catalog/emilia2_en_dialogue_diarize.yaml#L3) | — | 未登记 | 没有 |
| [emilia2_en_dialogue_diarize@moss-transcribe-diarize-0.9B-task31-clips-v1-20261129](../../catalog/emilia2_en_dialogue_diarize.yaml#L140) | — | 未登记 | 没有 |

- `emilia2_en_dialogue_diarize@moss-transcribe-diarize-0.9B`：Emilia2 m4a-128k 英文对话（≥120 秒，共 139,933 段 / 24,995.9 h）按录音随机抽 8,000.9 h（16,703 条录音、44,992 段）， 流程同 emilia2_zh_dialogue_diarize@moss-transcribe-diarize-0.9B：本地 MOSS-Transcribe-Diarize 0.9B 整段打说话人和文本， 粗筛 ≥2 人且每人 ≥5 秒（保留 7,771.3 h）；在停顿处切 30–120 秒窗口（281,816 个 / 7,762.1 h），按窗口整体保留或丢弃： Qwen3-ASR-1.7B 英文整窗识别，两边先统一写法（标点当词界，再过 whisper EnglishTextNormalizer）后 WER ≤ 15%（不计重叠处）， 拒 6,284 窗 / 156.9 h；与 Emilia2 自带的带时间短句比对说话人，拆分比例 ≤ 0.2，拒 1,971 窗 / 54.4 h；Qwen 输出循环 602 窗 / 16.3 h， 其他 75 窗 / 3.6 h。保留窗口里一个 MOSS 说话人覆盖两个及以上 Emilia2 说话人的（并人）11,733 窗 / 334.3 h 导出时直接丢弃， 不另列排除名单。Emilia2 英文对话自带的整段文本没有逐轮时间，带时间的短句只覆盖约 44% 的音频，所以要重新打。 记录按 cut_id + start/duration 引用 16 kHz FLAC。已知局限：约 11% 的窗口只有一个说话人；伪标签本身有错 （试跑抽样：文字核对误杀约 25%，说话人检查和并人检查的样本约一半是 MOSS 的错、一半是 Emilia2 的错）。 与 emilia2@tts-unified-v0.1、emilia2_short 同源，可按 recording_id 对应；如需留验证/测试集，请两边一起排除
- `emilia2_en_dialogue_diarize@moss-transcribe-diarize-0.9B-task31-clips-v1-20261129`：交给 open-audio-llm 71（任务 31 对话 KL 流）和 45（A 线方案 B）的 task31-dialog-real-en 清单，每段一条记录， 音频按 cut_id + start/duration 引用来源版本的 16 kHz FLAC，目标是交付的文本（不带说话人标签）。片段从一个说话人开始说话处起 （前 0.1 秒没人说话），opening_s（到另一人 ≥1 秒的发言开始，不计更短的附和）在 10–25 秒或 3–10 秒，两档 7:3； 片段 30–60 秒，止于没有别的轮跨过的轮尾，其他人共说 ≥3 秒，同一录音的片段互不重叠。文本按 en-v1：各轮按时间用空格拼接， 同一人相邻的轮次先接起来，只在换人处和片段结尾补 . ? !（原本没有时才补），没有跑标点学生模型，数字保持 MOSS 的写法 （阿拉伯数字和英文单词混用，不做 ITN）。伪标签本身有错，45 和 71 都只算 KL、不算 CE
- 含派生版本（与源数据可能重叠）

### emilia_en

Emilia 英语野外语音（已清洗）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [emilia_en@legacy](../../catalog/legacy_multilingual.yaml#L954) | 43,624.0 | 已登记 | 快照 20260914 |

- `emilia_en@legacy`：参考表注明 clean2604，Whisper + Qwen3ASR 转录、已有清洗；本次未复核实际样本
- 有含标点版本

### emotion1200_en

英文情感识别与描述评测（Emotion1200）

语言：en · 任务：说话人情感分类、情感与说话风格描述、语音情感识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [emotion1200_en_sec@eval-20260804](../../catalog/open_audio_eval.yaml#L1036) | 5.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/emotion1200_en_sec/` |
| [emotion1200_en_sepc@eval-20260804](../../catalog/open_audio_eval.yaml#L1102) | 5.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/emotion1200_en_sepc/` |
| [emotion1200_en_ser@eval-20260804](../../catalog/open_audio_eval.yaml#L972) | 5.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/emotion1200_en_ser/` |

- 当前仅登记评测入口

### eurospeech

英国议会发言语音（EuroSpeech）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [eurospeech@hf-7a55bbcee393](../../catalog/eurospeech.yaml#L1) | 3,788.3 | 已登记 | 没有 |
| [eurospeech@train-label-v1-20261202](../../catalog/eurospeech.yaml#L80) | 3,159.7 | 已登记 | 没有 |

- `eurospeech@hf-7a55bbcee393`：ETH Zurich 发布（NeurIPS 2025 数据集），22 个欧洲国家议会的发言录音，VAD 切成 3–20 秒，再用 ASR 把官方会议记录对齐到 语音段。本地只下了英国议会（uk 配置，英语）：train 888,252 段 3,711.5 h（1,130 场会议）、validation 9,181 段 38.1 h （15 场）、test 9,268 段 38.7 h（12 场），共 3,788.3 h，16 kHz 单声道 WAV。按整场会议划分，三份之间没有共用的源录音。 HF 版实际滤到 CER ≤ 0.30（数据卡写的是 CER < 20%）。文本是 Hansard 编辑过的官方记录，不是逐字转写：human_transcript 与 ASR 结果（asr_transcript）的 CER 中位数约 0.15、WER 中位数约 0.29，训练前建议按 cer 字段再筛或重新清洗。没有说话人 标签。音频按英国议会 PRU 下载与分享条款使用（不是开放许可，使用前核对），文本为 Open Government Licence v3。 其余 21 国没有下载：葡萄牙语由另一条工作线处理，其他语种不在本项目范围内
- `eurospeech@train-label-v1-20261202`：EuroSpeech uk train（英国议会，888,252 段 / 3,711.5 h）逐段重新定文本，规则同 worldspeech@train-label-v1-20261202：官方 Hansard（编辑稿）与 Qwen3-ASR-1.7B 转写按 whisper 规整器统一写法后 WER ≤10% 用 Hansard（metadata.text_source official）；否则 Qwen 与数据集自带 ASR 转写 ≤10% 改用 Qwen 文本（qwen3-asr，metadata.official_text 留原文）；都不过的丢。试跑 1,500 段：Hansard vs Qwen 中位 22.1%，Qwen vs 自带 ASR 中位 2.4%；抽看改用 Qwen 的 20 条都更贴近实际说的话（Hansard 删改口语、偶有词粘连），丢弃多是 Hansard 只覆盖音频的一部分或 Qwen 听错。保留 754,898 段 / 3,159.7 h（Hansard 678.8 h，Qwen 2,480.9 h）；丢 551.8 h（文本对不上 550.8 h、Qwen 循环 0.9 h、含非拉丁字母 0.07 h）。按段长各档保留 80–86%，按数据集 CER 各档保留 82–88%，没有偏向某类段。文本按规则 2 标点集合确定性规整，词不改（去掉 Hansard 里的 HH:MM:SS 时间戳）。音频是版本目录 audio/uk/ 下 16 kHz 单声道 FLAC（由原 WAV 无损转存）。validation、test 按场次划分、与 train 没有共用录音，没有动，留作评测候选。音频按英国议会 PRU 条款、文本 OGL v3，用户 2026-12-01 确认所有授权都可用于训练
- 含派生版本（与源数据可能重叠）

### fakeorreal_norm

FoR for-norm 伪造检测训练集

语言：en · 任务：deepfake_detection

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [fakeorreal_norm@yorku-20250429](../../catalog/fakeorreal_norm.yaml#L1) | 47.6 | 已登记 | 没有 |

- `fakeorreal_norm@yorku-20250429`：Fake-or-Real（FoR，York University）for-norm 版的 training 部分：英文，真人语音（多个公开朗读与演讲来源）和早期商用 / 开源 TTS（Google、Amazon、Baidu、Deep Voice 3 等）合成语音，按性别、音量、采样率做过归一化。53,868 条 16 kHz 单声道 wav、47.59 小时，真人 26,941、伪造 26,927（按目录 real / fake 定标签）。只收 training，validation 和 testing 没有下载；testing 已在 speech_deepfake_bench（for-norm、for-norm-dfarena 划分）里做评测，两边音频哈希没有重合。没有说话人和生成系统标注。原始归档 for-norm.tar.gz 的 SHA256（bcff3203…）由上传方记录。 经 COS 暂存目录 incoming/majunjie/20261210-deepfake/ 入库（AF-642，马浚杰从官方源下载上传，每个文件上传后读回比对 SHA256；开发机拉取后逐个文件对照上传清单 partial-batch-*.json 的 SHA256 和字节数核对）。 发布方未写明许可。创始人 12-16 决定可用于训练

### fleurs_en

多语朗读英语部分（FLEURS）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [fleurs_en@hf-70bb2e84b976](../../catalog/multilingual_asr_sources.yaml#L137) | 1.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_en/` |
| [fleurs_en@legacy](../../catalog/legacy_multilingual.yaml#L884) | 10.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_en/` |
| [fleurs_en@legacy-final-v1-20261120](../../catalog/text_final_v1.yaml#L3699) | 10.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_en/` |

- `fleurs_en@hf-70bb2e84b976`：Google FLEURS 的 en_us 子集（音频归档和 TSV 转写），只下载了 test，与 fleurs_pt 同一修订
- `fleurs_en@legacy-final-v1-20261120`：fleurs_en@legacy（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 fleurs_en@legacy；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- 有含标点版本
- 含派生版本（与源数据可能重叠）

### full_duplex_bench

全双工英文评测 v1.0 / v1.5 公开子集

语言：en · 任务：full_duplex

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [full_duplex_bench@hf-800e9b2d5493](../../catalog/full_duplex_bench.yaml#L1) | 6.1 | 已登记 | 没有 |

- `full_duplex_bench@hf-800e9b2d5493`：仅限内部评测，禁止训练和再发布。七个公开包按归档名划分。ICC 遵循原始条款，其余包为 MIT。v1.5 每题两条输入，按 metadata.case_id 配对。target 为原清单 ref JSON。留出题号和原始 WAV 字节 SHA256

### gigaspeech

有声书、播客和 YouTube 英语（GigaSpeech）

语言：en · 任务：语音识别、diarization、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [gigaspeech@asr-clean-v1-20261228](../../catalog/gigaspeech_test.yaml#L1) | 39.8 | 已登记 | 没有 |
| [gigaspeech@asr-qc-linked-v1-20261228](../../catalog/af151_gigaspeech_turns.yaml#L1) | 867.1 | 已登记 | 没有 |
| [gigaspeech@asr-qc-scale-v1-20261226](../../catalog/asr_qc_scale_20261226.yaml#L133) | 664.9 | 已登记 | 没有 |
| [gigaspeech@eval-20260804](../../catalog/open_audio_eval.yaml#L218) | 40.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/gigaspeech/` |
| [gigaspeech@icefall-20260908](../../catalog/icefall_runtime.yaml#L229) | 10,050.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/gigaspeech/` |
| [gigaspeech@legacy-20260804](../../catalog/icefall_base.yaml#L190) | 10,050.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/gigaspeech/` |
| [gigaspeech@punc-teacher-v1-20261102](../../catalog/punc_teacher_v1.yaml#L895) | 54.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/gigaspeech/` |
| [gigaspeech@punc-written-en-v1-20261102](../../catalog/en_punc_written_v1.yaml#L72) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/gigaspeech/` |
| [gigaspeech@train-punc-v1-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L1789) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/gigaspeech/` |
| [gigaspeech@train-punc-v1-20261102-final-v1-20261120-kd-pool-v1-20261127](../../catalog/aline_musci_kd_v1.yaml#L3) | — | 未登记 | 没有 |
| [gigaspeech@train-punc-v1-20261102-final-v1-20261120-kd-pool-v1-20261127-musci-kd-v1-20261127](../../catalog/aline_musci_kd_v1.yaml#L311) | — | 未登记 | 没有 |
| [gigaspeech@train-punc-v1-20261102-final-v1-20261120-kd-pool-v2-20261130](../../catalog/aline_kd_pool_v2.yaml#L2) | — | 未登记 | 没有 |
| [gigaspeech@train-punc-v1-20261102-final-v1-20261120-kd-pool-v2-20261130-musci-kd-v2-20261130](../../catalog/aline_musci_kd_v2.yaml#L2) | — | 未登记 | 没有 |
| [gigaspeech@youtube-diarize-census-v1-20261009](../../catalog/diarization_raw_gigaspeech-census.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/gigaspeech/` |
| [gigaspeech@legacy-20260804](../../catalog/icefall_base.yaml#L190) | 10,000.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/gigaspeech/` |

- `gigaspeech@asr-clean-v1-20261228`：English ASR evaluation on the original recording timeline. Parent access and licensing terms apply.
- `gigaspeech@asr-qc-linked-v1-20261228`：普通英语 ASR 训练。可与首批合用，按原句替换父版对应记录，避免重复采样
- `gigaspeech@asr-qc-scale-v1-20261226`：普通英语 ASR 训练子集。使用原录、原切点和父版带标点文本，只替换父版对应记录，禁止交叠采样
- `gigaspeech@punc-teacher-v1-20261102`：gigaspeech@legacy-20260804 的 train 监督片段里的 Qwen3.8-27B 老师给 45000 句加的英文标点（44168 句去掉标点后与输入一致，ok=true）：custom.punctuation_teacher 记输出 text、ok 和模型看到的无标点输入 input。这批句子用来微调 Qwen3-4B 学生，抽样见 amphiondata scripts/punctuation/build_teacher_set_en.py。只含这些句子，text 与父版本相同，不是标点后的文本；录音沿用父版本，不复制音频。中间产物，供复现和比较学生，不直接用于训练。脚本 scripts/punctuation/register_punc_intermediates.py
- `gigaspeech@punc-written-en-v1-20261102`：gigaspeech@legacy-20260804 训练集原标注加英文书面化标点并恢复大小写（规范 en-v1，amphiondata written_punctuation_en）：Qwen3.8-27B 给 10 万条加标点，蒸馏到 Qwen3-4B 学生（LoRA）跑全量，不带听音提示。只插 , . ? ! ; : 和改大小写，转小写去标点后与原标注逐词一致；模型改了词的条目退回原标注只加句号；代词 I 统一大写，首字母大写，每条以 . ? ! 结尾。文件与源 supervisions 条数、顺序相同，只换 text；导出后逐条回读核对
- `gigaspeech@train-punc-v1-20261102-final-v1-20261120`：gigaspeech@train-punc-v1-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 gigaspeech@train-punc-v1-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `gigaspeech@train-punc-v1-20261102-final-v1-20261120-kd-pool-v1-20261127`：A 线序列级蒸馏的伪标注池：gigaspeech@train-punc-v1-20261102-final-v1-20261120 随机 25000 条（种子 20261127），排除 A 线去重清单，文本、录音和音频不变
- `gigaspeech@train-punc-v1-20261102-final-v1-20261120-kd-pool-v1-20261127-musci-kd-v1-20261127`：A 线序列级蒸馏：gigaspeech@train-punc-v1-20261102-final-v1-20261120-kd-pool-v1-20261127 的随机子集，目标换成 Musci 的贪心解码（与参考的榜单归一化 WER > 0.3 的丢弃，按 A 线去重清单排除），音频不变
- `gigaspeech@train-punc-v1-20261102-final-v1-20261120-kd-pool-v2-20261130`：A 线伪标注第二批的标注池：gigaspeech@train-punc-v1-20261102-final-v1-20261120，排除数据侧全量污染核查名单和第一批已标注的条目，文本、录音和音频不变
- `gigaspeech@train-punc-v1-20261102-final-v1-20261120-kd-pool-v2-20261130-musci-kd-v2-20261130`：A 线序列级蒸馏第二批：gigaspeech@train-punc-v1-20261102-final-v1-20261120-kd-pool-v2-20261130 标注池，目标换成 Musci 的贪心解码（与参考的榜单归一化 WER > 0.3 的丢弃，按 A 线去重清单排除），音频不变
- `gigaspeech@youtube-diarize-census-v1-20261009`：GigaSpeech XL 全部 YouTube 录音（YOU*，21,472 条 / 11,765.9 h）的说话人数普查，只做了一小部分，占位登记，不要用于训练。2026-10-09 用本机 MOSS-Transcribe-Diarize 0.9B 整条打说话人和文本，完成 1082 条成功（共 1087 行，含失败待重试），约占计划 5%；Qwen3-ASR 文本校验只做了 36 条。用户决定先做中文，英文暂缓，没有继续。local_moss_records：每行一条录音，target 是按时间排序的 [说话人][起-止] 文本，metadata.local_moss 保留教师返回的分块、说话人链接、身份断点和 speaker_census（三种说话人数：global_labels 偏高、global_active、max_chunk_active）。qwen3_asr_en_records：Qwen3-ASR 对 MOSS 片段的转写（metadata.qwen3_asr_en）。audio_slots 指向本版本 youtube_xl_recordings 里的同名录音。脚本 scripts/diarization_raw_labels/register_raw_labels.py
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`gigaspeech@train-punc-v1-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/gigaspeech/`）

### groundtruth_meetings_en_in

印度英语三人会议，房间麦加领夹麦（GroundTruth）

语言：en · 任务：语音识别、带说话人标注的语音识别、说话人分段与归属

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [groundtruth_meetings_en_in@hf-710b148ab41f](../../catalog/groundtruth_meetings_en_in.yaml#L1) | 10.2 | 已登记 | 没有 |
| [groundtruth_meetings_en_in@train-label-v1-20261201](../../catalog/groundtruth_meetings_en_in.yaml#L60) | 15.0 | 已登记 | 没有 |

- `groundtruth_meetings_en_in@hf-710b148ab41f`：GroundTruth 2026 年 3 月录制的印度英语（en-IN）小型会议：40 场、约 10.08 小时（36,289 秒），12 位说话人轮流组合，每场固定 3 人，同处一间小会议室。每场有一路房间内置麦克风的整场录音（48 kHz 双声道 AAC），另有每位参与者领夹近讲麦的单独音轨（48 kHz 单声道 AAC，共 120 条）， 可做远场/近讲对照；会议领域为 NonBusiness 28 场、BusinessTechnical 7 场、BusinessGeneral 5 场，附说话人和录音环境的 JSON 元数据。不含转写。CC BY-NC 4.0
- `groundtruth_meetings_en_in@train-label-v1-20261201`：GroundTruth 印度英语三人会议 40 场（10.19 h），上游没有转写。领夹轨做过门限处理（不说话时约 -102 dB），按“本轨 > -70 dB 且不低于最响轨 20 dB”取每人的发言段（合并 0.4 秒内间隙，补 0.15 秒），说话人按领夹轨定；房间麦和领夹轨时间对齐（抽 7 场，包络相关的时差 ≤10 ms）。每段用 Qwen3-ASR-1.7B（en）转写作文本，whisper-large-v3 逐段转写作核对；短于 2 秒的段和 whisper 自身循环输出的段不参与核对（whisper 在短段上会循环输出 Thank you.）。在三轨都没人说话的停顿处切 30–120 秒窗口，按窗口汇总两引擎不一致率，≤15% 保留：316 窗里保留 294 窗，再去掉 Qwen 写出中文等非拉丁字母的 9 窗，剩 285 窗。两个划分是同一批窗口、同一文本的两种音频：train_far 用房间麦（远场），train_near 用三条领夹轨相加（近讲）。文本是机器转写伪标签，Qwen 有时在句中断句；按规则 2 标点集合确定性规整
- 含派生版本（与源数据可能重叠）

### hifitts

英文有声书高保真朗读（Hi-Fi TTS）

语言：en · 任务：语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [hifitts@tts-unified-v0.1](../../catalog/tts_unified.yaml#L841) | 291.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/hifitts/`、`amphion-tts-data-1373259071:HiFiTTS/`（原始数据） |

- `hifitts@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等

### hifitts2

英文有声书高保真朗读（Hi-Fi TTS 2）

语言：en · 任务：语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [hifitts2@tts-unified-v0.1](../../catalog/tts_unified.yaml#L888) | 35,932.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/hifitts2/` |

- `hifitts2@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等

### icsi

伯克利 ICSI 英文工作会议（近讲混合音轨）

语言：en · 任务：语音识别、说话人分段与归属

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [icsi@modelscope-argmaxinc-20261025](../../catalog/icsi.yaml#L1) | 71.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/icsi/` |

- `icsi@modelscope-argmaxinc-20261025`：ICSI 会议语料：伯克利 ICSI 研究所 2000–2002 年录的 75 场真实英文工作会议（每场 3–10 人，共 53 位登记说话人），71.7 小时。这一版的音频是官方的近讲混合音轨（把所有人的头戴麦叠成一路，16 kHz 单声道），每场带说话人分段（12.9 万段），适合做说话人日志评测；另附官方 MRT 原始转写（含时间、说话人）和 NXT 标注（词、分段、对话行为），可做多人会议 ASR。不含远场桌面麦通道

### ielts_speaking

英语口语模拟面试录音

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ielts_speaking@en-train-v1-20261217](../../catalog/af433_r10_relabel.yaml#L434) | 15.6 | 已登记 | 没有 |
| [ielts_speaking@hf-5045c70ea687](../../catalog/ielts_speaking.yaml#L1) | 19.7 | 已登记 | 没有 |

- `ielts_speaking@en-train-v1-20261217`：IELTS 口语模拟面试的训练窗口。上游文字是 Whisper large-v3 转写，原样保留（含 uh、um 等填充词，带大小写和标点），不改写；用 Qwen3-ASR-1.7B 逐窗复核（Whisper 与上游同源，不作核对）。比对前两边去掉填充词，所以填充词本身没有核对；交付文本不留填充词时要先规整。只取面试时间窗内标为 Candidate / Examiner 的句子，连续句拼成约 25 秒的窗口（单句超过 25 秒不切，最长 30.18 秒）。保留 3,015 窗 / 15.64 h，丢掉 137 窗 / 0.55 h。 门槛沿用阿语规则，没有用人工标注校准；抽 25 条被丢窗口按文字看：7 条是真问题（时间戳错位把考官下一问拼进窗口、解说词）；3 条只差数字、拼写写法（改用 en_norm_v2 后已收回）；7 条是 Qwen 漏掉重复词、连字符写法或输出截短造成的误杀；8 条判不了（很短的窗口或两边各有错）。被丢窗里考官句占 48%，保留窗里占 42%。角色（custom.roles）沿用上游 Qwen3-14B 的结果，未复核；speaker 为空。源版本 hf-5045c70ea687 已按 video_id 排除 1 段与评测重合的录音，本版本不含它。抽查明细见 run_dir en/ielts-windows/dropped-review.tsv，被丢名单 en/ielts-windows/dropped.jsonl
- `ielts_speaking@hf-5045c70ea687`：上游为 Amanafif554/IELTS-Dataset-WAV-and-Trasnscription 的 c57b38aa。Whisper large-v3 自动转写，规则和 Qwen3-14B 校正角色和边界。 读 transcriptions/*.json 时按 video_id 应用 exclude_records，余 93 段。只用面试时间窗内标为 Candidate 或 Examiner 的句子。 7 份待复核，6 份无分数。分数来自模拟面试或标题。发布方未写明许可
- 含派生版本（与源数据可能重叠）

### iemocap_ser

英文双人表演对话情感识别评测（IEMOCAP）

语言：en · 任务：语音情感识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [iemocap_ser@eval-20260804](../../catalog/open_audio_eval.yaml#L895) | 1.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/iemocap_ser/` |

- 当前仅登记评测入口

### krisp_voice_isolation

旁边有人说话时的真实录音转写评测（Krisp）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [krisp_voice_isolation@hf-626bac8ca07f](../../catalog/krisp_voice_isolation.yaml#L1) | 5.6 | 已登记 | 没有 |

- `krisp_voice_isolation@hf-626bac8ca07f`：Krisp 2026-09 发布的英文真实录音评测集，265 条、5.6 小时，47 位说话人，32 kHz 单声道，没有人工混音。 call_center 和 work 两部分按固定脚本录：主说话人先说，第二个人加入同时说，主说话人停下只剩第二个人，主说话人再接上； 每段标 primary、mix、secondary、noise。参考文本只写主说话人（人工逐字转写，保留口误和重复），secondary 段参考为空， 用来测模型会不会把旁边的人声也转写出来，与本项目 asr_babble_bench、ts_asr_* 测的是同一类问题，但没有注册音频。 phone_calls 只有主说话人，测手机和车内信号失真。每个场景一个 metadata.jsonl（说话人、性别、设备、环境、分段文本）。 CC BY-NC 4.0，仅限非商用

### legco_speech_en

香港立法会会议英语

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [legco_speech_en@icefall-20260908](../../catalog/icefall_runtime.yaml#L2308) | 249.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/legco_speech_en/` |
| [legco_speech_en@legacy-20260804](../../catalog/icefall_base.yaml#L1911) | 249.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/legco_speech_en/` |

- 含派生版本（与源数据可能重叠）

### libri2mix

LibriMix 两人混合的目标说话人评测

语言：en · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [libri2mix_lib@eval-20260804](../../catalog/open_audio_eval.yaml#L1246) | 8.4 | 已登记 | 快照 20260914 |
| [libri2mix_snrp10@eval-20260804](../../catalog/open_audio_eval.yaml#L1352) | 8.4 | 已登记 | 快照 20260914 |
| [libri2mix_snrp5@eval-20260804](../../catalog/open_audio_eval.yaml#L1300) | 8.4 | 已登记 | 快照 20260914 |
| [libri2mix_tsstyle@eval-20260804](../../catalog/open_audio_eval.yaml#L1166) | 11.2 | 已登记 | 快照 20260914 |

- 当前仅登记评测入口

### libri3mix

LibriMix 三人混合的目标说话人评测

语言：en · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [libri3mix_lib@eval-20260804](../../catalog/open_audio_eval.yaml#L1273) | 10.9 | 已登记 | 快照 20260914 |
| [libri3mix_snrp10@eval-20260804](../../catalog/open_audio_eval.yaml#L1378) | 10.9 | 已登记 | 快照 20260914 |
| [libri3mix_snrp5@eval-20260804](../../catalog/open_audio_eval.yaml#L1326) | 10.9 | 已登记 | 快照 20260914 |
| [libri3mix_tsstyle@eval-20260804](../../catalog/open_audio_eval.yaml#L1192) | 16.3 | 已登记 | 快照 20260914 |

- 当前仅登记评测入口

### libricss

LibriSpeech 外放录制的模拟会议

语言：en · 任务：语音识别、重叠语音检测、speech_separation

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [libricss@hf-uglyducking-20261023](../../catalog/libricss.yaml#L1) | 10.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/libricss/` |

- `libricss@hf-uglyducking-20261023`：LibriCSS：把 LibriSpeech test-clean 句子拼成约 10 分钟的“会议”，在办公室里用扬声器外放，7 麦圆形阵列录制，英文 16 kHz。6 种条件（无重叠长停顿 0L、无重叠短停顿 0S、重叠 10%–40% 的 OV10–OV40）各 10 个 session，共 60 段、10.1 小时、5023 句。每个 session 有 `record/raw_recording.wav`（7 通道录音）、`clean/` （外放源信号，`mix.wav` 单声道、`each_spk.wav` 8 通道）和 `transcription/meeting_info.txt`（起止时间、说话人、LibriSpeech 句子 ID、文本）。用于多人重叠 ASR 和语音分离评测；句子来自 LibriSpeech test-clean，不要和它一起当训练数据

### libriheavy

英文有声书，带标点和大小写（Libriheavy）

语言：en · 任务：语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [libriheavy@tts-unified-v0.1](../../catalog/tts_unified.yaml#L954) | 51,044.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/libriheavy/` |

- `libriheavy@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等

### librimix

LibriSpeech 混合的目标说话人数据

语言：en · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [librimix@960-current-audio-record-20260910](../../catalog/librimix.yaml#L156) | 6,921.9 | 已登记：按目标样本累计混合音频，非去重语料时长 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librimix/` |
| [librimix@960-current-audio-record-20260910-punc-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L138) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/librimix/` |
| [librimix@960-current-source-20260910](../../catalog/librimix.yaml#L1) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librimix/` |
| [librimix@960-legacy-audio-record-20260910](../../catalog/librimix.yaml#L483) | 6,865.5 | 已登记：按目标样本累计混合音频，非去重语料时长 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librimix/` |
| [librimix@960-legacy-source-20260910](../../catalog/librimix.yaml#L440) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librimix/` |

- `librimix@960-current-audio-record-20260910`：LibriMix_960 当前训练与测试（英文小写）；纯转写、独立 enrollment/mixture、空转写负样本
- `librimix@960-current-audio-record-20260910-punc-20261102-final-v1-20261120`：librimix@960-current-audio-record-20260910-punc-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 librimix@960-current-audio-record-20260910-punc-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `librimix@960-current-source-20260910`：LibriMix_960 当前训练与测试（英文小写）；转换输入快照，时长见通用版本
- `librimix@960-legacy-audio-record-20260910`：LibriMix_960 历史训练入口（保留原英文大小写）；纯转写、独立 enrollment/mixture、空转写负样本
- `librimix@960-legacy-source-20260910`：LibriMix_960 历史训练入口（保留原英文大小写）；转换输入快照，时长见通用版本
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`librimix@960-current-audio-record-20260910-punc-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/librimix/`）

### librimix_test

LibriMix 官方测试 + SpeakerBeam 注册

语言：en · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [librimix_test@speakerbeam-v1-20261209](../../catalog/librimix_test.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/librimix_test/` |

- `librimix_test@speakerbeam-v1-20261209`：LibriMix（Cosentino 等 2020）test 的 2 人、3 人混音各 3,000 段，按官方 metadata 与 create_librimix_from_metadata.py 的 16 kHz、max、mix_clean 配方从 LibriSpeech test-clean 生成（float32 读取、乘增益、末尾补零、相加，16 位 WAV），全部与本机已有的 LibriMix 官方生成（librimix 源目录 LibriMix_960-e58e26ef/Libri{2,3}Mix/wav16k/max/test/mix_clean）逐样本相同。每段混音里每个说话人轮流当目标；注册音频按 BUT SpeakerBeam 的 map_mixture2enrollment（TSE 通用列表，TCP、SQ-Whisper 等 TS-ASR 论文沿用）取同一测试集另一段混音里此人的源信号（同一配方的 16 kHz max 源，增益相同、末尾补零到那段混音的长度）。参考文本为 LibriSpeech 原文（大写、无标点），取自 OpenSLR 官方 test-clean 包的 *.trans.txt；本机 LibriSpeech test-clean 的 2,620 个 flac 与该官方包逐字节相同。只用于评测，不进训练

### librisevoc

LibriSeVoc 声码器重合成（伪造检测）

语言：en · 任务：deepfake_detection

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [librisevoc@zenodo-15127251](../../catalog/librisevoc.yaml#L1) | 242.9 | 已登记 | 没有 |

- `librisevoc@zenodo-15127251`：LibriSeVoc（Sun et al., CVPR 2023 workshop）：LibriTTS 的真人语句（gt）及其用 6 种神经声码器（DiffWave、MelGAN、Parallel WaveGAN、WaveGrad、WaveNet、WaveRNN）逐句重合成的版本，每种 13,201 条，共 92,407 条 24 kHz 单声道 wav、242.91 小时；labels.generator 为声码器名或 bonafide，说话人取文件名里的 LibriTTS 读者编号。这 92,407 个文件和 speech_deepfake_bench 里的 LibriSeVoc 音频逐字节相同：spoofradar 的 librisevoc-test 用其中 18,487 条，df-arena 的 librisevoc-all 用全部。这里把 spoofradar 用的 18,487 条单列为 spoofradar_test（只作内部定位，不进训练），其余 73,920 条为 train；用 train 训练后，df-arena 的 librisevoc-all 成绩不再是盲测，要另报或排除。 经 COS 暂存目录 incoming/majunjie/20261210-deepfake/ 入库（AF-642，马浚杰从官方源下载上传，每个文件上传后读回比对 SHA256；开发机拉取后逐个文件对照上传清单 partial-batch-*.json 的 SHA256 和字节数核对）。 评测隔离：按语料原始语句编号（LibriTTS、VCTK、AISHELL-1/3、LJSpeech）和 speech_deepfake_bench 比对，源语句被评测集用到的记录登记为 bench-overlap-<划分> 名单（librisevoc-all 92,407；librisevoc-test 18,487），记录仍留在 train，要报某个评测集的盲测成绩时用对应名单作 exclude_records

### librispeech

英文有声书朗读（LibriSpeech）；含热词和加噪版

语言：en · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [librispeech@asr-qc-pilot-v1-20261226](../../catalog/asr_qc_pilot_20261226.yaml#L24) | — | 未登记 | 没有 |
| [librispeech@eval-20260804](../../catalog/open_audio_eval.yaml#L574) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech/` |
| [librispeech@hotwords-v1-20261102](../../catalog/hotwords_v1_20261102.yaml#L240) | 65.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech/` |
| [librispeech@icefall-20260908](../../catalog/icefall_runtime.yaml#L1) | 971.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech/` |
| [librispeech@legacy-20260804](../../catalog/icefall_base.yaml#L1) | 971.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech/` |
| [librispeech@punc-teacher-v1-20261102](../../catalog/punc_teacher_v1.yaml#L1007) | 51.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech/` |
| [librispeech@punc-written-en-v1-20261102](../../catalog/en_punc_written_v1.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech/` |
| [librispeech@train-punc-v1-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L2523) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech/` |
| [librispeech_test_clean@eval-20260804](../../catalog/open_audio_eval.yaml#L665) | 5.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech/` |
| [librispeech_test_clean_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L510) | 5.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech_test_clean_hotwords/` |
| [librispeech_test_other@eval-20260804](../../catalog/open_audio_eval.yaml#L697) | 5.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech/` |
| [librispeech_test_other_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L542) | 5.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech_test_other_hotwords/` |
| [librispeech_traffic_snr0@icefall-20260908](../../catalog/icefall_runtime.yaml#L3887) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech_traffic_snr0/` |
| [librispeech_traffic_snr0@recipe-1](../../catalog/icefall_traffic_derived.yaml#L1) | 10.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech_traffic_snr0/` |
| [librispeech_traffic_snr10@icefall-20260908](../../catalog/icefall_runtime.yaml#L4095) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech_traffic_snr10/` |
| [librispeech_traffic_snr10@recipe-1](../../catalog/icefall_traffic_derived.yaml#L253) | 10.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech_traffic_snr10/` |
| [librispeech_traffic_snr15@icefall-20260908](../../catalog/icefall_runtime.yaml#L4199) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech_traffic_snr15/` |
| [librispeech_traffic_snr15@recipe-1](../../catalog/icefall_traffic_derived.yaml#L379) | 10.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech_traffic_snr15/` |
| [librispeech_traffic_snr20@icefall-20260908](../../catalog/icefall_runtime.yaml#L4303) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech_traffic_snr20/` |
| [librispeech_traffic_snr20@recipe-1](../../catalog/icefall_traffic_derived.yaml#L505) | 10.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech_traffic_snr20/` |
| [librispeech_traffic_snr5@icefall-20260908](../../catalog/icefall_runtime.yaml#L3991) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech_traffic_snr5/` |
| [librispeech_traffic_snr5@recipe-1](../../catalog/icefall_traffic_derived.yaml#L127) | 10.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech_traffic_snr5/` |
| [librispeech@legacy-20260804](../../catalog/icefall_base.yaml#L1) | 960.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech/` |

- `librispeech@hotwords-v1-20261102`：librispeech@train-punc-v1-20261102 中被 TS 场景池（open-audio-llm 训练配方 train-data-v7set30）用作目标或干扰语音的句子，带热词标注：custom.hotwords 是这句里说到的热词，按本行文本的写法（英文按整词匹配、不分大小写，所有格算同一个词；本行文本里找不到的词去掉）；custom.hotword_labeling 记标注来源、标注时看到的文本和模型原始抽取。47421 句里 13808 句有热词。只含标过的句子，文本与父版本相同；录音沿用父版本，不复制音频。脚本 scripts/ts_hotwords/register_hotwords.py，标注工具 scripts/ts_hotwords/label_hotwords.py
- `librispeech@punc-teacher-v1-20261102`：librispeech@legacy-20260804 的 train 监督片段里的 Qwen3.8-27B 老师给 15000 句加的英文标点（14436 句去掉标点后与输入一致，ok=true）：custom.punctuation_teacher 记输出 text、ok 和模型看到的无标点输入 input。这批句子用来微调 Qwen3-4B 学生，抽样见 amphiondata scripts/punctuation/build_teacher_set_en.py。只含这些句子，text 与父版本相同，不是标点后的文本；录音沿用父版本，不复制音频。中间产物，供复现和比较学生，不直接用于训练。脚本 scripts/punctuation/register_punc_intermediates.py
- `librispeech@punc-written-en-v1-20261102`：librispeech@legacy-20260804 训练集原标注加英文书面化标点并恢复大小写（规范 en-v1，amphiondata written_punctuation_en）：Qwen3.8-27B 给 10 万条加标点，蒸馏到 Qwen3-4B 学生（LoRA）跑全量，不带听音提示。只插 , . ? ! ; : 和改大小写，转小写去标点后与原标注逐词一致；模型改了词的条目退回原标注只加句号；代词 I 统一大写，首字母大写，每条以 . ? ! 结尾。文件与源 supervisions 条数、顺序相同，只换 text；导出后逐条回读核对
- `librispeech@train-punc-v1-20261102-final-v1-20261120`：librispeech@train-punc-v1-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 librispeech@train-punc-v1-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`librispeech@train-punc-v1-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeech/`）

### librispeechmix

LibriSpeechMix 官方 TS 测试

语言：en · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [librispeechmix@official-test-v1-20261209](../../catalog/librispeechmix.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/librispeechmix/` |

- `librispeechmix@official-test-v1-20261209`：Kanda 等 2020 年发布的 LibriSpeechMix（SOT、SA-ASR 论文的评测集），按官方 list/test-clean-{1,2,3}mix.jsonl 与 utils/mix_wavs.py 从 LibriSpeech test-clean 生成：float64 读取、按 int(delay×16000) 前补零、末尾补零对齐后直接相加，16 kHz 16 位 WAV。每段混音里每个说话人轮流当目标（与 CONF-TSASR、Maeda 2025 等 TS-ASR 论文一致），注册音频为该目标的官方 speaker_profile（同一人另 2 句，不与混音里的句子重复），两句之间补 0.5 秒静音拼成一段；评测按客户端口径截取前 N 秒。参考文本为 LibriSpeech 原文（大写、无标点）。只用于评测，不进训练

### libritts_r

英文有声书 TTS 语料，音频经修复（LibriTTS-R）

语言：en · 任务：语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [libritts_r@tts-unified-v0.1](../../catalog/tts_unified.yaml#L998) | 583.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/libritts_r/`、`amphion-tts-data-1373259071:LibriTTS-R/`（原始数据） |

- `libritts_r@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等

### liva_au_conversations

澳大利亚英语双声道通话样本

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [liva_au_conversations@en-train-v1-20261217](../../catalog/af433_r10_relabel.yaml#L525) | 0.0 | 已登记 | 没有 |
| [liva_au_conversations@hf-194f0c0f9636](../../catalog/liva_au_conversations.yaml#L1) | 0.1 | 已登记 | 没有 |

- `liva_au_conversations@en-train-v1-20261217`：澳大利亚英语双声道通话公开样本（3 段 × 60 秒）。每轮按说话人所在声道切，文字原样用发布方转写（来源未知），去掉 8 条纯非语音事件。两个引擎逐轮机核：45 轮中 42 轮与某一引擎词错率 ≤0.2，其余 3 轮逐条对照两个引擎看过后全部保留。说话人按声道区分，性别和地区来自发布方 metadata。规模很小：6 个说话人，都是悉尼的男性，口音覆盖有限
- `liva_au_conversations@hf-194f0c0f9636`：澳大利亚英语双人通话的公开样本。每段左右声道分开，两路波形不同。transcripts/ 中 53 条标注有 8 条纯非语音事件。发布方仅说明完整版转写经过两轮人工复核，样本转写来源未知，须复核。只统计公开的三分钟。发布方未写明许可
- 含派生版本（与源数据可能重叠）

### ljspeech

LJSpeech 1.1 英语单人朗读（伪造检测真人侧）

语言：en · 任务：语音识别、deepfake_detection、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ljspeech@1.1](../../catalog/ljspeech.yaml#L1) | 23.9 | 已登记 | 没有 |
| [ljspeech@tts-unified-v0.1](../../catalog/tts_unified.yaml#L1045) | 23.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/ljspeech/`、`amphion-tts-data-1373259071:LJSpeech/`（原始数据） |

- `ljspeech@1.1`：LJ Speech 1.1：一位女性朗读 7 本非虚构书籍的英文片段，13,100 条 22.05 kHz 单声道 wav、23.92 小时，带人工转写 metadata.csv。记录里不带文本（人工转写在 source 目录的 metadata.csv）。这里登记为伪造语音检测的真人（bonafide）样本，和 wavefake@zenodo-5642694 里 7 个 ljspeech_* 声码器重合成目录成对使用（WaveFake 配方的真人侧）；发布方没有官方划分，全部放在 train。记录 target 全为 bonafide，labels.speaker 为 LJ。来源键 ljspeech:LJxxx-xxxx 与 WaveFake 的 LJSpeech 重合成共用，按录音编号排除时会同时排除两边。原始归档 LJSpeech-1.1.tar.bz2 的 SHA256（be1a3045…）由上传方核对过。公有领域。 经 COS 暂存目录 incoming/majunjie/20261210-deepfake/ 入库（AF-642，马浚杰从官方源下载上传，每个文件上传后读回比对 SHA256；开发机拉取后逐个文件对照上传清单 partial-batch-*.json 的 SHA256 和字节数核对）
- `ljspeech@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等

### magicdata_multistream_en

英文双人自然对话分轨录音（MagicData 样本）

语言：en · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magicdata_multistream_en@hf-6b3e11aea621](../../catalog/magicdata_multistream.yaml#L61) | 2.8 | 已登记 | 没有 |

- `magicdata_multistream_en@hf-6b3e11aea621`：MagicData 多声道自然对话数据的英文开源样本：8 段两人手机自由对话（消费、人文、金融、娱乐、情感等话题），8 位美国说话人 （纽约和加州，5 男 3 女），每人一条独立音轨，16 kHz 单声道 WAV，逐句人工转写带起止时间和事件标记，格式与中文样本相同。 规模很小，适合作分轨对话和全双工流程的小样本检查。卡片正文限定仅供学术研究、不得商用（YAML 未写许可证）

### magichub_en_children_read

中国儿童英语朗读（MagicHub）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_en_children_read@magichub-20210319](../../catalog/magichub_read.yaml#L606) | 1.7 | 已登记 | 没有 |

- `magichub_en_children_read@magichub-20210319`：MagicHub 开源的 ASR-SCEChilSC 中国儿童英语朗读语料：10 名 7 岁及以下的中国儿童（男女各 5）用手机读英语单词、短语和日常句子，共 2,266 句，室内录制。每句一个 WAV， UTTRANSINFO/UTTERANCEINFO.txt 给出人工转写，SPKINFO.txt 记录说话人性别、年龄、籍贯和设备。属照稿朗读。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_en_pakistani_read

巴基斯坦口音英语朗读（MagicHub）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_en_pakistani_read@magichub-20210819](../../catalog/magichub_read.yaml#L661) | 4.0 | 已登记 | 没有 |

- `magichub_en_pakistani_read@magichub-20210819`：MagicHub 开源的 ASR-SPakEDuSC 巴基斯坦口音英语朗读语料：7 人（男 4 女 3）用手机读英语日常句子，共 2,191 句，室内录制。每句一个 WAV，UTTRANSINFO/UTTERANCEINFO.txt 给出人工转写， SPKINFO.txt 记录说话人性别、年龄、籍贯和设备。属照稿朗读。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编），README 另写明未经许可不得再分发

### magichub_en_telephony_conversation

英语电话对话 8 kHz（MagicHub）

语言：en · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_en_telephony_conversation@magichub-20210319](../../catalog/magichub_conversation.yaml#L1422) | 5.1 | 已登记 | 没有 |

- `magichub_en_telephony_conversation@magichub-20210319`：MagicHub 开源的 ASR-ETeleCSC 英语电话对话：13 通电话、5.08 小时，8 kHz 单声道，每通两人在同一文件里（文件名 G201-1 等，同组号是同一组说话人的多通电话） 。逐句人工转写带起止时间、说话人编号和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### maryland_bill_hearings

马里兰州议会委员会听证英语

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [maryland_bill_hearings@hf-0083f57f7d5d](../../catalog/maryland_bill_hearings.yaml#L1) | 95.7 | 已登记 | 没有 |
| [maryland_bill_hearings@train-label-v1-20261201](../../catalog/maryland_bill_hearings.yaml#L64) | 85.3 | 已登记 | 没有 |

- `maryland_bill_hearings@hf-0083f57f7d5d`：马里兰州议会（Maryland General Assembly）委员会法案听证的转写评测集，音频取自议会官方 YouTube 频道的听证录像： 71 场听证、19 个委员会，按停顿切成约 2 分钟的片段，共 2,834 段、95.65 小时，16 kHz 单声道 FLAC（与 MP4 视频片段同存于 parquet）。 真实会议场景：议员、证人、工作人员轮流发言，有专名（议员姓名、法案编号）与数字，803 段标为多人重叠说话。 只下载 100h 配置（它包含 10h、1h 两个配置的全部样本），不下载 96 GB 的原始整场视频。 转写分两类，用 label_source 区分：human 300 段（10.20 小时，即 10h 配置）由两三个商用模型初稿、按分歧逐处人工听音核对改写，可作人工转写； auto_3model_rover 2,534 段（85.45 小时）是 mai-transcribe-2、gemini-3.5-transcribe、Nemotron-3.5-Transcribe 三模型 ROVER 共识， 未经人工核对（agreement_score ≥ 0.85），相当于模型伪标签，用作训练前须按 AmphionData 规则另行清洗。 CC0（州政府发布）
- `maryland_bill_hearings@train-label-v1-20261201`：只用 auto_3model_rover 的 2,534 段（三家商用模型 ROVER 共识，未经人工核对）。每段约 2 分钟整段用 Qwen3-ASR-1.7B 转写；与 ROVER 差 >10% 的段再用 whisper-large-v3 转写。两个引擎都与 ROVER 差 >15% WER 才丢：丢 3 段。Qwen 在 2 分钟长段上会编出整句（差异最大的 25 段 whisper 几乎都和 ROVER 一致），不能单独作丢弃依据。human 300 段（10 场听证，与 auto 段不同场）不进训练，作参照：Qwen 对人工 WER 中位 3.3%，ROVER 对 Qwen 中位 2.9%。文本按规则 2 标点集合确定性规整。原数据集是评测集，这里只取伪标签部分做训练
- 含派生版本（与源数据可能重叠）

### meetingbank

美国六城市议会会议录音（MeetingBank）

语言：en · 任务：语音识别、说话人分段与归属

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [meetingbank@hf-27779a666ff5](../../catalog/meetingbank.yaml#L1) | 3,416.7 | 已登记 | 没有 |
| [meetingbank@train-label-v1-20261203](../../catalog/meetingbank.yaml#L62) | 2,867.8 | 已登记 | 没有 |

- `meetingbank@hf-27779a666ff5`：MeetingBank（Hu 等，ACL 2023）：美国 6 个城市市议会的公开会议录音（视频来自 Granicus 存档），多人发言、议事规程和公众评论都有。论文称 1,366 场、3,579 小时以上；本仓库实有 1,335 个非空 mp3、3,416.7 小时：Alameda 126 个 538.7 h、Boston 32 个 72.6 h、Denver 404 个 998.2 h、King County 131 个 242.0 h、Long Beach 312 个 1,111.2 h、Seattle 330 个 453.9 h，多为 44.1 kHz 双声道。另有一个 Long Beach 文件在两个 zip 里重复，Denver 和 King County 各有一个 0 字节文件。 音频按城市打成不压缩的 zip（<城市>/mp3/*.zip）；每个城市另有转写 zip，每场一个 <音频名>.mp3.transcript.json，是机器转写（分段带说话人编号、逐词置信度和时间， 单位 100 纳秒），不是人工转写，1,322 个非空音频有对应转写；还有视频地址列表。会议纪要和摘要在 Zenodo 主数据里，不在本登记范围内。CC BY-NC-SA 4.0
- `meetingbank@train-label-v1-20261203`：MeetingBank 美国 6 个城市议会（Alameda、Boston、Denver、KingCounty、LongBeach、Seattle）1,322 场整场会议录音，上游是机器转写（按说话人分段，不是人工）。在上游分段的停顿处切 30–120 秒窗口，共 113,146 窗 / 3,154.8 h。标签用 Qwen3-ASR-1.7B 整窗转写，task asr，不分说话人；上游说话人分段只作未核对的元数据（metadata.upstream_speakers）。规则在两轮试跑（379 窗）上定：Qwen 与上游统一写法后 WER ≤10，且 Qwen 没有上游缺的连续 ≥12 词，直接保留（2,413.3 h）；否则用 whisper-large-v3 顺序长音频解码（带温度回退）再转一遍，Qwen 与 whisper ≤10，且 Qwen 没有上游和 whisper 都缺的连续 ≥12 词，保留（454.6 h）；其余丢弃。连续独有词这一条用来拦 Qwen 编出的整句、循环输出和歌词。保留 102,873 窗 / 2,867.8 h（90.9%）。丢弃 286.9 h：不一致 185.0 h，抽 20 条约四成是误杀，多在门槛边上，差在人名写法和口头词，其余是西语公众发言、点名表决段、whisper 幻觉等；连续独有词 101.5 h，抽 20 条约 18 条该丢（Qwen 循环、编句、歌词、把西语译成英语）；含非拉丁字母 0.5 h。保留比例按城市 90–95%，Boston 78.7%（点名和议案编号段多）；按窗长各档相近。文本：Boston 窗口里 Qwen 写的 document(s) 改成 docket(s)（526 处），“the eyes have it” 改成 ayes（43 处），补回 Qwen 拼接长音频时粘连的标点后空格；按规则 2 标点集合确定性规整，词不改。音频是版本目录 audio/ 下每场原始 mp3（从上游 zip 原样取出），按偏移读取已核对（6 个城市各一场，soundfile 与整段顺序解码逐样本一致）。CC BY-NC-SA 4.0，用户 2026-12-01 确认所有授权都可用于训练
- 含派生版本（与源数据可能重叠）

### meld_ser

美剧《老友记》对话情感识别评测（MELD）

语言：en · 任务：语音情感识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [meld_ser@eval-20260804](../../catalog/open_audio_eval.yaml#L863) | 2.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/meld_ser/` |

- 当前仅登记评测入口

### mls

英文有声书朗读（MLS 英语）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [mls@asr-qc-scale-v1-20261226](../../catalog/asr_qc_scale_20261226.yaml#L285) | 14,185.5 | 已登记 | 没有 |
| [mls@eval-20260804](../../catalog/open_audio_eval.yaml#L249) | 15.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mls/` |
| [mls@icefall-20260908](../../catalog/icefall_runtime.yaml#L147) | 44,691.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mls/` |
| [mls@legacy-20260804](../../catalog/icefall_base.yaml#L117) | 44,691.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mls/` |
| [mls@punc-written-en-v1-20261109](../../catalog/punc_written_mls_emilia.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/mls/` |
| [mls@legacy-20260804](../../catalog/icefall_base.yaml#L117) | 44,500.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mls/` |

- `mls@asr-qc-scale-v1-20261226`：普通英语 ASR 训练子集。使用原录、原切点和父版带标点文本，只替换父版对应记录，禁止交叠采样
- `mls@punc-written-en-v1-20261109`：mls@legacy-20260804 训练集原标注（全小写、无标点）加英文书面化标点并恢复大小写（规范 en-v1，amphiondata written_punctuation_en）， 学生 student-en-v1（与 punc-written-en-v1-20261102 同一模型）跑全量，不带听音提示。只插 , . ? ! ; : 和改大小写，转小写去标点后与原标注逐词一致。 只在连字符和空格上不同的输出（约 3.7%，如 story-hour 写成 story hour）把标点和大小写搬回原标注，原标注的词和连字符不变； 模型改了词的条目（约 1.7%，多为原标注粘词或 OCR 错字）退回原标注只加句号。代词 I 统一大写，首字母大写，每条以 . ? ! 结尾。 文件与源 supervisions 条数、顺序相同，只换 text；导出后逐条回读核对，0 个问题
- 含派生版本（与源数据可能重叠）

### msp_podcast_ser

英文播客情感识别评测（MSP-Podcast）

语言：en · 任务：语音情感识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [msp_podcast_ser@eval-20260804](../../catalog/open_audio_eval.yaml#L927) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/msp_podcast_ser/` |

- 当前仅登记评测入口

### nonverbaltts

—

语言：en · 任务：语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [nonverbaltts@tts-unified-v0.1](../../catalog/tts_unified.yaml#L1204) | 17.6 | 已登记 | 没有 |

- `nonverbaltts@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等

### notsofar

微软英文远场会议，真实录制与模拟（NOTSOFAR）

语言：en · 任务：语音识别、连续语音分离、diarization、重叠语音检测、带说话人标注的语音识别、说话人分段与归属

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [notsofar@hf-ba8fd0f034ce-recorded-240825.1](../../catalog/multilingual_multispeaker.yaml#L367) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/notsofar/` |
| [notsofar@hf-ba8fd0f034ce-sim-v1.5-200h](../../catalog/multilingual_multispeaker.yaml#L428) | 200.0 | 估算 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/notsofar/` |
| [notsofar_sdm@icefall-20260908](../../catalog/icefall_runtime.yaml#L3013) | 176.9 | 已登记：单远场麦克风标注片段 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/notsofar_sdm/` |
| [notsofar_sdm@meeting-windows-v1-20261008](../../catalog/diarization_raw_real-meetings.yaml#L288) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/notsofar_sdm/` |
| [notsofar_sdm@teacher-calibration-v1-20261009](../../catalog/diarization_raw_teacher-calibration.yaml#L193) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/notsofar_sdm/` |

- `notsofar_sdm@icefall-20260908`：标注片段时长，重叠语音或多麦克风可能重复计时
- `notsofar_sdm@meeting-windows-v1-20261008`：NOTSOFAR-1 真实会议（单通道 SC 设备 ch0，每个设备算一条录音，因为设备间采样不同步）的说话人归属 ASR 窗口（aligned_utterance_timestamps_v1）：人工标注的说话人和时间，转写为源清单文字，只去空白。按 30 / 120 / 300 / 600 s 切窗，每个 split 的 records 一行一个窗口，turns 在 metadata；train / dev / test 都有。音频由 audio-index 指向源数据集里的 ch0.wav，不复制。没有窗口被排除。脚本 scripts/diarization_raw_labels/register_raw_labels.py
- `notsofar_sdm@teacher-calibration-v1-20261009`：说话人日志老师校准（2026-10-09）：在有人工标注的 NOTSOFAR train 单通道 ch0 39 场 / 4.02 h 上比较本机 MOSS 0.9B、MOSS Pro、百炼 qwen-audio-3.1-asr-flash 三个老师，并用 Qwen3-ASR 对本机 MOSS 的每个片段做文本校验；付费调用经用户批准，仅用于这次校准。每个 *_records 文件一个老师，每行一条录音，target 是按时间排序的 [说话人][起-止] 文本，教师返回的分块、说话人链接、身份断点留在 metadata.<老师>；teacher_agreement_records 每行一个人工标注片段，metadata.teacher_agreement 记各老师的说话人、边界和字错误率（analysis/segments.jsonl，用于确定多老师一致性过滤门槛）。NOTSOFAR 的 qwen3_asr_records 是第一版，误用 to_language=zh 把英文部分译成中文，已被 qwen3_asr_en_records 更正，保留原始输出。录音沿用 notsofar_sdm@icefall-20260908 train_rec_0（只用其中被抽中的录音），不复制音频。脚本 scripts/diarization_raw_labels/register_raw_labels.py

### nptel2020

NPTEL2020 印度英语讲课的双引擎核对标签

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [nptel2020@train-label-v1-20261209](../../catalog/nptel2020.yaml#L56) | 10,235.3 | 已登记 | 没有 |
| [nptel2020@zenodo-2021-03](../../catalog/nptel2020.yaml#L1) | 13,358.3 | 已登记 | 没有 |

- `nptel2020@train-label-v1-20261209`：NPTEL2020（AI4Bharat 从 NPTEL YouTube 频道抓取的印度英语理工科讲课，按上传字幕切好的短句，平均 7.8 秒）逐句按音频重新转写。上游 train/valid/test 三个划分都并入 train（评测集里没有 NPTEL），原划分记在 metadata.source_split。字幕全大写、无标点、数字拼写，且常漏词、错词或与音频错位（valid 抽 2,076 句试跑：Qwen 与字幕 WER ≤10 只占 52% 时长），不直接当标签。每句用 Qwen3-ASR-1.7B（自动判语种）转写，Qwen 与字幕对不上的再用 whisper-large-v3 转写；比较先去半截词、规整、合并紧挨着的 1–3 词重复，再算边缘容忍 WER（同 UPS）。规则：Qwen 判为英语、无非拉丁字母、没有卡住重复（同一 1–3 词单位连续 ≥50 次），且 Qwen 与字幕或 Qwen 与 whisper 的 WER ≤10 时保留，标签用 Qwen 文本，其余丢。试跑按时长保留 77.3%（只用 whisper 核对 73.2%，印度口音和术语让 whisper 错得多；字幕补救的段抽 6 段 Qwen 都对）。全量 6,251,020 句 / 13,358.1 h（源包里 649 个空 wav 跳过）保留 4,843,138 句 / 10,235.3 h（按时长 76.6%，三个上游划分都在 76.6–76.7%），其中字幕核对通过 3,281,328 句、whisper 核对通过 1,561,810 句（metadata.verified_by），覆盖 17,728 个讲课视频；丢对不上 1,368,003 句 / 3,035.0 h、非英语 34,867 句 / 75.4 h、非拉丁字母 4,933 句 / 12.2 h、卡住重复 79 句 / 0.2 h。文本按规则 2 标点集合确定性规整，词不改。已知局限：字幕切点与说话不齐，句首句尾常是半句话；抽查第一块，约 0.6% 时长的保留句 Qwen 词数不到字幕一半，抽查的句子是字幕与音频错位（Qwen 文字是字幕的一段），按能量看的一句在转写出的话之后基本是静音。音频是版本目录 audio/ 下从上游 tar 原样取出的 16 kHz 单声道 wav。原视频以 YouTube Creative Commons（CC BY）发布。训练时用 train_exclude_records 排除 3 句（评测隔离）
- `nptel2020@zenodo-2021-03`：AI4Bharat 2020 年 4 月从 NPTEL-HRD YouTube 频道抓取的讲课视频（只取有人工上传字幕的视频）：印度口音英语，覆盖工程、计算机、数学、自然科学等课程，术语密集。 按 LibriSpeech 格式切成短句，每条一个 16 kHz 单声道 wav、一个 txt 文本和一个 json 元数据。实测 train 5,001,549 条 10,687.9 小时、valid 624,968 条 1,334.7 小时、test 625,152 条 1,335.7 小时，共 6,251,669 条 13,358.3 小时，少于项目 README 说的约 15,700 小时。文本来自视频的人工上传字幕，不是逐字转写， 切分对齐质量不一（作者另给出 Pure-Set 小样本，不在本次下载内）；valid 和 train 各有 1 条 txt 为空、1 条 wav 没有 json。原视频以 YouTube Creative Commons（CC BY）发布。 压缩 1,210.3 GB，Zenodo 上 26 个 .tar.gz 分卷（train 20 个、valid 3 个、test 3 个），同一 split 的分卷按顺序拼接后才是完整的 tar.gz
- 含派生版本（与源数据可能重叠）

### open_clinical_conversations

英文模拟问诊录音合集（含 OSCE 272 场）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [open_clinical_conversations@hf-06053cd9be2e](../../catalog/open_clinical_conversations.yaml#L1) | 51.9 | 已登记 | 没有 |

- `open_clinical_conversations@hf-06053cd9be2e`：Sully.ai 把四个公开的医患对话数据整理成统一格式（2026-11 发布）。有音频的部分：272 场 Fareez 等人（Scientific Data 2022）的 加拿大 OSCE 问诊录音，医生与扮演患者按病例卡即兴问诊，以呼吸科为主（呼吸 213、肌骨 46、消化 6、心血管 5、皮肤和综合各 1）， 共 51.9 小时，原始数据在 figshare 上以 CC0 发布（本机访问 figshare 返回 403，所以从这份整理版获取）；另 57 场 PriMock57， 医生和患者两轨被混成单声道，与本项目已有的 primock57 是同一批问诊，所以这一划分加了 group，不计入总时长。音频统一转成 16 kHz 单声道 MP3，转写按 Clinician/Patient/Family member 分轮次（OSCE 26,572 轮），连续同一说话人的轮次已合并，没有逐句时间。 卡片称全部是角色扮演、人工转写，原论文的转写流程未核对。encounters.jsonl 另含 207 场 ACI-Bench 和 MTS-Dialog 1,701 段 对话文本（无音频），可用于对话转病历的文本评测。整体按 CC BY 4.0 分发，每行带来源许可证

### open_yap

熟人之间的英文双声道自然对话样本（Open Yap 1K）

语言：en · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [open_yap@hf-a08b1c80e501](../../catalog/open_yap.yaml#L1) | 8.9 | 已登记 | 没有 |
| [open_yap@train-label-v1-20261201](../../catalog/open_yap.yaml#L62) | 8.8 | 已登记 | 没有 |

- `open_yap@hf-a08b1c80e501`：The Agentic Data Company 2026-09 发布的 Open Yap 1K 的公开样本：16 段、8.92 小时、8 位说话人的英文自然对话， 双方是朋友或家人，用自己的设备在真实环境里通话，每人一条 48 kHz 单声道 FLAC 音轨，保留重叠、附和、笑声。 每段一个 JSON：两侧词级时间戳转写、话题、轮次统计、说话人自报的年龄段/性别/口音、响度和底噪等测量值。 转写是 Deepgram Nova-3 自动生成，未经人工核对。仓库里 open-yap-1k-sample.tar 与 shard-00000/00001.tar 是同样的 16 段， 不要重复计数。样本为 CC BY 4.0（可商用），附带请求：不要识别说话人、不要克隆具体某人的声音。完整 1,000 小时语料需按 Open Yap 1K 数据使用协议向发布方申请，不在 Hugging Face 上
- `open_yap@train-label-v1-20261201`：Open Yap 1K 公开样本（16 段、8.92 h，每人一条音轨）。说话人按音轨定；上游 Deepgram Nova-3 词级转写按 0.6 秒间隔拼成语句，在两轨都没人说话的停顿处切 30–120 秒窗口，每条音轨只取本人发言片段拼起来用 Qwen3-ASR-1.7B 转写比对，窗口内总编辑数 / 参照词数 ≤30% 保留：300 窗全部通过（中位 5%，p99 15%）。文本按规则 2 标点集合确定性规整。整窗用长静音时 Qwen 会编句子，所以核对用裁剪拼接的音频。样本附带请求：不要识别说话人、不要克隆具体某人的声音
- 含派生版本（与源数据可能重叠）

### otospeech_full_duplex_280h

英语真人双人全双工对话（otoSpeech 280h）

语言：en · 任务：full_duplex_dialogue

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [otospeech_full_duplex_280h@hf-2414bdaaa9c9](../../catalog/otospeech_full_duplex_280h.yaml#L1) | 289.0 | 已登记 | 没有 |

- `otospeech_full_duplex_280h@hf-2414bdaaa9c9`：oto 发布的英语双人全双工对话：两位真人参与者按话题提示（random-chat 927 段）或产品点评（product-review 198 段）在线交谈， 每段一个 48 kHz 双声道 FLAC，一人一个声道，保留重叠、打断、笑声，录音设备和房间各不相同。共 1,125 段、289.01 小时（卡片写约 280 小时）， 425 个说话人编号。每段一个 json：时长、话题和提示、静音处理过的区间（redacted_segments，共约 0.52 小时，因隐私被静音，训练时宜跳过）、 说话人资料（年龄、性别、母语、居住国等，自愿填写可能缺）、会后问卷和人工 / 内部评级。没有转写，原始未处理版本。 这是 gated 数据集，用 Boxp 账号在 Hugging Face 点同意后下载（创始人 12-15 决定）。CC BY 4.0（可商用）；卡片要求不得识别或去匿名化说话人、 不得还原被静音的内容。发布方另有处理过的 141 小时版本和 1,125 小时商用版，这里没有收

### otospeech_task_oriented_20h

英语真人双人任务型全双工对话（20h）

语言：en · 任务：full_duplex_dialogue

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [otospeech_task_oriented_20h@hf-1a575fae19e8](../../catalog/otospeech_task_oriented_20h.yaml#L1) | 20.0 | 已登记 | 没有 |

- `otospeech_task_oriented_20h@hf-1a575fae19e8`：oto 发布的英语双人任务型全双工对话：两位真人在线合作完成 7 类任务（看图聊天 photo-talk 35 段、找不同 18、NASA 求生排序 11、画像描述 9、招聘决策 8、 七巧板指挥 5、口述填表 2），每段一个 48 kHz 双声道 FLAC，一人一个声道。共 58 段、20.01 小时、27 个说话人编号。每段 json 带和录音时间线对齐的 交互事件（点击、翻页、提交等，带时间戳）、任务状态、参与者产出物（artifacts/）、说话人资料和会后问卷；任务素材在 resources/， 其中 Photo Talk 用的 YFCC/Flickr 图片没有随包分发，只给了链接和署名。没有转写。会话类型都是 task-session，和 otoSpeech 280h 的 random-chat / product-review 会话不重复。发布方导出清单标 release_eligible: true，自动做过 PII 静音处理，参与者编号是 HMAC 假名。 这是 gated 数据集，用 Boxp 账号在 Hugging Face 点同意后下载（创始人 12-15 决定）。CC BY 4.0（可商用）；卡片要求不得识别说话人、不得还原被静音的内容， 任务素材按 resources 里记录的各自许可署名

### otospeech_task_oriented_v2

英语真人双人任务型全双工对话（v2）

语言：en · 任务：full_duplex_dialogue

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [otospeech_task_oriented_v2@hf-352cd782f344](../../catalog/otospeech_task_oriented_v2.yaml#L1) | 17.4 | 已登记 | 没有 |

- `otospeech_task_oriented_v2@hf-352cd782f344`：oto 发布的英语双人任务型全双工对话第二批：在 otoSpeech-full-duplex-task-oriented-20h 之后采集，那 58 段不重复。11 类任务（看图聊天 13 段、找不同 10、 NASA 求生排序 8、文字游戏 5、和 AI 一起聊 3、七巧板指挥 3、招聘决策 2、画像描述 2、口述填表 2、协同浏览 2、AI 任务 1），每段一个 48 kHz 双声道 FLAC， 一人一个声道。共 47 段、17.38 小时、29 个说话人编号，8,301 个和录音时间线对齐的交互事件、10 个参与者产出物。没有转写。 注意：发布方的导出清单 export-manifest.json 标 release_eligible: false，未完成项写的是“音频、事件和产出物的人工隐私审核”和“任务素材再分发许可审核”， 但仓库按 CC BY 4.0 公开发布；用于训练没有问题，对外再分发前先确认这两项。自动做过 PII 静音处理，参与者编号是 HMAC 假名。 这是 gated 数据集，用 Boxp 账号在 Hugging Face 点同意后下载（创始人 12-15 决定）。CC BY 4.0（可商用）；卡片要求不得识别说话人、不得还原被静音的内容

### otospeech_video_full_duplex_21h

英语真人双人全双工对话带视频（oto）

语言：en · 任务：full_duplex_dialogue

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [otospeech_video_full_duplex_21h@hf-63ba6ad7cabf](../../catalog/otospeech_video_full_duplex_21h.yaml#L1) | 20.7 | 已登记 | 没有 |

- `otospeech_video_full_duplex_21h@hf-63ba6ad7cabf`：oto 发布的英语双人全双工对话带视频版：两位真人在线自由交谈（random-chat），每人一路摄像头和一个音频声道。共 81 段、20.65 小时、27 个说话人编号， 每段一个 48 kHz 双声道 FLAC、两路单人 MP4 视频、两份单人逐词带时间戳的转写（发布方给的自动识别结果，带置信分，卡片说明可能有识别和对齐错误、没有人工校对）， 以及说话人资料、话题和问卷。会话编号和 otospeech_full_duplex_280h 没有重合。这是 gated 数据集，用 Boxp 账号点同意后下载（创始人 12-15 决定）。 许可不是 CC：见 license_terms，商用训练允许，但有不得再分发、不得克隆声音、对外模型条款须带限制、收到移除通知 30 天内删除等义务

### perit_duplex_support

英语客服角色扮演对话双声道（Perit）

语言：en · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [perit_duplex_support@hf-2b280ef13753](../../catalog/perit_duplex_support.yaml#L1) | 5.1 | 已登记 | 没有 |
| [perit_duplex_support@train-label-v1-20261210](../../catalog/perit_duplex_support.yaml#L59) | 4.5 | 已登记 | 没有 |

- `perit_duplex_support@hf-2b280ef13753`：Perit 2026-10 在 HF 发布的英语客服对话：8 位美国英语母语表演者分 4 组搭档，按脚本或场景扮演客服和顾客，共 45 段、5.10 小时，涵盖医疗预约、账单支付、航旅、保险理赔、 IT 支持等；每段双声道 48 kHz WAV，一人一个声道，重叠、插话、附和照原样保留，整段做过 -16 LUFS 响度归一化（两个声道联合处理）。metadata.csv 给出角色、场景、 脚本编号、原始采样率和各声道首次发声时间（哪一声道是客服不固定）。没有转写，需要打标。属照稿/情景表演，不是真实来电。CC BY 4.0
- `perit_duplex_support@train-label-v1-20261210`：Perit 公开的 45 段英语客服角色扮演（5.1 h，8 位演员，一人一个声道，哪个声道是客服每段不同），上游没有转写。按声道电平切发言段：10 ms 帧高于 max(-50 dB, 本声道 5% 分位 +10 dB) 且不低于另一声道 20 dB 算本人在说，间隔 <0.4 s 合并，<0.25 s 丢，两端各留 0.15 s，超过 28 s 在最静处切开。Qwen3-ASR-1.7B 逐段转写作文本，whisper-large-v3 逐段核对。3,890 段里 613 段 whisper 输出固定的幻觉句（Thank you.、Subtitles by the Amara.org community 等）而 Qwen 写的不同（多是 Oh/Okay，几处编出整句），这些段电平中位 -41 dB（说话段 -13 到 -17 dB），是呼吸和杂音，不算发言；Qwen 写成“嗯。”的 15 段哼声改用 whisper 文本。两个声道都不说话的停顿处切 30–120 秒窗口，窗口总编辑数 / 参照词数 ≤15% 保留：163 窗 / 4.51 h；拒 3 窗 / 0.09 h，都是同一段对话里逐字母念车牌、保单号（Qwen 写单词、whisper 写数字）。说话人按声道定（ch0/ch1），客服/客户角色见上游 metadata.csv。文本按规则 2 标点集合确定性规整。演员是脚本表演，不是真实客服电话。CC BY 4.0。评测隔离：同句检查和包含检查（≥13 词连续相同或 6–12 词整句包含）都是 0 条
- 含派生版本（与源数据可能重叠）

### podcast_fillers

英语播客整集（PodcastFillers 音频）

语言：en · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [podcast_fillers@hf-5fa6e462b3d3](../../catalog/podcast_fillers.yaml#L1) | 145.2 | 已登记 | 没有 |
| [podcast_fillers@train-label-v1-20261201](../../catalog/podcast_fillers.yaml#L60) | 140.8 | 已登记 | 没有 |

- `podcast_fillers@hf-5fa6e462b3d3`：Adobe Research（Zhu、Caceres、Salamon，Interspeech 2022）的 PodcastFillers：199 集完整英语播客、145 小时、350 多位说话人，男女均衡，音频取自 SoundCloud 上按 CC 许可发布的节目，逐集许可见 metadata.csv：CC BY 3.0 100 集、CC BY-SA 3.0 79 集、CC BY-ND 3.0 20 集。原版另附 85,803 个人工标注的音频事件（约 3.5 万个 uh/um 填充词，其余是呼吸、笑声、音乐等）和自动转写，标注为非商用许可，不在这个副本里。原版放在 Zenodo（本机访问被拒），这里登记 Hugging Face 上 ylacombe 按集整理的 mp3 副本：按原划分放在 data/train、validation、test 下（173、6、20 集，44.1 kHz 双声道 mp3），另有 metadata.csv；data/.DS_Store 是上传者的 macOS 目录缓存，无用
- `podcast_fillers@train-label-v1-20261201`：PodcastFillers 199 集英语播客（145.17 h）。流程同 emilia2_en_dialogue_diarize@moss-transcribe-diarize-0.9B：本地 MOSS-Transcribe-Diarize 0.9B 整集打说话人和文本，在停顿处切 30–120 秒窗口，Qwen3-ASR-1.7B 英文整窗核对（WER ≤15），整窗保留或丢弃。保留 4,902 窗 / 140.9 h；文字不过 130 窗 / 3.3 h（抽 20 条：约一半是 MOSS 把英文写成德语、漏句，约一半是 Qwen 把片尾音乐写成歌词或幻觉），循环输出 9 窗。没有上游说话人参照，说话人只来自 MOSS，没有独立核对（有窗口被分成 8 人以上）。含非拉丁字母的 1 窗去掉。文本按规则 2 标点集合确定性规整。逐集许可见源 metadata.csv（CC BY / BY-SA / BY-ND 3.0），用户 2026-12-01 确认都可用于训练
- 含派生版本（与源数据可能重叠）

### primock57

英文全科医生模拟问诊分轨录音（PriMock57）

语言：en · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [primock57@github-cd2ac707ad03](../../catalog/primock57.yaml#L1) | 8.6 | 已登记 | 没有 |

- `primock57@github-cd2ac707ad03`：Babylon Health 的全科远程问诊模拟数据（ACL 2022）：7 位执业医生与 57 位扮演患者的员工按病例卡进行线上视频问诊，共 57 场、8.6 小时， 医生和患者分轨（16 kHz 16 bit WAV，源自 Opus 编码的视频流），transcripts/ 下是逐句人工转写的 Praat TextGrid（共 7,108 个非空区间）， 另有医生写的问诊记录、病例清单和笔记生成的人工评测数据。对话内容是按病例卡即兴进行的，不是真实患者，但说话方式自然，适合 医疗场景对话识别、带说话人识别和医患对话评测。CC BY 4.0

### sbcsae

美式英语自然口语对话（SBCSAE）

语言：en · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [sbcsae@openslr-155](../../catalog/sbcsae.yaml#L1) | 23.3 | 已登记 | 没有 |

- `sbcsae@openslr-155`：加州大学圣塔芭芭拉分校语言学系编纂的 Santa Barbara Corpus of Spoken American English（原由 LDC 分四部分发行，2000–2005）， OpenSLR 155 镜像的完整版：60 段各约 20 分钟、共 23.3 小时的自然口语互动，录于美国各地，说话人背景和对话场合多样， 22.05 kHz（56 段立体声、4 段单声道）。每段同时给出 WAV、MP3，以及带时间标记的 TRN 和 CHAT（.cha）两种格式转写，docs/ 下有说话人和片段信息表。只有一个归档文件、上游没有公布哈希，下载时做了完整的 gzip 流校验，sha256 是本地计算值。规模小、录音年代较早，主要用于自然对话 ASR 评测和对话分析。CC BY-ND 3.0 US （禁止演绎：可以使用和原样分发，但不得发布修改后的版本）

### seamless_interaction

面对面双人对话音视频 dev/test（Seamless）

语言：en · 任务：语音识别、full_duplex_dialogue、带说话人标注的语音识别、说话人分段与归属

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [seamless_interaction@hf-ba9e212ab927](../../catalog/seamless_interaction.yaml#L1) | 250.8 | 已登记 | 没有 |
| [seamless_interaction@train-audio-flac16-20261211](../../catalog/seamless_interaction.yaml#L146) | 7,831.5 | 已登记 | 没有 |
| [seamless_interaction@train-label-v1-20261203](../../catalog/seamless_interaction.yaml#L61) | 104.8 | 已登记 | 没有 |

- `seamless_interaction@hf-ba9e212ab927`：Meta 的 Seamless Interaction 数据集（4,000 多小时面对面双人互动），这里只下载了 dev 和 test，train 约 27 TB 没下。包括 naturalistic（自由交谈）和 improvised（按情境提示即兴对话）两类，共 719 个 WebDataset tar、808.1 GB，体积大部分是视频。每个 tar 按参与者打包：去串音后的单人 wav（48 kHz 单声道 float）、HD 视频、动作特征 npz，以及 json 里的转写和 VAD；extras/ 下另有单独打包的音频、转写、VAD、动作和视频。共 4,641 个 wav，按文件名去重后 4,439 个、250.8 小时，每个是一位参与者的单独音轨，对应 2,219 段对话（2,190 段两人都有）、289 位参与者。上游有重复：201 个 wav 在多个 tar 里出现且内容完全相同，其中 129 个同时在 dev 和 test 里，155 个同时在 improvised 和 naturalistic 里，拿来做评测要先去重。转写是自动生成的逐词对齐结果（带置信分），不是人工转写，约 95% 的 wav 有转写；抽样文本是英语。CC BY-NC 4.0
- `seamless_interaction@train-audio-flac16-20261211`：Meta Seamless Interaction 的 train 部分，只取音频和转写：每段对话两位参与者各一条去串音后的单人音轨，适合全双工对话训练（每人一路）。上游 train 是 20,728 个 WebDataset tar（约 27 TB，大部分是视频），这里用 HTTP 范围请求只读 tar 里的 .wav 和 .json 成员，没下视频（.mp4）和动作特征（.npz），也没下 extras/。 wav 原为 48 kHz 单声道 float32，转存为同采样率 16 位 FLAC（没有样本超出 ±1，转换只损失量化精度）；json 是上游转写和 VAD，原样保存。 共 124,516 条音轨、7,831.5 小时、3,344 位参与者：naturalistic（自由交谈）45,002 段对话 5,212.1 h，improvised（按情境提示即兴对话）17,322 段 2,619.4 h。 564 条上游音轨没有声音（0 帧，转写也为空），只在索引里记为 empty。转写是自动生成的逐词对齐结果（带置信分），不是人工转写，需要打标。 和已登记的 dev/test（hf-ba9e212ab927）没有相同的音轨或对话，但有 99 位参与者两边都出现，拿 dev/test 做评测时要按说话人去重。CC BY-NC 4.0。 exclude_records 的编号是会话编号，即成员名去掉 `_P<参与者>` 和扩展名后的 `V<nn>_S<nnnn>_I<nnnnnnnn>`，命中的会话两条音轨都跳过
- `seamless_interaction@train-label-v1-20261203`：Seamless Interaction 的 dev/test（naturalistic、improvised）面对面英语双人对话，每位参与者一条已去串音的音轨，上游是自动逐词转写（不是人工）。同名音轨去重后转成 16 kHz FLAC（版本目录 audio16k/，4,290 条）。7 段对话两条音轨都是空文件；136 段有一方没有任何上游转写，其中不少音轨明显有人声，整段跳过。其余 2,002 段在两人都不说话的停顿处切 30–120 秒窗口，每条音轨只取本人发言片段拼接后用 Qwen3-ASR-1.7B 转写比对，窗口内总编辑数 / 参照词数 ≤30% 保留：3,881 窗 / 104.84 h；拒 192 窗 / 4.89 h，抽 20 条看约 13 条是两轨互相串音、上游把对方的话写进本人轨，约 4 条整窗只有零星附和，约 2 条误杀。说话人按音轨定。664 条源音轨本身有削波（峰值 1.0，削波样本中位 0.005%），未处理。文本按规则 2 标点集合确定性规整
- 含派生版本（与源数据可能重叠）

### singapore_english

新加坡口音英语（Hugging Face 来源）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [singapore_english@icefall-20260908](../../catalog/icefall_runtime.yaml#L429) | 3.9 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/singapore_english/` |
| [singapore_english@legacy-20260804](../../catalog/icefall_base.yaml#L375) | 3.9 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/singapore_english/` |
| [singapore_english@legacy-20260804](../../catalog/icefall_base.yaml#L375) | 2.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/singapore_english/` |

- `singapore_english@legacy-20260804`：新加坡英语；登记 cleaned 标注，尚未核实清洗引擎和规则
- 含派生版本（与源数据可能重叠）

### singaporean

新加坡口音英语小样本

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [singaporean@icefall-20260908](../../catalog/icefall_runtime.yaml#L393) | 0.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/singaporean/` |
| [singaporean@legacy-20260804](../../catalog/icefall_base.yaml#L335) | 0.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/singaporean/` |
| [singaporean@legacy-20260804](../../catalog/icefall_base.yaml#L335) | 0.2 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/singaporean/` |

- `singaporean@legacy-20260804`：新加坡英语；登记 cleaned 标注，尚未核实清洗引擎和规则
- 含派生版本（与源数据可能重叠）

### slr162_noisy_conversation

约 1 小时多人嘈杂环境英语对话（OpenSLR 162）

语言：en · 任务：语音识别、带说话人标注的语音识别、说话人分段与归属

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [slr162_noisy_conversation@openslr-162](../../catalog/slr162_noisy_conversation.yaml#L1) | 1.0 | 已登记 | 没有 |
| [slr162_noisy_conversation@train-label-v1-20261201](../../catalog/slr162_noisy_conversation.yaml#L59) | 0.9 | 已登记 | 没有 |

- `slr162_noisy_conversation@openslr-162`：尼日利亚明纳联邦理工大学 Rasheed Mudasiru 的本科项目录音（2025）：真实声学环境下多人英语自然交谈，有重叠说话和明显背景噪声，用于音频取证、多说话人分离和语音增强研究。 页面写 63 分钟；实际 zip 内 190 个 WAV，其中 189 个可读、共 59.05 分钟，audio_189.wav 只有 44 字节文件头。片段多为 15–25 秒（20 秒的 110 个），格式不统一： 48 kHz 双声道 126 个、44.1 kHz 单声道 45 个、48 kHz 单声道 18 个，均为 16 位 PCM。另有 info.txt、about.html。不含转写和说话人标注。单个 zip，OpenSLR 未公布哈希，sha256 为本地计算。MIT
- `slr162_noisy_conversation@train-label-v1-20261201`：OpenSLR 162（本科生项目录制的嘈杂多人英文对话，189 段、每段约 20 秒，audio_189.wav 只有文件头，已跳过）。MOSS-Transcribe-Diarize 0.9B 打说话人和文本，每段整段作为一个窗口用 Qwen3-ASR-1.7B 核对（WER ≤15）：保留 176 段 / 0.94 h。说话人没有独立核对。文本按规则 2 标点集合确定性规整
- 含派生版本（与源数据可能重叠）

### slurp

英语智能家居口令真人录音（SLURP）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [slurp@zenodo-4274930](../../catalog/slurp.yaml#L1) | 57.4 | 已登记 | 没有 |

- `slurp@zenodo-4274930`：Spoken Language Understanding Resource Package（EMNLP 2020）：真人对着设备念众包写好的智能家居口令 （18 个场景、46 种动作、93 种意图，带实体标注），每句同时用近讲耳麦（文件名带 -headset）和若干远场设备录音，共 72,395 条 16 kHz 单声道 FLAC、57.4 小时。官方划分 train 11,514 句 / 50,628 条录音、devel 2,033 / 8,690、test 2,974 / 13,078； 三个划分之间没有相同录音，但说话人大量重合（metadata.json 里有 174 个说话人编号，train 与 test 共有 136 个）， 不是按说话人切分的。文本取 GitHub 仓库 pswietojanski/slurp 的 train/devel/test.jsonl（口令原文、规范化文本、意图、实体、 每条录音的文件名）和 metadata.json（每条录音的说话人编号和众包核对状态）。同一份 Zenodo 记录里的 slurp_synth（TTS 合成） 和 GitHub 里的 train_synthetic.jsonl 不收。音频 CC BY-NC 4.0（不可商用），文本 CC BY 4.0

### spgispeech

SPGISpeech 1.0 开发集（dev 三分之一）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [spgispeech@hf-14e69dd3b80e-dev-v1-20261129](../../catalog/aline_board_dev_v1.yaml#L255) | — | 未登记 | 没有 |
| [spgispeech@hf-14e69dd3b80e-s](../../catalog/spgispeech.yaml#L3) | — | 未登记 | 没有 |
| [spgispeech@hf-14e69dd3b80e-s-final-v3-20261127](../../catalog/spgispeech.yaml#L48) | — | 未登记 | 没有 |
| [spgispeech@hf-14e69dd3b80e-s-final-v3-20261127-musci-kd-v1-20261127](../../catalog/aline_musci_kd_v1.yaml#L388) | — | 未登记 | 没有 |

- `spgispeech@hf-14e69dd3b80e-dev-v1-20261129`：SPGISpeech 1.0 dev 的第一个分片（三个之一，13,102 段 / 396 通电话），作英文榜单 spgispeech 的开发集；没有榜单测试集的通话（按 call id 比）。整个 dev 约 3.9 万段，挑模型用一个分片已经足够
- `spgispeech@hf-14e69dd3b80e-s`：Kensho（S&P Global）SPGISpeech 1.0 的 S 配置 train：2007–2020 年上市公司财报电话会议切成 5–15 秒的单人片段，77,073 段、196.2 小时，16 kHz 单声道。转写是 S&P Global 的专业转写，按编辑规范写成书面形式（大小写、标点、非标准词书面化），口吃和语气词大多删掉。数据有访问门控，用户 2026-11-27 用 HF 账号接受了条款：仅限非商业研究，不得再分发。只下载了 S 的 train（6 个 parquet）；validation、test 没下（榜单 test 在 open_asr_leaderboard 副本里）
- `spgispeech@hf-14e69dd3b80e-s-final-v3-20261127`：spgispeech@hf-14e69dd3b80e-s 的 train 按训练文本规范 v3 建的训练版本，供 open-audio-llm A 线（英文榜单版）用 Musci 做序列级蒸馏，学榜单 SPGISpeech test 的整理稿写法（Musci 在 SPGISpeech 2.0 音频上按逐字写，只在与 test 同分布的 1.0 音频上按整理稿写）。目标是 S&P Global 转写原文（规则 2 只补句首大写和句末标点）。与榜单 test 句子文本近乎相同的记录在 metadata.spgispeech1_test_ids 标出，训练配方按它排除。Kensho 条款：仅限非商业研究
- `spgispeech@hf-14e69dd3b80e-s-final-v3-20261127-musci-kd-v1-20261127`：A 线序列级蒸馏：spgispeech@hf-14e69dd3b80e-s-final-v3-20261127 的随机子集，目标换成 Musci 的贪心解码（与参考的榜单归一化 WER > 0.3 的丢弃，按 A 线去重清单排除），音频不变
- 含派生版本（与源数据可能重叠）

### spgispeech2

财报电话会议多说话人英语（SPGISpeech 2.0）

语言：en · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [spgispeech2@hf-f4ce91de393c](../../catalog/spgispeech2.yaml#L1) | 3,649.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/spgispeech2/` |
| [spgispeech2@hf-f4ce91de393c-final-v3-20261125](../../catalog/text_final_v3.yaml#L531) | — | 未登记 | 没有 |
| [spgispeech2@hf-f4ce91de393c-final-v3-20261125-musci-kd-v1-20261127](../../catalog/aline_musci_kd_v1.yaml#L150) | — | 未登记 | 没有 |

- `spgispeech2@hf-f4ce91de393c`：Kensho（S&P Global）发布的 SPGISpeech 多说话人版本（Interspeech 2025）：2021–2024 年上市公司财报电话会议录音，多取自 问答环节，切成 50–90 秒的片段，每段至少 2 位说话人（2 人约 83%、3 人约 16%，最多 6 人），口音覆盖母语和非母语商务英语。 转写是 S&P Global 的专业人工转写（官方称准确率 99% 以上），用“\|”标出说话人切换，并附每段的数字说话人编号列表； supplemental_data/alignment_files.tar.gz 是每段的对齐 JSON。本地共 3,649.2 小时（README 写 3,780 h，v1.0.0 因法律原因 删掉约 3% 的片段）：train 156,753 段、39,864 人、3,367.0 h；dev 6,195 段、4,914 人、133.2 h；test 6,932 段、5,371 人、 149.0 h；共 41,117 个说话人编号，16 kHz 单声道 PCM WAV 嵌在 parquet 中。三个划分没有共享会议（call_id 互斥），但有共享 说话人（train 与 test 共 4,702 人）。转写按编辑规范而非逐字：口吃、重复和部分寒暄会被删掉，长片段里残留较多。数据有 访问门控，已用用户的 HF 账号同意 Kensho 条款（2025 年 7 月版，上游 LICENSE 文件为空，条款以 README 门控文本为准）： 仅限内部非商业研究；用它训练的模型及其输出若对外提供，必须免费且条款不宽于本条款；不得用于与 Kensho 竞争的商用转写或 ASR 产品、声纹识别或验证、语音克隆、说话人画像；不得识别或联系说话人真实身份；不得再分发
- `spgispeech2@hf-f4ce91de393c-final-v3-20261125`：SPGISpeech 2.0 财报电话会议（50–90 秒多说话人片段）切成不超过 30 秒的单说话人短句，train/dev/test 沿用原划分，直接按训练文本规范 v3 建，供 open-audio-llm A 线（英文榜单版）第二轮训练。文本用 raw_transcript（S&P Global 专业转写：书面写法，删了口吃和大部分语气词，不是逐字稿），时间取 supplemental_data 的词级对齐（按字母数字拆分后匹配，词全部有时间）。片段边缘可能被截断的首尾词不进文本；对齐把多个词挤在很短时间里的段（每秒超过 8 个词）丢掉。没有找到与 SPGISpeech 1.0 test（Open ASR 榜单）同一录音的条目；与 1.0 test 句子文本近乎相同的记录（多是主持人结束语等套话）在 metadata.spgispeech1_test_ids 标出。Kensho 研究许可：仅限非商用研究，用它训练的模型须免费提供。音频转成 16 kHz 单声道 FLAC
- `spgispeech2@hf-f4ce91de393c-final-v3-20261125-musci-kd-v1-20261127`：A 线序列级蒸馏：spgispeech2@hf-f4ce91de393c-final-v3-20261125 的随机子集，目标换成 Musci 的贪心解码（与参考的榜单归一化 WER > 0.3 的丢弃，按 A 线去重清单排除），音频不变
- 含派生版本（与源数据可能重叠）

### tal100_en

TAL 英语语音识别数据

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [tal100_en@icefall-20260908](../../catalog/icefall_runtime.yaml#L488) | 4.8 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/tal100_en/` |
| [tal100_en@legacy-20260804](../../catalog/icefall_base.yaml#L432) | 4.8 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/tal100_en/` |

- 含派生版本（与源数据可能重叠）

### tedlium3

英语 TED 演讲第 3 版（TED-LIUM 3）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [tedlium3@hf-8083dbe64f82](../../catalog/tedlium3.yaml#L1) | 458.6 | 已登记 | 没有 |

- `tedlium3@hf-8083dbe64f82`：LIUM 发布的 TED-LIUM 第 3 版英语 TED 演讲语料（Hernandez 等，SPECOM 2018），HF 上 sanchit-gandhi/tedlium-data 是官方 release3 的 parquet 转存， 音频按句切好嵌在 parquet 里（16 kHz 单声道），每行带转写、讲者、性别和原 .sph 文件名。train 2,351 场演讲，已包含第 1、2 版的训练数据；validation 8 场、 test 11 场是沿用第 1、2 版的标准开发集和测试集（legacy 划分），不能混进训练，也是评测隔离检查里用的 TED-LIUM 参考。test 里有 314 行 inter_segment_gap（文本为 ignore_time_segment_in_scoring， 0.44 h），评分时跳过。转写是对齐后的字幕文本，全小写、缩写拆开（it 's），生词记为 <unk>，不是严格逐字。原发布许可 CC BY-NC-ND 3.0，HF 转存卡片没写许可， 以原发布为准。TED-LIUM 1/2 和第 3 版的 OpenSLR 下载链接都已失效（404），release_date 取论文 arXiv 1805.04699 的月份

### unsupervised_peoples_speech

UPS 无标注英语音频（前 300 包）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [unsupervised_peoples_speech@hf-d917e17e86f6](../../catalog/unsupervised_peoples_speech.yaml#L1) | 32,287.2 | 已登记 | 没有 |
| [unsupervised_peoples_speech@train-label-v1-20261205](../../catalog/unsupervised_peoples_speech.yaml#L60) | 8,247.3 | 已登记 | 没有 |

- `unsupervised_peoples_speech@hf-d917e17e86f6`：MLCommons 从 Archive.org 抓取的 CC BY / CC BY-SA 音频原文件（全集 11,131 个 tar、约 47.4 TB、超过 100 万小时，没有切分和转写），这里只下载了英语人声最多的 300 个 tar（audio/ 和 audio2/ 各 150 个，1.27 TB）和根目录的 licenses.jsonl（逐文件许可）、lang_id_results.jsonl（Whisper large-v3 语种判断）、vad_results.jsonl（Silero VAD 人声区间）、README、.gitattributes。选法：按上游语种判断和 VAD 统计每个 tar 中判为英语的文件的人声时长，取前 300 个（每个至少 84.8 小时）。300 个 tar 共 50,644 个文件，其中 50,173 个 mp3；VAD 人声合计 32,287.2 小时，判为英语的 31,426.7 小时；另有 378 个 .srt、81 个 .vtt 字幕（上传者附带，未核对）和十几个杂项文件。采样率和格式按原上传保留。没有人工转写，交给标注线打标签。已登记的 peoples_speech 同样取自 Archive.org，是带转写的 3 万小时语料，两者可能有重叠，未核对
- `unsupervised_peoples_speech@train-label-v1-20261205`：Archive.org 英语长音频（UPS 前 300 包），上游只有 Whisper 语种判断和 Silero VAD，没有转写。只取上游判为英语的文件；按节目筛：不收 LibriVox 有声书（87 个条目，与 MLS 英语、LibriSpeech 测试集同源）、合成语音节目（2 个）和仇恨团体的广播和布道（33 个），同一节目（条目名去掉数字和分集）最多取 300 小时，共选 21,166 个文件；其中 882 个（316 h）是同一录音在不同条目下的重复上传（上游 VAD 时间完全相同），只留一份，另有 9 个文件解码后与上游时间轴对不上，丢掉。mp3 从 tar 顺序解码写成 16 kHz 单声道 FLAC（版本目录 audio16k/，libsndfile 解不了或长度不符的用 ffmpeg），20,275 个文件分 87 块识别。沿用上游 VAD 人声区间，相邻间隔小于 2 秒合并，每段不超过 25 秒。每段用 Qwen3-ASR-1.7B 自动判语种并转写，再用 whisper-large-v3 转写。规则（试跑 770 段，分层抽 193 个文件）：Qwen 判为英语，同一个 1–3 词单位连续重复不到 50 次（识别卡住重复的段丢掉，真实说话在同批数据里最多重复 20 次），且两边去掉口头重复和半截词、统一写法后的边缘容忍 WER ≤10，才保留，标签用 Qwen 文本。试跑按时长保留 85.3%；被丢的抽 25 段约 7–8 段是误杀，接近门槛的保留段每段约 1–3 个词不对，作伪标签可用；判为非英语的抽 15 段都是音乐、音效；音乐类节目里偶有歌词被收下（抽 30 段有 1 段）。识别完后按保留段 Qwen 文本的 13 词片段比对文件，与另一个文件共有 ≥10 个且占本文件 ≥30%、两者保留时长相差不超过 1% 的，判为同一录音（编码不同的重复上传、同一节目的重播），整份丢掉 272 个文件（duplicate_files.json）。全部 87 块识别完，19,641 个文件有保留段，731 个节目。保留 1,655,747 段 / 8,247.3 h（按时长 83.1%）；丢文字对不上 1,624.9 h、语种 59.8 h、识别卡住重复 3.5 h、含非拉丁字母 4.9 h、重复上传 56.5 h。内容很杂：电台节目和广播剧、最高法院口头辩论、布道、讲座、播客、新闻等。文本按规则 2 标点集合确定性规整，词不改。每条记录按 start/duration 引用整个文件的 FLAC 里的一段（757 段末尾越过文件末尾不超过 30 ms，截到末尾）。上游许可 CC BY 4.0 / CC BY-SA 4.0（逐文件见源目录 licenses.jsonl），用户 2026-12-01 确认所有授权都可用于训练
- 含派生版本（与源数据可能重叠）

### urgent2024

URGENT 2024 官方验证集（加噪与干净）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [urgent2024@hf-231e45142538](../../catalog/aline_board_dev_v1.yaml#L357) | — | 未登记 | 没有 |

- `urgent2024@hf-231e45142538`：URGENT 2024 语音增强挑战的官方验证集（validation 阶段，1,000 条仿真样本），作英文榜单 urgent24 / urgent24-clean（同一挑战的 non-blind test）的开发集。转写为 <not-available> 的 369 条没有 ASR 标注，不收，剩 631 条。源语音和噪声来源见 HF README（LibriVox/DNS5、LibriTTS、CommonVoice 11、VCTK、YouTube 等）

### uwb_atcc

捷克空域真实空管通话英语（UWB-ATCC）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [uwb_atcc@hf-1e8270beb8c1](../../catalog/uwb_atcc.yaml#L1) | 13.0 | 已登记 | 没有 |

- `uwb_atcc@hf-1e8270beb8c1`：西波希米亚大学的 UWB-ATCC：捷克空域真实的管制员与飞行员无线电通话，英语（非母语口音为主），人工转写并按说话人角色 标注。这里是 Idiap 为 ATC 语音识别基准整理上传到 HF 的版本：按说话人段切好，id 末尾 _AT 是管制员、_PI 是飞行员、 PIAT 是两者同段；文本已规范化。实测音频是 8 kHz 单声道 16 bit（卡片特征写 16 kHz，与实际不符），共 14,113 段、 13.0 小时，少于语料主页的 20 小时。划分不是随机的：test 全部是塔台（TWR）录音，train 是区域管制（ACCU）、进近（APP） 和少量塔台，两边有 1 条录音重叠。信道窄带、噪声和失真都很重，适合嘈杂无线电通话和专业术语场景的识别评测。 许可证按 LINDAT 原始语料写 CC BY-NC-SA 4.0；LINDAT 原站本机直连和走代理都连不上，暂时没有核对原始发布

### vctk

多口音英语朗读（VCTK）

语言：en · 任务：语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [vctk@tts-unified-v0.1](../../catalog/tts_unified.yaml#L1467) | 82.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/vctk/`、`amphion-tts-data-1373259071:VCTK/`（原始数据） |

- `vctk@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等

### voicearena_meetings

美式英语线上多人会议，分轨（Voice Arena）

语言：en · 任务：语音识别、带说话人标注的语音识别、说话人分段与归属

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [voicearena_meetings@hf-2fd685e39ebf](../../catalog/voicearena_meetings.yaml#L1) | 1.1 | 已登记 | 没有 |

- `voicearena_meetings@hf-2fd685e39ebf`：Voice Arena Meetings v1.0（2026-12-04）：3 场美式英语线上会议，共 68 分钟，每场 8–11 人（共 29 条说话人声道）。每人用自己的麦克风、单独一路声道录音， 所有声道同一时钟；另有整场混音。场景是给定角色后即兴表演的情景对话（模拟法庭、生态课交作业、家长会），不是照稿朗读，也不是真实业务会议；重叠说话占 15% 以下到 15–30%。参与者都是成年人，书面同意录音和公开发布。转写由识别模型出初稿、人工改字、强制对齐定时间、两轮人工复核加一遍终听，按说话人逐字转写（verbatim， 12,832 词），另附去掉语气词和断词的 clean 版；格式为 SegLST，另有 RTTM、UEM、STM 和每场元数据，可评测识别、说话人分离和带说话人的识别（cpWER、ORC-WER）。 上游定位为评测集（只有 test 划分），这里只作评测、不进训练。音频为 48 kHz 16 位单声道 FLAC。CC BY-NC 4.0（LICENSE.md 与数据卡一致）

### voicebank_demand

语音增强标准集（VoiceBank-DEMAND）

语言：en · 任务：speech_enhancement

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [voicebank_demand@hf-jacoblincool-16k-20261023](../../catalog/voicebank_demand.yaml#L1) | 10.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/voicebank_demand/` |

- `voicebank_demand@hf-jacoblincool-16k-20261023`：VoiceBank-DEMAND 语音增强标准集：VCTK 朗读句子加 DEMAND 等噪声，每条有带噪和干净两份等长音频，英文。原始 48 kHz，这份镜像降到 16 kHz。train 28 个说话人 11572 对 9.4 小时，test 2 个说话人 824 对 0.6 小时。只有音频 ID，没有转写；用于增强、去噪评测（PESQ、STOI 等），不用于 ASR

### voicebench

VoiceBench 语音助手评测（两个子集）

语言：en · 任务：spoken_qa

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [voicebench@hf-b02edcef](../../catalog/voicebench.yaml#L1) | — | 未登记 | 没有 |
| [voicebench@qa-20261216](../../catalog/voicebench.yaml#L70) | 10.0 | 已登记 | 没有 |

- `voicebench@hf-b02edcef`：VoiceBench（Chen et al., TACL 2026）只下载了两个子集：openbookqa（455 道 OpenBookQA 四选一，题干、选项和指令由 Google TTS 读出，合成语音）和 sd-qa（SD-QA，即 TyDi-QA 的问题由 真人用 11 种英语口音朗读，每种口音 553 题，参考答案人工标注）。音频以字节存在 parquet 里
- `voicebench@qa-20261216`：AmphionLive 下一代 S2 的 G7 内容问答评测（Flow AF-795、AF-894，需求单第 7 项）。openbookqa：455 道四选一，合成语音（Google TTS），target 是选项字母。 sd_qa_<口音>：真人朗读的英文事实问答，11 种口音各 553 题，同一行在各口音里是同一道题（脚本逐行核对过），labels.question_id 相同，可做逐题配对；target 是人工参考答案。 labels.question_text 是题面文字（给“真实转写”和“只给选项”两种对照输入用）。音频原样从 parquet 写出
- 含派生版本（与源数据可能重叠）

### voices

真实房间外放的英文远场评测（VOiCES）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [voices@hf-prummn-20261023](../../catalog/voices.yaml#L1) | 27.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/voices/` |

- `voices@hf-prummn-20261023`：VOiCES 远场评测子集：LibriSpeech 句子在 4 个真实房间里用扬声器外放、同时放干扰声（多人 babble、音乐、电视或无干扰），由近处（mc01）和远处（mc05）麦克风录下，英文 16 kHz 单声道。共 6400 条、27.9 小时、100 个说话人，每个“房间 × 干扰 × 麦克风”组合 200 条，带小写转写（metadata 的 answer 字段）。只是 devkit 测试集的抽样，不是全量。 句子来自 LibriSpeech，不要和 LibriSpeech 一起当训练数据

### voxpopuli_en

VoxPopuli 英语欧洲议会发言

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [voxpopuli_en@hf-42f01879c780](../../catalog/voxpopuli_en.yaml#L1) | 532.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/voxpopuli_en/` |
| [voxpopuli_en@hf-42f01879c780-dev-v1-20261129](../../catalog/aline_board_dev_v1.yaml#L142) | — | 未登记 | 没有 |
| [voxpopuli_en@hf-42f01879c780-final-v3-20261125](../../catalog/text_final_v3.yaml#L101) | — | 未登记 | 没有 |
| [voxpopuli_en@hf-42f01879c780-final-v3-20261125-kd-pool-v2-20261130](../../catalog/aline_kd_pool_v2.yaml#L114) | — | 未登记 | 没有 |
| [voxpopuli_en@hf-42f01879c780-final-v3-20261125-kd-pool-v2-20261130-musci-kd-v2-20261130](../../catalog/aline_musci_kd_v2.yaml#L160) | — | 未登记 | 没有 |

- `voxpopuli_en@hf-42f01879c780`：VoxPopuli 人工转写 ASR 数据的英语全部划分（HF parquet 转换版，音频以 16 kHz WAV 字节存在 parquet 内）： 2009–2020 年欧洲议会全会的现场发言，不少议员以英语为外语，口音多样，以即席或半即席讲话为主，train 中男声约占 57%（按条数）。 train 182,482 条、639 人、522.6 小时；test 1,842 条、286 人、4.9 小时；validation 1,753 条、71 人、5.0 小时；全部标为 gold transcript。raw_text 为空的有 train 5,463 条、test 52 条、validation 58 条，这些行只有 normalized_text，使用时需回退到 规范化文本。Granary v2（已登记）也含 train 这部分。与已有 voxpopuli_fr/de 取自同一 HF 修订。CC0
- `voxpopuli_en@hf-42f01879c780-dev-v1-20261129`：VoxPopuli 英文 validation，作英文榜单 voxpopuli-cleaned-aa 的开发集。官方 validation 和 test 共用很多全会场次：1,753 段里 1,046 段与榜单测试记录同场次，整场去掉，剩 108 场、701 段
- `voxpopuli_en@hf-42f01879c780-final-v3-20261125`：VoxPopuli 英文 train（欧洲议会演讲）的训练文本终版，直接按训练文本规范 v3 建，供 open-audio-llm A 线（英文榜单版）训练。目标用 raw_text（带大小写和标点），按规则 2 只补句首大写和句末标点，词中的破折号改连字符、两侧没有字母的引号删掉，源文本丢了开引号后留在词尾的闭引号（s 以外字母后的 '，如 dignity'）删掉，不改词；raw_text 为空的行用 normalized_text 经 en-v1 学生模型补标点和大小写。wav 从 parquet 原样落盘（32 位浮点，16 kHz）
- `voxpopuli_en@hf-42f01879c780-final-v3-20261125-kd-pool-v2-20261130`：A 线伪标注第二批的标注池：voxpopuli_en@hf-42f01879c780-final-v3-20261125，排除数据侧全量污染核查名单和第一批已标注的条目，文本、录音和音频不变
- `voxpopuli_en@hf-42f01879c780-final-v3-20261125-kd-pool-v2-20261130-musci-kd-v2-20261130`：A 线序列级蒸馏第二批：voxpopuli_en@hf-42f01879c780-final-v3-20261125-kd-pool-v2-20261130 标注池，目标换成 Musci 的贪心解码（与参考的榜单归一化 WER > 0.3 的丢弃，按 A 线去重清单排除），音频不变
- 含派生版本（与源数据可能重叠）

### voxpopuli_unlabelled_en

欧洲议会英语会议录音无标注（VoxPopuli）

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [voxpopuli_unlabelled_en@fair-v2](../../catalog/voxpopuli_unlabelled_en.yaml#L1) | 28,127.5 | 已登记 | 没有 |
| [voxpopuli_unlabelled_en@train-label-v1-20261203](../../catalog/voxpopuli_unlabelled_en.yaml#L56) | 21,659.1 | 已登记 | 没有 |

- `voxpopuli_unlabelled_en@fair-v2`：VoxPopuli 无标注部分的英语 en_v2 子集：2009–2020 年欧洲议会会议的英语音轨，整场录音、未切分，16 kHz 单声道 ogg。共 22,107 个文件、28,127.5 小时：en_<年>.tar 12 个，全是全体会议（PLENARY），9,865 个 5,248.0 小时；en_<年>_2.tar 12 个，以委员会会议（COMMITTEE 8,619 个）和特别会议（SPECIAL 3,618 个）为主，12,242 个 22,879.4 小时，两组之间没有重名文件。VoxPopuli README 给的 en_v2 24.1K 小时是按 VAD 切分后的时长。没有转写。已登记的 voxpopuli_en 是同一来源有官方转写对齐的 train 部分（522.6 小时）。CC0
- `voxpopuli_unlabelled_en@train-label-v1-20261203`：VoxPopuli 欧洲议会英语频道整场录音，上游没有任何转写，共 22,107 场。和 VoxPopuli 有标注版 test、validation 同场的 762 场整场排除，不进本版本。源 Ogg 的时间戳有回退，按偏移读会和顺序解码错开几十到几百毫秒，所以每场按顺序解码写成 16 kHz 单声道 FLAC（版本目录 audio16k/），切段、识别、导出都只用 FLAC。fsmn-vad 找人声，相邻人声间隔小于 2 秒就合并，每段不超过 25 秒（长段在最安静的 25 ms 处切开），丢掉不到 1 秒的段。每段用 Qwen3-ASR-1.7B 自动判语种并转写，再用 whisper-large-v3 转写。规则：Qwen 判为英语，且两边统一写法后的 WER ≤10 才保留，标签用 Qwen 文本；比较时忽略碰到段两端、每端不超过 3 个词的多写或少写（切点上被切开的词、whisper 段首段尾多写的 And、Thank you）。规则以 VoxPopuli 有人工文本的 train 抽 400 段为参照定：直接比 WER 时丢弃的段约七成是误杀，改成忽略两端后保留 97.0% 时长，保留段 Qwen 与人工 WER 中位 2.8%。全部 231 块、21,345 场识别完（20,181 场有保留段），分两次登记：第一部分 156 块（2026-12-04，records/train.jsonl.gz、audio-index.jsonl.gz），第二部分 75 块（2026-12-06，records/train-part2.jsonl.gz、audio-index-part2.jsonl.gz，场次与第一部分不重复）；train 划分同时用两部分，Lance 索引 record_index-v2/ 覆盖两部分（旧的 record_index/ 只有第一部分）。合计保留 4,248,771 段 / 21,659.1 h（按时长 89.0%）；丢文字对不上 2,423.1 h，第一部分抽 20 段约一半 Qwen 文字可用（whisper 漏写段尾主持人的话，或整段只写 Thank you very much.），约 3 段该丢，其余难判，误杀不占多数，规则不改；丢语种 258.2 h，抽 20 段约 19 段该丢（没有同传时漏出的希腊语、瑞典语、波兰语等原声）；其中判成中文的抽 20 段都该丢（噪声、掌声上 Qwen 编出中文语气词），没判出语种的抽 20 段 19 段该丢（Qwen 没写出文字）；含非拉丁字母 3.1 h。按段长保留：<2 秒 66%、2–5 秒 71%、5–15 秒 84%、≥15 秒 90%，短于 15 秒的段在时长上约占 13%。按会议类型保留：委员会 15,653.6 h、全体会议 3,213.6 h、特别会议 2,784.5 h，两部分各类型保留率都在 88–89%；按年份（2009–2020）每年保留 88.0–89.7%，没有系统性丢掉某类会议或年份。同一天的 SPECIAL、DEBATE、PLENARY-widetrim 录音会重复全体会议的发言，所以版本内有少量重复语音（未去重）。文本按规则 2 标点集合确定性规整，词不改。每条记录按 start/duration 引用整场 FLAC 里的一段。CC0，用户 2026-12-01 确认所有授权都可用于训练
- 含派生版本（与源数据可能重叠）

### vystadial

英语用户打电话给餐馆查询对话系统

语言：en · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [vystadial@openslr-6](../../catalog/vystadial.yaml#L1) | 45.0 | 已登记 | 没有 |

- `vystadial@openslr-6`：查理大学 Vystadial 2013 电话语音语料的英语部分（Korvas 等，LREC 2014）：用户通过 VoIP 电话和剑桥餐馆信息查询对话系统交谈时说的话， 按句切开，共 51,463 句、45.02 小时，16 kHz 单声道 WAV，每句一个 .wav.trn 人工转写（全大写，如 I'M LOOKING FOR A MODERATELY PRICED RESTAURANT）。 说话内容是对机器的简短查询，口语、窄带、有噪声，适合电话场景识别。data/ 存全部音频，train/dev/test 目录用符号链接定义划分 （47,462 / 2,000 / 2,000 句，README 写 train 47,463）；另附一个 bigram 语言模型。原始发布还有捷克语包，不在 AmphionASR 支持语种里， 下载核对后已于 2026-12-08 删除，所以本条只含英语。CC BY-SA 3.0

## 中文及粤语数据

### 3dspeaker

跨设备、距离和方言的中文声纹数据（3D-Speaker）

语言：zh · 任务：说话人身份识别、声纹验证

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [3dspeaker@official-source-20260911](../../catalog/3dspeaker.yaml#L1) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/3dspeaker/` |
| [3dspeaker@speaker-records-v1-20260912](../../catalog/3dspeaker.yaml#L121) | 1,275.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/3dspeaker/` |

- `3dspeaker@official-source-20260911`：跨设备、距离和方言声纹数据；包含三个官方验证配对清单，转写只覆盖普通话
- `3dspeaker@speaker-records-v1-20260912`：已解包、实测音频头并生成通用说话人记录；保留官方划分和标注

### OpenSLR 159 AISHELL-5

车内多人中文对话，远场麦克风（AISHELL-5）

语言：zh · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [aishell5@far-mic-v1-20261010](../../catalog/zh_dialogue.yaml#L350) | 445.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell5/` |

- 含派生版本（与源数据可能重叠）

### add2023_track1_2

ADD 2023 赛道 1.2 训练集（伪造检测）

语言：zh · 任务：deepfake_detection

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [add2023_track1_2@zenodo-12151404](../../catalog/add2023_track1_2.yaml#L1) | 23.7 | 已登记 | 没有 |

- `add2023_track1_2@zenodo-12151404`：ADD 2023（第二届音频深度伪造检测挑战）赛道 1.2（伪造音频检测）的训练集：中文，真人语音和多种 TTS / 语音转换生成的伪造语音。27,084 条 wav，真人 3,012、伪造 24,072，标签取官方 label.txt（genuine / fake）。包里另有官方提供的 GD_gram 特征（.mat，81,252 个），原样保留在 source 目录，不生成记录。只收训练集，开发集没有下载；本地鉴伪评测集的 add2023-r1 / r2 是这个赛道的两轮评测集，两边音频哈希没有重合。没有说话人标注。 AF-642 第四批：开发机直接从官方源下载（不经 COS 暂存目录），每个文件和发布方公布的校验值核对。许可原样为非商用（CC BY-NC-ND 4.0）；创始人 12-15 决定可入库并用于训练

### add2023_track3

ADD 2023 赛道 3 训练集（伪造算法识别）

语言：zh · 任务：deepfake_detection

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [add2023_track3@zenodo-12179632](../../catalog/add2023_track3.yaml#L1) | 34.9 | 已登记 | 没有 |

- `add2023_track3@zenodo-12179632`：ADD 2023 赛道 3（伪造算法识别）的训练集：中文，7 类各 3,200 条（1 类真人、6 类伪造算法），标签取官方 label.txt（0–6），labels.algorithm_class 为原始类号。官方没写哪一类是真人：类 6 的原始文件名是 AISHELL-3 的语句编号（log_train.txt），抽一条和 AISHELL-3 原录音比对相关系数 0.9997，判为真人；类 0 来自商用 TTS 音色 xiaoyun，是伪造。登记 22,397 条、34.92 小时（16 kHz 15,997 条、24 kHz 6,400 条），真人 3,200、伪造 19,197；类 2 有 3 个上游文件只有 163–174 字节、没有音频，没生成记录。metadata.original_file 为 log_train.txt 里的原始路径（目录 A–G 对应类 0–6）。只收训练集，开发集没有下载；本地鉴伪评测集里没有这个赛道，两边音频哈希没有重合。 AF-642 第四批：开发机直接从官方源下载（不经 COS 暂存目录），每个文件和发布方公布的校验值核对。许可原样为非商用（CC BY-NC-ND 4.0）；创始人 12-15 决定可入库并用于训练。 评测隔离：按语料原始语句编号（LibriTTS、VCTK、AISHELL-1/3、LJSpeech）和 speech_deepfake_bench 比对，源语句被评测集用到的记录登记为 bench-overlap-<划分> 名单（codecfake 12,800；xmad-bench 178），记录仍留在 train，要报某个评测集的盲测成绩时用对应名单作 exclude_records

### aidatatang

中文手机朗读（aidatatang）；含清洗和热词版

语言：zh · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [aidatatang@alignment-v1-20261008](../../catalog/zh_source_alignment.yaml#L2) | 145.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aidatatang/` |
| [aidatatang@clean-dual-qwen-moss-v1-20261008](../../catalog/zh_source_clean.yaml#L329) | 145.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aidatatang/` |
| [aidatatang@icefall-20260908](../../catalog/icefall_runtime.yaml#L1625) | 145.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aidatatang/` |
| [aidatatang@legacy-20260804](../../catalog/icefall_base.yaml#L1254) | 145.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aidatatang/` |
| [aidatatang_hotwords@hotwords-v1-20260805](../../catalog/local_lhotse_derived.yaml#L932) | 145.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aidatatang_hotwords/` |
| [aidatatang@legacy-20260804](../../catalog/icefall_base.yaml#L1254) | 140.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aidatatang/` |

- `aidatatang@alignment-v1-20261008`：aidatatang@icefall-20260908 train 全部 237265 句的词级强制对齐（2026-10-08，Qwen3-ForcedAligner-0.6B，amphiondata main 6daabaf）。custom.alignment 含 status（aligned 171212 句 / needs_review 66053 句，后者有零时长或越界的词）、items（每个字或词的文本和起止秒，从该句开头算起）、issues、time_reference、unit、audio_duration。文本是对齐时所用的原标注文本；录音沿用 aidatatang@clean-dual-qwen-moss-v1-20261008 的 train 录音，不复制音频。脚本 scripts/label_registration/register_alignments.py
- `aidatatang@clean-dual-qwen-moss-v1-20261008`：aidatatang@icefall-20260908 的全部监督片段（上游称 train，实为含官方 dev/test 说话人的全量，故登记为 all），经 Qwen3-ASR-1.7B 与 MOSS-Transcribe-Diarize 双引擎一致性清洗；逐条写入 custom.clean（pass、reason、action、engine_status），不删除记录，读取时按 require_clean_pass 过滤。音频沿用源版本，不复制。规则 consensus-v6 / wenetspeech-faithful-v5：pass 236834、reject 431。少于 2 个字的 too_short 共 251 条按规则不经引擎直接 pass。用于合成时建议在 pass 之外再要求：两引擎均有效、MOSS 只输出 1 个说话人、action 不是 review_consensus；too_short 另要求两引擎规范化后与原文完全一致。按此筛选保留 220726 条、134.34 小时（too_short 通过 144/251）
- 含派生版本（与源数据可能重叠）

### aishell

中文朗读（AISHELL-1）；含清洗和热词版

语言：zh · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [aishell@eval-20260804](../../catalog/open_audio_eval.yaml#L1) | 10.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell/` |
| [aishell@icefall-20260908](../../catalog/icefall_runtime.yaml#L1012) | 179.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell/` |
| [aishell@legacy-20260804](../../catalog/icefall_base.yaml#L708) | 179.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell/` |
| [aishell@legacy-20260804-final-v4-20261127](../../catalog/text_final_v4.yaml#L5843) | 179.0 | 已登记 | 没有 |
| [aishell@punc-gold-v1-20261029](../../catalog/punc_teacher_v1.yaml#L730) | 0.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell/` |
| [aishell@punc-teacher-v1-20261029](../../catalog/punc_teacher_v1.yaml#L381) | 3.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell/` |
| [aishell@punc-written-v1-20261029](../../catalog/zh_punc_written_v1.yaml#L2) | 150.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell/` |
| [aishell_clean@clean-v1-20260805](../../catalog/local_lhotse_derived.yaml#L605) | 10.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell_clean/` |
| [aishell_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L414) | 10.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell_hotwords/` |
| [aishell_hotwords@hotwords-v1-20260805](../../catalog/local_lhotse_derived.yaml#L652) | 160.9 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell_hotwords/` |
| [aishell@legacy-20260804](../../catalog/icefall_base.yaml#L708) | 155.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell/` |
| [aishell@legacy-20260804-final-v4-20261127](../../catalog/text_final_v4.yaml#L5843) | 155.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 没有 |

- `aishell@legacy-20260804-final-v4-20261127`：aishell@legacy-20260804 的训练文本终版 v4：在 aishell@legacy-20260804-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）18,098 条，value 10,892 处、date 4,491 处、digits 3,380 处、percent 2,543 处、decimal 1,079 处、time 430 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `aishell@punc-gold-v1-20261029`：aishell@icefall-20260908 的 train 监督片段里的 普通话标点试点的 10 句手写参照标点（规范 v1，逗号从紧）：custom.punctuation_gold.text 是参照，custom.punctuation_hint 记试点用的 Qwen3-ASR 与 FireRedPunc 带标点转写。只含这些句子，text 与父版本相同，不是标点后的文本；录音沿用父版本，不复制音频。中间产物，供复现和比较学生，不直接用于训练。脚本 scripts/punctuation/register_punc_intermediates.py
- `aishell@punc-teacher-v1-20261029`：aishell@icefall-20260908 的 train 监督片段里的 Qwen3.8-27B 老师给 3000 句加的书面化标点（2988 句去掉标点后与输入一致，ok=true）：custom.punctuation_teacher 记输出 text、ok 和模型看到的无标点输入 input；custom.punctuation_hint.qwen 是提示用的 Qwen3-ASR 转写；其中 59 句是留出的评测句，另带学生 v1 的输出 custom.punctuation_student。这批句子用来微调 Qwen3-4B 学生，抽样见 amphiondata scripts/punctuation/build_teacher_set.py。只含这些句子，text 与父版本相同，不是标点后的文本；录音沿用父版本，不复制音频。中间产物，供复现和比较学生，不直接用于训练。脚本 scripts/punctuation/register_punc_intermediates.py
- `aishell@punc-written-v1-20261029`：aishell@icefall-20260908 训练集原标注加书面化标点（GB/T 15834，逗号从紧）：微调后的 Qwen3-4B（Qwen3.8-27B 的 9.6 万条输出蒸馏）以 Qwen3-ASR-1.7B 听音频得到的带标点转写作语气提示，只往原标注里插标点。模型改动了原文的条目，把模型输出的标点按字对齐搬回原标注；每条以 。？！ 结尾；原标注的字、空格（首尾除外）和大小写不变。没有汉字的条目（英文句子、拼读字母）和标注为空的条目原样保留。文件与源 supervisions 条数、顺序相同，只换 text。试点 200 条人工参照上：WenetSpeech markF1 92.4、其他来源 88.9（老师 93.2 / 88.2，原 FireRedPunc 79.8）
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`aishell@legacy-20260804-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell/`）

### aishell2

中文朗读（AISHELL-2）；含清洗和热词版

语言：zh · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [aishell2@clean-dual-qwen-moss-v1-20261009](../../catalog/zh_source_clean_20261009.yaml#L2) | 998.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell2/` |
| [aishell2@eval-20260804](../../catalog/open_audio_eval.yaml#L32) | 4.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell2/` |
| [aishell2@hotwords-v1-20261102](../../catalog/hotwords_v1_20261102.yaml#L1) | 887.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell2/` |
| [aishell2@icefall-20260908](../../catalog/icefall_runtime.yaml#L1094) | 1,004.8 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell2/` |
| [aishell2@legacy-20260804](../../catalog/icefall_base.yaml#L781) | 1,004.8 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell2/` |
| [aishell2@punc-gold-v1-20261029](../../catalog/punc_teacher_v1.yaml#L675) | 0.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell2/` |
| [aishell2@punc-teacher-v1-20261029](../../catalog/punc_teacher_v1.yaml#L323) | 8.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell2/` |
| [aishell2@punc-written-v1-20261029](../../catalog/zh_punc_written_v1.yaml#L66) | 1,000.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell2/` |
| [aishell2@train-punc-v1-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L3763) | — | 未登记 | 没有 |
| [aishell2_clean@clean-v1-20260805](../../catalog/local_lhotse_derived.yaml#L723) | 4.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell2_clean/` |
| [aishell2_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L446) | 4.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell2_hotwords/` |
| [aishell2_hotwords@hotwords-v1-20260805](../../catalog/local_lhotse_derived.yaml#L769) | 4.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell2_hotwords/` |
| [aishell2@legacy-20260804](../../catalog/icefall_base.yaml#L781) | 1,036.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell2/` |

- `aishell2@clean-dual-qwen-moss-v1-20261009`：aishell2@icefall-20260908 的 train 监督片段，经 Qwen3-ASR-1.7B 与 MOSS-Transcribe-Diarize 双引擎一致性清洗（与 2026-10-08 的 primewords、aishell3、aidatatang、magicdata、magicdata_ramc 同一流程）；逐条写入 custom.clean（pass、reason、action、engine_status、两引擎各自和互相的 CER、MOSS 说话人段），不删除记录，读取时按 require_clean_pass 过滤。音频沿用源版本，不复制。规则 consensus-v6 / wenetspeech-faithful-v5：1009223 条中 pass 1006205、reject 3018。少于 2 个字的 too_short 共 48080 条按规则不经引擎直接 pass。restore_disfluency 改写了 27 条的 text（原文留在 custom.original_text）；无标点清单另把 123 条的标点和撇号去掉。引擎原始结果和复核清单在 evidence/。脚本 scripts/zh_source_clean/register_clean_dual.py
- `aishell2@hotwords-v1-20261102`：aishell2@train-punc-v1-20261102 中被 TS 场景池（open-audio-llm 训练配方 train-data-v7set30）用作目标或干扰语音的句子，带热词标注：custom.hotwords 是这句里说到的热词，按本行文本的写法（中文按子串匹配；本行文本里找不到的词去掉）；custom.hotword_labeling 记标注来源、标注时看到的文本和模型原始抽取。902095 句里 332131 句有热词。只含标过的句子，文本与父版本相同；录音沿用父版本，不复制音频。脚本 scripts/ts_hotwords/register_hotwords.py，标注工具 scripts/ts_hotwords/label_hotwords.py
- `aishell2@punc-gold-v1-20261029`：aishell2@icefall-20260908 的 train 监督片段里的 普通话标点试点的 20 句手写参照标点（规范 v1，逗号从紧）：custom.punctuation_gold.text 是参照，custom.punctuation_hint 记试点用的 Qwen3-ASR 与 FireRedPunc 带标点转写。只含这些句子，text 与父版本相同，不是标点后的文本；录音沿用父版本，不复制音频。中间产物，供复现和比较学生，不直接用于训练。脚本 scripts/punctuation/register_punc_intermediates.py
- `aishell2@punc-teacher-v1-20261029`：aishell2@icefall-20260908 的 train 监督片段里的 Qwen3.8-27B 老师给 8000 句加的书面化标点（7985 句去掉标点后与输入一致，ok=true）：custom.punctuation_teacher 记输出 text、ok 和模型看到的无标点输入 input；custom.punctuation_hint.qwen 是提示用的 Qwen3-ASR 转写；其中 142 句是留出的评测句，另带学生 v1 的输出 custom.punctuation_student。这批句子用来微调 Qwen3-4B 学生，抽样见 amphiondata scripts/punctuation/build_teacher_set.py。只含这些句子，text 与父版本相同，不是标点后的文本；录音沿用父版本，不复制音频。中间产物，供复现和比较学生，不直接用于训练。脚本 scripts/punctuation/register_punc_intermediates.py
- `aishell2@punc-written-v1-20261029`：aishell2@icefall-20260908 训练集原标注加书面化标点（GB/T 15834，逗号从紧）：微调后的 Qwen3-4B（Qwen3.8-27B 的 9.6 万条输出蒸馏）以 Qwen3-ASR-1.7B 听音频得到的带标点转写作语气提示，只往原标注里插标点。模型改动了原文的条目，把模型输出的标点按字对齐搬回原标注；每条以 。？！ 结尾；原标注的字、空格（首尾除外）和大小写不变。没有汉字的条目（英文句子、拼读字母）和标注为空的条目原样保留。文件与源 supervisions 条数、顺序相同，只换 text。试点 200 条人工参照上：WenetSpeech markF1 92.4、其他来源 88.9（老师 93.2 / 88.2，原 FireRedPunc 79.8）
- `aishell2@train-punc-v1-20261102-final-v4-20261127`：aishell2@train-punc-v1-20261102 的训练文本终版 v4：在 aishell2@train-punc-v1-20261102-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）180,996 条，value 102,811 处、digits 40,377 处、decimal 23,652 处、date 17,815 处、percent 9,033 处、latin 5,972 处、time 2,655 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`aishell2@train-punc-v1-20261102-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell2/`）

### aishell3

中文多人朗读（AISHELL-3）；含清洗、热词、TTS 版

语言：zh · 任务：语音识别、热词增强语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [aishell3@alignment-v1-20261008](../../catalog/zh_source_alignment.yaml#L67) | 63.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell3/` |
| [aishell3@clean-dual-qwen-moss-v1-20261008](../../catalog/zh_source_clean.yaml#L167) | 63.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell3/` |
| [aishell3@eval-20260804](../../catalog/open_audio_eval.yaml#L63) | 22.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell3/` |
| [aishell3@icefall-20260908](../../catalog/icefall_runtime.yaml#L1147) | 85.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell3/` |
| [aishell3@legacy-20260804](../../catalog/icefall_base.yaml#L837) | 85.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell3/` |
| [aishell3@legacy-20260804-final-v4-20261127](../../catalog/text_final_v4.yaml#L6080) | 85.6 | 已登记 | 没有 |
| [aishell3@punc-written-v1-20261123](../../catalog/zh_punc_written_v1_aishell3.yaml#L2) | 63.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell3/` |
| [aishell3@tts-unified-v0.1](../../catalog/tts_unified.yaml#L1) | 85.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/aishell3/`、`amphion-tts-data-1373259071:AISHELL-3/`（原始数据） |
| [aishell3_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L478) | 22.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell3_hotwords/` |
| [aishell3_hotwords@hotwords-v1-20260805](../../catalog/local_lhotse_derived.yaml#L815) | 85.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell3_hotwords/` |
| [aishell3@legacy-20260804](../../catalog/icefall_base.yaml#L837) | 65.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell3/` |
| [aishell3@legacy-20260804-final-v4-20261127](../../catalog/text_final_v4.yaml#L6080) | 65.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 没有 |

- `aishell3@alignment-v1-20261008`：aishell3@icefall-20260908 train 全部 63262 句的词级强制对齐（2026-10-08，Qwen3-ForcedAligner-0.6B，amphiondata main 6daabaf）。custom.alignment 含 status（aligned 57990 句 / needs_review 5272 句，后者有零时长或越界的词）、items（每个字或词的文本和起止秒，从该句开头算起）、issues、time_reference、unit、audio_duration。文本是对齐时所用的原标注文本；录音沿用 aishell3@clean-dual-qwen-moss-v1-20261008 的 train 录音，不复制音频。脚本 scripts/label_registration/register_alignments.py
- `aishell3@clean-dual-qwen-moss-v1-20261008`：aishell3@icefall-20260908 的 train 监督片段，经 Qwen3-ASR-1.7B 与 MOSS-Transcribe-Diarize 双引擎一致性清洗；逐条写入 custom.clean（pass、reason、action、engine_status），不删除记录，读取时按 require_clean_pass 过滤。音频沿用源版本，不复制。规则 consensus-v6 / wenetspeech-faithful-v5：pass 63219、reject 43。少于 2 个字的 too_short 共 1982 条按规则不经引擎直接 pass。用于合成时建议在 pass 之外再要求：两引擎均有效、MOSS 只输出 1 个说话人、action 不是 review_consensus；too_short 另要求两引擎规范化后与原文完全一致。按此筛选保留 57965 条、57.77 小时（too_short 通过 1898/1982）
- `aishell3@legacy-20260804-final-v4-20261127`：aishell3@legacy-20260804 的训练文本终版 v4：在 aishell3@legacy-20260804-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）8,051 条，value 4,333 处、digits 1,802 处、decimal 1,209 处、date 1,095 处、percent 626 处、time 145 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `aishell3@punc-written-v1-20261123`：aishell3@legacy-20260804 训练集原标注加书面化标点，方法与 punc-written-v1-20261029 相同（amphiondata docs/written-punctuation.md：GB/T 15834、逗号从紧；Qwen3-4B 学生 punc-student-v1 以 Qwen3-ASR-1.7B 听音频得到的带标点转写作语气提示，只往原标注里插标点）。模型改动了原文的 29 条，把模型输出的标点按字对齐搬回原标注；16 条补了句末 。；原标注的字、空格和大小写不变。文件与源 supervisions 条数、顺序相同，只换 text，63,262 条逐条回读通过
- `aishell3@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`aishell3@legacy-20260804-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell3/`）

### aishell4

中文多人会议（AISHELL-4）；含轮流说话混合版

语言：zh · 任务：语音识别、diarization、带说话人标注的语音识别、说话人分段与归属、目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [aishell4@allspk-asr-v1-20261103-final-v4-20261127](../../catalog/text_final_v4.yaml#L4245) | — | 未登记 | 没有 |
| [aishell4@allspk-ts-v1-20261104-final-v4-20261127](../../catalog/text_final_v4.yaml#L4516) | — | 未登记 | 没有 |
| [aishell4@asr-20261014](../../catalog/amphionasr_v4.yaml#L262) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell4/` |
| [aishell4@asr-20261014-ctxclean-20261110](../../catalog/context_correction_clean_zh.yaml#L860) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell4/` |
| [aishell4@asr-20261014-punc-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L3844) | — | 未登记 | 没有 |
| [aishell4@diarization-benchmark-v1-20261021](../../catalog/diarization_benchmark.yaml#L1) | 12.7 | 已登记 | 没有 |
| [aishell4@icefall-20260908](../../catalog/icefall_runtime.yaml#L1206) | 119.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell4/` |
| [aishell4@legacy-20260804](../../catalog/icefall_base.yaml#L892) | 28.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell4/` |
| [aishell4@punc-teacher-v1-20261029](../../catalog/punc_teacher_v1.yaml#L245) | 3.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell4/` |
| [aishell4@punc-written-v1-20261029](../../catalog/zh_punc_written_v1.yaml#L130) | 107.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell4/` |
| [aishell4@teacher-review-v1-20261010](../../catalog/diarization_raw_zh-meeting-review.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell4/` |
| [aishell4@turn-taking-20261014](../../catalog/amphionasr_v4.yaml#L1) | 322.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell4/` |
| [aishell4@turn-taking-20261014-ctxclean-20261110](../../catalog/context_correction_clean_zh.yaml#L1189) | 322.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell4/` |
| [aishell4@turn-taking-20261014-utts](../../catalog/ts_window_utts.yaml#L115) | 66.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell4/` |
| [aishell4@turn-taking-20261014-utts-punc-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L3147) | 301.2 | 已登记 | 没有 |

- `aishell4@allspk-asr-v1-20261103-final-v4-20261127`：aishell4@allspk-asr-v1-20261103 的训练文本终版 v4：在 aishell4@allspk-asr-v1-20261103-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）783 条，digits 966 处、value 962 处、percent 80 处、latin 59 处、date 50 处、time 30 处、decimal 1 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `aishell4@allspk-ts-v1-20261104-final-v4-20261127`：aishell4@allspk-ts-v1-20261104 的训练文本终版 v4：在 aishell4@allspk-ts-v1-20261104-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）431 条，value 299 处、digits 221 处、percent 34 处、latin 27 处、date 21 处、time 11 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `aishell4@asr-20261014`：会议普通转写。每条 supervision 一条，时长 0.5～30 秒，文本非空。多通道只取第 0 路
- `aishell4@asr-20261014-ctxclean-20261110`：在 aishell4@asr-20261014 上做的上下文纠偏清洗：说话人讲字怎么写（组词、拆字、偏旁、否定对比）而标注写成同音别字的，按说明改正；拿不准的整条去掉。判定依据见 context_correction_clean_zh@v1-20261110
- `aishell4@asr-20261014-punc-20261102-final-v4-20261127`：aishell4@asr-20261014-punc-20261102 的训练文本终版 v4：在 aishell4@asr-20261014-punc-20261102-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）2,954 条，value 2,017 处、digits 1,101 处、date 128 处、percent 120 处、latin 118 处、time 82 处、decimal 1 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `aishell4@diarization-benchmark-v1-20261021`：Frozen local evaluation slice; audio and RTTM bytes copied unchanged. Not a claim of official release equivalence or training disjointness.
- `aishell4@punc-teacher-v1-20261029`：aishell4@icefall-20260908 的 train 监督片段里的 Qwen3.8-27B 老师给 3000 句加的书面化标点（2765 句去掉标点后与输入一致，ok=true）：custom.punctuation_teacher 记输出 text、ok 和模型看到的无标点输入 input；custom.punctuation_hint.qwen 是提示用的 Qwen3-ASR 转写；其中 53 句是留出的评测句，另带学生 v1 的输出 custom.punctuation_student。这批句子用来微调 Qwen3-4B 学生，抽样见 amphiondata scripts/punctuation/build_teacher_set.py。只含这些句子，text 与父版本相同，不是标点后的文本；录音沿用父版本，不复制音频。中间产物，供复现和比较学生，不直接用于训练。脚本 scripts/punctuation/register_punc_intermediates.py
- `aishell4@punc-written-v1-20261029`：aishell4@icefall-20260908 训练集原标注加书面化标点（GB/T 15834，逗号从紧）：微调后的 Qwen3-4B（Qwen3.8-27B 的 9.6 万条输出蒸馏）以 Qwen3-ASR-1.7B 听音频得到的带标点转写作语气提示，只往原标注里插标点。模型改动了原文的条目，把模型输出的标点按字对齐搬回原标注；每条以 。？！ 结尾；原标注的字、空格（首尾除外）和大小写不变。没有汉字的条目（英文句子、拼读字母）和标注为空的条目原样保留。文件与源 supervisions 条数、顺序相同，只换 text。试点 200 条人工参照上：WenetSpeech markF1 92.4、其他来源 88.9（老师 93.2 / 88.2，原 FireRedPunc 79.8）
- `aishell4@teacher-review-v1-20261010`：AISHELL-4 train（186 场）的老师复核与时间更正（2026-10-10）：本机 MOSS-Transcribe-Diarize 0.9B 和 Qwen3-ASR-1.7B 对整场会议打标，与人工标注逐场对照，估计每场标注相对音频的时间偏移（包络滞后、MOSS 与人工配对偏移、AliMeeting 另有近场对远场 GCC-PHAT 滞后），决定平移或整场排除，并写出更正后的参考标注。train_supervisions_corrected_0：更正后的 train 标注 102254 条（源 102254 条，平移了 0 条的开始时间，去掉 0 条，源里没有的 0 条），Lhotse 格式，字段同源版本；整场排除的会议不从标注里删除，切窗口时按 excluded_meetings 跳过。excluded_meetings：3 场整场排除（1.709 h）及原因。train_supervisions_gap_fills_0：老师补出的 34 条漏标语音（fill / gap / overlap_other，说话人为原标注 ID，custom.diarize 记检查），不可用区间与未采纳片段在 gap_merge_records 的 metadata.gap_merge。moss_records / qwen3_asr_records 是两位教师的整场原始标签（metadata.local_moss / metadata.qwen3_asr）；offsets_records / near_far_lag_records / correction_decision_records 是逐场偏移估计和决定（metadata.time_offset / near_far_lag / correction_decision）；review_example_records 是文字差异等抽样证据。录音沿用 aishell4@icefall-20260908，不复制音频。脚本 scripts/diarization_raw_labels/register_raw_labels.py
- `aishell4@turn-taking-20261014`：会议 turn-taking。整句拼成 2/3 人混合窗，时长 0.5～30 秒。注册音是窗外另一句，1～30 秒。有近场时远场:近场 = 3:1
- `aishell4@turn-taking-20261014-ctxclean-20261110`：在 aishell4@turn-taking-20261014 上做的上下文纠偏清洗：说话人讲字怎么写（组词、拆字、偏旁、否定对比）而标注写成同音别字的，按说明改正；拿不准的整条去掉。判定依据见 context_correction_clean_zh@v1-20261110
- `aishell4@turn-taking-20261014-utts`：aishell4@turn-taking-20261014 的 train 划分（不含 eval/test），时间线取自 aishell4@icefall-20260908 的 train 人工标注。加 metadata.window_utts（窗口内每句的说话人与相对混合起点的起止，取自来源标注并截到窗口，截断的标 clipped）与同一命名空间的 metadata.target_speaker，供 open-audio-llm 帧级说话人活动标签（objective.ts_activity_weight）；其余字段不变，音频引用改指本版本，音频索引与原版逐行相同。正样本的目标语句与转写逐字一致（忽略空白和标点；窗口边缘截断的句子允许只转写一部分）才写时间线，负样本只有注册人确实不在窗口里说话才写；其余记录不写时间线（不出帧级标签）。负样本中注册人按标注其实在窗口内说话的记录 ID 列在 excluded-records-<split>.txt，训练配方用 exclude_records 排除。生成脚本 audio-data-contract scripts/ts_robust/add_window_utts.py，逐划分统计见 report.json
- `aishell4@turn-taking-20261014-utts-punc-20261102-final-v4-20261127`：aishell4@turn-taking-20261014-utts-punc-20261102 的训练文本终版 v4：在 aishell4@turn-taking-20261014-utts-punc-20261102-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）2,414 条，value 1,818 处、digits 1,053 处、date 113 处、percent 105 处、latin 103 处、time 71 处、decimal 1 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`aishell4@allspk-asr-v1-20261103-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell4/`）、`aishell4@allspk-ts-v1-20261104-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell4/`）、`aishell4@asr-20261014-punc-20261102-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell4/`）、`aishell4@turn-taking-20261014-utts-punc-20261102-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell4/`）

### aishell4_meeting_sot

AISHELL-4 会议切窗的多人按人转写数据

语言：zh · 任务：带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [aishell4_meeting_sot@meeting-channel-view-v2-20261010](../../catalog/zh_farfield.yaml#L1) | 377.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/zh_farfield_channel_views/` |
| [aishell4_meeting_sot@real-meetings-v2-20261010](../../catalog/zh_meeting_v2.yaml#L1) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell4_meeting_sot/` |
| [aishell4_meeting_sot@similar-voice-v1-20261014](../../catalog/similar_voice.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell4_meeting_sot/` |

- `aishell4_meeting_sot@similar-voice-v1-20261014`：aishell4_meeting_sot@real-meetings-v2-20261010 的“音色相近”子集：每个训练窗口里最相近两位说话人的声纹余弦相似度，各划分（窗口长度）取前 1/3。声纹模型 ERes2NetV2（iic/speech_eres2netv2_sv_zh-cn_16k-common），每人取不与他人重叠的语音（片段 ≥0.3 秒，合计 ≥1.5 秒，最多 10 秒）；30/300/600 秒窗口用对应 120 秒窗口里同一说话人的声纹均值。少于两个有声纹说话人的窗口不入选。标注不改，记录逐行照抄源版本，音频仍指向源版本。源版本训练排除名单里的记录（选模留出集、目标为空窗口）已剔除。用途：下一轮训练额外加采相近音色的窗口

### aishell5_meeting_sot

AISHELL-5 车内对话切窗的多人按人转写数据

语言：zh · 任务：带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [aishell5_meeting_sot@far-mic-v1-20261010](../../catalog/zh_dialogue.yaml#L417) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell5_meeting_sot/` |
| [aishell5_meeting_sot@similar-voice-v1-20261014](../../catalog/similar_voice.yaml#L401) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/aishell5_meeting_sot/` |

- `aishell5_meeting_sot@similar-voice-v1-20261014`：aishell5_meeting_sot@far-mic-v1-20261010 的“音色相近”子集：每个训练窗口里最相近两位说话人的声纹余弦相似度，各划分（窗口长度）取前 1/3。声纹模型 ERes2NetV2（iic/speech_eres2netv2_sv_zh-cn_16k-common），每人取不与他人重叠的语音（片段 ≥0.3 秒，合计 ≥1.5 秒，最多 10 秒）；30/300/600 秒窗口用对应 120 秒窗口里同一说话人的声纹均值。少于两个有声纹说话人的窗口不入选。标注不改，记录逐行照抄源版本，音频仍指向源版本。源版本训练排除名单里的记录（选模留出集、目标为空窗口）已剔除。用途：下一轮训练额外加采相近音色的窗口

### aishellmix

AISHELL-2 混合的目标说话人训练与测试数据

语言：zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [aishellmix@original-audio-record-20260910](../../catalog/aishellmix.yaml#L380) | 6,733.1 | 已登记：按目标样本累计混合音频，非去重语料时长 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishellmix/` |
| [aishellmix@original-source-20260910](../../catalog/aishellmix.yaml#L281) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishellmix/` |
| [aishellmix@pack3-current-audio-record-20260910](../../catalog/aishellmix.yaml#L114) | 7,489.2 | 已登记：按目标样本累计混合音频，非去重语料时长 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishellmix/` |
| [aishellmix@pack3-current-audio-record-20260910-punc-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L3) | — | 未登记 | 没有 |
| [aishellmix@pack3-current-source-20260910](../../catalog/aishellmix.yaml#L1) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishellmix/` |

- `aishellmix@original-audio-record-20260910`：AISHELLMix 原版历史训练（enrollment 至少 2 秒）与项目测试数据；纯转写、独立 enrollment/mixture、空转写负样本
- `aishellmix@original-source-20260910`：AISHELLMix 原版历史训练（enrollment 至少 2 秒）与项目测试数据；转换输入快照，时长见通用版本
- `aishellmix@pack3-current-audio-record-20260910`：AISHELLMix pack3 当前与历史等价训练数据；纯转写、独立 enrollment/mixture、空转写负样本
- `aishellmix@pack3-current-audio-record-20260910-punc-20261102-final-v4-20261127`：aishellmix@pack3-current-audio-record-20260910-punc-20261102 的训练文本终版 v4：在 aishellmix@pack3-current-audio-record-20260910-punc-20261102-final-v1-20261120 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）594,750 条，value 586,245 处、digits 144,929 处、date 106,785 处、decimal 94,410 处、percent 53,213 处、latin 33,220 处、time 15,567 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `aishellmix@pack3-current-source-20260910`：AISHELLMix pack3 当前与历史等价训练数据；转换输入快照，时长见通用版本
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`aishellmix@pack3-current-audio-record-20260910-punc-20261102-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/aishellmix/`）

### alimeeting

中文远场会议，多人重叠语音（AliMeeting）

语言：zh · 任务：语音识别、连续语音分离、diarization、重叠语音检测、带说话人标注的语音识别、说话人分段与归属、目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [alimeeting@diarization-benchmark-v1-20261021](../../catalog/diarization_benchmark.yaml#L69) | 10.8 | 已登记 | 没有 |
| [alimeeting@diarization-benchmark-v1-20261021-2023test](../../catalog/diarization_benchmark.yaml#L138) | 10.0 | 已登记 | 没有 |
| [alimeeting@openslr-119-far-local-20260903](../../catalog/alimeeting_far_raw.yaml#L1) | 125.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting/` |
| [alimeeting@openslr-119-local-20260826](../../catalog/multilingual_multispeaker.yaml#L1) | 157.9 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting/` |
| [alimeeting_sdm@allspk-asr-v1-20261103](../../catalog/allspk_asr_v1.yaml#L159) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting_sdm/` |
| [alimeeting_sdm@allspk-asr-v1-20261103-final-v4-20261127](../../catalog/text_final_v4.yaml#L715) | — | 未登记 | 没有 |
| [alimeeting_sdm@allspk-ts-v1-20261104](../../catalog/allspk_ts_v1.yaml#L180) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting_sdm/` |
| [alimeeting_sdm@allspk-ts-v1-20261104-final-v4-20261127](../../catalog/text_final_v4.yaml#L817) | — | 未登记 | 没有 |
| [alimeeting_sdm@asr-20261014](../../catalog/amphionasr_v4.yaml#L726) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting_sdm/` |
| [alimeeting_sdm@asr-20261014-punc-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L634) | — | 未登记 | 没有 |
| [alimeeting_sdm@icefall-20260908](../../catalog/icefall_runtime.yaml#L2851) | 157.9 | 已登记：单远场麦克风标注片段 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting_sdm/` |
| [alimeeting_sdm@punc-gold-v1-20261029](../../catalog/punc_teacher_v1.yaml#L840) | 0.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting_sdm/` |
| [alimeeting_sdm@punc-teacher-v1-20261029](../../catalog/punc_teacher_v1.yaml#L439) | 2.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting_sdm/` |
| [alimeeting_sdm@punc-written-v1-20261029](../../catalog/zh_punc_written_v1.yaml#L473) | 140.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting_sdm/` |
| [alimeeting_sdm@teacher-calibration-v1-20261009](../../catalog/diarization_raw_teacher-calibration.yaml#L97) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting_sdm/` |
| [alimeeting_sdm@teacher-review-v1-20261010](../../catalog/diarization_raw_zh-meeting-review.yaml#L155) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting_sdm/` |
| [alimeeting_sdm@turn-taking-20261014](../../catalog/amphionasr_v4.yaml#L378) | 427.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting_sdm/` |
| [alimeeting_sdm@turn-taking-20261014-utts](../../catalog/ts_window_utts.yaml#L1) | 82.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting_sdm/` |
| [alimeeting_sdm@turn-taking-20261014-utts-punc-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L152) | — | 未登记 | 没有 |

- `alimeeting@diarization-benchmark-v1-20261021`、`alimeeting@diarization-benchmark-v1-20261021-2023test`：Frozen local evaluation slice; audio and RTTM bytes copied unchanged. Not a claim of official release equivalence or training disjointness.
- `alimeeting@openslr-119-far-local-20260903`：远场会议、多说话人、重叠语音；训练集 8 条标注越界，使用前需处理
- `alimeeting_sdm@allspk-asr-v1-20261103`：AliMeeting 训练集的普通 ASR 多人窗口：按 alimeeting_sdm@icefall-20260908 训练集标注，在每段录音上依次切出不重叠的窗口，每个窗口长度在 10–90 秒间均匀抽取，只在没人说话（前后静音至少 0.2 秒）处下刀；目标文本是窗口内所有说话人每句话的书面化标点文本（alimeeting_sdm@punc-written-v1-20261029，同一 ID）按开始时间顺序拼接，不区分说话人。重叠语音超过窗口时长 10% 的窗口丢弃（普通转写的字序不确定），有任一句缺标点文本的窗口丢弃。音频引用 alimeeting_sdm@asr-20261014 训练集（只取第 0 路），不复制。用途：普通 ASR 模式下多人轮流说话时转写每个人、长录音不提前结束（此前普通 ASR 训练数据每条只转写一个说话人）。保留 2527 个窗口，丢弃：重叠 3811、缺标点 0、短于 5 秒 140；说话人数分布 {'1': 235, '2': 1954, '3': 213, '4+': 125}
- `alimeeting_sdm@allspk-asr-v1-20261103-final-v4-20261127`：alimeeting_sdm@allspk-asr-v1-20261103 的训练文本终版 v4：在 alimeeting_sdm@allspk-asr-v1-20261103-final-v1-20261120 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）659 条，value 1,877 处、time 138 处、percent 111 处、date 108 处、digits 57 处、latin 18 处、decimal 3 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本和热词列表一起改；其余字段、录音清单和音频照旧，引用起点版本的产物
- `alimeeting_sdm@allspk-ts-v1-20261104`：AliMeeting 训练集的目标说话人（TS）多人窗口，与 alimeeting_sdm@allspk-asr-v1-20261103 用同一批窗口、同一段音频：普通 ASR 版本转写窗口里所有人，这里只转写注册的那个人，让模型在同一段音频上靠提示区分两种任务（只训普通 ASR 版本时，TS 模式在多人轮流说话的音频上会把别人的话也写进来）。train：每个窗口选一个在窗口里说话的人作目标（在有注册音的说话人里均匀抽），目标文本是此人在窗口内各句的书面化标点文本（alimeeting_sdm@punc-written-v1-20261029）按开始时间顺序拼接；train_neg：每个窗口选一个同一录音里、窗口内没说话的人（有的话），目标为空。注册音取同一录音里此人在窗口外的一句话，长 3–10 秒（没有则放宽到 2–15 秒），且没有其他句子与之重叠。两个音频位都引用 alimeeting_sdm@asr-20261014 训练集（与窗口同一路），不复制。正样本 2521 条（6 个窗口没有可用注册音），负样本 421 条（2106 个窗口没有不在场的说话人）；正样本窗口的说话人数分布 {'1': 231, '2': 1953, '3': 213, '4+': 124}
- `alimeeting_sdm@allspk-ts-v1-20261104-final-v4-20261127`：alimeeting_sdm@allspk-ts-v1-20261104 的训练文本终版 v4：在 alimeeting_sdm@allspk-ts-v1-20261104-final-v1-20261120 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）447 条，value 920 处、time 79 处、percent 47 处、date 39 处、digits 22 处、latin 8 处、decimal 1 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本和热词列表一起改；其余字段、录音清单和音频照旧，引用起点版本的产物
- `alimeeting_sdm@asr-20261014`：会议普通转写。每条 supervision 一条，时长 0.5～30 秒，文本非空。多通道只取第 0 路
- `alimeeting_sdm@asr-20261014-punc-20261102-final-v4-20261127`：alimeeting_sdm@asr-20261014-punc-20261102 的训练文本终版 v4：在 alimeeting_sdm@asr-20261014-punc-20261102-final-v1-20261120 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）5,960 条，value 6,281 处、time 582 处、date 417 处、digits 352 处、latin 344 处、percent 310 处、decimal 24 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `alimeeting_sdm@icefall-20260908`：标注片段时长，重叠语音或多麦克风可能重复计时
- `alimeeting_sdm@punc-gold-v1-20261029`：alimeeting_sdm@icefall-20260908 的 train 监督片段里的 普通话标点试点的 15 句手写参照标点（规范 v1，逗号从紧）：custom.punctuation_gold.text 是参照，custom.punctuation_hint 记试点用的 Qwen3-ASR 与 FireRedPunc 带标点转写。只含这些句子，text 与父版本相同，不是标点后的文本；录音沿用父版本，不复制音频。中间产物，供复现和比较学生，不直接用于训练。脚本 scripts/punctuation/register_punc_intermediates.py
- `alimeeting_sdm@punc-teacher-v1-20261029`：alimeeting_sdm@icefall-20260908 的 train 监督片段里的 Qwen3.8-27B 老师给 3000 句加的书面化标点（2780 句去掉标点后与输入一致，ok=true）：custom.punctuation_teacher 记输出 text、ok 和模型看到的无标点输入 input；custom.punctuation_hint.qwen 是提示用的 Qwen3-ASR 转写；其中 58 句是留出的评测句，另带学生 v1 的输出 custom.punctuation_student。这批句子用来微调 Qwen3-4B 学生，抽样见 amphiondata scripts/punctuation/build_teacher_set.py。只含这些句子，text 与父版本相同，不是标点后的文本；录音沿用父版本，不复制音频。中间产物，供复现和比较学生，不直接用于训练。脚本 scripts/punctuation/register_punc_intermediates.py
- `alimeeting_sdm@punc-written-v1-20261029`：alimeeting_sdm@icefall-20260908 训练集原标注加书面化标点（GB/T 15834，逗号从紧）：微调后的 Qwen3-4B（Qwen3.8-27B 的 9.6 万条输出蒸馏）以 Qwen3-ASR-1.7B 听音频得到的带标点转写作语气提示，只往原标注里插标点。模型改动了原文的条目，把模型输出的标点按字对齐搬回原标注；每条以 。？！ 结尾；原标注的字、空格（首尾除外）和大小写不变。没有汉字的条目（英文句子、拼读字母）和标注为空的条目原样保留。文件与源 supervisions 条数、顺序相同，只换 text。试点 200 条人工参照上：WenetSpeech markF1 92.4、其他来源 88.9（老师 93.2 / 88.2，原 FireRedPunc 79.8）
- `alimeeting_sdm@teacher-calibration-v1-20261009`：说话人日志老师校准（2026-10-09）：在有人工标注的 AliMeeting train 远场 ch0 6 条 / 3.34 h 上比较本机 MOSS 0.9B、MOSS Pro、百炼 qwen-audio-3.1-asr-flash 三个老师，并用 Qwen3-ASR 对本机 MOSS 的每个片段做文本校验；付费调用经用户批准，仅用于这次校准。每个 *_records 文件一个老师，每行一条录音，target 是按时间排序的 [说话人][起-止] 文本，教师返回的分块、说话人链接、身份断点留在 metadata.<老师>；teacher_agreement_records 每行一个人工标注片段，metadata.teacher_agreement 记各老师的说话人、边界和字错误率（analysis/segments.jsonl，用于确定多老师一致性过滤门槛）。录音沿用 alimeeting_sdm@icefall-20260908 train_rec_0（只用其中被抽中的录音），不复制音频。脚本 scripts/diarization_raw_labels/register_raw_labels.py
- `alimeeting_sdm@teacher-review-v1-20261010`：AliMeeting train 远场（209 场）的老师复核与时间更正（2026-10-10）：本机 MOSS-Transcribe-Diarize 0.9B 和 Qwen3-ASR-1.7B 对整场会议打标，与人工标注逐场对照，估计每场标注相对音频的时间偏移（包络滞后、MOSS 与人工配对偏移、AliMeeting 另有近场对远场 GCC-PHAT 滞后），决定平移或整场排除，并写出更正后的参考标注。train_supervisions_corrected_0：更正后的 train 标注 186360 条（源 186360 条，平移了 949 条的开始时间，去掉 0 条，源里没有的 0 条），Lhotse 格式，字段同源版本；整场排除的会议不从标注里删除，切窗口时按 excluded_meetings 跳过。excluded_meetings：36 场整场排除（19.211 h）及原因。train_supervisions_gap_fills_0：老师补出的 79 条漏标语音（fill / gap / overlap_other，说话人为原标注 ID，custom.diarize 记检查），不可用区间与未采纳片段在 gap_merge_records 的 metadata.gap_merge。moss_records / qwen3_asr_records 是两位教师的整场原始标签（metadata.local_moss / metadata.qwen3_asr）；offsets_records / near_far_lag_records / correction_decision_records 是逐场偏移估计和决定（metadata.time_offset / near_far_lag / correction_decision）；review_example_records 是文字差异等抽样证据。录音沿用 alimeeting_sdm@icefall-20260908，不复制音频。脚本 scripts/diarization_raw_labels/register_raw_labels.py
- `alimeeting_sdm@turn-taking-20261014`：会议 turn-taking。整句拼成 2/3 人混合窗，时长 0.5～30 秒。注册音是窗外另一句，1～30 秒。有近场时远场:近场 = 3:1
- `alimeeting_sdm@turn-taking-20261014-utts`：alimeeting_sdm@turn-taking-20261014 的 train 划分（不含 eval/test），时间线取自 alimeeting_sdm@icefall-20260908 的 train 人工标注。加 metadata.window_utts（窗口内每句的说话人与相对混合起点的起止，取自来源标注并截到窗口，截断的标 clipped）与同一命名空间的 metadata.target_speaker，供 open-audio-llm 帧级说话人活动标签（objective.ts_activity_weight）；其余字段不变，音频引用改指本版本，音频索引与原版逐行相同。正样本的目标语句与转写逐字一致（忽略空白和标点；窗口边缘截断的句子允许只转写一部分）才写时间线，负样本只有注册人确实不在窗口里说话才写；其余记录不写时间线（不出帧级标签）。负样本中注册人按标注其实在窗口内说话的记录 ID 列在 excluded-records-<split>.txt，训练配方用 exclude_records 排除。生成脚本 audio-data-contract scripts/ts_robust/add_window_utts.py，逐划分统计见 report.json
- `alimeeting_sdm@turn-taking-20261014-utts-punc-20261102-final-v4-20261127`：alimeeting_sdm@turn-taking-20261014-utts-punc-20261102 的训练文本终版 v4：在 alimeeting_sdm@turn-taking-20261014-utts-punc-20261102-final-v1-20261120 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）4,327 条，value 5,713 处、time 549 处、date 392 处、digits 308 处、latin 291 处、percent 268 处、decimal 26 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`alimeeting_sdm@allspk-asr-v1-20261103-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting_sdm/`）、`alimeeting_sdm@allspk-ts-v1-20261104-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting_sdm/`）、`alimeeting_sdm@asr-20261014-punc-20261102-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting_sdm/`）、`alimeeting_sdm@turn-taking-20261014-utts-punc-20261102-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting_sdm/`）

### alimeeting_near_farsim_meeting_sot

AliMeeting 近讲加混响噪声模拟远场的会议窗口

语言：zh · 任务：带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [alimeeting_near_farsim_meeting_sot@near-farsim-v1-20261009](../../catalog/zh_farfield.yaml#L167) | 399.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting_near_farsim_meeting_sot/` |

### alimeeting_sdm_meeting_sot

AliMeeting 远场会议切窗的多人按人转写数据

语言：zh · 任务：带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [alimeeting_sdm_meeting_sot@meeting-channel-view-v2-20261010](../../catalog/zh_farfield.yaml#L84) | 327.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/zh_farfield_channel_views/` |
| [alimeeting_sdm_meeting_sot@real-meetings-v2-20261010](../../catalog/zh_meeting_v2.yaml#L99) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting_sdm_meeting_sot/` |
| [alimeeting_sdm_meeting_sot@similar-voice-v1-20261014](../../catalog/similar_voice.yaml#L135) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/alimeeting_sdm_meeting_sot/` |

- `alimeeting_sdm_meeting_sot@similar-voice-v1-20261014`：alimeeting_sdm_meeting_sot@real-meetings-v2-20261010 的“音色相近”子集：每个训练窗口里最相近两位说话人的声纹余弦相似度，各划分（窗口长度）取前 1/3。声纹模型 ERes2NetV2（iic/speech_eres2netv2_sv_zh-cn_16k-common），每人取不与他人重叠的语音（片段 ≥0.3 秒，合计 ≥1.5 秒，最多 10 秒）；30/300/600 秒窗口用对应 120 秒窗口里同一说话人的声纹均值。少于两个有声纹说话人的窗口不入选。标注不改，记录逐行照抄源版本，音频仍指向源版本。源版本训练排除名单里的记录（选模留出集、目标为空窗口）已剔除。用途：下一轮训练额外加采相近音色的窗口

### biic_podcast_ser

中文播客情感识别评测（BIIC-Podcast）

语言：zh · 任务：语音情感识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [biic_podcast_ser@eval-20260804](../../catalog/open_audio_eval.yaml#L799) | 22.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/biic_podcast_ser/` |

- 当前仅登记评测入口

### business_feedback

业务反馈的目标说话人 bad case，仅评测

语言：zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [business_feedback@ts-20261010](../../catalog/business_feedback.yaml#L1) | 0.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/business_feedback/` |
| [business_feedback@ts-20261012](../../catalog/business_feedback.yaml#L64) | 0.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/business_feedback/` |
| [business_feedback@ts-20261016](../../catalog/business_feedback.yaml#L126) | 0.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/business_feedback/` |
| [business_feedback@ts-20261019](../../catalog/business_feedback.yaml#L208) | 0.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/business_feedback/` |
| [business_feedback@ts-20261021](../../catalog/business_feedback.yaml#L270) | 0.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/business_feedback/` |
| [business_feedback@ts-20261022](../../catalog/business_feedback.yaml#L312) | 0.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/business_feedback/` |

- `business_feedback@ts-20261010`：业务反馈的目标说话人 bad case，每个批次一个版本，只用于评测，不进训练。测试人员在办公室注册一个人的声纹，同时用 pad 播放干扰声（歌曲、对白）时反馈的 7 个调试包（8 段输入）。 每段输入为 3 秒注册音频加一个识别片段；7 个包使用同一段注册音频
- `business_feedback@ts-20261012`：业务反馈的目标说话人 bad case，每个批次一个版本，只用于评测，不进训练。测试人员把设备放在一个环境里持续收音，定时查看结果，反馈的 5 个调试包（case-08 到 case-12）。 每段输入为 3 秒注册音频加一个识别片段；与第一批使用同一段注册音频
- `business_feedback@ts-20261016`：业务反馈的目标说话人 bad case，每个批次一个版本，只用于评测，不进训练。测试人员持续收音时反馈的 31 个调试包（表格第 2–37 行，去掉与第二批重复的包），与第二批使用同一段注册音频。 每段输入为 3 秒注册音频加一个识别片段；目标是否在场与参考文本经复核人逐条听音确认
- `business_feedback@ts-20261019`：业务反馈的目标说话人 bad case，每个批次一个版本，只用于评测，不进训练。测试人员持续收音时反馈的 2 个调试包（表格第 38、39 行），换了一段新的注册音频。 每段输入为 3 秒注册音频加一个识别片段；目标是否在场取自表格的错误类型，在场那条的参考文本由自动复核确定，未经人工听审
- `business_feedback@ts-20261021`：业务反馈的目标说话人 bad case，每个批次一个版本，只用于评测，不进训练。测试人员持续收音时反馈的 2 个调试包（表格第 40、41 行），换了一段新的注册音频。 每段输入为 3 秒注册音频加一个识别片段；两条都是机主未说话、另一个人说了一句约 1 秒的短话，模型输出了这句话
- `business_feedback@ts-20261022`：业务反馈的目标说话人 bad case，每个批次一个版本，只用于评测，不进训练。用户直接提供的两段长录音（没有调试包），机主全程未说话，旁边外放电视剧对白，期望输出为空； 按 25 秒连续分窗，每窗一条，共 10 条；注册录音 8.28 秒整段保存，客户端取前 5 秒

### childmandarin

3–5 岁儿童普通话语音（ChildMandarin）

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [childmandarin@icefall-20260908](../../catalog/icefall_runtime.yaml#L1861) | 41.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/childmandarin/` |
| [childmandarin@legacy-20260804](../../catalog/icefall_base.yaml#L1462) | 41.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/childmandarin/` |

- 含派生版本（与源数据可能重叠）

### childtalk

多方言儿童与看护人对话（ChildTalk）

语言：zh · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [childtalk@hf-85136f74007a](../../catalog/childtalk.yaml#L1) | 125.4 | 已登记 | 没有 |

- `childtalk@hf-85136f74007a`：南开大学（NKU-HLT）发布的中文儿童对话语料（ACL 2026 Findings）：500 位 2.5–8 岁儿童各与一位看护人（多为父母）对话， 共 504 段、125.4 小时，16 kHz 单声道 WAV。覆盖普通话（38.4 小时）、西南官话（35.2 小时）、胶辽、中原、东北、兰银、冀鲁、 江淮、北京官话，以及晋语和闽南语。short/ 是按句切出的 88,943 条（112.5 小时，其中儿童 51,075 条、84.1 小时，其余是看护人）， long/ 是整段录音，information/long 下每段一个带起止时间和说话人编号的 TSV 转写。train/dev/test 按对话划分，儿童和看护人在 三个划分之间都不重叠。转写标出 <NON/>、<UNK/>、<BREATH/>、<LAUGH/> 等事件和 <OVERLAP> 重叠。数据以 23 个 1 GB 分卷的 childtalk.tar.gz 发布，需先拼接再解压。U4xxx_U5xxx 系列的 104 段长对话转写里 wav_id 列与文件名和短句编号不一致 （如 U4024_U5024_S0.txt 里写成 U1024_U2024_S0_1_none），按文件名和行序对应。CC BY-NC-SA 4.0，仅限非商业学术研究， 数据卡还要求使用者遵守数据使用协议、不得尝试识别参与者身份

### cicc_wealth

中文金融热词合成语音，含清洗版及原稿

语言：zh · 任务：热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [cicc_wealth@source-20261227](../../catalog/cicc_wealth.yaml#L1) | — | 未登记 | 没有 |
| [cicc_wealth@train-v1-20261228](../../catalog/cicc_wealth.yaml#L46) | 3,553.7 | 已登记 | 没有 |

- `cicc_wealth@source-20261227`：以公开金融研究和保荐材料为脚本，由 dots.tts-soar 合成，使用随机音色及 AISHELL-2、AISHELL-3、MagicData 参考音色。原清单共 881427 条。音频沿用 aidc_data 下的 cicc_wealth/audio
- `cicc_wealth@train-v1-20261228`：中文金融热词合成语音，剔除含斜杠的热词，规范有回识别依据的并列项，其余含斜杠的句子暂存待核。仅用于内部训练

### cicc_wealth_eval

中文金融热词专项合成语音评测

语言：zh · 任务：热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [cicc_wealth_eval@v1-20261228](../../catalog/cicc_wealth_eval.yaml#L1) | 2.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/cicc_wealth_eval/` |

- `cicc_wealth_eval@v1-20261228`：公开金融文档抽句后按词表覆盖率选句，使用随机音色合成。仅保留共享版的单声道 16 kHz 音频和对应标注。词表顺序固定，逐句真值仅用于评分与明确标记的真值对照

### cnceleb1

中文跨场景声纹数据（CN-Celeb1）

语言：zh · 任务：说话人身份识别、声纹验证

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [cnceleb1@openslr-82-v2](../../catalog/cnceleb1.yaml#L1) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cnceleb1/` |
| [cnceleb1@speaker-records-v1-20260912](../../catalog/cnceleb1.yaml#L59) | 270.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cnceleb1/` |

- `cnceleb1@openslr-82-v2`：中文跨场景声纹数据，修正版 v2；train 对应官方 dev，test 对应官方 eval
- `cnceleb1@speaker-records-v1-20260912`：已解包、实测音频头并生成通用说话人记录；保留官方划分和标注

### cnceleb2

中文跨场景声纹训练数据（CN-Celeb2）

语言：zh · 任务：说话人身份识别、声纹验证

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [cnceleb2@openslr-82-v2](../../catalog/cnceleb2.yaml#L1) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cnceleb2/` |
| [cnceleb2@speaker-records-v1-20260912](../../catalog/cnceleb2.yaml#L79) | 1,084.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cnceleb2/` |

- `cnceleb2@openslr-82-v2`：中文跨场景声纹训练数据，修正版 v2；三个分包按 aa、ab、ac 顺序构成同一个 tar.gz
- `cnceleb2@speaker-records-v1-20260912`：已解包、实测音频头并生成通用说话人记录；保留官方划分和标注

### common_voice_zh

Common Voice 中文众包朗读；含清洗、热词、加噪版

语言：zh · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [common_voice_zh@ac-a1-sft-v1-20261224](../../catalog/cv_hotword_ac_a1.yaml#L1) | 7.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh/` |
| [common_voice_zh@ac-m1-stable-v1-20261226](../../catalog/cv_hotword_ac_m1.yaml#L1) | 0.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh/` |
| [common_voice_zh@clean-dual-qwen-moss-v1-20261009](../../catalog/zh_source_clean_20261009.yaml#L338) | 41.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh/` |
| [common_voice_zh@hf-8262c16bf297](../../catalog/multilingual_asr_sources.yaml#L64) | 17.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh/` |
| [common_voice_zh@icefall-20260908](../../catalog/icefall_runtime.yaml#L1697) | 76.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh/` |
| [common_voice_zh@legacy-20260804](../../catalog/icefall_base.yaml#L1323) | 76.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh/` |
| [common_voice_zh@punc-written-v1-20261102](../../catalog/zh_punc_written_v1_gaps.yaml#L66) | 42.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh/` |
| [common_voice_zh@retrieval-labels-dev-v2-20261227](../../catalog/cv_hotword_labels_zh_dev.yaml#L1) | 2.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh/` |
| [common_voice_zh@retrieval-labels-train-v2-20261227](../../catalog/cv_hotword_labels_zh_train.yaml#L1) | 39.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh/` |
| [common_voice_zh@retrieval-v1-20261221](../../catalog/cv_hotword_retrieval.yaml#L1) | 41.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh/` |
| [common_voice_zh@train-punc-v1-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L978) | — | 未登记 | 没有 |
| [common_voice_zh@utility-adoption-v1-20261227](../../catalog/cv_hotword_utility_adoption.yaml#L1) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh/` |
| [common_voice_zh@utility-jev4-v1-20261223](../../catalog/cv_hotword_utility_jev4.yaml#L1) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh/` |
| [common_voice_zh@utility-marginal-v1-20261226](../../catalog/cv_hotword_utility_marginal.yaml#L1) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh/` |
| [common_voice_zh@utility-marginal-v2-20261226](../../catalog/cv_hotword_utility_marginal_zh_v2.yaml#L1) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh/` |
| [common_voice_zh@utility-pilot-v1-20261221](../../catalog/cv_hotword_utility_pilot.yaml#L1) | — | 未登记 | 没有 |
| [common_voice_zh@utility-top50-v1-20261221](../../catalog/cv_hotword_utility_top50.yaml#L1) | — | 未登记 | 没有 |
| [commonvoice_zh@eval-20260804](../../catalog/open_audio_eval.yaml#L318) | 17.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh/` |
| [commonvoice_zh_clean@clean-v1-20260805](../../catalog/local_lhotse_derived.yaml#L487) | 17.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/commonvoice_zh_clean/` |
| [commonvoice_zh_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L382) | 17.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/commonvoice_zh_hotwords/` |
| [commonvoice_zh_hotwords@hotwords-v1-20260805](../../catalog/local_lhotse_derived.yaml#L534) | 60.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/commonvoice_zh_hotwords/` |
| [cv_zh_noise_audioset_esc@eval-20260804](../../catalog/open_audio_eval.yaml#L2070) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_noise_audioset_esc/` |
| [cv_zh_noise_audioset_esc_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2774) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_noise_audioset_esc_hotwords/` |
| [cv_zh_noise_audioset_traffic@eval-20260804](../../catalog/open_audio_eval.yaml#L2038) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_noise_audioset_traffic/` |
| [cv_zh_noise_audioset_traffic_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2742) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_noise_audioset_traffic_hotwords/` |
| [cv_zh_noise_dns@eval-20260804](../../catalog/open_audio_eval.yaml#L2006) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_noise_dns/` |
| [cv_zh_noise_dns_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2710) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_noise_dns_hotwords/` |
| [cv_zh_noise_musan_music@eval-20260804](../../catalog/open_audio_eval.yaml#L1942) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_noise_musan_music/` |
| [cv_zh_noise_musan_music_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2646) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_noise_musan_music_hotwords/` |
| [cv_zh_noise_musan_noise@eval-20260804](../../catalog/open_audio_eval.yaml#L1910) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_noise_musan_noise/` |
| [cv_zh_noise_musan_noise_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2614) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_noise_musan_noise_hotwords/` |
| [cv_zh_noise_musan_speech@eval-20260804](../../catalog/open_audio_eval.yaml#L1974) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_noise_musan_speech/` |
| [cv_zh_noise_musan_speech_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2678) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_noise_musan_speech_hotwords/` |
| [cv_zh_noise_wham@eval-20260804](../../catalog/open_audio_eval.yaml#L2102) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_noise_wham/` |
| [cv_zh_noise_wham_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2806) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_noise_wham_hotwords/` |
| [cv_zh_rir_rirmega@eval-20260804](../../catalog/open_audio_eval.yaml#L1878) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_rir_rirmega/` |
| [cv_zh_rir_rirmega_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2582) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_rir_rirmega_hotwords/` |
| [cv_zh_rir_slr26@eval-20260804](../../catalog/open_audio_eval.yaml#L1782) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_rir_slr26/` |
| [cv_zh_rir_slr26_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2486) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_rir_slr26_hotwords/` |
| [cv_zh_rir_slr28_real@eval-20260804](../../catalog/open_audio_eval.yaml#L1846) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_rir_slr28_real/` |
| [cv_zh_rir_slr28_real_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2550) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_rir_slr28_real_hotwords/` |
| [cv_zh_rir_slr28_sim@eval-20260804](../../catalog/open_audio_eval.yaml#L1814) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_rir_slr28_sim/` |
| [cv_zh_rir_slr28_sim_hotwords@eval-20260804](../../catalog/open_audio_eval.yaml#L2518) | 17.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cv_zh_rir_slr28_sim_hotwords/` |
| [common_voice_zh@legacy-20260804](../../catalog/icefall_base.yaml#L1323) | 43.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh/` |

- `common_voice_zh@ac-a1-sft-v1-20261224`：A+C 方案的 A1 联合监督训练数据。每条录音保留普通 ASR、Gemma 真实召回、等长度 donor 干扰列表、单候选真实干预和单候选 donor 干预。音频引用 retrieval-v1 的父版本，热词列表 固定写入 audio-record metadata.prompt_hotwords
- `common_voice_zh@ac-m1-stable-v1-20261226`：仅使用 train。af980-a1-r7 两轮 ae 的空提示、真实列表、等长干扰列表三组错误数均逐句一致且至少一组与空提示不同。每段录音保留三种提示和原始转写，时长按三次计
- `common_voice_zh@clean-dual-qwen-moss-v1-20261009`：common_voice_zh@icefall-20260908 的 train 监督片段，经 Qwen3-ASR-1.7B 与 MOSS-Transcribe-Diarize 双引擎一致性清洗（与 2026-10-08 的 primewords、aishell3、aidatatang、magicdata、magicdata_ramc 同一流程）；逐条写入 custom.clean（pass、reason、action、engine_status、两引擎各自和互相的 CER、MOSS 说话人段），不删除记录，读取时按 require_clean_pass 过滤。音频沿用源版本，不复制。规则 consensus-v6 / wenetspeech-faithful-v5：29560 条中 pass 28448、reject 1112。少于 2 个字的 too_short 共 0 条按规则不经引擎直接 pass。restore_disfluency 改写了 1 条的 text（原文留在 custom.original_text）；无标点清单另把 192 条的标点和撇号去掉。引擎原始结果和复核清单在 evidence/。脚本 scripts/zh_source_clean/register_clean_dual.py
- `common_voice_zh@hf-8262c16bf297`：Common Voice 17.0 zh-CN 的非官方 HF 镜像（官方 Mozilla 仓库需要授权），只下载了 test，与 common_voice_pt@hf-8262c16bf297 同一修订
- `common_voice_zh@punc-written-v1-20261102`：common_voice_zh@legacy-20260804 训练集原标注加书面化标点，方法与 punc-written-v1-20261029 相同（amphiondata docs/written-punctuation.md：GB/T 15834、逗号从紧；Qwen3-4B 学生 punc-student-v1 以 Qwen3-ASR-1.7B 听音频得到的带标点转写作语气提示，只往原标注里插标点）。模型改动原文的条目按字对齐把标点搬回原标注；每条以 。？！ 结尾；没有汉字的条目和空标注原样保留。文件与源 supervisions 条数、顺序相同，只换 text
- `common_voice_zh@retrieval-labels-dev-v2-20261227`：AF-980 词表内热词机器补标。沿用父版本 dev 全部录音、转写、说话人和原标注。只追加两个模型均选中的词。无人工听审
- `common_voice_zh@retrieval-labels-train-v2-20261227`：AF-980 词表内热词机器补标。沿用父版本 train 全部录音、转写、说话人和原标注。只追加两个模型均选中的词。无人工听审
- `common_voice_zh@retrieval-v1-20261221`：AF-980。只取 Common Voice 中文热词版 train，保留无标注热词的句子。按说话人切分，去掉与双语原始 test 及已知评测参考重合的样本，dev 不含与 train 同句的样本。详见 docs/datasets/cv-hotword-retrieval.md
- `common_voice_zh@train-punc-v1-20261102-final-v4-20261127`：common_voice_zh@train-punc-v1-20261102 的训练文本终版 v4：在 common_voice_zh@train-punc-v1-20261102-final-v1-20261120 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）984 条，value 1,029 处、date 96 处、digits 12 处、time 4 处、percent 1 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `common_voice_zh@utility-adoption-v1-20261227`：AF-980 C12 中文，按训练 ID 关联父版。masks 按子集 0 至 15 排列。相对空提示，两轮都增错且新增词两轮都写入，参考及两轮对照均不含该词时对应位置 1。最低位为首词
- `common_voice_zh@utility-jev4-v1-20261223`：AF-980 训练集上的四个候选与跨说话人替换实验，见 docs/datasets/cv-hotword-utility-jev4.md
- `common_voice_zh@utility-marginal-v1-20261226`：AF-980 训练录音四词保序子集两次回放。trials 按种子 9801、9802 和掩码 0 至 15 排列，最低位为首词。仅供训练
- `common_voice_zh@utility-marginal-v2-20261226`：AF-980 C9 中文训练干预。继承 v1 的 315 条，从已登记 train 按说话人轮取 3072 条，覆盖 639 人。每条保留四词的 16 个保序子集在 A0 上两轮回放的编辑计数，含持平样本。仅供训练
- `common_voice_zh@utility-pilot-v1-20261221`：AF-980 中文训练标签试跑。仅保存原训练 ID、漏词、近音词及对照词的教师信号，详见 docs/datasets/cv-hotword-utility-pilot.md
- `common_voice_zh@utility-top50-v1-20261221`：AF-980 训练集 Gemma v3 前 50 词与教师效用标签，见 docs/datasets/cv-hotword-utility-top50.md
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`common_voice_zh@train-punc-v1-20261102-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh/`）

### common_voice_zh_hk

众包朗读粤语（Common Voice 香港）

语言：yue · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [common_voice_zh_hk@icefall-20260908](../../catalog/icefall_runtime.yaml#L2516) | 25.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh_hk/` |
| [common_voice_zh_hk@legacy-20260804](../../catalog/icefall_base.yaml#L2126) | 25.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_zh_hk/` |

- 含派生版本（与源数据可能重叠）

### context_correction_clean_zh

上下文纠偏 GRPO 奖励用的目标位置（第二轮配方）

语言：zh · 任务：语音识别、目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [context_correction_clean_zh@grpo-targets-v1-20261120](../../catalog/context_correction_clean_zh.yaml#L3591) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/context_correction_clean_zh/` |
| [context_correction_clean_zh@grpo-targets-v2-20261121](../../catalog/context_correction_clean_zh.yaml#L3663) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/context_correction_clean_zh/` |
| [context_correction_clean_zh@think-v1-20261112](../../catalog/context_correction_clean_zh.yaml#L2314) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/context_correction_clean_zh/` |
| [context_correction_clean_zh@think-v2-20261113-final-v1-20261120](../../catalog/context_correction_clean_zh.yaml#L3747) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/context_correction_clean_zh/` |
| [context_correction_clean_zh@think-v3-20261117](../../catalog/context_correction_clean_zh.yaml#L3381) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/context_correction_clean_zh/` |
| [context_correction_clean_zh@v1-20261110](../../catalog/context_correction_clean_zh.yaml#L14) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/context_correction_clean_zh/` |

- `context_correction_clean_zh@grpo-targets-v1-20261120`：按第二轮说字 SFT 配方（open-audio-llm runs/zh-ctx-clue-target-20261117 configs/train-data-template.yaml）的训练来源，给出合成说字数据和带说明的真实录音的纠偏目标：合成 5,901 条，真实录音 1,110 条（有清洗改动的 208 条带易混写法）。还没有用于训练；配方变了要按新配方重建
- `context_correction_clean_zh@grpo-targets-v2-20261121`：grpo-targets-v1-20261120 换到 GRPO 数据配置（open-audio-llm runs/zh-ctx-grpo-20261120 configs/train-data-grpo.yaml，回放 runs/zh-ctx-clue-target-20261117 configs/train-data-template-synth-ts-twins.yaml 的终版）的来源键和记录 ID。7,011 行全部找到，9,349 个目标中 3 个就近移位，没有丢失。GRPO 起点是该 SFT 配方的 checkpoint-3000
- `context_correction_clean_zh@think-v1-20261112`：从 context_correction_clean_zh@v1-20261110 的判定结果，给清洗过的各来源训练记录生成 think 文本：每个被说明的词一句， 字和原话取两个判定模型的说明，两个模型给的字必须一致（改字窗口里一个模型写的是改前的字、或只多写了同一个词里的字的，对齐后算一致）； 只在"不是…"里出现的字、只点名的偏旁不成句，否定对比并进相邻写法的原话；原话超过 30 字、说话人随后改口、写法不在文本里的，只进 think 关。 每行一条训练记录（dataset + record_id，对应各来源的派生版本；alimeeting_sdm 是原版本；record_id 是 open-audio-llm 加载后的记录 ID， WenetSpeech、VITW 为 <dataset>@<version>:train:<supervision id>）：think_on=true 的给出 think， think_on=false 的只能按 think 关训练（not_hit 和规则候选里仍有讲写法的，判定不一的也不确定），未列出的记录是普通样本，think 开时用固定句"这段没有说明字怎么写。"。 WenetSpeech、VITW 按分段训练：原话整段落在哪个分段，该分段才有 think；原话被分段切开的，只有切开后仍是完整"X的X"的那段保留。 执行者看过全部新增规则放出的样本和各只进 think 关原因的抽样，结论写在运行目录 README 的"CoT 生成"一节。 还没有用于训练
- `context_correction_clean_zh@think-v2-20261113-final-v1-20261120`：上下文纠偏 SFT 的 think 文件按 (dataset@version, record_id) 匹配训练记录，think-v2-20261113 写的是 ctxclean 等中间版本，配方换到训练文本终版（text-final-v1-20261120）以后键对不上（加载器报错）。这一版只换键，think 文本、开关和行都不变：每个来源的 dataset 键按 provenance.superseded_by 一跳（或原版本加 -final-v1-20261120）换成终版；带版本号的记录 ID（由 Lhotse cut 建的记录，如 wenetspeech_clean）换前缀，split:id 形式的不变；include 名单同样改写。逐行核对：34,533 行（think 开 2,187 行）的记录在终版里全部存在；终版改过字的 140 条（字母连写 127 条，WenetSpeech 英文写回 13 条）都不影响 think 引用的说字原话；think 开的行里有 9 条“写作”的字不在本条文字里，ctxclean 版本也一样（这些记录只有说明那句），不是终版带来的。命名和做法与训练文本终版负责方（amphiondata-64）确认过。生成脚本 open-audio-llm runs/zh-ctx-clue-target-20261117/scripts/build_think_v2_final.py
- `context_correction_clean_zh@think-v3-20261117`：think-v2-20261113 的 11 个清洗来源和 context_correction_synth_zh@train-v1-20261114 的 think 行，改写成先写线索、再写目标与不写的字；行和 think 开关不变。用于 open-audio-llm runs/zh-ctx-clue-target-20261117 的 clue-target 三组（第 1、2 问）。这个写法没有通过第 1 问的判定，上下文纠偏 SFT 配方仍用 think-v2；登记是为了能复现这几组训练
- `context_correction_clean_zh@v1-20261110`：清洗对象是 AmphionASR v4 配方里的中文真实口语来源：wenetspeech_podcast、wenetspeech_youtube（l-20261014）、 emilia2_short（short-20261014 与 short-lance-20261023）、emilia2_dialog、emilia2_mix、magicdata_ramc / aishell4 / alimeeting_sdm （asr-20261014 与 turn-taking-20261014）、vitw（2m-20261013）；朗读类（hw_sft 中文部分等）不扫。 找出说话人用组词、拆字、偏旁或否定对比说明字怎么写的句子，由两个不同家族的 LLM 独立判断标注是否与说明一致： 一致的列为正例；两边改法完全相同、只改写法不改读音、说明部分读音经 Qwen3-ASR 核对的才改正；其余隔离、不进训练。 本版本只存判定清单（逐条判定与依据、正例、隔离名单、统计），不是训练集；改正后的训练数据以各来源的派生版本另行登记。 context_correction_zh 评测用过的 190 条 WenetSpeech 播客录音（83,220 段、48.9 h）一并排除。 wenetspeech_podcast 已完成（派生版本 wenetspeech_podcast@l-20261014-ctxclean-20261110）。 会议来源（人工标注）已完成：不做 Qwen3-ASR 音频核对（远场、电话音频上 ASR 不如人工标注准，试跑 4 个音频不符全是 ASR 听错）； 派生版本 magicdata_ramc@asr-20261014-ctxclean-20261110、magicdata_ramc@turn-taking-20261014-ctxclean-20261110、 aishell4@asr-20261014-ctxclean-20261110、aishell4@turn-taking-20261014-ctxclean-20261110；alimeeting_sdm 两个版本没有改动或隔离，继续用原版本。 wenetspeech_youtube 已完成（派生版本 wenetspeech_youtube@l-20261014-ctxclean-20261110）。 vitw 已完成（派生版本 vitw@2m-20261013-ctxclean-20261110，只去掉 3 段存疑，另 2 段已捞回）：音频是加了回声、噪声、丢帧的劣化音频， Qwen3-ASR 识别不出，不做音频核对。 emilia2_dialog 已完成（派生版本 emilia2_dialog@dialog-turn-taking-20261013-enroll-ctxclean-20261110，同时去掉 ts_asr_real 留出的评测源录音）： 混合音频里还有别人说话，音频核对改为在识别结果里找说明、只数标注里没被听到的音节。 emilia2_short 已完成（派生版本 emilia2_short@short-lance-20261023-ctxclean-20261110，音频读 Lance）；m4a 版 short-20261014 已被取代、 音频已删，不出派生版本，只登记它的 exclude_records 名单。 emilia2_mix 已完成（派生版本 emilia2_mix@mix-20261013-ctxclean-20261110，同时去掉 ts_asr_real 留出的评测源录音）： 音频核对读混音协议里目标说话人的干净原片段；抽检发现 8 段改错或多改，改判为隔离。 2026-11-12 捞回：因文本原因隔离、首轮没有模型提出改法的窗口，两个模型再判一次“原标注是否已照说明写对”， 两边都说对、机械检查和音频核对都通过的放回训练（原文不动，不进正例）；执行者逐条看过全部放回的 129 段文本， 判错 6 段、存疑 12 段写进各来源的 review_rejected 名单、仍然隔离，最终放回 111 段不同文本。 2026-11-13 把判定迁到交付配方 v7set34 实际训练的版本（clean.py transfer，不重新判定）：wenetspeech_clean@train-punc-v1-20261102 按分段 ID、emilia2_mix@mix-20261013-utts 与会议带标点版本按去掉标点后的文本对应，改字按字对齐写进带标点的文本，文本对不上的改字窗口隔离；这些来源的判定清单（*_punc、emilia2_mix_utts、wenetspeech_clean）与派生版本一并登记，wenetspeech_clean 同样去掉评测录音
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`context_correction_clean_zh@think-v2-20261113`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/context_correction_clean_zh/`）

### context_correction_synth_zh

合成说字数据的 TTS 声音做的普通识别对话（所有人的话）

语言：zh · 任务：语音识别、目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [context_correction_synth_zh@asr-dialog-v1-20261122-final-v4-20261127](../../catalog/text_final_v4.yaml#L7009) | 33.1 | 已登记 | 没有 |
| [context_correction_synth_zh@implicit-v1-20261117-final-v4-20261127](../../catalog/text_final_v4.yaml#L6455) | 12.3 | 已登记 | 没有 |
| [context_correction_synth_zh@train-v1-20261114-final-v4-20261127](../../catalog/text_final_v4.yaml#L6287) | 29.8 | 已登记 | 没有 |
| [context_correction_synth_zh@ts-twins-v1-20261121-final-v4-20261127](../../catalog/text_final_v4.yaml#L6613) | 22.3 | 已登记 | 没有 |

- `context_correction_synth_zh@asr-dialog-v1-20261122-final-v4-20261127`：context_correction_synth_zh@asr-dialog-v1-20261122 的训练文本终版 v4：在 context_correction_synth_zh@asr-dialog-v1-20261122 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）905 条，time 544 处、value 404 处、digits 283 处、date 4 处；target 含竖线的 159 条移到 quarantine 划分（受保护词展开时没去掉备选，TTS 两种写法都念了；纠偏线 2026-11-27 确认；记录内容不变），按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本和热词列表一起改；其余字段、录音清单和音频照旧，引用起点版本的产物
- `context_correction_synth_zh@implicit-v1-20261117-final-v4-20261127`：context_correction_synth_zh@implicit-v1-20261117 的训练文本终版 v4：在 context_correction_synth_zh@implicit-v1-20261117 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）180 条，value 150 处、time 26 处、date 10 处、decimal 6 处、digits 2 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本、热词列表和上下文纠偏标签一起改；其余字段、录音清单和音频照旧，引用起点版本的产物
- `context_correction_synth_zh@train-v1-20261114-final-v4-20261127`：context_correction_synth_zh@train-v1-20261114 的训练文本终版 v4：在 context_correction_synth_zh@train-v1-20261114 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）1,002 条，time 483 处、value 329 处、digits 280 处、date 4 处；target 含竖线的 148 条移到 quarantine 划分（受保护词展开时没去掉备选，TTS 两种写法都念了；纠偏线 2026-11-27 确认；记录内容不变），按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本、热词列表和上下文纠偏标签一起改；其余字段、录音清单和音频照旧，引用起点版本的产物
- `context_correction_synth_zh@ts-twins-v1-20261121-final-v4-20261127`：context_correction_synth_zh@ts-twins-v1-20261121 的训练文本终版 v4：在 context_correction_synth_zh@ts-twins-v1-20261121 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）451 条，time 221 处、value 147 处、digits 124 处、date 2 处；target 含竖线的 74 条移到 quarantine 划分（受保护词展开时没去掉备选，TTS 两种写法都念了；纠偏线 2026-11-27 确认；记录内容不变），按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本、热词列表和上下文纠偏标签一起改；其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`context_correction_synth_zh@asr-dialog-v1-20261122`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/context_correction_synth_zh/`）、`context_correction_synth_zh@implicit-v1-20261117`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/context_correction_synth_zh/`）、`context_correction_synth_zh@train-v1-20261114`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/context_correction_synth_zh/`）、`context_correction_synth_zh@ts-twins-v1-20261121`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/context_correction_synth_zh/`）

### context_correction_zh

中文上下文纠偏评测集，同音词按语境写

语言：zh · 任务：语音识别、目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [context_correction_zh@v1-20261018](../../catalog/context_correction_zh.yaml#L1) | 17.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/context_correction_zh/` |
| [context_correction_zh@v2-20261116](../../catalog/context_correction_zh.yaml#L108) | 40.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/context_correction_zh/` |

- `context_correction_zh@v1-20261018`：上下文纠偏评测集，只用于评测，不进训练。说话人在同一段话里用说明或语境确定了某个同音词的写法 (显式说字、同名一致性、隐式语义)，识别结果应按上下文写。题目由 qwen3.6-plus 生成、 deepseek-v4-pro 独立复核，Qwen3-TTS 用测试划分说话人的声音合成，SenseVoiceSmall 拼音级质检； 另有从 WenetSpeech 播客挖掘的真实录音。生成脚本 scripts/context_correction/
- `context_correction_zh@v2-20261116`：上下文纠偏评测集 v2 的新增部分，只用于评测，不进训练；与 v1（v1-20261018）的拆分一起组成评测集。 synthetic_indep：kimi-k3.1-pro 出题，deepseek-v4-pro 和 doubao-seed-2.1-pro 依次复核（都通过才收录）， glm-5.2 只看文字盲解隐式题；出题提示、题型（新增专名指代、字义说明、逐字说明、对话问答）、场景、 TTS（CosyVoice3）和音色（aidatatang 及 AISHELL-1、MAGICDATA、THCHS-30 测试划分）都不与训练数据重合。 mined_real：从原版 Emilia-ZH 挖掘的真实录音，本地 Qwen3.6-27B 扫描和预筛，doubao-seed-2.1-pro 与 deepseek-v4-pro 各自标注且一致才收录。两组都用 SenseVoiceSmall 与 FireRedASR2-AED 做拼音级质检（任一家全对即过）， 抽检认定答案不可靠的条目隔离。每条带与训练数据重合的 seen / unseen 标记。 生成脚本 scripts/context_correction/

### csemotions

中文表演情绪语音（CSEMOTIONS）

语言：zh · 任务：语音情感识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [csemotions@hf-19498e62](../../catalog/csemotions.yaml#L1) | — | 未登记 | 没有 |
| [csemotions@ser-split-20261216](../../catalog/csemotions.yaml#L62) | 6.0 | 已登记 | 没有 |
| [csemotions@tts-unified-v0.1](../../catalog/tts_unified.yaml#L44) | 10.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/csemotions/`、`amphion-tts-data-1373259071:CSEMOTIONS/`（原始数据） |

- `csemotions@hf-19498e62`：10 位普通话配音演员（男女各 5 位）表演七类情绪，4,160 段 48 kHz WAV。上游仅有 train，训练和 G3 使用按演员和台词隔离的派生版本
- `csemotions@ser-split-20261216`：AmphionLive S2 中文情绪和 G3 判定（AF-894）。按哈希取男女各 2 位演员，留出其 218 句归一化台词。测试只取这些演员的留出台词，训练只取其余 6 位演员的其他台词。labels.emotion4 非空即中性、高兴、生气、悲伤四类，训练 1,176 条，测试 255 条。每句仅有一种表演情绪，词义可能提示答案
- `csemotions@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等
- 含派生版本（与源数据可能重叠）

### dingqiao_meeting

—

语言：zh · 任务：说话人分段与归属

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [dingqiao_meeting@acceptance-20260918](../../catalog/dingqiao_meeting.yaml#L7) | 0.3 | 已登记 | 快照 20260918 |

- `dingqiao_meeting@acceptance-20260918`：Customer on-site acceptance recordings supplied 2026-09-18 for SDK replay. Audio bytes unchanged from the delivered WAVs and verified against samples.json sha256, frames, sample rate and channels.

### duplexconv

中文多人自然对话，LLM 辅助标注（DuplexConv）

语言：zh · 任务：语音识别、带说话人标注的语音识别、说话人分段与归属

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [duplexconv@hf-0bb99da7ab7a](../../catalog/duplexconv.yaml#L1) | 2,000.2 | 已登记 | 没有 |
| [duplexconv@train-label-v1-20261201-ctxclean-20261202-nolyrics-20261203](../../catalog/duplexconv.yaml#L290) | 1,556.3 | 已登记 | 没有 |

- `duplexconv@hf-0bb99da7ab7a`：西工大 ASLP 与 QualiaLabs 2026-06 开源，93,709 段、2,000.2 小时（每段 8–618 秒，平均 76.8 秒）的中文多人自然对话， 辅导课（Edu、edu，700.0 h）和闲聊（none_Edu，1,300.2 h）两类场景。每段一个 48 kHz 多声道 WAV（2–4 声道，标注按声道 分开），打包在约 8 GB 的 tar 里；标注在各文件夹的 jsons.tar.gz，每段一个同名 JSON，按声道列出语句：起止时间、语种、 LLM 打的性别/年龄/情感/口音/副语言标签和文本、轮次状态（complete、incomplete、backchannel、wait）、语句内的说话人分段、 SNR、MOS 和声音事件。共 1,749,177 条语句、2,486.8 小时（重叠部分按每人分别计时）。转写和各类标签都由 LLM 辅助流水线 生成，不是人工精标：6.6% 的语句没有文本，闲聊场景 41% 的语句没有轮次状态、20% 语种为 unknown；音频与标注一一对应。 团队计划用 AmphionData 重新清洗转写后再用于训练。同系列的 100 小时人工精标版见 smoothconv。按文件大小和前 1 MiB 内容比对，与 smoothconv 的 2,503 段没有完全相同的片段，但切分不同的同源录音无法据此排除。 CC BY-NC 4.0，仅限学术研究
- `duplexconv@train-label-v1-20261201-ctxclean-20261202-nolyrics-20261203`：在 train-label-v1-20261201-ctxclean-20261202 上，闲聊（none_Edu）窗口里训练文本写着歌词（直播背景音乐的唱词，或本人唱歌）的声道整声道去掉：该声道的语句从 target 和 metadata.turns 删除；音频用其余声道按原录音的混音增益重新相加，写成本版本目录 audio16k_mix/ 下的窗级单声道混音；说话人按出现顺序重新编号，labels 和 check_agg 重算，剩余声道核对误差 >30 或没有文本的窗整窗去掉。辅导课（Edu、edu）不动。用户 2026-12-03 定的处理单位是声道（只删歌词句会让伴奏留在音频里却没有文本）。判定：两个本地开源模型 Qwen3.6-27B、Qwen3.8-27B（关思考，提示词 lyrics-v1）逐窗逐声道判断，任一判为歌词即删；第二轮（lyrics-read-v1）两者都判为“念出来的文案”（语音房试音文案、语录等）则保留，救回 831 个声道。以 180 窗 409 个声道的人工判读（参考 qwen-audio-3.1-captioner 给出的唱歌段和背景音乐描述）为准：歌词声道召回 82%，干净声道误删 0.6%；漏掉的多是夹在聊天里的一两句歌词片段，只看文本判不出。结果：闲聊 60,053 窗中 15,634 窗去掉 16,953 个声道；其中 695 窗删完没有文本、776 窗剩余声道核对不过，整窗去掉；闲聊余 58,582 窗 / 915.95 h（原 945.53 h），训练文本字数减少 17.7%（被删声道里也有大量普通聊天）。全版本 1/2/3/4 人窗口由 943/78,768/14,568/3,150 变为 9,133/74,630/10,371/1,824。改动窗的 metadata.lyrics_removal 写明删掉的声道、原文本、父版本 check_agg 和音频位置
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`duplexconv@train-label-v1-20261201-ctxclean-20261202`（COS：没有）

### emilia2_zh_dialogue_diarize

Emilia2 中文对话的说话人日志伪标签

语言：zh · 任务：语音识别、diarization、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [emilia2_zh_dialogue_diarize@hotwords-qwen3.8-flash-m4a64k-v1](../../catalog/emilia2_zh_dialogue_diarize.yaml#L416) | 3,167.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2_zh_dialogue_diarize/` |
| [emilia2_zh_dialogue_diarize@listening-review-v1-20261014](../../catalog/listening_review.yaml#L67) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2_zh_dialogue_diarize/` |
| [emilia2_zh_dialogue_diarize@listening-review-v1-20261016](../../catalog/listening_review.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2_zh_dialogue_diarize/` |
| [emilia2_zh_dialogue_diarize@moss-transcribe-diarize-0.9B-m4a64k](../../catalog/emilia2_zh_dialogue_diarize.yaml#L322) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2_zh_dialogue_diarize/` |
| [emilia2_zh_dialogue_diarize@moss-transcribe-diarize-0.9B-pro4plus-sim06](../../catalog/emilia2_zh_dialogue_diarize.yaml#L213) | — | 未登记 | 没有 |
| [emilia2_zh_dialogue_diarize@similar-voice-v1-20261014](../../catalog/similar_voice.yaml#L696) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2_zh_dialogue_diarize/` |
| [emilia2_zh_dialogue_diarize@teacher-labels-v1-20261010](../../catalog/diarization_raw_emilia2-128k.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2_zh_dialogue_diarize/` |
| [emilia2_zh_dialogue_diarize@teacher-labels-v1-20261015](../../catalog/diarization_raw_emilia2-64k.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2_zh_dialogue_diarize/` |

- `emilia2_zh_dialogue_diarize@hotwords-qwen3.8-flash-m4a64k-v1`：对 emilia2_zh_dialogue_diarize@moss-transcribe-diarize-0.9B-m4a64k 窗口合并后的每句转写， 用通用大模型抽取热词（人名、地名、机构、专有名词），每次 20 句、按录音内相邻句分组， 结果逐句写回；经规则过滤（单字、纯英文碎片、常见国名、长于 12 字）。 前后两段用了不同模型：b000–b020（1,710,408 句）用阿里 qwen3.8-flash；阿里账号欠费后， b021–b046（2,084,494 句）改用火山 doubao-seed-2-1-turbo-260628，提示词相同。 在 300 句开发集上 doubao 精确率 0.79、召回 0.70，qwen3.8-flash 为 0.87、0.74（参照由 qwen 输出生成，偏向 qwen）； 有热词的句子占比 qwen 段 20.9%、doubao 段 18.1%。文件里不区分行来自哪个模型，按批次号区分。 hotwords.jsonl.gz 每行 {id, hotwords}，id 对应窗口合并 supervisions 的句 id；842 句未标（hotwords 缺失）， 其中 234 句是 qwen 段内容审核拒绝，608 句是 doubao 段重试后仍失败。 句级旁路文件，按窗口使用时需同时排除 speaker_merge 窗口
- `emilia2_zh_dialogue_diarize@listening-review-v1-20261014`：emilia2_zh_dialogue_diarize@moss-transcribe-diarize-0.9B-pro4plus 中被人工听审过的 11 条数据行（父版本数据行原样照抄，录音和音频索引沿用父版本），每行的 metadata.listening_review（Lhotse custom.listening_review）是关于这条记录的听审答案列表：问题、选项、回答、备注、回答日期、听审名称、片段起止和选项含义（resolved_to）。共 12 条答案（emilia2-pro-diff-20261014 10 条、emilia2-pro-overlap-20261014 1 条、listen-review-20261012 1 条），11 条已挂到数据行。其中 1 条没有记录 ID 或记录不在父版本数据行里，无法挂到行上，只在证据文件里。证据文件 listening_review.jsonl.gz 含该版本全部答案。只含被听过的记录，不是完整数据版本，不用于训练。脚本 scripts/label_registration/register_listening_review.py
- `emilia2_zh_dialogue_diarize@listening-review-v1-20261016`：emilia2_zh_dialogue_diarize@moss-transcribe-diarize-0.9B 中被人工听审过的 34 条数据行（父版本数据行原样照抄，录音和音频索引沿用父版本），每行的 metadata.listening_review（Lhotse custom.listening_review）是关于这条记录的听审答案列表：问题、选项、回答、备注、回答日期、听审名称、片段起止和选项含义（resolved_to）。共 34 条答案（emilia2-speaker-merge-20261014 10 条、emilia2-speaker-split-20261015 24 条），34 条已挂到数据行。证据文件 listening_review.jsonl.gz 含该版本全部答案。只含被听过的记录，不是完整数据版本，不用于训练。脚本 scripts/label_registration/register_listening_review.py
- `emilia2_zh_dialogue_diarize@moss-transcribe-diarize-0.9B-m4a64k`：Emilia2 解包数据中 m4a-64k 子集的中文对话（≥120 秒，源 46,615 条 / 3,895 h）的说话人日志伪标签； moss-transcribe-diarize-0.9B 版本只覆盖 m4a-128k 子集，两者录音不重叠，可以一起用。 流程与该版本相同：本地 MOSS-Transcribe-Diarize 0.9B 粗筛（≥2 人且每人 ≥5 秒，保留 43,877 条 / 3,720.4 h）并整条打说话人和文本； 在停顿处切成 30–120 秒窗口（149,199 个 / 3,715.4 h），按窗口整体保留或丢弃：Qwen3-ASR 整窗识别，文字差异 ≤ 15%（不计重叠处，丢 48.8 h）； 与 Emilia2 自带的带时间短句比对说话人，上游同一人被拆到其他编号的比例 ≤ 0.2（丢 45.0 h）；120 秒内无停顿等其他原因丢 19.4 h， 剩 144,774 个 / 3,602.0 h。规则和门槛沿用 128k 版本的校准与听审结论，没有重新校准（同一来源、同类节目，只是码率不同）。 与 128k 版本不同，被并人检查标记的窗口（一个 MOSS 说话人覆盖两个及以上 Emilia2 原始说话人）导出时已经剔除， 共 6,130 个 / 161.1 h，各说话人数档丢 3.0–6.5%；训练不需要再排除。 音频引用解包后转成的 16 kHz 单声道 FLAC（完整解码 m4a，不补零不截断），记录按 cut_id + start/duration 引用，不需要 ffmpeg。 约 3.3% 的记录最后一句的结束时间比音频末尾晚（MOSS 时间戳），几乎都在 0.1 秒以内，最多的两条晚 0.8 秒和 9.9 秒；128k 版本也有同样现象。 已知局限：约 10.7% 的窗口只有一个说话人；有声剧、短剧中一人配多角时 MOSS 可能按角色拆成多个说话人。 与 emilia2@tts-unified-v0.1 同源，可按 recording_id 对应；如需留验证/测试集，请两边一起排除
- `emilia2_zh_dialogue_diarize@moss-transcribe-diarize-0.9B-pro4plus-sim06`：替代 moss-transcribe-diarize-0.9B-pro4plus：同一批录音、同样的 30–120 秒窗口，两个版本不要一起用。 我们的模型和 MOSS 的差距主要在声音相近时把话归错人（AliMeeting dev 高相似窗口归错 3.3% 对 0.3%）， 因此把上一版本中仍是本地 0.9B 标注、2–3 个说话人、两个最像的说话人声纹余弦 ≥ 0.6 的 10,721 个窗口 / 277.8 h （用户 2026-10-28 批准付费）按窗口片段送 MOSS Pro（moss-transcribe-diarize-pro）重标，再过同样的整窗文字核对 （Qwen3-ASR，CER ≤ 15%，不计重叠）和说话人检查（Emilia2 自带短句，split ≤ 0.2）：10,396 个换成 Pro 标注； 225 个未通过而丢弃；100 个 Pro 没有结果（安全策略拒绝），沿用本地标注。 并人窗口按最终标注重算后剔除，共 11,427 个 / 314.0 h（本地标注 8,813 个，与上一版本相同；Pro 标注 2,614 个，比上一版本多 272 个，都来自这次重标）。 结果 209,319 条 / 5470.1 h，其中 Pro 标注 35,544 条 / 944.2 h（上一版本 25,420 条 / 682.6 h）。 训练排除名单（train_120s-training-exclusion）只剩 515 条：仍是本地标注的 ≥4 人窗口和 0.80 拆人嫌疑窗口；上一版本同规则的名单是 1,850 条。 记录里不区分标注来源，逐窗口的来源（labels_from）在运行目录 export/window-merge-v7/。 音频与上一版本相同（16 kHz 单声道 FLAC，按 cut_id + start/duration 引用，不需要 ffmpeg）。 已知局限同上一版本：约 17% 的窗口只有一个说话人；有声剧、短剧中一人配多角时可能按角色拆成多个说话人。 与 emilia2@tts-unified-v0.1 同源，可按 recording_id 对应；如需留验证/测试集，请两边一起排除
- `emilia2_zh_dialogue_diarize@similar-voice-v1-20261014`：Emilia2 中文多人对话说话人日志伪标签的“音色相近”子集：先剔除源版本训练排除名单 train_120s-speaker-merge-excluded-records.txt （10,766 个 MOSS 把两人并成一人的窗口），其余窗口按最相近两位说话人的 ERes2NetV2 声纹余弦相似度取前 1/3。每人取不与他人重叠的语音（片段 ≥0.3 秒，合计 ≥1.5 秒，最多 10 秒）；少于两个有声纹说话人的窗口（含单人窗口）不入选。标注不改，记录逐行照抄源版本，音频仍指向源版本（解包 m4a，读取需要 ffmpeg）。用途：下一轮训练额外加采相近音色的窗口
- `emilia2_zh_dialogue_diarize@teacher-labels-v1-20261010`：Emilia2 中文多人对话（m4a-128k 子集，zh、≥120 秒，78,994 条 / 8,097 h）说话人日志流水线的全部教师原始标签和窗口核对结果，是 moss-transcribe-diarize-0.9B / -pro4plus / -pro4plus-sim06 三个训练版本的上游，本身不是训练集。local_moss_records：本机 MOSS-Transcribe-Diarize 0.9B 整条标注，78,994 条录音（其中 78,994 条成功），每行 metadata.local_moss 含分块、说话人链接和身份断点；qwen3_asr_records：Qwen3-ASR 对本地 MOSS 片段的逐段转写（32,279 条录音，只做了前几批）；merge_local_records：第一版逐片段文字核对的合并结果（31,658 条录音，metadata.merge_local 含 usable / excluded 片段和各项检查，同批的 supervisions.jsonl.gz 与 excluded.jsonl.gz 是它的逐行拆分，已逐批核对一致，没有重复登记）；moss_pro_recording_records：MOSS Pro 对前 4 批的整条标注（积分用完中断，1293 条成功）；pro4plus_records（27,811 个窗口片段，≥4 人窗口）、prosim06_records（10,721 个，2–3 人且声纹相似 ≥0.6，metadata.selection 记人数和相似度）、pro_audit_records（1,500 个随机抽样窗口）是 MOSS Pro 对窗口片段的标注，时间相对窗口起点，audio_slots 带窗口的 start/duration；window_check_records：最终窗口核对结果（232,534 个窗口，kept = 通过，reasons = 拒绝原因，cer / speaker_split，primary_text 和 Qwen3-ASR 的 check_text，labels_from 标明本地 0.9B 还是 Pro），是 sim06 版本的上一层，含被拒窗口。audio_slots 指向 emilia2_zh_dialogue_diarize@moss-transcribe-diarize-0.9B 的 train_120s 音频索引（FLAC 16 kHz），其中只有通过粗筛并切出窗口的 53,965 条录音有音频文件，其余录音只剩标签。未登记：逐块原始响应 raw/（标签文件已含全部分段）、window-plan 与中间窗口核对版本 v1–v6（可由最终版本和标签重算）、listen-review。脚本 scripts/diarization_raw_labels/register_raw_labels.py
- `emilia2_zh_dialogue_diarize@teacher-labels-v1-20261015`：Emilia2 m4a-64k 中文对话（≥120 秒，46,615 条 / 3,895 h）的本机 MOSS-Transcribe-Diarize 0.9B 原始整条标签和窗口核对结果，是 moss-transcribe-diarize-0.9B-m4a64k 训练版本的上游，本身不是训练集。local_moss_records：46,615 条录音（成功 46,615），metadata.local_moss 含分块、说话人链接和身份断点；window_check_records：窗口核对结果 149,199 个（通过 144,774，拒绝 4,425），含被拒窗口及原因、Qwen3-ASR 整窗文字 check_text、字错误率和说话人拆分比例。audio_slots 指向 emilia2_zh_dialogue_diarize@moss-transcribe-diarize-0.9B-m4a64k 的音频索引（FLAC 16 kHz），只有切出窗口的录音有音频文件。未登记：逐块原始响应 raw/、Qwen3-ASR 窗口原始响应（文字已在 check_text）、window-plan、upstream-shorts（Emilia2 自带短句，来源数据的抽取，不是标签）、backup-m4a-paths（m4a 路径备份，不是标签）。脚本 scripts/diarization_raw_labels/register_raw_labels.py
- 已并入的旧版本：`emilia2_zh_dialogue_diarize@moss-transcribe-diarize-0.9B-pro4plus`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2_zh_dialogue_diarize/`）

### emilia2_zh_overlap_farsim

Emilia2 中文对话重排的重叠远场多人数据

语言：zh · 任务：带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [emilia2_zh_overlap_farsim@overlap-farsim-v1-20261013](../../catalog/emilia2_zh_overlap_farsim.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2_zh_overlap_farsim/` |

- `emilia2_zh_overlap_farsim@overlap-farsim-v1-20261013`：由 emilia2_zh_dialogue_diarize@moss-transcribe-diarize-0.9B 的 2–3 人 120 秒窗口（排除 ≥4 人名单）重排生成的重叠远场多人对话：逐句从原窗口单声道剪出，与他人相距 < 0.02 秒（含原本重叠）的句子保持原相对时间作为整块，其余按说话人连续段提前造成重叠（窗口目标重叠率 0.15 + 0.35·Beta(2,2)，单处重叠 ≤ 较短一段的 80%），并把短应答放进对方长段内；每位说话人在同一真实房间（SLR28）不同测点卷积，MUSAN 噪声 0–20 dB。实测重叠率均值 0.23（p10/p50/p90 0.14/0.22/0.35），实测 < 0.12 的窗口不收（80,465 个，多为独白或大段整块）。文字与说话人沿用 MOSS 0.9B 伪标签（试跑以 MOSS Pro 为参照文字错误率约 3%），时间戳按重排后更新。试跑难度核对：zh-emilia2-6000 / MOSS 0.9B 不计复读 cpER 34.4 / 25.6（AliMeeting dev 为 20.8 / 15.6）。只用于训练

### emilia_nv

普通话副语言语音（Emilia-NV）

语言：zh · 任务：语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [emilia_nv@hf-cdd8b7a3](../../catalog/emilia_nv.yaml#L1) | 573.4 | 已登记 | 没有 |
| [emilia_nv@tts-unified-v0.1](../../catalog/tts_unified.yaml#L406) | 573.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/emilia_nv/` |

- `emilia_nv@hf-cdd8b7a3`：模型自动生成转写和 18 类行内标签，无说话人标注。18 个 WebDataset tar，成员扩展名为 .wav，编码混有 MP3 和 PCM。固定种子从一个分片抽听 15 条，笑声和叹气各 5 条吻合，标咳嗽的 5 条仅 1 条明确听到咳嗽。仅作补充来源，不计入人工核实正例
- `emilia_nv@tts-unified-v0.1`：18 个 WebDataset tar 的大小和 SHA-256 与 HF 一致。上游 NVSpeech 的 174,179 条均为 train，没有说话人标签。副语言感知 ASR 自动生成转写及 18 类行内标签，含笑、咳嗽、叹气，未计入人工核实正例。音频已归档，恢复后使用前需抽听

### emilia_zh

Emilia 中文野外语音（已清洗）

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [emilia_zh@clean-dual-qwen-moss-v1-20261009](../../catalog/zh_source_clean_20261009.yaml#L982) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia_zh/` |
| [emilia_zh@icefall-20260908](../../catalog/icefall_runtime.yaml#L982) | 23,956.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia_zh/` |
| [emilia_zh@legacy](../../catalog/legacy_multilingual.yaml#L2530) | 40,848.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia_zh/` |
| [emilia_zh@legacy-20260804](../../catalog/icefall_base.yaml#L676) | 23,956.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia_zh/` |
| [emilia_zh@punc-written-v1-20261109](../../catalog/punc_written_mls_emilia.yaml#L59) | 23,956.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia_zh/` |
| [emilia_zh@legacy-20260804](../../catalog/icefall_base.yaml#L676) | 23,956.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia_zh/` |

- `emilia_zh@clean-dual-qwen-moss-v1-20261009`：占位，不可训练。emilia_zh@icefall-20260908 的 9824236 条监督片段做 Qwen3-ASR-1.7B 与 MOSS 双引擎清洗，运行在 Qwen 4419122 条、MOSS 4487099 条处中断（2026-10-10），没有写出任何 custom.clean 判决，也没有 pass / reject 结果。这里只登记两个引擎已完成部分的原始输出（evidence/engine_results_partial_*.jsonl.gz，每行 id、raw、language、hypothesis，id 即源监督片段 id），其余约一半片段没有输出。使用前须续跑引擎并出判决，再另立新版本；任务和配方不得引用本版本。脚本 scripts/zh_source_clean/register_clean_dual.py
- `emilia_zh@legacy`：参考表注明 clean2604，Whisper + Qwen3ASR 转录、已有清洗；本次未复核实际样本
- `emilia_zh@punc-written-v1-20261109`：emilia_zh@legacy-20260804 训练集 cuts（原标注无标点）加书面化标点（amphiondata docs/written-punctuation.md，普通话规范 v1）， 学生 student-v1（与 punc-written-v1-20261029 同一模型），不带 Qwen3-ASR 听音提示（试点上 markF1 比带提示低约 2–3 点）。只往原标注里插标点； 模型改动原文的条目按字对齐把标点搬回原标注；每条以 。？！ 结尾。文件与源 cuts 条数、顺序相同，只换每个 cut 里 supervision 的 text；导出后完整回读，0 个问题。 icefall-20260908 快照里登记的 emilia_zh_cuts_all_cleaned_punc.jsonl.gz 在磁盘上不存在，与本版本无关
- 有含标点版本
- 含派生版本（与源数据可能重叠）

### emotion1200_zh

中文情感识别与描述评测（Emotion1200）

语言：zh · 任务：说话人情感分类、情感与说话风格描述、语音情感识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [emotion1200_zh_sec@eval-20260804](../../catalog/open_audio_eval.yaml#L1069) | 4.9 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/emotion1200_zh_sec/` |
| [emotion1200_zh_sepc@eval-20260804](../../catalog/open_audio_eval.yaml#L1134) | 4.9 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/emotion1200_zh_sepc/` |
| [emotion1200_zh_ser@eval-20260804](../../catalog/open_audio_eval.yaml#L1004) | 4.9 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/emotion1200_zh_ser/` |

- 当前仅登记评测入口

### fleurs_zh

多语朗读中文部分（FLEURS）

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [fleurs_zh@hf-70bb2e84b976](../../catalog/multilingual_asr_sources.yaml#L1) | 3.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_zh/` |
| [fleurs_zh@icefall-20260908](../../catalog/icefall_runtime.yaml#L1907) | 14.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_zh/` |
| [fleurs_zh@legacy](../../catalog/legacy_multilingual.yaml#L2460) | 14.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_zh/` |
| [fleurs_zh@legacy-20260804-final-v4-20261127](../../catalog/text_final_v4.yaml#L6175) | 14.1 | 已登记 | 没有 |

- `fleurs_zh@hf-70bb2e84b976`：Google FLEURS 的 cmn_hans_cn 子集（音频归档和 TSV 转写），只下载了 test，与 fleurs_pt 同一修订
- `fleurs_zh@legacy-20260804-final-v4-20261127`：fleurs_zh@legacy-20260804 的训练文本终版 v4：在 fleurs_zh@legacy-20260804-final-v3-20261124 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）80 条，value 70 处、date 14 处、percent 8 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本和热词列表一起改；其余字段、录音清单和音频照旧，引用起点版本的产物
- 有含标点版本
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`fleurs_zh@legacy-20260804-final-v3-20261124`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_zh/`）

### hi_mia

固定中文唤醒词的远场声纹验证（HI-MIA）

语言：zh · 任务：说话人身份识别、声纹验证

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [hi_mia@openslr-85-test-v2](../../catalog/hi_mia.yaml#L1) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/hi_mia/` |
| [hi_mia@speaker-records-v1-20260912](../../catalog/hi_mia.yaml#L101) | 533.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/hi_mia/` |

- `hi_mia@openslr-85-test-v2`：固定中文唤醒词的远场声纹验证；使用修复损坏音频的 test_v2，含官方同人/异人配对答案
- `hi_mia@speaker-records-v1-20260912`：已解包、实测音频头并生成通用说话人记录；保留官方划分和标注

### hw_grpo_candidates

GRPO 热词挖掘候选（未背过的中文热词提示，含近音易混词）

语言：zh · 任务：热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [hw_grpo_candidates@v1-20261101](../../catalog/hw_grpo_candidates.yaml#L1) | 62.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/hw_grpo_candidates/` |

- `hw_grpo_candidates@v1-20261101`：GRPO 热词挖掘候选：10.28 版本没背过的中文热词提示。语音取自 primewords、MagicData、TALCS 的 train 划分（有 clean 版本的只用通过且文本未改的），剔除 054 配方用过的录音与文本和所有评测集的文本与音频；正确词由 LLM 抽取、另一 LLM 复核，人名优先；易混词由 doubao-seed-2-1-pro 生成、deepseek-v4-pro 复核。gold 列表 = 正确词 + 易混词 + 无关词，no_gold 列表不含正确词，均打乱且首位不放正确词，长度 30–50（训练加载器不再追加池词）。只是候选：挖掘阶段用 10.28 采样后只留会出错的提示。脚本 scripts/grpo_candidates/hotwords.py

### kespeech

普通话与 8 种次方言（KeSpeech）；含清洗和热词版

语言：zh · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [kespeech@clean-dual-qwen-moss-v1-20261009](../../catalog/zh_source_clean_20261009.yaml#L165) | 1,393.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/kespeech/` |
| [kespeech@eval-20260804](../../catalog/open_audio_eval.yaml#L125) | 31.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/kespeech/` |
| [kespeech@eval-southwestern-20261012](../../catalog/zh_asr_eval.yaml#L165) | 4.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/kespeech/` |
| [kespeech@hotwords-v1-20261102](../../catalog/hotwords_v1_20261102.yaml#L56) | 956.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/kespeech/` |
| [kespeech@icefall-20260908](../../catalog/icefall_runtime.yaml#L1513) | 1,434.8 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/kespeech/` |
| [kespeech@legacy-20260804](../../catalog/icefall_base.yaml#L1162) | 1,434.8 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/kespeech/` |
| [kespeech@punc-gold-v1-20261029](../../catalog/punc_teacher_v1.yaml#L610) | 0.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/kespeech/` |
| [kespeech@punc-teacher-v1-20261029](../../catalog/punc_teacher_v1.yaml#L177) | 15.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/kespeech/` |
| [kespeech@punc-written-v1-20261029](../../catalog/zh_punc_written_v1.yaml#L275) | 1,396.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/kespeech/` |
| [kespeech@train-punc-v1-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L337) | — | 未登记 | 没有 |
| [kespeech_clean@clean-v1-20260805](../../catalog/local_lhotse_derived.yaml#L86) | 31.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/kespeech/` |
| [kespeech_hotwords@hotwords-v1-20260805](../../catalog/local_lhotse_derived.yaml#L129) | 31.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/kespeech_hotwords/` |
| [kespeech@legacy-20260804](../../catalog/icefall_base.yaml#L1162) | 1,428.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/kespeech/` |

- `kespeech@clean-dual-qwen-moss-v1-20261009`：kespeech@icefall-20260908 的 train 监督片段，经 Qwen3-ASR-1.7B 与 MOSS-Transcribe-Diarize 双引擎一致性清洗（与 2026-10-08 的 primewords、aishell3、aidatatang、magicdata、magicdata_ramc 同一流程）；逐条写入 custom.clean（pass、reason、action、engine_status、两引擎各自和互相的 CER、MOSS 说话人段），不删除记录，读取时按 require_clean_pass 过滤。音频沿用源版本，不复制。规则 consensus-v6 / wenetspeech-faithful-v5：884021 条中 pass 882365、reject 1656。少于 2 个字的 too_short 共 474 条按规则不经引擎直接 pass。restore_disfluency 改写了 697 条的 text（原文留在 custom.original_text）；无标点清单另把 698 条的标点和撇号去掉。引擎原始结果和复核清单在 evidence/。脚本 scripts/zh_source_clean/register_clean_dual.py
- `kespeech@hotwords-v1-20261102`：kespeech@train-punc-v1-20261102 中被 TS 场景池（open-audio-llm 训练配方 train-data-v7set30）用作目标或干扰语音的句子，带热词标注：custom.hotwords 是这句里说到的热词，按本行文本的写法（中文按子串匹配；本行文本里找不到的词去掉）；custom.hotword_labeling 记标注来源、标注时看到的文本和模型原始抽取。632755 句里 165824 句有热词。只含标过的句子，文本与父版本相同；录音沿用父版本，不复制音频。脚本 scripts/ts_hotwords/register_hotwords.py，标注工具 scripts/ts_hotwords/label_hotwords.py
- `kespeech@punc-gold-v1-20261029`：kespeech@icefall-20260908 的 train 监督片段里的 普通话标点试点的 20 句手写参照标点（规范 v1，逗号从紧）：custom.punctuation_gold.text 是参照，custom.punctuation_hint 记试点用的 Qwen3-ASR 与 FireRedPunc 带标点转写。只含这些句子，text 与父版本相同，不是标点后的文本；录音沿用父版本，不复制音频。中间产物，供复现和比较学生，不直接用于训练。脚本 scripts/punctuation/register_punc_intermediates.py
- `kespeech@punc-teacher-v1-20261029`：kespeech@icefall-20260908 的 train 监督片段里的 Qwen3.8-27B 老师给 10000 句加的书面化标点（9930 句去掉标点后与输入一致，ok=true）：custom.punctuation_teacher 记输出 text、ok 和模型看到的无标点输入 input；custom.punctuation_hint.qwen 是提示用的 Qwen3-ASR 转写；其中 207 句是留出的评测句，另带学生 v1 的输出 custom.punctuation_student。这批句子用来微调 Qwen3-4B 学生，抽样见 amphiondata scripts/punctuation/build_teacher_set.py。只含这些句子，text 与父版本相同，不是标点后的文本；录音沿用父版本，不复制音频。中间产物，供复现和比较学生，不直接用于训练。脚本 scripts/punctuation/register_punc_intermediates.py
- `kespeech@punc-written-v1-20261029`：kespeech@icefall-20260908 训练集原标注加书面化标点（GB/T 15834，逗号从紧）：微调后的 Qwen3-4B（Qwen3.8-27B 的 9.6 万条输出蒸馏）以 Qwen3-ASR-1.7B 听音频得到的带标点转写作语气提示，只往原标注里插标点。模型改动了原文的条目，把模型输出的标点按字对齐搬回原标注；每条以 。？！ 结尾；原标注的字、空格（首尾除外）和大小写不变。没有汉字的条目（英文句子、拼读字母）和标注为空的条目原样保留。文件与源 supervisions 条数、顺序相同，只换 text。试点 200 条人工参照上：WenetSpeech markF1 92.4、其他来源 88.9（老师 93.2 / 88.2，原 FireRedPunc 79.8）
- `kespeech@train-punc-v1-20261102-final-v4-20261127`：kespeech@train-punc-v1-20261102 的训练文本终版 v4：在 kespeech@train-punc-v1-20261102-final-v1-20261120 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）102,859 条，value 68,383 处、digits 35,313 处、date 22,754 处、time 1,340 处、percent 311 处、decimal 11 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`kespeech@train-punc-v1-20261102-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/kespeech/`）

### legco_speech

香港立法会会议粤语

语言：yue · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [legco_speech@icefall-20260908](../../catalog/icefall_runtime.yaml#L2278) | 20,227.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/legco_speech/` |
| [legco_speech@legacy-20260804](../../catalog/icefall_base.yaml#L1879) | 20,227.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/legco_speech/` |
| [legco_speech@qwen3-asr-full-v1-20261103](../../catalog/legco_speech_qwen.yaml#L72) | 20,226.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/legco_speech/` |
| [legco_speech@qwen3-asr-v1-20261103](../../catalog/legco_speech_qwen.yaml#L1) | 20,153.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/legco_speech/` |

- `legco_speech@qwen3-asr-full-v1-20261103`：legco_speech@icefall-20260908 里 LegCo-Speech（香港立法会）粤语训练集的全部可转写条目（9,445,418 条 / 20226.4 h），原标注（繁体口语粤语，像机器转写）一字不改；每条加 custom.qwen_asr：共享的 Qwen3-ASR-1.7B 对整段文件的转写（hypothesis）、语种（language）、与原标注的字错误率（SpeechIO TextNorm，ref_tokens / hyp_tokens / errors / cer 百分数），以及保留规则 v2 的调整后错误数 errors_v2 和判定 keep_reason。整体 CER 8.90 %，Qwen 在 WSYue-ASR-eval short 上自身 CER 为 6.2。源 9,445,794 条里 376 条（0.8 h）是解不开的坏 Ogg 文件，没有转写，不在本版本内。清单里每条 supervision 的 start 都是 0，但段文件比 duration 长 0–1 s、语音偏后：Qwen 转写整段文件，按 supervision 截音频训练会有错位。同声传译段的原标注是中文译文、音频是英文，这类段多被规则丢弃。录音沿用父版本，不复制音频。脚本 scripts/legco_qwen/
- `legco_speech@qwen3-asr-v1-20261103`：LegCo-Speech 粤语训练集（legco_speech@icefall-20260908）用 Qwen3-ASR-1.7B 逐条核对后保留的部分：9,379,728 条 / 20153.0 h（占可转写时长的 99.6 %）。规则 v2（被拒样本抽查后定）：两边统一 噉/咁、呢/咧，Qwen 开头结尾多出的邻段字不计，不到 2 s 的段不判、保留，其余调整后 CER < 30 % 保留；原标注规范化后为空的纯语气词段不保留。原标注不改，不拿 Qwen 的文字替换。每行的 custom.qwen_asr 与 legco_speech@qwen3-asr-full-v1-20261103 中相同；被去掉的条目和全部转写见该版本。清单里每条 supervision 的 start 都是 0，但段文件比 duration 长 0–1 s、语音偏后：Qwen 转写整段文件，按 supervision 截音频训练会有错位。同声传译段的原标注是中文译文、音频是英文，这类段多被规则丢弃。录音沿用父版本，不复制音频。脚本 scripts/legco_qwen/
- 含派生版本（与源数据可能重叠）

### m3ed_ser

中文电视剧对话情感识别评测（M3ED）

语言：zh · 任务：语音情感识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [m3ed_ser@eval-20260804](../../catalog/open_audio_eval.yaml#L831) | 1.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/m3ed_ser/` |

- 当前仅登记评测入口

### magicdata

中文手机朗读（MAGICDATA）；含清洗和热词版

语言：zh · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magicdata@alignment-v1-20261008](../../catalog/zh_source_alignment.yaml#L132) | 711.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata/` |
| [magicdata@clean-dual-qwen-moss-v1-20261008](../../catalog/zh_source_clean.yaml#L499) | 711.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata/` |
| [magicdata@eval-20260804](../../catalog/open_audio_eval.yaml#L94) | 28.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata/` |
| [magicdata@hotwords-v1-20261102](../../catalog/hotwords_v1_20261102.yaml#L128) | 466.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata/` |
| [magicdata@icefall-20260908](../../catalog/icefall_runtime.yaml#L1361) | 754.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata/` |
| [magicdata@legacy-20260804](../../catalog/icefall_base.yaml#L1019) | 754.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata/` |
| [magicdata@legacy-20260804-final-v4-20261127](../../catalog/text_final_v4.yaml#L5962) | 754.7 | 已登记 | 没有 |
| [magicdata@punc-written-v1-20261102](../../catalog/zh_punc_written_v1_gaps.yaml#L2) | 711.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata/` |
| [magicdata_hotwords@hotwords-v1-20260805](../../catalog/local_lhotse_derived.yaml#L176) | 711.9 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_hotwords/` |
| [magicdata@legacy-20260804](../../catalog/icefall_base.yaml#L1019) | 747.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata/` |
| [magicdata@legacy-20260804-final-v4-20261127](../../catalog/text_final_v4.yaml#L5962) | 747.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 没有 |

- `magicdata@alignment-v1-20261008`：magicdata@icefall-20260908 train 全部 573478 句的词级强制对齐（2026-10-08，Qwen3-ForcedAligner-0.6B，amphiondata main 6daabaf）。custom.alignment 含 status（aligned 402005 句 / needs_review 171473 句，后者有零时长或越界的词）、items（每个字或词的文本和起止秒，从该句开头算起）、issues、time_reference、unit、audio_duration。文本是对齐时所用的原标注文本；录音沿用 magicdata@clean-dual-qwen-moss-v1-20261008 的 train 录音，不复制音频。脚本 scripts/label_registration/register_alignments.py
- `magicdata@clean-dual-qwen-moss-v1-20261008`：magicdata@icefall-20260908 的 train 监督片段，经 Qwen3-ASR-1.7B 与 MOSS-Transcribe-Diarize 双引擎一致性清洗；逐条写入 custom.clean（pass、reason、action、engine_status），不删除记录，读取时按 require_clean_pass 过滤。音频沿用源版本，不复制。规则 consensus-v6 / wenetspeech-faithful-v5：pass 572637、reject 841。少于 2 个字的 too_short 共 241 条按规则不经引擎直接 pass。用于合成时建议在 pass 之外再要求：两引擎均有效、MOSS 只输出 1 个说话人、action 不是 review_consensus；too_short 另要求两引擎规范化后与原文完全一致。按此筛选保留 525329 条、644.54 小时（too_short 通过 136/241）
- `magicdata@hotwords-v1-20261102`：magicdata@punc-written-v1-20261102 中被 TS 场景池（open-audio-llm 训练配方 train-data-v7set30）用作目标或干扰语音的句子，带热词标注：custom.hotwords 是这句里说到的热词，按本行文本的写法（中文按子串匹配；本行文本里找不到的词去掉）；custom.hotword_labeling 记标注来源、标注时看到的文本和模型原始抽取。391237 句里 83817 句有热词，其中 238826 句复用 hw_sft@hw-20261014 的已有标注。只含标过的句子，文本与父版本相同；录音沿用 magicdata@legacy-20260804，不复制音频。脚本 scripts/ts_hotwords/register_hotwords.py，标注工具 scripts/ts_hotwords/label_hotwords.py
- `magicdata@legacy-20260804-final-v4-20261127`：magicdata@legacy-20260804 的训练文本终版 v4：在 magicdata@legacy-20260804-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）21,504 条，value 14,131 处、time 8,268 处、digits 847 处、date 617 处、decimal 38 处、percent 26 处、latin 4 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `magicdata@punc-written-v1-20261102`：magicdata@legacy-20260804 训练集原标注加书面化标点，方法与 punc-written-v1-20261029 相同（amphiondata docs/written-punctuation.md：GB/T 15834、逗号从紧；Qwen3-4B 学生 punc-student-v1 以 Qwen3-ASR-1.7B 听音频得到的带标点转写作语气提示，只往原标注里插标点）。模型改动原文的条目按字对齐把标点搬回原标注；每条以 。？！ 结尾；没有汉字的条目和空标注原样保留。文件与源 supervisions 条数、顺序相同，只换 text。语音助手类指令多，书名号较密（每百字约 1.25 对）
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`magicdata@legacy-20260804-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata/`）

### magicdata_dialect_tts_lite_cantonese

广州粤语 TTS 录音小样本（MagicData）

语言：yue · 任务：语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magicdata_dialect_tts_lite_cantonese@hf-3921e83fae9f](../../catalog/magicdata_dialect_tts_lite.yaml#L58) | 0.2 | 已登记 | 没有 |

- `magicdata_dialect_tts_lite_cantonese@hf-3921e83fae9f`：Magic Data 2026-06 在 HF 发布的广州粤语语音合成录音样本（目录名 Guangzhou Cantonese Speech Corpus for TTS）：本地人用广州粤语读日常口语化句子 54 句、 0.22 小时，48 kHz 单声道 WAV，ProsodyLabeling/txt.txt 给出每句的方言汉字转写。量很小，主要用来看方言口语风格。属照稿朗读。HF 卡片写 apache-2.0， MagicHub 同名页面写 CC BY-NC-ND 4.0，以更严的为准

### magicdata_dialect_tts_lite_henan

河南话 TTS 录音小样本（MagicData）

语言：zh · 任务：语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magicdata_dialect_tts_lite_henan@hf-843b6239fcd9](../../catalog/magicdata_dialect_tts_lite.yaml#L1) | 0.2 | 已登记 | 没有 |

- `magicdata_dialect_tts_lite_henan@hf-843b6239fcd9`：Magic Data 2026-06 在 HF 发布的河南话语音合成录音样本（目录名 Henan Dialect Speech Corpus for TTS）：本地人用河南话读日常口语化句子 74 句、 0.24 小时，48 kHz 单声道 WAV，ProsodyLabeling/txt.txt 给出每句的方言汉字转写。量很小，主要用来看方言口语风格。属照稿朗读。HF 卡片写 apache-2.0， MagicHub 同名页面写 CC BY-NC-ND 4.0，以更严的为准

### magicdata_dialect_tts_lite_northeastern

东北话 TTS 录音小样本（MagicData）

语言：zh · 任务：语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magicdata_dialect_tts_lite_northeastern@hf-f103c01a3cc6](../../catalog/magicdata_dialect_tts_lite.yaml#L115) | 0.2 | 已登记 | 没有 |

- `magicdata_dialect_tts_lite_northeastern@hf-f103c01a3cc6`：Magic Data 2026-06 在 HF 发布的东北话语音合成录音样本（目录名 Dongbei Dialect Speech Corpus for TTS）：本地人用东北话读日常口语化句子 75 句、 0.21 小时，48 kHz 单声道 WAV，ProsodyLabeling/txt.txt 给出每句的方言汉字转写。量很小，主要用来看方言口语风格。属照稿朗读。HF 卡片写 apache-2.0， MagicHub 同名页面写 CC BY-NC-ND 4.0，以更严的为准

### magicdata_dialect_tts_lite_sichuanese

四川话 TTS 录音小样本（MagicData）

语言：zh · 任务：语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magicdata_dialect_tts_lite_sichuanese@hf-1e22581096ca](../../catalog/magicdata_dialect_tts_lite.yaml#L229) | 0.2 | 已登记 | 没有 |

- `magicdata_dialect_tts_lite_sichuanese@hf-1e22581096ca`：Magic Data 2026-06 在 HF 发布的四川话语音合成录音样本（目录名 Sichuan Dialect Speech Corpus for TTS）：本地人用四川话读日常口语化句子 77 句、 0.19 小时，48 kHz 单声道 WAV，ProsodyLabeling/txt.txt 给出每句的方言汉字转写。量很小，主要用来看方言口语风格。属照稿朗读。HF 卡片写 apache-2.0， MagicHub 同名页面写 CC BY-NC-ND 4.0，以更严的为准

### magicdata_dialect_tts_lite_wu

吴语 TTS 录音小样本（MagicData）

语言：zh · 任务：语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magicdata_dialect_tts_lite_wu@hf-5e55f1a7feec](../../catalog/magicdata_dialect_tts_lite.yaml#L172) | 0.2 | 已登记 | 没有 |

- `magicdata_dialect_tts_lite_wu@hf-5e55f1a7feec`：Magic Data 2026-06 在 HF 发布的吴语（江苏）语音合成录音样本（目录名 Jiangsu Dialect Speech Corpus for TTS）：本地人用吴语（江苏） 读日常口语化句子 102 句、0.23 小时，48 kHz 单声道 WAV，ProsodyLabeling/txt.txt 给出每句的方言汉字转写。量很小，主要用来看方言口语风格。属照稿朗读。 HF 卡片写 apache-2.0，MagicHub 同名页面写 CC BY-NC-ND 4.0，以更严的为准

### magicdata_multistream_zh

中文双人自然对话分轨录音（MagicData 样本）

语言：zh · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magicdata_multistream_zh@hf-156a68949f65](../../catalog/magicdata_multistream.yaml#L1) | 5.2 | 已登记 | 没有 |

- `magicdata_multistream_zh@hf-156a68949f65`：MagicData 商用多声道自然对话数据的开源样本：27 段两人手机自由对话（教育、时事、文旅、就业等 9 个话题），每人一条独立音轨 （16 kHz 单声道 WAV），各自带起止时间的逐句人工转写，标出 [+] 重叠、[LAUGHTER]、[SONANT]、[ENS] 噪声和 [PII] 等，打断和抢话 在分轨里完整保留，适合全双工对话和带说话人识别的评测。规模小、说话人单一：只有 6 位 21–25 岁的辽宁籍男性，SPKINFO.txt 记录 各自的手机型号。HF 卡片 YAML 写 apache-2.0，但正文限定仅供学术研究、不得商用，以更严的条款为准；同一份数据在 MagicHub 组织下 另有一个副本

### magicdata_ramc

中文手机通话自然对话（MagicData-RAMC）

语言：zh · 任务：语音识别、diarization、带说话人标注的语音识别、说话人分段与归属、目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magicdata_ramc@alignment-v1-20261008](../../catalog/zh_source_alignment.yaml#L197) | 125.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/` |
| [magicdata_ramc@allspk-asr-v1-20261103-final-v4-20261127](../../catalog/text_final_v4.yaml#L4105) | — | 未登记 | 没有 |
| [magicdata_ramc@allspk-ts-v1-20261104-final-v4-20261127](../../catalog/text_final_v4.yaml#L4349) | — | 未登记 | 没有 |
| [magicdata_ramc@asr-20261014](../../catalog/amphionasr_v4.yaml#L3159) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/` |
| [magicdata_ramc@asr-20261014-ctxclean-20261110](../../catalog/context_correction_clean_zh.yaml#L747) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/` |
| [magicdata_ramc@clean-dual-pass-20261027](../../catalog/magicdata_ramc_clean_pass.yaml#L1) | 125.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/` |
| [magicdata_ramc@clean-dual-qwen-moss-v1-20261008](../../catalog/zh_source_clean.yaml#L663) | 125.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/` |
| [magicdata_ramc@diarization-benchmark-v1-20261021](../../catalog/diarization_benchmark.yaml#L275) | 20.6 | 已登记 | 没有 |
| [magicdata_ramc@gap-labels-v1-20261009](../../catalog/diarization_raw_ramc-gap.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/` |
| [magicdata_ramc@icefall-20260908](../../catalog/icefall_runtime.yaml#L1443) | 150.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/` |
| [magicdata_ramc@legacy-20260804](../../catalog/icefall_base.yaml#L1091) | 150.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/` |
| [magicdata_ramc@listening-review-v1-20261027](../../catalog/listening_review.yaml#L134) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/` |
| [magicdata_ramc@punc-gold-v1-20261029](../../catalog/punc_teacher_v1.yaml#L785) | 0.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/` |
| [magicdata_ramc@punc-teacher-v1-20261029](../../catalog/punc_teacher_v1.yaml#L497) | 2.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/` |
| [magicdata_ramc@punc-written-v1-20261029](../../catalog/zh_punc_written_v1.yaml#L213) | 125.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/` |
| [magicdata_ramc@speaker-identity-v1-20261028](../../catalog/ramc_speaker_identity.yaml#L2) | 125.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/` |
| [magicdata_ramc@teacher-calibration-v1-20261009](../../catalog/diarization_raw_teacher-calibration.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/` |
| [magicdata_ramc@train-punc-v1-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L3999) | 125.5 | 已登记 | 没有 |
| [magicdata_ramc@turn-taking-20261014](../../catalog/amphionasr_v4.yaml#L2886) | 403.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/` |
| [magicdata_ramc@turn-taking-20261014-ctxclean-20261110](../../catalog/context_correction_clean_zh.yaml#L950) | 403.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/` |
| [magicdata_ramc@turn-taking-20261014-utts](../../catalog/ts_window_utts.yaml#L341) | 41.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/` |
| [magicdata_ramc@turn-taking-20261014-utts-punc-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L3330) | 337.1 | 已登记 | 没有 |

- `magicdata_ramc@alignment-v1-20261008`：magicdata_ramc@icefall-20260908 train 全部 168464 句的词级强制对齐（2026-10-08，Qwen3-ForcedAligner-0.6B，amphiondata main 6daabaf）。custom.alignment 含 status（aligned 109797 句 / needs_review 58667 句，后者有零时长或越界的词）、items（每个字或词的文本和起止秒，从该句开头算起）、issues、time_reference、unit、audio_duration。文本是对齐时所用的原标注文本；录音沿用 magicdata_ramc@clean-dual-qwen-moss-v1-20261008 的 train 录音，不复制音频。脚本 scripts/label_registration/register_alignments.py
- `magicdata_ramc@allspk-asr-v1-20261103-final-v4-20261127`：magicdata_ramc@allspk-asr-v1-20261103 的训练文本终版 v4：在 magicdata_ramc@allspk-asr-v1-20261103-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）1,887 条，value 2,432 处、digits 739 处、date 647 处、latin 409 处、time 217 处、percent 73 处、decimal 45 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `magicdata_ramc@allspk-ts-v1-20261104-final-v4-20261127`：magicdata_ramc@allspk-ts-v1-20261104 的训练文本终版 v4：在 magicdata_ramc@allspk-ts-v1-20261104-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）1,204 条，value 1,311 处、digits 420 处、date 393 处、latin 252 处、time 147 处、percent 41 处、decimal 23 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `magicdata_ramc@asr-20261014`：会议普通转写。每条 supervision 一条，时长 0.5～30 秒，文本非空。多通道只取第 0 路
- `magicdata_ramc@asr-20261014-ctxclean-20261110`：在 magicdata_ramc@asr-20261014 上做的上下文纠偏清洗：说话人讲字怎么写（组词、拆字、偏旁、否定对比）而标注写成同音别字的，按说明改正；拿不准的整条去掉。判定依据见 context_correction_clean_zh@v1-20261110
- `magicdata_ramc@clean-dual-pass-20261027`：magicdata_ramc@clean-dual-qwen-moss-v1-20261008 训练集（MagicData-RAMC 电话对话）里清洗标记 custom.clean.pass=true 的分段，共 166711 条 / 125.0 小时（源 168464 条，去掉未通过的 1753 条）；每行原样保留，包括 custom.clean，只用无标点文本。录音清单沿用源版本（与 icefall-20260908 共用），不复制音频；保留所有说话人，留出测试 / 验证集说话人由读取方决定。用途：带 Lance 记录索引的 clean-only 版本，供 RAMC 目标说话人场景池（build_ts_scene_pool.py --ramc）按说话人取句；recipe_parameters.clean_pass_only 声明每行都已通过。脚本 scripts/ramc_clean_pass.py
- `magicdata_ramc@clean-dual-qwen-moss-v1-20261008`：magicdata_ramc@icefall-20260908 的 train 监督片段，经 Qwen3-ASR-1.7B 与 MOSS-Transcribe-Diarize 双引擎一致性清洗；逐条写入 custom.clean（pass、reason、action、engine_status），不删除记录，读取时按 require_clean_pass 过滤。音频沿用源版本，不复制。规则 consensus-v6 / wenetspeech-faithful-v5：pass 166711、reject 1753。少于 2 个字的 too_short 共 16573 条按规则不经引擎直接 pass。用于合成时建议在 pass 之外再要求：两引擎均有效、MOSS 只输出 1 个说话人、action 不是 review_consensus；too_short 另要求两引擎规范化后与原文完全一致。按此筛选保留 122956 条、88.85 小时（too_short 通过 10332/16573）
- `magicdata_ramc@diarization-benchmark-v1-20261021`：Frozen local evaluation slice; audio and RTTM bytes copied unchanged. Not a claim of official release equivalence or training disjointness.
- `magicdata_ramc@gap-labels-v1-20261009`：MagicData-RAMC train（289 段对话 / 149.65 h）原标注漏标语音的补全标注，原标注不改。2026-10-09 用本机 MOSS-Transcribe-Diarize 0.9B 整段打说话人（540 s 切块、120 s 重叠），Qwen3-ASR-1.7B 只转写可能新增语音的片段，再对照原标注合并（文字错误率 ≤ 10%）。train_supervisions_gap_fills_0：5304 条可用补全（1.2232 h，Lhotse supervision，说话人为原标注 ID，custom.diarize 记类别 fill / gap / overlap_other 和一致性检查），只含补全，不含原标注；11806 个不可用区间（4.0447 h，切窗口时应掩蔽）和未采纳的重叠记录在 gap_merge_cer10_records 的 metadata.gap_merge。moss_records / qwen3_asr_records 是两位教师的整段原始标签（每行一段对话，metadata.local_moss / metadata.qwen3_asr）。更宽松门槛的 merge/ 结果（5,484 条）可由 gap_merge_cer10_records 里保留的逐片段 cer 重算，没有单独登记。录音沿用 magicdata_ramc@legacy-20260804 train_rec_0，不复制音频。脚本 scripts/diarization_raw_labels/register_raw_labels.py
- `magicdata_ramc@listening-review-v1-20261027`：magicdata_ramc@speaker-identity-v1-20261028 中被人工听审过的 63 条数据行（父版本数据行原样照抄，录音和音频索引沿用父版本），每行的 metadata.listening_review（Lhotse custom.listening_review）是关于这条记录的听审答案列表：问题、选项、回答、备注、回答日期、听审名称、片段起止和选项含义（resolved_to）。共 34 条答案（ramc-voice-identities-20261028 34 条），34 条已挂到数据行。证据文件 listening_review.jsonl.gz 含该版本全部答案。只含被听过的记录，不是完整数据版本，不用于训练。脚本 scripts/label_registration/register_listening_review.py
- `magicdata_ramc@punc-gold-v1-20261029`：magicdata_ramc@icefall-20260908 的 train 监督片段里的 普通话标点试点的 15 句手写参照标点（规范 v1，逗号从紧）：custom.punctuation_gold.text 是参照，custom.punctuation_hint 记试点用的 Qwen3-ASR 与 FireRedPunc 带标点转写。只含这些句子，text 与父版本相同，不是标点后的文本；录音沿用父版本，不复制音频。中间产物，供复现和比较学生，不直接用于训练。脚本 scripts/punctuation/register_punc_intermediates.py
- `magicdata_ramc@punc-teacher-v1-20261029`：magicdata_ramc@icefall-20260908 的 train 监督片段里的 Qwen3.8-27B 老师给 3000 句加的书面化标点（2851 句去掉标点后与输入一致，ok=true）：custom.punctuation_teacher 记输出 text、ok 和模型看到的无标点输入 input；custom.punctuation_hint.qwen 是提示用的 Qwen3-ASR 转写；其中 60 句是留出的评测句，另带学生 v1 的输出 custom.punctuation_student。这批句子用来微调 Qwen3-4B 学生，抽样见 amphiondata scripts/punctuation/build_teacher_set.py。只含这些句子，text 与父版本相同，不是标点后的文本；录音沿用父版本，不复制音频。中间产物，供复现和比较学生，不直接用于训练。脚本 scripts/punctuation/register_punc_intermediates.py
- `magicdata_ramc@punc-written-v1-20261029`：magicdata_ramc@icefall-20260908 训练集原标注加书面化标点（GB/T 15834，逗号从紧）：微调后的 Qwen3-4B（Qwen3.8-27B 的 9.6 万条输出蒸馏）以 Qwen3-ASR-1.7B 听音频得到的带标点转写作语气提示，只往原标注里插标点。模型改动了原文的条目，把模型输出的标点按字对齐搬回原标注；每条以 。？！ 结尾；原标注的字、空格（首尾除外）和大小写不变。没有汉字的条目（英文句子、拼读字母）和标注为空的条目原样保留。文件与源 supervisions 条数、顺序相同，只换 text。试点 200 条人工参照上：WenetSpeech markF1 92.4、其他来源 88.9（老师 93.2 / 88.2，原 FireRedPunc 79.8）。原标注约一半条目带部分标点，按新规范重加
- `magicdata_ramc@speaker-identity-v1-20261028`：magicdata_ramc@clean-dual-pass-20261027 全部 166711 条训练分段，文本等字段与父版本相同，新增 custom.speaker_identity：MagicData-RAMC 每段对话给说话人发新编号，同一个人会挂在几个编号下，部分 train 编号的声纹也与 dev/test 说话人相同。same_voice 列出与本编号声纹相似度 ≥ 0.60 的其他编号（298 对，涉及 383 个编号），heldout_match 记与本编号声纹相同的 dev/test 单元（113 个 train 编号），没有则为 null。identities.json / report.json 是生成器输出，suspects.json（同编号与不同编号的相似度分布、跨录音疑似同人对）和heldout_match.json（各阈值下与 dev/test 匹配的 train 编号）是阈值依据。声纹单元嵌入（.npz）是特征不是标注，不登记。录音沿用父版本，不复制音频。脚本 scripts/label_registration/register_ramc_identity.py，生成器 scripts/ts_robust/ramc_voice_identities.py
- `magicdata_ramc@teacher-calibration-v1-20261009`：说话人日志老师校准（2026-10-09）：在有人工标注的 RAMC train 6 条 / 3.17 h 上比较本机 MOSS 0.9B、MOSS Pro、百炼 qwen-audio-3.1-asr-flash 三个老师，并用 Qwen3-ASR 对本机 MOSS 的每个片段做文本校验；付费调用经用户批准，仅用于这次校准。每个 *_records 文件一个老师，每行一条录音，target 是按时间排序的 [说话人][起-止] 文本，教师返回的分块、说话人链接、身份断点留在 metadata.<老师>；teacher_agreement_records 每行一个人工标注片段，metadata.teacher_agreement 记各老师的说话人、边界和字错误率（analysis/segments.jsonl，用于确定多老师一致性过滤门槛）。录音沿用 magicdata_ramc@legacy-20260804 train_rec_0（只用其中被抽中的录音），不复制音频。脚本 scripts/diarization_raw_labels/register_raw_labels.py
- `magicdata_ramc@train-punc-v1-20261102-final-v4-20261127`：magicdata_ramc@train-punc-v1-20261102 的训练文本终版 v4：在 magicdata_ramc@train-punc-v1-20261102-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）3,985 条，value 2,932 处、digits 898 处、date 724 处、latin 521 处、time 254 处、percent 92 处、decimal 51 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `magicdata_ramc@turn-taking-20261014`：会议 turn-taking。整句拼成 2/3 人混合窗，时长 0.5～30 秒。注册音是窗外另一句，1～30 秒。有近场时远场:近场 = 3:1
- `magicdata_ramc@turn-taking-20261014-ctxclean-20261110`：在 magicdata_ramc@turn-taking-20261014 上做的上下文纠偏清洗：说话人讲字怎么写（组词、拆字、偏旁、否定对比）而标注写成同音别字的，按说明改正；拿不准的整条去掉。判定依据见 context_correction_clean_zh@v1-20261110
- `magicdata_ramc@turn-taking-20261014-utts`：magicdata_ramc@turn-taking-20261014 的 train 划分（不含 eval/test），时间线取自 magicdata_ramc@icefall-20260908 的 train 人工标注。加 metadata.window_utts（窗口内每句的说话人与相对混合起点的起止，取自来源标注并截到窗口，截断的标 clipped）与同一命名空间的 metadata.target_speaker，供 open-audio-llm 帧级说话人活动标签（objective.ts_activity_weight）；其余字段不变，音频引用改指本版本，音频索引与原版逐行相同。正样本的目标语句与转写逐字一致（忽略空白和标点；窗口边缘截断的句子允许只转写一部分）才写时间线，负样本只有注册人确实不在窗口里说话才写；其余记录不写时间线（不出帧级标签）。负样本中注册人按标注其实在窗口内说话的记录 ID 列在 excluded-records-<split>.txt，训练配方用 exclude_records 排除。生成脚本 audio-data-contract scripts/ts_robust/add_window_utts.py，逐划分统计见 report.json
- `magicdata_ramc@turn-taking-20261014-utts-punc-20261102-final-v4-20261127`：magicdata_ramc@turn-taking-20261014-utts-punc-20261102 的训练文本终版 v4：在 magicdata_ramc@turn-taking-20261014-utts-punc-20261102-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）2,377 条，value 2,345 处、digits 695 处、date 586 处、latin 351 处、time 205 处、percent 75 处、decimal 35 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`magicdata_ramc@allspk-asr-v1-20261103-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/`）、`magicdata_ramc@allspk-ts-v1-20261104-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/`）、`magicdata_ramc@train-punc-v1-20261102-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/`）、`magicdata_ramc@turn-taking-20261014-utts-punc-20261102-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc/`）

### magicdata_ramc_farsim_meeting_sot

RAMC 对话加混响噪声模拟远场的窗口

语言：zh · 任务：带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magicdata_ramc_farsim_meeting_sot@ramc-v2-farsim-v1-20261010](../../catalog/zh_farfield.yaml#L252) | 566.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc_farsim_meeting_sot/` |

### magicdata_ramc_meeting_sot

MagicData-RAMC 对话切窗的按人转写数据

语言：zh · 任务：带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magicdata_ramc_meeting_sot@real-meetings-v2-20261010](../../catalog/zh_meeting_v2.yaml#L197) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc_meeting_sot/` |
| [magicdata_ramc_meeting_sot@similar-voice-v1-20261014](../../catalog/similar_voice.yaml#L269) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/magicdata_ramc_meeting_sot/` |

- `magicdata_ramc_meeting_sot@similar-voice-v1-20261014`：magicdata_ramc_meeting_sot@real-meetings-v2-20261010 的“音色相近”子集：每个训练窗口里最相近两位说话人的声纹余弦相似度，各划分（窗口长度）取前 1/3。声纹模型 ERes2NetV2（iic/speech_eres2netv2_sv_zh-cn_16k-common），每人取不与他人重叠的语音（片段 ≥0.3 秒，合计 ≥1.5 秒，最多 10 秒）；30/300/600 秒窗口用对应 120 秒窗口里同一说话人的声纹均值。少于两个有声纹说话人的窗口不入选。标注不改，记录逐行照抄源版本，音频仍指向源版本。源版本训练排除名单里的记录（选模留出集、目标为空窗口）已剔除。用途：下一轮训练额外加采相近音色的窗口

### magichub_cantonese_conversation

广州粤语双人对话（MagicHub）

语言：yue · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_cantonese_conversation@magichub-20210319](../../catalog/magichub_conversation.yaml#L586) | 4.4 | 已登记 | 没有 |

- `magichub_cantonese_conversation@magichub-20210319`：MagicHub 开源的 ASR-CCantCSC 广州粤语对话语料：10 对说话人（男 14 女 6）围绕话题对话 10 段，两人在同一个单声道文件里，室内手机录制（16 kHz 单声道 WAV） 。逐句人工转写带起止时间、说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等，SPKINFO.txt 记录说话人信息。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_cantonese_read

广州粤语日常句子朗读（MagicHub）

语言：yue · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_cantonese_read@magichub-20210319](../../catalog/magichub_read.yaml#L388) | 4.1 | 已登记 | 没有 |

- `magichub_cantonese_read@magichub-20210319`：MagicHub 开源的 ASR-SCCantDuSC 广州粤语日常句子朗读语料：10 人（男女各 5）用手机读日常句子，共 4,060 句，室内录制。每句一个 WAV，UTTRANSINFO/UTTERANCEINFO.txt 给出人工转写， SPKINFO.txt 记录说话人性别、年龄、籍贯和设备。属照稿朗读。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编），README 另写明未经许可不得再分发

### magichub_cantonese_read_in_vehicle

广州粤语车内指令朗读（MagicHub）

语言：yue · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_cantonese_read_in_vehicle@magichub-20210910](../../catalog/magichub_read.yaml#L442) | 5.8 | 已登记 | 没有 |

- `magichub_cantonese_read_in_vehicle@magichub-20210910`：MagicHub 开源的 ASR-SCCantCabSC 广州粤语车内指令朗读语料：10 人（女 7 男 3）在车内读数字、指令和查询句，双声道 16 kHz，共 6,219 句，室内录制。 每句一个 WAV，UTTRANSINFO/UTTERANCEINFO.txt 给出人工转写，SPKINFO.txt 记录说话人性别、年龄、籍贯和设备。属照稿朗读。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_changsha_dialect_conversation

长沙话双人对话分轨（MagicHub）

语言：zh · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_changsha_dialect_conversation@magichub-20210813](../../catalog/magichub_conversation.yaml#L702) | 2.1 | 已登记 | 没有 |

- `magichub_changsha_dialect_conversation@magichub-20210813`：MagicHub 开源的 ASR-CChshDiaCSC 长沙话对话语料：同一对说话人（男女各 1）围绕话题对话 6 段，室内手机录制，每人一条独立音轨（16 kHz 单声道 WAV）。逐句人工转写带起止时间、 说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等，SPKINFO.txt 记录说话人信息。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_chuan_yu_dialect

川渝 12 城方言朗读（MagicHub）

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_chuan_yu_dialect@magichub-20260626](../../catalog/magichub_read.yaml#L1) | 38.5 | 已登记 | 没有 |

- `magichub_chuan_yu_dialect@magichub-20260626`：Magic Data 2026-06 在 MagicHub 开源的 Chuan-Yu 12-City Sub-dialect Speech Dataset（包名 Sichuan Dialect Scripted Speech Corpus.zip， 本地改为下划线文件名）：成都、重庆、乐山、宜宾、泸州、自贡、内江、雅安、西昌、南充、达州、广安 12 个城市的本地人用当地方言读日常句子，38 人（女 23 男 15），共 13,068 句、 38.47 小时（页面写 33 小时），16 kHz 单声道，多用手机小程序录制。每个城市一个目录，UTTERANCEINFO.txt 给出转写，SPKINFO.txt 记录籍贯和设备。属照稿朗读， 不是自然对话。MagicHub 页面写 CC BY-NC-ND 4.0，HF 同名仓库卡片写 CC BY 4.0（该仓库只有说明、没有数据），以更严的为准

### magichub_nanchang_dialect_conversation

南昌话双人对话分轨（MagicHub）

语言：zh · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_nanchang_dialect_conversation@magichub-20210813](../../catalog/magichub_conversation.yaml#L762) | 2.0 | 已登记 | 没有 |

- `magichub_nanchang_dialect_conversation@magichub-20210813`：MagicHub 开源的 ASR-CNanDiaCSC 南昌话（赣语）对话语料：同一对说话人（男女各 1）围绕话题对话 6 段，室内手机录制，每人一条独立音轨（16 kHz 单声道 WAV） 。逐句人工转写带起止时间、说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等，SPKINFO.txt 记录说话人信息。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_shanghai_dialect_conversation

上海话双人对话（MagicHub）

语言：zh · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_shanghai_dialect_conversation@magichub-20210319](../../catalog/magichub_conversation.yaml#L644) | 4.3 | 已登记 | 没有 |

- `magichub_shanghai_dialect_conversation@magichub-20210319`：MagicHub 开源的 ASR-CShhiDiaCSC 上海话对话语料：10 对说话人（男 5 女 15）围绕话题对话 10 段，两人在同一个单声道文件里，室内手机录制（16 kHz 单声道 WAV） 。逐句人工转写带起止时间、说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等，SPKINFO.txt 记录说话人信息。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_shanghai_dialect_read

上海话日常句子朗读（MagicHub）

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_shanghai_dialect_read@magichub-20210319](../../catalog/magichub_read.yaml#L334) | 4.4 | 已登记 | 没有 |

- `magichub_shanghai_dialect_read@magichub-20210319`：MagicHub 开源的 ASR-SCShhiDiaDuSC 上海话日常句子朗读语料：10 人（男女各 5）用手机读日常句子，共 4,819 句，室内录制。每句一个 WAV，UTTRANSINFO/UTTERANCEINFO.txt 给出人工转写， SPKINFO.txt 记录说话人性别、年龄、籍贯和设备。属照稿朗读。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编），README 另写明未经许可不得再分发

### magichub_sichuan_dialect_conversation

四川话双人对话（MagicHub）

语言：zh · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_sichuan_dialect_conversation@magichub-20210319](../../catalog/magichub_conversation.yaml#L528) | 4.9 | 已登记 | 没有 |

- `magichub_sichuan_dialect_conversation@magichub-20210319`：MagicHub 开源的 ASR-CSichDiaCSC 四川话对话语料：12 对说话人（男 11 女 13）围绕话题对话 12 段，两人在同一个单声道文件里，室内手机录制（16 kHz 单声道 WAV） 。逐句人工转写带起止时间、说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等，SPKINFO.txt 记录说话人信息。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_sichuan_dialect_read

四川话日常句子朗读（MagicHub）

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_sichuan_dialect_read@magichub-20210319](../../catalog/magichub_read.yaml#L280) | 7.1 | 已登记 | 没有 |

- `magichub_sichuan_dialect_read@magichub-20210319`：MagicHub 开源的 ASR-SCSichDiaDuSC 四川话日常句子朗读语料：10 人（男女各 5）用手机读日常句子，共 6,522 句，室内录制。每句一个 WAV，UTTRANSINFO/UTTERANCEINFO.txt 给出人工转写， SPKINFO.txt 记录说话人性别、年龄、籍贯和设备。属照稿朗读。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编），README 另写明未经许可不得再分发

### magichub_singapore_mandarin_conversation

新加坡华语双人对话分轨（MagicHub）

语言：zh · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_singapore_mandarin_conversation@magichub-20220913](../../catalog/magichub_conversation.yaml#L882) | 4.1 | 已登记 | 没有 |

- `magichub_singapore_mandarin_conversation@magichub-20220913`：MagicHub 开源的 ASR-SgpCCSC 新加坡华语对话语料：4 位说话人（女 3 男 1）对话 12 段，室内手机录制，每人一条独立音轨（16 kHz 单声道 WAV）。逐句人工转写带起止时间、 说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等，SPKINFO.txt 记录说话人信息。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_tianjin_dialect_conversation

天津话双人对话分轨（MagicHub）

语言：zh · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_tianjin_dialect_conversation@magichub-20211111](../../catalog/magichub_conversation.yaml#L468) | 4.0 | 已登记 | 没有 |

- `magichub_tianjin_dialect_conversation@magichub-20211111`：MagicHub 开源的 ASR-CTjDiaCSC 天津话对话语料：3 对说话人（女 4 男 2）围绕话题对话 11 段，室内手机录制，每人一条独立音轨（16 kHz 单声道 WAV）。逐句人工转写带起止时间、 说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等，SPKINFO.txt 记录说话人信息。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编）

### magichub_wu_accent_mandarin_conversation

吴语口音普通话对话分轨（MagicHub）

语言：zh · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_wu_accent_mandarin_conversation@magichub-20210709](../../catalog/magichub_conversation.yaml#L942) | 1.5 | 已登记 | 没有 |

- `magichub_wu_accent_mandarin_conversation@magichub-20210709`：MagicHub 开源的 ASR-CWAcstCSC 吴语口音普通话对话语料：4 位说话人（女 3 男 1）围绕话题对话 4 段，室内手机录制，每人一条独立音轨（16 kHz 单声道 WAV） 。逐句人工转写带起止时间、说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等，SPKINFO.txt 记录说话人信息。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_wuhan_dialect_read

武汉话日常句子朗读（MagicHub）

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_wuhan_dialect_read@magichub-20210709](../../catalog/magichub_read.yaml#L551) | 5.1 | 已登记 | 没有 |

- `magichub_wuhan_dialect_read@magichub-20210709`：MagicHub 开源的 ASR-SCWuhDiaDuSC 武汉话日常句子朗读语料：10 人（男女各 5，页面写 4 人，以 SPKINFO 为准）用手机读日常句子，共 5,082 句，室内录制。 每句一个 WAV，UTTRANSINFO/UTTERANCEINFO.txt 给出人工转写，SPKINFO.txt 记录说话人性别、年龄、籍贯和设备。属照稿朗读。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_zh_conversation

普通话面对面对话（MagicHub）

语言：zh · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_zh_conversation@magichub-20211213](../../catalog/magichub_conversation.yaml#L404) | 4.0 | 已登记 | 没有 |

- `magichub_zh_conversation@magichub-20211213`：MagicHub 开源的 ASR-CCSC 普通话面对面对话：手机在室内录制，30 个文件、4.04 小时，16 kHz 单声道（文件名 CTS-CN-F2F-日期）。逐句人工转写带起止时间、 说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、 不得改编）

### magichub_zh_conversation_multidevice

普通话话题对话六路多设备同录（MagicHub）

语言：zh · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_zh_conversation_multidevice@magichub-20210813](../../catalog/magichub_conversation.yaml#L164) | 10.4 | 已登记 | 没有 |

- `magichub_zh_conversation_multidevice@magichub-20210813`：MagicHub 开源的 ASR-MultiDeviCCSC：30 对说话人围绕指定话题对话，共 60 段、10.39 小时；每段同时用 6 路录：安卓手机、iPhone、录音笔、TESCOM 双声道， 以及两人各自的近讲音轨，共 360 个 WAV、62.31 小时音频。每人一个 Praat TextGrid 人工转写，共 15,081 个有文字的区间（9.67 h）；另附 MDT Data Collection.xls 记录采集信息。 适合做远近场、跨设备对比。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编）

### magichub_zh_emotional_read

普通话多人情感朗读（MagicHub）

语言：zh · 任务：语音识别、语音情感识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_zh_emotional_read@magichub-20250919](../../catalog/magichub_read.yaml#L1151) | 1.7 | 已登记 | 没有 |

- `magichub_zh_emotional_read@magichub-20250919`：Magic Data 2025-09 在 MagicHub 开源的多人情感语音数据（包名 Chinese_Emotional_Reading_Audio_Dataset.zip）：10 人（男女各 5） 在录音棚按标注的情绪（【高兴】等）读与情绪对应的句子，每人 120 句，共 1,200 句、1.74 小时，16 kHz 单声道（20 个文件为 24 位）。每人一个 UTTRANSINFO.txt， 给出情绪标签和转写。面向情感语音合成和情感识别。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编）

### magichub_zh_heavy_accent_conversation

重口音普通话双人对话分轨（MagicHub）

语言：zh · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_zh_heavy_accent_conversation@magichub-20220801](../../catalog/magichub_conversation.yaml#L96) | 43.9 | 已登记 | 没有 |

- `magichub_zh_heavy_accent_conversation@magichub-20220801`：MagicHub 开源的 ASR-CStrMAcstCSC 重口音普通话对话语料：41 位 16–42 岁说话人（男 20 女 21；籍贯四川 17、广东 13、河南 10、山西 1）两两在室内用手机对话， 每人一条独立音轨，共 138 条音轨、58.78 小时音频；按会话编号合并为 102 段、43.87 小时，其中 36 段两条音轨齐全。逐句人工转写带起止时间、说话人和性别，标注 [*] 听不清、 + 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等，SPKINFO.txt 记录说话人信息。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_zh_interview_conversation

普通话访谈与自媒体口播（MagicHub）

语言：zh · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_zh_interview_conversation@magichub-20220825](../../catalog/magichub_conversation.yaml#L232) | 8.3 | 已登记 | 没有 |

- `magichub_zh_interview_conversation@magichub-20220825`：MagicHub 开源的 ASR-CIntervCSC 普通话访谈与自媒体测试集（原包名“访谈 & 自媒体 public测试集.zip”，本地改为 ASCII 文件名）：访谈 7 段 4.23 小时、 自媒体 19 段 4.04 小时（文件名是 B 站视频 BV 号，内容如科普口播），共 26 段 8.27 小时，16 kHz 单声道。逐句人工转写带起止时间、说话人和性别，标注 [*] 听不清、 + 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编） 

### magichub_zh_read_in_vehicle

普通话车内指令朗读双麦（MagicHub）

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_zh_read_in_vehicle@magichub-20210421](../../catalog/magichub_read.yaml#L59) | 6.2 | 已登记 | 没有 |

- `magichub_zh_read_in_vehicle@magichub-20210421`：MagicHub 开源的 ASR-SCCabSC 普通话车内指令朗读语料：10 人（男女各 5）在车内读车载指令和查询句，遮阳板和嘴边各一支麦克风同步录制，WAV 为双声道 44.1 kHz， 共 5,948 句，室内录制。每句一个 WAV，UTTRANSINFO/UTTERANCEINFO.txt 给出人工转写，SPKINFO.txt 记录说话人性别、年龄、籍贯和设备。属照稿朗读。 许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编），README 另写明未经许可不得再分发

### magichub_zh_read_in_vehicle_2

普通话车载场景句子朗读（MagicHub）

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_zh_read_in_vehicle_2@magichub-20210910](../../catalog/magichub_read.yaml#L114) | 8.5 | 已登记 | 没有 |

- `magichub_zh_read_in_vehicle_2@magichub-20210910`：MagicHub 开源的 ASR-SCCabSC 普通话车载场景多领域句子朗读语料：38 人（女 21 男 17）在室内用手机读车载相关的多领域句子，共 8,480 句，室内录制。每句一个 WAV， UTTRANSINFO/UTTERANCEINFO.txt 给出人工转写，SPKINFO.txt 记录说话人性别、年龄、籍贯和设备。属照稿朗读。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_zh_read_keyword_spotting

普通话唤醒词三语速朗读（MagicHub）

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_zh_read_keyword_spotting@magichub-20211111](../../catalog/magichub_read.yaml#L169) | 3.2 | 已登记 | 没有 |

- `magichub_zh_read_keyword_spotting@magichub-20211111`：MagicHub 开源的 ASR-SCKwsptSC 普通话唤醒词朗读语料：101 人（女 54 男 47）用麦克风按快、中、慢三种语速读唤醒词和短指令，48 kHz，共 4,545 句，室内录制。 每句一个 WAV，UTTRANSINFO/UTTERANCEINFO.txt 给出人工转写，SPKINFO.txt 记录说话人性别、年龄、籍贯和设备。属照稿朗读。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_zh_read_keyword_spotting_2

普通话唤醒词三语速朗读二（MagicHub）

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_zh_read_keyword_spotting_2@magichub-20211213](../../catalog/magichub_read.yaml#L224) | 6.8 | 已登记 | 没有 |

- `magichub_zh_read_keyword_spotting_2@magichub-20211213`：MagicHub 开源的 ASR-SCKwsptSC 普通话小型唤醒词朗读语料：37 人（女 24 男 13）用麦克风按快、中、慢三种语速读唤醒词，48 kHz，共 11,030 句（包名 Mandarin_Chinese_Scripted_Speech_Corpus(small-footprint_keyword） .zip，本地改为 ASCII 文件名），室内录制。每句一个 WAV，UTTRANSINFO/UTTERANCEINFO.txt 给出人工转写，SPKINFO.txt 记录说话人性别、年龄、 籍贯和设备。属照稿朗读。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编），README 另写明未经许可不得再分发

### magichub_zh_telephony_conversation

普通话话题电话对话 8 kHz（MagicHub）

语言：zh · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_zh_telephony_conversation@magichub-20221121](../../catalog/magichub_conversation.yaml#L348) | 5.1 | 已登记 | 没有 |

- `magichub_zh_telephony_conversation@magichub-20221121`：MagicHub 开源的 ASR-CTeleCSC 普通话电话对话：围绕指定话题的通话 15 个文件、5.09 小时，8 kHz 单声道。逐句人工转写带起止时间、说话人和性别，标注 [*] 听不清、 + 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编），README 另写明未经许可不得再分发

### magichub_zh_tts_customer_service

普通话客服场景女声 TTS 录音（MagicHub）

语言：zh · 任务：语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_zh_tts_customer_service@magichub-20210319](../../catalog/magichub_read.yaml#L1039) | 0.4 | 已登记 | 没有 |

- `magichub_zh_tts_customer_service@magichub-20210319`：MagicHub 开源的 TTS-SCCusSerFSC：一位 22 岁女性在录音棚（Neumann U87、Neve 1073、RME Fireface）读金融、旅游、教育、保险和通用五类客服话术 250 句， 48 kHz 单声道，0.38 小时；ProsodyLabeling 下按领域给出带韵律分级的文本和拼音（英文词给音素）。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编）

### magichub_zh_tts_daily_use

普通话女声 TTS 录音电脑手机同录（MagicHub）

语言：zh · 任务：语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_zh_tts_daily_use@magichub-20211213](../../catalog/magichub_read.yaml#L1095) | 2.3 | 已登记 | 没有 |

- `magichub_zh_tts_daily_use@magichub-20211213`：MagicHub 开源的 TTS-SCDuFSC：6 位女性（F001–F006）在录音棚各读 200 句日常句子，每句同时用电脑和手机录制（Wave-PC、Wave-mobile），共 1,200 句 × 2 路 = 2,400 个 48 kHz 单声道 WAV、 2.26 小时（每路约 1.13 小时）；Proofreading 下给出带韵律分级的文本和拼音。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编）

### magichub_zh_web_meeting

普通话网络会议 8 kHz（MagicHub）

语言：zh · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_zh_web_meeting@magichub-20210608](../../catalog/magichub_conversation.yaml#L291) | 5.2 | 已登记 | 没有 |

- `magichub_zh_web_meeting@magichub-20210608`：MagicHub 开源的 ASR-CCMeetingSC：笔记本与手机之间的普通话网络会议录音 10 段、5.20 小时，8 kHz 单声道（文件名带会议人数和设备，如 2P_lenovo_iphonexr） 。逐句人工转写带起止时间、说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_zhengzhou_dialect_conversation

郑州话双人对话分轨（MagicHub）

语言：zh · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_zhengzhou_dialect_conversation@magichub-20210608](../../catalog/magichub_conversation.yaml#L822) | 2.0 | 已登记 | 没有 |

- `magichub_zhengzhou_dialect_conversation@magichub-20210608`：MagicHub 开源的 ASR-CZDiaCSC 郑州话对话语料：同一对说话人（男女各 1）围绕话题对话 6 段，室内手机录制，每人一条独立音轨（16 kHz 单声道 WAV）。逐句人工转写带起止时间、 说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等，SPKINFO.txt 记录说话人信息。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_zhengzhou_dialect_read

郑州话日常句子朗读（MagicHub）

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_zhengzhou_dialect_read@magichub-20210608](../../catalog/magichub_read.yaml#L497) | 5.0 | 已登记 | 没有 |

- `magichub_zhengzhou_dialect_read@magichub-20210608`：MagicHub 开源的 ASR-SCZDiaDuSC 郑州话日常句子朗读语料：10 人（男女各 5）用手机读日常句子，共 5,132 句，室内录制。每句一个 WAV，UTTRANSINFO/UTTERANCEINFO.txt 给出人工转写， SPKINFO.txt 记录说话人性别、年龄、籍贯和设备。属照稿朗读。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编），README 另写明未经许可不得再分发

### mdcc

香港粤语有声书朗读（MDCC）；含加噪版

语言：yue · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [mdcc@icefall-20260908](../../catalog/icefall_runtime.yaml#L2338) | 73.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mdcc/` |
| [mdcc@legacy-20260804](../../catalog/icefall_base.yaml#L1943) | 73.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mdcc/` |
| [mdcc_traffic_snr0@icefall-20260908](../../catalog/icefall_runtime.yaml#L3943) | 11.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mdcc_traffic_snr0/` |
| [mdcc_traffic_snr0@recipe-1](../../catalog/icefall_traffic_derived.yaml#L71) | 11.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mdcc_traffic_snr0/` |
| [mdcc_traffic_snr10@icefall-20260908](../../catalog/icefall_runtime.yaml#L4151) | 11.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mdcc_traffic_snr10/` |
| [mdcc_traffic_snr10@recipe-1](../../catalog/icefall_traffic_derived.yaml#L323) | 11.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mdcc_traffic_snr10/` |
| [mdcc_traffic_snr15@icefall-20260908](../../catalog/icefall_runtime.yaml#L4255) | 11.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mdcc_traffic_snr15/` |
| [mdcc_traffic_snr15@recipe-1](../../catalog/icefall_traffic_derived.yaml#L449) | 11.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mdcc_traffic_snr15/` |
| [mdcc_traffic_snr20@icefall-20260908](../../catalog/icefall_runtime.yaml#L4359) | 11.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mdcc_traffic_snr20/` |
| [mdcc_traffic_snr20@recipe-1](../../catalog/icefall_traffic_derived.yaml#L575) | 11.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mdcc_traffic_snr20/` |
| [mdcc_traffic_snr5@icefall-20260908](../../catalog/icefall_runtime.yaml#L4047) | 11.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mdcc_traffic_snr5/` |
| [mdcc_traffic_snr5@recipe-1](../../catalog/icefall_traffic_derived.yaml#L197) | 11.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mdcc_traffic_snr5/` |

- 含派生版本（与源数据可能重叠）

### meeting_synth_zh

在线合成会议的模板与素材库

语言：zh · 任务：带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [meeting_synth_zh@v1-20261031](../../catalog/meeting_synth_zh.yaml#L2) | 1,692.4 | 部分划分 | 没有 |

- `meeting_synth_zh@v1-20261031`：在线会议合成器的素材库，训练时由 open-audio-llm 在线合成会议（catalog_dataset 的 online_meeting 来源，open_audio_llm.data.meeting_online）。以真实会议时间轴为模板：AliMeeting 167 场、AISHELL-4 176 场、AISHELL-5 568 场，共 295.1 h。每轮用另一场真实对话连续的近讲语音重新配音：素材 26.1 万句，AliMeeting 110.7 h、AISHELL-5 93.9 h。合成后再加真实房间冲激响应、各人音量差和会议室噪声。训练窗口 train_30s / 120s / 300s 的记录只写模板位置，音频在线生成。zh245 留出的 18 场会议不进池（provenance.holdout_excluded）。保真度检查、素材审计（之后排除了 49 场）和 AISHELL-5 听审见运行目录 README。2026-10-31 构建，当时只登记在版本目录的本地 catalog.jsonl（根别名 meeting_synth_zh_v1）；2026-11-28 补登进注册表，沿用同一根别名和相对路径，本地 catalog 照旧可用。构建脚本 runs/zh-diar-meeting-synth-20261031/scripts/build_meeting_pool.py。许可沿用 AliMeeting / AISHELL-4 / AISHELL-5 原条款

### mir1k

中文流行歌卡拉 OK 片段，人声伴奏分轨（MIR-1K）

语言：zh · 任务：noise

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [mir1k@modelscope-20261017](../../catalog/mir1k.yaml#L1) | 2.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/mir1k/` |

- `mir1k@modelscope-20261017`：MIR-1K：1000 段中文流行歌卡拉 OK 片段（3–12 秒，共 2.22 小时），16 kHz 双声道 16 bit，左声道伴奏、右声道人声；`Wavfile/` 是切好的片段，`Lyrics/` 是 Big5 编码的歌词。两个声道相加即带伴奏的歌（近似外放的歌曲），只用于评测里「只有歌声、没有人说话」的场景

### police_asr_unified

警务合成语音统合版（V1–V6 合并）

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [police_asr_unified@icefall-20260908](../../catalog/police_asr_unified.yaml#L278) | 805.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/police_asr_unified/` |
| [police_asr_unified@train-punc-v1-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L3668) | — | 未登记 | 没有 |
| [police_asr_unified@v1-20261009](../../catalog/police_asr_unified.yaml#L1) | 805.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/police_asr_unified/` |

- `police_asr_unified@icefall-20260908`：Icefall consumption view of the V1-V6 merged release; the train/dev/test manifests, splits and text are those of v1-20261009.
- `police_asr_unified@train-punc-v1-20261102-final-v4-20261127`：police_asr_unified@train-punc-v1-20261102 的训练文本终版 v4：在 police_asr_unified@train-punc-v1-20261102-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）67,527 条，value 34,519 处、latin 20,842 处、digits 18,038 处、time 2,395 处、date 252 处、percent 191 处、decimal 21 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `police_asr_unified@v1-20261009`：警务合成语音统合版：V1-V6 全部批次合并为 train/dev/test 三个集合，不复制音频
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`police_asr_unified@train-punc-v1-20261102-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/police_asr_unified/`）、`police_robust_monitor@icefall-20260908`（COS：快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/police_robust_monitor/`）、`police_synthetic_zh_accent@icefall-20260908`（COS：快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/police_synthetic_zh_accent/`）、`police_synthetic_zh_accent@legacy-rebalance-100k-20260916`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/police_synthetic_zh_accent/`）、`police_synthetic_zh_accent@v1-20260817`（COS：快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/police_synthetic_zh_accent/`）、`police_synthetic_zh_accent@v2-20260818`（COS：快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/police_synthetic_zh_accent/`）、`police_synthetic_zh_accent@v3-20260820`（COS：快照 20260914）、`police_synthetic_zh_accent@v5-20260830-qc`（COS：快照 20260914）、`police_synthetic_zh_accent@v5-20260830-qwen75-cosy25`（COS：快照 20260914）、`police_terms_v5@icefall-20260908`（COS：快照 20260914）、`police_terms_v5_dev@icefall-20260908`（COS：快照 20260914）、`police_terms_v5_test@icefall-20260908`（COS：快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/police_terms_v5_test/`）、`police_v6_8h@icefall-20260908`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/police_v6_8h/`）、`police_v6_8h@v6-8h-20260915`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/police_v6_8h/`）、`police_v6_acceptance_205@icefall-20260908`（COS：快照 20260921、`amphion-audio-backup-1373259071:audio-data-contract/datasets/police_v6_acceptance_205/`）、`police_v6_acceptance_205@v6-acceptance-20260921`（COS：快照 20260921、`amphion-audio-backup-1373259071:audio-data-contract/datasets/police_v6_acceptance_205/`）、`police_v6_expanded@icefall-20260908`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/police_v6_expanded/`）、`police_v6_expanded@v6-expanded-20260915`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/police_v6_expanded/`）

### police_number_reading_train

警务号码报读训练数据（手机号、身份证），每条配无关警务热词

语言：zh · 任务：热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [police_number_reading_train@hwconf-v1-20261210](../../catalog/police_number_reading_train.yaml#L1) | 44.6 | 已登记 | 没有 |

- `police_number_reading_train@hwconf-v1-20261210`：单独报读的手机号和身份证号，task asr_hotwords，修 12.05 模型不带热词也读错号码的问题（tdtech_badcase@v4-20261210：「幺八」开头听错、连续 6 个 1 少一位、身份证加背景人声出错）。22,000 条，44.65 h：手机号 8,000、身份证 8,000、连续相同数字 3,000（手机号、身份证各半，3–8 个相同数字，1 最多）、身份证加背景人声 3,000。号码随机生成（手机号用在用号段；身份证省份代码、出生日期、顺序码和校验位都合规，约两成以 X 结尾），与 tdtech_badcase v4 的 cases.jsonl 标签和热词扫描号码不重复，全部号码互不相同。「1」读幺或一各半（整串一致）；节奏连读、分组（手机号 3-4-4，身份证 6-8-4、6-4-4-4、3-3-4-4-4）、逐位停顿各约三分之一；X 读作 X 或叉。目标文本是前缀加阿拉伯数字号码加「。」（训练文本终版写法）：交付规范检查 zh_norms.py（ts-overlap-20261119/task32-stage2/report-r6，按 scripts/text_final 的规则 5、7、9）查全部 26,000 条目标文本，0 处违例。背景人声类：组间停顿再加长、首尾加静音，九成混入一位 WenetSpeech 训练集口语说话人，时长占 10/30/50%，报读人比背景高 0–6 dB（鼎桥 idpause 实测约 0–2 dB），一成只加长停顿；目标文本只含报读人的话。Qwen3-TTS-12Hz-1.7B-Base 克隆警务术语单说训练集的 train 口音说话人（331 人），每个号码一人。核对：Qwen3-ASR-1.7B 转写，号码逐位一致（幺/一、叉/X 归一）、前缀之外最多差一个音节、没有生成到上限，否则丢弃；Qwen3-ASR 自己也会把连续六个 1 少听一个（鼎桥评测音频 id-132/133/136 三条全错），所以号码不一致的再用 Paraformer-zh 转写，它听对整串就保留（评测号码音频 59 段上 Qwen3-ASR 听对 50、Paraformer 48、任一听对 56）。metadata.confusable_hotwords 是从鼎桥内置热词表拆出的 police-pool-train.txt（1,000 词）里随机抽的 5–50 个词（个数均匀），不含目标文本里出现的词；hotwords 为空（号码本身不是热词）。police-pool-heldout.txt 留给评测，不用。open-audio-llm 热词优化支线 2026-12-10 请求（task39-hotword-confusables/DATA-REQUEST-numbers.md）。质检与样例见 qc.yaml

### police_robust_monitor

警务合成测试语音的干净及 7 种退化版本，只用于评测

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [police_robust_monitor@eval-20261113](../../catalog/police_robust_monitor.yaml#L1) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/police_robust_monitor/` |

- `police_robust_monitor@eval-20261113`：警务合成语音鲁棒性监控集：60 条测试语音（police_synthetic_zh_accent@icefall-20260908 的 test、test_qwen3_tts、test_cosyvoice3 各 20 条）的干净版和 7 种退化版（foreground_snr5、foreground_snr0、local_gain_snr5、narrowband、eq_bandpass、rir、clipping），每个划分 60 条，共 480 条。内容与 icefall-20260908 逐条相同（文本、说话人、时长和音频文件都不变，音频不复制，索引指向数据集目录 source/ 下的原文件），只是改成 AudioRecord 并给每条换了不重复的 ID：<条件>-<子集>-audio-<hash>，子集为 test / test_qwen3_tts / test_cosyvoice3；原 cut ID 保留在 metadata.icefall_cut_id。icefall-20260908 的 cut ID 不含子集，每个划分 60 条只有 40 个不同 ID，按 ID 读取的评测器会报重复或丢样本。只用于评测，不进训练
- 含派生版本（与源数据可能重叠）

### police_scene_bench

鼎桥验收表各使用场景的模拟评测，仅评测

语言：zh · 任务：语音识别、热词增强语音识别、带说话人标注的语音识别、目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [police_scene_bench@external-v1-20261029](../../catalog/police_scene_bench.yaml#L1910) | 50.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/police_scene_bench/` |
| [police_scene_bench@v1-20261028](../../catalog/police_scene_bench.yaml#L1) | 70.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/police_scene_bench/` |

- `police_scene_bench@external-v1-20261029`：police_scene_bench@v1-20261028 的对外版：安静、轻度、中度噪声的每个场景从 100 条中删去部分条目，使端侧 SDK 0.3.25（179M）与云侧 AmphionASR 1.7B 在这些场景都达到验收表「关键要求」（端侧通用/术语/号码 ≥98%、机主分开 ≥97%、重叠 ≥70%、热词命中 ≥97%、角色分离 ≤4 人 ≥92%；云侧通用/术语/号码与机主 ≥99%、角色分离 ≤4 人 ≥95%、5–8 人 ≥90%、上下文矫正转写 ≥97%）；重度噪声、极限恶劣两档不删减，保留全部 100 条，数字与原版相同。删去的条目按上述两个系统的识别结果挑选，所以本版数字偏乐观，不代表整体水平，内部评测仍用 v1-20261028。记录内容与 v1-20261028 逐条相同（只改音频引用的版本号），音频共用 v1-20261028 的文件；不含 TTS 听测材料。共 7651 条，选择脚本与逐条清单见本目录 README.md
- `police_scene_bench@v1-20261028`：警务场景模拟评测集，用于与鼎桥（td-tech）的验收：按《技术指标_场景分级拆分_鼎桥沟通更新版_20261026》的具体使用场景逐个模拟，每个场景 100 条，覆盖通用识别、行业术语（含 300 词热词表）、号码（含新合成的全国车牌、新能源车牌和电动车号牌）、机主识别（分开/重叠讲话）、角色分离（≤4 人、5–8 人）、上下文矫正和各能力的极限档。佩戴设备的民警近讲不加混响，其他人加所在场所的 MIT 实测混响；噪声为 DEMAND、FSD50K 评测划分的真实录音和不进训练的中文合成背景人声，按表格噪声分档的信噪比混合。PDT 对讲机用低码率窄带编解码模拟链路，执法记录仪用过载削波、高通和自动增益近似（极限档全部经过，另有与原场景配对的设备通道和 2 米远场版本）。另附 TTS 听测文本（tts-eval-texts，在线 LLM 生成，MOS 仍需人工听测）。语音是合成数据（Qwen3-TTS 等，未人工听审），多人对话由独立的句子拼接，内容不连贯。只用于评测，不进训练。配方 scripts/police_scene_bench/recipe.yaml

### police_terms_single

警务术语单说测试集，仅评测

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [police_terms_single@listening-review-v1-20261022](../../catalog/listening_review.yaml#L191) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/police_terms_single/` |
| [police_terms_single@qc-v1-20261022](../../catalog/police_terms_qc.yaml#L2) | 1.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/police_terms_single/` |
| [police_terms_single@v1-20261022](../../catalog/police_terms_single.yaml#L2) | 1.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/police_terms_single/` |

- `police_terms_single@listening-review-v1-20261022`：police_terms_single@v1-20261022 中被人工听审过的 7 条数据行（父版本数据行原样照抄，录音和音频索引沿用父版本），每行的 metadata.listening_review（Lhotse custom.listening_review）是关于这条记录的听审答案列表：问题、选项、回答、备注、回答日期、听审名称、片段起止和选项含义（resolved_to）。共 10 条答案（police-terms-single-20261022 10 条），7 条已挂到数据行。其中 3 条没有记录 ID 或记录不在父版本数据行里，无法挂到行上，只在证据文件里。证据文件 listening_review.jsonl.gz 含该版本全部答案。只含被听过的记录，不是完整数据版本，不用于训练。脚本 scripts/label_registration/register_listening_review.py
- `police_terms_single@qc-v1-20261022`：police_terms_single@v1-20261022 的 3264 条录音，加上逐条质检结果：custom.qc 是共享 Qwen3-ASR-1.7B 转写后与术语按拼音对齐得到的多出/缺少/替换音节数、是否字全对、是否通过及未通过原因。custom.firered_crosscheck 标出 FireRedASR2-AED 交叉核对会拒绝的录音（试过未采用）。合成并检查过但没有入选的 3165 条（被检查拒绝、超出每术语名额或只转写未打分）在证据文件 qc_not_shipped 里，每条一行，没有录音。录音和文本沿用父版本。脚本 scripts/label_registration/register_police_qc.py
- `police_terms_single@v1-20261022`：警务术语单说测试集，只用于评测，不进训练。每条录音只说一个警务术语，不带句子；参考文本就是术语， supervision 的 custom.target_terms 为该术语（评测器据此报术语命中率）。术语取自警言警语 V6.0 术语表 （police_synthetic_zh_accent@legacy-rebalance-100k-20260916 source_entries 中 term/app 两类，共 1,088 个）， 每个术语 3 个说话人。Qwen3-TTS-12Hz-1.7B-Base 克隆原警务测试集的 test 口音说话人（参考音频为本机找回的原片段， 参考文本用 Qwen3-ASR 重新转写），全部是带口音的普通话。起因：实测单说术语时命中率很低，而现有警务测试集几乎都是整句 （police_asr_unified@v1-20261009 test 47,006 条里只有 9 条是单说术语）

### police_terms_single_train

警务术语单说训练集

语言：zh · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [police_terms_single_train@hotwords-confusable-v1-20261102](../../catalog/train_punc_v1.yaml#L399) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/police_terms_single_train/` |
| [police_terms_single_train@hotwords-confusable-v1-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L492) | — | 未登记 | 没有 |
| [police_terms_single_train@listening-review-v1-20261024](../../catalog/listening_review.yaml#L247) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/police_terms_single_train/` |
| [police_terms_single_train@punc-written-v1-20261102](../../catalog/zh_punc_written_v1_gaps.yaml#L130) | 11.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/police_terms_single_train/` |
| [police_terms_single_train@qc-v1-20261023](../../catalog/police_terms_qc.yaml#L92) | 11.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/police_terms_single_train/` |
| [police_terms_single_train@train-punc-v1-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L423) | — | 未登记 | 没有 |
| [police_terms_single_train@v1-20261023](../../catalog/police_terms_single_train.yaml#L2) | 11.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/police_terms_single_train/` |

- `police_terms_single_train@hotwords-confusable-v1-20261102`：警务术语单说训练集的热词版本：每条录音一条 asr_hotwords 记录，hotwords 为该条的目标术语，metadata.confusable_hotwords 为读音相近的其他警务术语（拼音音节最长公共片段 ≥ 较短术语的一半且 ≥ 2 个音节；字母按中文习惯读法，如 e 读 yi），训练时可作为干扰词放进列表（如 e警保 与 义警）。文本为 punc-written-v1-20261102 的带标点写法，录音同 v1-20261023
- `police_terms_single_train@hotwords-confusable-v1-20261102-final-v4-20261127`：police_terms_single_train@hotwords-confusable-v1-20261102 的训练文本终版 v4：按规则 9（zh-num-v1）检查后没有要改的数字（“四句话，十六字”是固定说法，保留汉字），文本与起点版本 police_terms_single_train@hotwords-confusable-v1-20261102-final-v1-20261120 相同
- `police_terms_single_train@listening-review-v1-20261024`：police_terms_single_train@v1-20261023 中被人工听审过的 10 条数据行（父版本数据行原样照抄，录音和音频索引沿用父版本），每行的 metadata.listening_review（Lhotse custom.listening_review）是关于这条记录的听审答案列表：问题、选项、回答、备注、回答日期、听审名称、片段起止和选项含义（resolved_to）。共 10 条答案（police-terms-single-train-20261023 10 条），10 条已挂到数据行。证据文件 listening_review.jsonl.gz 含该版本全部答案。只含被听过的记录，不是完整数据版本，不用于训练。脚本 scripts/label_registration/register_listening_review.py
- `police_terms_single_train@punc-written-v1-20261102`：police_terms_single_train@v1-20261023 训练集原标注加书面化标点，方法与 punc-written-v1-20261029 相同（amphiondata docs/written-punctuation.md：GB/T 15834、逗号从紧；Qwen3-4B 学生 punc-student-v1 以 Qwen3-ASR-1.7B 听音频得到的带标点转写作语气提示，只往原标注里插标点）。模型改动原文的条目按字对齐把标点搬回原标注；每条以 。？！ 结尾；没有汉字的条目和空标注原样保留。文件与源 supervisions 条数、顺序相同，只换 text。每条只说一个术语，多数只补句号；120 条没有汉字的术语（如 WPS、DNA）原样保留
- `police_terms_single_train@qc-v1-20261023`：police_terms_single_train@v1-20261023 的 21760 条录音，加上逐条质检结果：custom.qc 是共享 Qwen3-ASR-1.7B 转写后与术语按拼音对齐得到的多出/缺少/替换音节数、是否字全对、是否通过及未通过原因。合成并检查过但没有入选的 3638 条（被检查拒绝、超出每术语名额或只转写未打分）在证据文件 qc_not_shipped 里，每条一行，没有录音。录音和文本沿用父版本。脚本 scripts/label_registration/register_police_qc.py
- `police_terms_single_train@train-punc-v1-20261102-final-v4-20261127`：police_terms_single_train@train-punc-v1-20261102 的训练文本终版 v4：按规则 9（zh-num-v1）检查后没有要改的数字（“四句话，十六字”是固定说法，保留汉字），文本与起点版本 police_terms_single_train@train-punc-v1-20261102-final-v1-20261120 相同
- `police_terms_single_train@v1-20261023`：警务术语单说训练集：每条录音只说一个警务术语，不带句子；文本就是术语，supervision 的 custom.target_terms 为该术语。 术语取自警言警语 V6.0 术语表（police_synthetic_zh_accent@legacy-rebalance-100k-20260916 source_entries 中 term/app 两类，共 1,088 个，全部使用，不按旧的术语划分留出），每个术语 20 个不同说话人。 Qwen3-TTS-12Hz-1.7B-Base 克隆原警务数据的 train 口音说话人（不含粤语、不用 dev/test 说话人；参考音频为本机找回的原片段， 参考文本用 Qwen3-ASR 重新转写），全部是带口音的普通话。起因：实测单说术语时命中率很低， police_asr_unified@v1-20261009 train 里单说术语只有 2,065 条、1.11 h
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`police_terms_single_train@hotwords-confusable-v1-20261102-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/police_terms_single_train/`）、`police_terms_single_train@train-punc-v1-20261102-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/police_terms_single_train/`）

### police_text_gaps_train

警务训练文本缺口的按类别补量（13 个说法）

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [police_text_gaps_train@v2-20261123-final-v4-20261127](../../catalog/text_final_v4.yaml#L6731) | 29.6 | 已登记 | 没有 |

- `police_text_gaps_train@v2-20261123-final-v4-20261127`：police_text_gaps_train@v2-20261123 的训练文本终版 v4：在 police_text_gaps_train@v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）3,624 条，value 3,811 处、digits 500 处、time 51 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本和热词列表一起改；其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`police_text_gaps_train@v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/police_text_gaps_train/`）

### police_v6_test_instr_train

V6 留在测试集的 5 条指令的训练语音

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [police_v6_test_instr_train@v1-20261123-final-v4-20261127](../../catalog/text_final_v4.yaml#L6888) | 18.1 | 已登记 | 没有 |

- `police_v6_test_instr_train@v1-20261123-final-v4-20261127`：police_v6_test_instr_train@v1-20261123 的训练文本终版 v4：在 police_v6_test_instr_train@v1-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）2,017 条，value 2,017 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本和热词列表一起改；其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`police_v6_test_instr_train@v1-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/police_v6_test_instr_train/`）

### primewords

中文手机朗读（Primewords）；含清洗版

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [primewords@alignment-v1-20261008](../../catalog/zh_source_alignment.yaml#L262) | 99.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/primewords/` |
| [primewords@clean-dual-qwen-moss-v1-20261008](../../catalog/zh_source_clean.yaml#L1) | 98.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/primewords/` |
| [primewords@icefall-20260908](../../catalog/icefall_runtime.yaml#L1661) | 99.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/primewords/` |
| [primewords@legacy-20260804](../../catalog/icefall_base.yaml#L1292) | 99.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/primewords/` |

- `primewords@alignment-v1-20261008`：primewords@icefall-20260908 train 全部 50384 句的词级强制对齐（2026-10-08，Qwen3-ForcedAligner-0.6B，amphiondata main 6daabaf）。custom.alignment 含 status（aligned 44478 句 / needs_review 5906 句，后者有零时长或越界的词）、items（每个字或词的文本和起止秒，从该句开头算起）、issues、time_reference、unit、audio_duration。文本是对齐时所用的原标注文本；录音沿用 primewords@clean-dual-qwen-moss-v1-20261008 的 train 录音，不复制音频。脚本 scripts/label_registration/register_alignments.py
- `primewords@clean-dual-qwen-moss-v1-20261008`：primewords@icefall-20260908 的 train 监督片段，经 Qwen3-ASR-1.7B 与 MOSS-Transcribe-Diarize 双引擎一致性清洗；逐条写入 custom.clean（pass、reason、action、engine_status），不删除记录，读取时按 require_clean_pass 过滤。音频沿用源版本，不复制。规则 consensus-v6 / wenetspeech-faithful-v5：pass 50119、reject 265。少于 2 个字的 too_short 共 12 条按规则不经引擎直接 pass。用于合成时建议在 pass 之外再要求：两引擎均有效、MOSS 只输出 1 个说话人、action 不是 review_consensus；too_short 另要求两引擎规范化后与原文完全一致。按此筛选保留 41860 条、82.06 小时（too_short 通过 4/12）
- 含派生版本（与源数据可能重叠）

### realman

真实录制的中文多通道阵列语音（RealMAN）

语言：zh · 任务：语音识别、noise、sound_source_localization、speech_enhancement

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [realman@hf-aishell-20261025](../../catalog/realman.yaml#L1) | 83.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/realman/` |
| [realman@icefall-20260908](../../catalog/icefall_runtime.yaml#L3133) | 83.7 | 已登记：已准备标注片段 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/realman/` |
| [realman@punc-teacher-v1-20261029](../../catalog/punc_teacher_v1.yaml#L119) | 4.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/realman/` |
| [realman@punc-written-v1-20261029](../../catalog/zh_punc_written_v1.yaml#L598) | 64.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/realman/` |

- `realman@hf-aishell-20261025`：RealMAN 真实录制的 32 麦阵列中文数据（NeurIPS 2024）：扬声器在 32 个真实场景（教室、办公室、食堂、球场、地铁、公交、轿车、街边等）外放普通话，阵列录下 32 路 48 kHz 音频，含静止和移动声源，每句带直达声干净参考（dp_speech）、声源方位和距离、转写。语音共 51147 句、83.7 小时（train 64.0、val 8.1、test 11.6），来自 55 个说话人的 19629 条不同句子，三个划分之间句子和说话人都不重叠；另有 31 个场景的纯噪声录音 144.5 小时。用于多通道/单通道降噪、远场 ASR 和声源定位；单通道用时取任意一个 CH。val/test 的 ma_noisy_speech 是官方带噪混合，*_raw 里是对应的干净阵列语音和噪声。这是完整版（32 通道全部解压）；只要 ASR 的 CH0 可用 `realman@icefall-20260908`
- `realman@icefall-20260908`：标注片段时长，重叠语音或多麦克风可能重复计时
- `realman@punc-teacher-v1-20261029`：realman@icefall-20260908 的 train 监督片段里的 Qwen3.8-27B 老师给 2500 句加的书面化标点（2257 句去掉标点后与输入一致，ok=true）：custom.punctuation_teacher 记输出 text、ok 和模型看到的无标点输入 input；custom.punctuation_hint.qwen 是提示用的 Qwen3-ASR 转写；其中 53 句是留出的评测句，另带学生 v1 的输出 custom.punctuation_student。这批句子用来微调 Qwen3-4B 学生，抽样见 amphiondata scripts/punctuation/build_teacher_set.py。只含这些句子，text 与父版本相同，不是标点后的文本；录音沿用父版本，不复制音频。中间产物，供复现和比较学生，不直接用于训练。脚本 scripts/punctuation/register_punc_intermediates.py
- `realman@punc-written-v1-20261029`：realman@icefall-20260908 训练集原标注加书面化标点（GB/T 15834，逗号从紧）：微调后的 Qwen3-4B（Qwen3.8-27B 的 9.6 万条输出蒸馏）以 Qwen3-ASR-1.7B 听音频得到的带标点转写作语气提示，只往原标注里插标点。模型改动了原文的条目，把模型输出的标点按字对齐搬回原标注；每条以 。？！ 结尾；原标注的字、空格（首尾除外）和大小写不变。没有汉字的条目（英文句子、拼读字母）和标注为空的条目原样保留。文件与源 supervisions 条数、顺序相同，只换 text。试点 200 条人工参照上：WenetSpeech markF1 92.4、其他来源 88.9（老师 93.2 / 88.2，原 FireRedPunc 79.8）
- 含派生版本（与源数据可能重叠）

### realman_zh_far_asr

RealMAN 远场中文转写训练数据

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [realman_zh_far_asr@zh-far-replay-v1-20261009](../../catalog/zh_farfield.yaml#L337) | 64.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/zh_far_replay/` |

### seniortalk

75–85 岁老人普通话对话（SeniorTalk）

语言：zh · 任务：语音识别、带说话人标注的语音识别、说话人分段与归属

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [seniortalk@hf-d1ddfa691c4b](../../catalog/seniortalk.yaml#L1) | 55.5 | 已登记 | 没有 |

- `seniortalk@hf-d1ddfa691c4b`：智源研究院与南开大学发布的超高龄老人中文对话语料：202 位 75–85 岁老人（来自 16 个省份，男女约 7:13），两两自由对话， 手机在安静室内录制，110 段、55.5 小时，16 kHz，以双声道 WAV 内嵌在 Parquet 中。dialogue_data 每段的 text 是逐行 TSV： 起止时间、说话人编号、性别、省份、口音轻重、转写，带 [NOISE]、[SONANT] 等事件标记，重叠处用 [+]…[+] 标出，可用于说话人日志 和带说话人的转写；少数说话人编号格式不规范（如 38、035搁），读取时要规整成三位数。sentence_data 是按句切出的 ASR 子集 （37.8 小时，60,029 句，平均 2.3 秒），音频取自同一批对话录音，但说话人划分和对话子集不同：抽查不少于 8 字的句子， sentence_test 里 2,735/3,287 句出现在 dialogue_train 的转写中，sentence_train 里 2,769/25,221 句出现在 dialogue_test 中， 两套划分不能混用。仓库根目录另有一个 0 字节的 test 空文件。CC BY-NC-SA 4.0，仅限学术和非商业研究，发布方条款还要求 不得再分发、参与者要求删除时须配合删除

### shalcas22a

普通话高保真朗读口令短词长句（SHALCAS22A）

语言：zh · 任务：语音识别、声纹验证

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [shalcas22a@openslr-138](../../catalog/shalcas22a.yaml#L1) | 20.0 | 已登记 | 没有 |

- `shalcas22a@openslr-138`：中科院声学所上海声学实验室与无锡三度智能 2022 年发布的普通话语料 SHALCAS22A：60 人在安静环境用高保真麦克风录制，每人 243 句，共 14,580 句、19.99 小时， 44.1 kHz 单声道 WAV。内容是数字口令（按不同分组读出）、中文短词和长句，content.txt 给出每个内容编号对应的文本，filename_info.txt 说明文件名各字段。 作者定位是文本相关/无关的声纹验证，也可用于朗读 ASR。release_date 取 OpenSLR 归档的 Last-Modified。CC BY-NC-ND 4.0

### smiip_nv

普通话表演副语言与情绪（SMIIP-NV）

语言：zh · 任务：语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [smiip_nv@hf-081cf86a](../../catalog/smiip_nv.yaml#L1) | 33.1 | 已登记 | 没有 |
| [smiip_nv@tts-unified-v0.1](../../catalog/tts_unified.yaml#L1263) | 33.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/smiip_nv/` |

- `smiip_nv@hf-081cf86a`：37 位说话人表演五类情绪，笑、哭、咳嗽等事件的位置和时间戳由人工标注。只取主包音频，按划分包录音编号划分。spk_test 保留给选模，与训练录音编号和音频 SHA-256 无交集，说话人有交集。训练从 spk_train 索引排除 spk-train-exclude 中 49 条与留出同句和 2 条缺标录音，余 14,719 条
- `smiip_nv@tts-unified-v0.1`：SMIIP_NV.zip 及划分包 SHA-256 与 HF 一致。37 位说话人、5 类情绪，笑、哭、咳嗽的位置和时间戳由人工标注（Wu 等，ACM MM 2025，原论文第 3 页）。17,377 条归档为 train，其中 3 条无标注。SMIIP_NV_SPK_finetune.zip 复用同批音频，仅提供划分。训练必须按 selection 排除 spk_test 的 2,607 条，不能直接使用全量 train。音频已归档

### smoothconv

中文多人自然对话，多声道人工精标（SmoothConv）

语言：zh · 任务：语音识别、语音情感识别、带说话人标注的语音识别、说话人分段与归属

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [smoothconv@hf-cd74b4fca285](../../catalog/smoothconv.yaml#L1) | 100.5 | 已登记 | 没有 |
| [smoothconv@s2-labels-20261216](../../catalog/smoothconv.yaml#L105) | 41.9 | 已登记 | 没有 |
| [smoothconv@s2-nv-pairs-20261216](../../catalog/smoothconv.yaml#L240) | 9.5 | 已登记 | 没有 |

- `smoothconv@hf-cd74b4fca285`：西工大 ASLP 与 QualiaLabs 2026-06 开源的中文全双工多人自然对话，2,503 段、100.5 小时（每段 60–635 秒），辅导课和闲聊两类场景。 每段一个 48 kHz 多声道 WAV（2–4 声道，每位说话人一个声道）和一个同名 JSON：instances 里每条带声道号、起止时间（毫秒级）、 说话人编号、轮次状态（complete、incomplete、backchannel、wait）、性别、年龄段、情感、笑声咳嗽等事件，以及人工转写； 有约两成条目缺轮次标签。共 130,077 个标注段、125.7 小时（重叠部分按每人分别计时）。可用于说话人日志、带说话人转写、 轮次判断和全双工对话建模。同源的 2,000 小时 LLM 辅助标注版见 duplexconv，ASLP-lab/FastTurn-Testset 也取自本数据， 用本数据做评测时要排除这两者中的重叠录音。CC BY-NC 4.0，仅限学术研究
- `smoothconv@s2-labels-20261216`：AmphionLive 下一代 S2 需求单第 5 项（Flow AF-795、AF-894）：把 SmoothConv 的人工标注整理成“片段 + 情绪 / 事件标签 + 说话人”。每条记录是一个标注段：说话人所在声道（ref.channel，从 0 数） 在该段起止时间内的音频；labels 带情感（原样，emotion4 映射中性、高兴、生气、悲伤，其余为 null）、事件（笑、清嗓、叹气、咳嗽、喊、打哈欠、哭、耳语、喷嚏、打嗝、尖叫）、说话人（会话号:说话人， 只在本会话内有意义）、性别、年龄段、轮次，metadata 带人工转写。只收有说话人标签、0.3–30 秒、有已知情感或至少一个上述事件的段。 排除录音（按会话，同一录音的所有切段一起去掉）：FastTurn-Testset 的 key 就是 SmoothConv 标注段 id，命中 260 个会话；DuplexConv 文件名里没有会话号，按转写比对，同一 DuplexConv 文件里 出现 ≥2 句本段的长句（规范化后 ≥8 字），或有一句 ≥15 字的句子只出现在一个 DuplexConv 文件里，算同一录音，命中 27 个会话；合计 283 个会话、685 段（全部 2,503 段）。 FastTurn 里另有 6,452 条不在 SmoothConv（长句也对不上），与本版本无关。 留出按会话（种子哈希顺序取到 10% 记录）：train 63035 条 / 37.637 h / 1043 个会话，holdout 7008 条 / 4.269 h / 122 个会话。 训练里情感：中性 46423、高兴 6322、生气 993、悲伤 684；事件：笑 5340、清嗓 1154、叹气 979、咳嗽 572。 留出没有声明全局 provenance.holdout，只供 S2 选模和报告。仅研究用途：CC BY-NC 4.0 不得商用，用它训练的权重也只作研究
- `smoothconv@s2-nv-pairs-20261216`：AmphionLive 下一代 S2 需求单第 6 项（Flow AF-795、AF-894）：人工核实的笑声、咳嗽、叹气正例，每条配一个同源、同说话条件的负例，给 G5 和副语言训练用。仅研究用途（CC BY-NC 4.0）。 取自 smoothconv@s2-labels-20261216（人工标注，已排除与 FastTurn、DuplexConv 同源的会话）：正例是 labels.events 含笑、咳嗽或叹气的段；负例是同一会话、同一说话人（同一声道）里没有任何事件、 时长最接近的段，每个负例只用一次，按时长从长到短配。找不到负例的正例不收（数目见 report.json）。划分沿用上游（按会话留出）。labels.nv 是三个标记，labels.nv_in_speech 表示正例里同时有说话（边说边笑）， labels.pair_id 把正负例连起来，labels.role 标正 / 负。 train 6507 对（笑 5086、咳嗽 541、叹气 933，边说边笑等 4119），holdout 628 对（笑 498、咳嗽 41、叹气 91）；正负例平均时长差 0.569 / 0.846 秒
- 含派生版本（与源数据可能重叠）

### speechio

SpeechIO 中文 ASR 排行榜评测集

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [speechio@eval-original-20261011](../../catalog/zh_asr_eval.yaml#L64) | 63.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/speechio/` |
| [speechio@legacy](../../catalog/legacy_multilingual.yaml#L2570) | 63.8 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/speechio/` |

- 有含标点版本

### tal100_zh

TAL 中文语音识别数据

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [tal100_zh@icefall-20260908](../../catalog/icefall_runtime.yaml#L1779) | 5.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/tal100_zh/` |
| [tal100_zh@legacy-20260804](../../catalog/icefall_base.yaml#L1396) | 5.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/tal100_zh/` |

- 含派生版本（与源数据可能重叠）

### tdtech_badcase

鼎桥反馈的识别回退样本（e警保 × 多种热词表），仅评测

语言：zh · 任务：热词增强语音识别、目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [tdtech_badcase@v1-20261104](../../catalog/tdtech_badcase.yaml#L1) | 0.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tdtech_badcase/` |
| [tdtech_badcase@v2-20261104](../../catalog/tdtech_badcase.yaml#L65) | 0.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tdtech_badcase/` |
| [tdtech_badcase@v3-20261104](../../catalog/tdtech_badcase.yaml#L149) | 0.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tdtech_badcase/` |
| [tdtech_badcase@v4-20261210](../../catalog/tdtech_badcase.yaml#L273) | 0.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tdtech_badcase/` |

- `tdtech_badcase@v1-20261104`：鼎桥反馈的识别回退样本，作为固定守门。v1：e警保 6 条（5 条客户真人采集，与 tdtech_customer_bench police-cmd 同 sha256；1 条 macOS 合成），参考一律为 e警保；客户在用的 10.26 版本（048 avg3）6/6，10.28 版本（054 avg3）3/6。两个切分音频相同，分别下发 audiollm-go 出厂内置热词表整表（1296 条）和只含 e警保 的表。只用于评测
- `tdtech_badcase@v2-20261104`：鼎桥反馈的识别回退样本，作为固定守门。v1：e警保 6 条（5 条客户真人采集，与 tdtech_customer_bench police-cmd 同 sha256；1 条 macOS 合成），参考一律为 e警保；客户在用的 10.26 版本（048 avg3）6/6，10.28 版本（054 avg3）3/6。三个切分音频相同（在 source/v1-20261104），分别下发 audiollm-go 出厂内置热词表整表（1296 条）、只含 e警保 的表、只含 e警保 与 义警 的表（已知热词表带 义警 时 e警保 出错，这是触发它的最小表；v2 新增）。只用于评测
- `tdtech_badcase@v3-20261104`：鼎桥反馈的识别回退样本，作为固定守门。v1：e警保 6 条（5 条客户真人采集，与 tdtech_customer_bench police-cmd 同 sha256；1 条 macOS 合成），参考一律为 e警保；客户在用的 10.26 版本（048 avg3）6/6，10.28 版本（054 avg3）3/6。五个切分音频相同（在 source/v1-20261104），分别下发 audiollm-go 出厂内置热词表整表（1296 条）、只含 e警保 的表、只含 e警保 与 义警 的表（v2 新增）；e警保 加词表里 44 条 3 字以内含“警”的近音词（v3 新增，规模同线上单次请求）、同一批近音词去掉 e警保（v3 新增）。只用于评测
- `tdtech_badcase@v4-20261210`：鼎桥反馈的识别回退样本，作为固定守门。v4：鼎桥 12-10 反馈的 12.05 模型（amphionasr-1.7b-v3-ar-r7-confgate）相对现网（d0babe44）的回退用例，只含新切分，e警保 各切分仍在 v3-20261104。号码类（numtts、numfill、idpause、hotword-sweep）按号码整串是否出现在输出里打分；热词表从鼎桥出厂内置热词表（1300 条）中固定抽取，不在运行时随机。numtts 只收了两版结果不同的条目（254 条中的 38 条），不是完整集；“连续 6 个 1 少一位”（id-132/133/136/140）与热词无关，不带热词也会错。idpause 与 owner 的参考取现网模型输出（机器参考）。只用于评测

### tdtech_customer_bench

鼎桥客户真实录音的语音识别评测，仅评测

语言：zh · 任务：语音识别、热词增强语音识别、目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [tdtech_customer_bench@v1-20261102](../../catalog/tdtech_customer_bench.yaml#L1) | 0.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tdtech_customer_bench/` |
| [tdtech_customer_bench@v2-20261102](../../catalog/tdtech_customer_bench.yaml#L65) | 0.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tdtech_customer_bench/` |
| [tdtech_customer_bench@v3-20261103](../../catalog/tdtech_customer_bench.yaml#L152) | 0.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tdtech_customer_bench/` |
| [tdtech_customer_bench@v4-20261104](../../catalog/tdtech_customer_bench.yaml#L239) | 0.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tdtech_customer_bench/` |
| [tdtech_customer_bench@v5-20261105](../../catalog/tdtech_customer_bench.yaml#L371) | 0.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tdtech_customer_bench/` |

- `tdtech_customer_bench@v1-20261102`：鼎桥（td-tech）客户提供的真实录音（邮件/Wiki 基线 2026-09-30，由 EvalHub 整理发布），只用于评测，不进训练。参考文本未全部经人工听审：通用识别只保留三份机器转写中两份一致的条目，难样例被筛掉，数字偏乐观；警务指令的参考来自录音分组的指令词，39 条经人工确认
- `tdtech_customer_bench@v2-20261102`：鼎桥（td-tech）客户提供的真实录音（邮件/Wiki 基线 2026-09-30，由 EvalHub 整理发布），只用于评测，不进训练。参考文本未全部经人工听审：通用识别只保留三份机器转写中两份一致的条目，难样例被筛掉，数字偏乐观；警务指令的参考来自录音分组的指令词，39 条经人工确认；警务指令另有一份带 300 词热词表的副本（police-cmd-hw300），音频相同
- `tdtech_customer_bench@v3-20261103`：鼎桥（td-tech）客户提供的真实录音（邮件/Wiki 基线 2026-09-30，由 EvalHub 整理发布），只用于评测，不进训练。参考文本未全部经人工听审：通用识别只保留三份机器转写中两份一致的条目，难样例被筛掉，数字偏乐观；警务指令的参考来自录音分组的指令词，39 条经人工确认；警务指令另有一份带 audiollm-go 出厂内置热词表（1296 条）的副本（police-cmd-builtin），音频相同
- `tdtech_customer_bench@v4-20261104`：鼎桥（td-tech）客户提供的真实录音（邮件/Wiki 基线 2026-09-30，由 EvalHub 整理发布），只用于评测，不进训练。参考文本未全部经人工听审：通用识别只保留三份机器转写中两份一致的条目，难样例被筛掉，数字偏乐观；警务指令的参考来自录音分组的指令词，39 条经人工确认；警务指令另有一份带 audiollm-go 出厂内置热词表（1296 条）的副本（police-cmd-builtin），音频相同。v4 加机主识别（6 段，机主由人工听审确定，文字取多模型一致转写）和人名热词（2 段，参考经人工听审）；角色分离的多模型打标一致率太低（约 12%），不进本版本
- `tdtech_customer_bench@v5-20261105`：鼎桥（td-tech）客户提供的真实录音（邮件/Wiki 基线 2026-09-30，由 EvalHub 整理发布），只用于评测，不进训练。参考文本未全部经人工听审：通用识别只保留三份机器转写中两份一致的条目，难样例被筛掉，数字偏乐观；警务指令的参考来自录音分组的指令词，39 条经人工确认；警务指令另有一份带 audiollm-go 出厂内置热词表（1296 条）的副本（police-cmd-builtin），音频相同。v4 加机主识别（6 段，机主由人工听审确定，文字取多模型一致转写）和人名热词（2 段，参考经人工听审）；角色分离的多模型打标一致率太低（约 12%），不进本版本。v5 按客户确认把人名“黄晋飞”写进参考和人名表，其余与 v4 相同

### thchs30

清华中文朗读（THCHS-30）；含热词版

语言：zh · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [thchs30@eval-20260804](../../catalog/open_audio_eval.yaml#L156) | 6.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/thchs30/` |
| [thchs30@icefall-20260908](../../catalog/icefall_runtime.yaml#L1279) | 34.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/thchs30/` |
| [thchs30@legacy-20260804](../../catalog/icefall_base.yaml#L946) | 34.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/thchs30/` |
| [thchs30_hotwords@hotwords-v1-20260805](../../catalog/local_lhotse_derived.yaml#L886) | 25.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/thchs30_hotwords/` |
| [thchs30@legacy-20260804](../../catalog/icefall_base.yaml#L946) | 35.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/thchs30/` |

- 含派生版本（与源数据可能重叠）

### threed_speaker_zh_far_asr

3D-Speaker 远场普通话转写训练数据

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [threed_speaker_zh_far_asr@punc-written-v1-20261102](../../catalog/zh_punc_written_v1_gaps.yaml#L194) | 71.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/threed_speaker_zh_far_asr/` |
| [threed_speaker_zh_far_asr@train-punc-v1-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L3929) | — | 未登记 | 没有 |
| [threed_speaker_zh_far_asr@zh-far-replay-clean-v1-20261010](../../catalog/zh_farfield.yaml#L501) | 71.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/threed_speaker_zh_far_asr/` |
| [threed_speaker_zh_far_asr@zh-far-replay-v1-20261009](../../catalog/zh_farfield.yaml#L463) | 75.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/zh_far_replay/` |

- `threed_speaker_zh_far_asr@punc-written-v1-20261102`：threed_speaker_zh_far_asr@zh-far-replay-clean-v1-20261010 训练集原标注加书面化标点，方法与 punc-written-v1-20261029 相同（amphiondata docs/written-punctuation.md：GB/T 15834、逗号从紧；Qwen3-4B 学生 punc-student-v1 以 Qwen3-ASR-1.7B 听音频得到的带标点转写作语气提示，只往原标注里插标点）。模型改动原文的条目按字对齐把标点搬回原标注；每条以 。？！ 结尾；没有汉字的条目和空标注原样保留。文件与源 supervisions 条数、顺序相同，只换 text
- `threed_speaker_zh_far_asr@train-punc-v1-20261102-final-v4-20261127`：threed_speaker_zh_far_asr@train-punc-v1-20261102 的训练文本终版 v4：在 threed_speaker_zh_far_asr@train-punc-v1-20261102-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）2,382 条，value 1,873 处、digits 541 处、latin 199 处、time 179 处、date 76 处、percent 25 处、decimal 5 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本和热词列表一起改；其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`threed_speaker_zh_far_asr@train-punc-v1-20261102-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/threed_speaker_zh_far_asr/`）

### ts004

—

语言：zh · 任务：语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts004@tts-unified-v0.1](../../catalog/tts_unified.yaml#L1430) | 1.4 | 已登记 | 没有 |

- `ts004@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等

### ts_asr_dev

合成的中文目标说话人 ASR 开发集

语言：zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_asr_dev@v1-20261017](../../catalog/ts_asr_dev.yaml#L1) | 10.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_dev/` |

- `ts_asr_dev@v1-20261017`：目标说话人 ASR 评测集：由 AISHELL-3、KeSpeech、MagicData、AISHELL-2、AISHELL-1 的官方 test 划分合成，覆盖注册音频劣化、目标说话人进场离场与缺席、纯噪声、环境与设备。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe.yaml

### ts_asr_enroll_len

目标说话人评测：注册音频长度

语言：zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_asr_enroll_len@v1-20261020](../../catalog/ts_asr_enroll_len.yaml#L1) | 1.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_enroll_len/` |

- `ts_asr_enroll_len@v1-20261020`：目标说话人 ASR 评测集：由 AISHELL-3、KeSpeech、MagicData、AISHELL-2、AISHELL-1 的官方 test 划分合成，覆盖注册音频劣化、目标说话人进场离场与缺席、纯噪声、环境与设备。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe.yaml

### ts_asr_nearfar

目标说话人评测：同一窗口换注册换人（成对）

语言：zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_asr_nearfar@firstother-pair-v2-20261210](../../catalog/ts_asr_nearfar.yaml#L4067) | 115.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearfar/` |
| [ts_asr_nearfar@firstother-simband-v2-20261210](../../catalog/ts_asr_nearfar.yaml#L4250) | 15.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearfar/` |
| [ts_asr_nearfar@firstother-v1-20261104](../../catalog/ts_asr_nearfar.yaml#L2474) | 18.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearfar/` |
| [ts_asr_nearfar@firstother-v2-20261105](../../catalog/ts_asr_nearfar.yaml#L2741) | 33.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearfar/` |
| [ts_asr_nearfar@firstother-v4-20261210](../../catalog/ts_asr_nearfar.yaml#L4333) | 91.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearfar/` |
| [ts_asr_nearfar@listening-review-v1-20261022](../../catalog/listening_review.yaml#L503) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearfar/` |
| [ts_asr_nearfar@v1-20261014](../../catalog/ts_asr_nearfar.yaml#L1) | 6.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearfar/` |
| [ts_asr_nearfar@v2-20261022](../../catalog/ts_asr_nearfar.yaml#L505) | 6.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearfar/` |
| [ts_asr_nearfar@v3-20261022](../../catalog/ts_asr_nearfar.yaml#L1489) | 6.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearfar/` |
| [ts_asr_nearfar@v3-hotword-labels-20261102](../../catalog/ts_benchmark_hotword_labels.yaml#L3034) | 6.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearfar/` |

- `ts_asr_nearfar@firstother-pair-v2-20261210`：ts_asr_nearfar@firstother-pair-v1-20261207 去掉划分内重复的 2063 条样本：firstother-v3 有的会议窗口被用不同窗口编号取了两次，pair 给窗口里每个说话人各出一条，于是同一划分里出现混合音频逐字节相同、目标和参考也相同的两条（simband 从 pair 复制，跨 control / crowded 也有）。每个划分按记录顺序保留第一条，其余记录、ID 与音频不变（音频索引指向 firstother-pair-v1-20261207 的文件）。去掉的记录与它重复的记录见 source/firstother-pair-v2-20261210/dropped.jsonl，统计见 report.json。只用于评测，不进训练。生成脚本 scripts/ts_real/firstother_dedup.py
- `ts_asr_nearfar@firstother-simband-v2-20261210`：ts_asr_nearfar@firstother-simband-v1-20261207 去掉划分内重复的 273 条样本：firstother-v3 有的会议窗口被用不同窗口编号取了两次，pair 给窗口里每个说话人各出一条，于是同一划分里出现混合音频逐字节相同、目标和参考也相同的两条（simband 从 pair 复制，跨 control / crowded 也有）。每个划分按记录顺序保留第一条，其余记录、ID 与音频不变（音频索引指向 firstother-simband-v1-20261207 的文件）。去掉的记录与它重复的记录见 source/firstother-pair-v2-20261210/dropped.jsonl，统计见 report.json。只用于评测，不进训练。生成脚本 scripts/ts_real/firstother_dedup.py
- `ts_asr_nearfar@firstother-v1-20261104`：“谁先开口”对照：复现一条内部返回的 TS-ASR badcase（45 秒三人同屋交替说话，注册是另一次单独录的 5 秒声纹，会话开头是非目标说话人清晰发言，所有版本都整段转写了先开口的人；把那句挪到末尾或改用会话内语音注册都能认对），原因是两个因素叠加：注册与会话不同录音、匹配信号弱，以及混合开头先是非目标说话人。从 AliMeeting Test 远场通道 0 的人工标注里按完整语句切 25–45 秒窗口，窗口内至少 3 人说话、目标累计说话至少 5 秒，不做混合。firstother：窗口第一个开口的不是目标，且目标第一句之前已有非目标一整句不少于 1.2 秒、被他人重叠不超过 20% 的语句；firsttarget：同样规则下目标先开口，作对照，与 firstother 同一批会议、每个（会议，说话人数）取相同窗口数。每个窗口一对样本：目标在场，和目标缺席（注册取同会议不在窗口里说话的人，没有时取其他会议的人，labels.absent_source）。注册沿用 ts_asr_real@v4-20261022：窗外第一句，后接同一人窗外无他人重叠的语句共存 10 秒，客户端取前 5 秒，前 5 秒他人说话不少于 0.3 秒的在 -enrollmix 划分；注册和开头那句都过声纹核对（头戴麦之和建档），不过的换句或整窗隔离，见 source/<版本>/report.json。注册三种：ef 远场通道 0（同通道）、en 本人头戴麦同样片段（跨通道，接近单独录的声纹）、ed 为 en 加限带（3.5–5 kHz 低通或 4 kHz 以上 −6 dB 高架）后再加 WHAM! 测试集稳态噪声（SNR 15–25 dB），参数逐条记在 metadata.enroll_degradation，劣化后的声纹核对结果在 metadata.enroll_degraded_voice_check；混合一律远场通道 0（mf）。窗口长于 ts_asr_real 的 26 秒上限，评测需整段送入。实际：10 场会议、每类 149 个窗口（firstother 1 窗因开头那句声纹核对不过被隔离，余 148），平均 36–37 秒，3 人 / 4 人窗口约 2:1；窗口须 ≥3 人而会议只有 3–4 人，目标缺席样本绝大多数（285/297）只能取其他会议的人；所有注册的前 5 秒都无他人说话，没有 -enrollmix 划分；劣化注册全部仍通过声纹核对。只用于评测，不进训练。生成脚本 scripts/ts_real/first_speaker.py
- `ts_asr_nearfar@firstother-v2-20261105`：ts_asr_nearfar@firstother-v1-20261104 的近场混合与声纹相似度版，窗口、注册、劣化参数和记录 ID 与 v1 相同，可逐条对照。内部返回的 TS-ASR badcase 的注册比会话更吵（会话是安静的近讲录音），而 v1 的混合是远场通道 0、带混响，所以新增 en-mn、ed-mn：注册同 en-mf、ed-mf，混合取窗口内各说话人头戴麦之和、电平对齐远场混合；mf 各划分不变。每条记录加 labels.target_sim / impostor_sim / sim_margin / opener_sim：ECAPA（WeSpeaker ECAPA-TDNN512-LM）计算注册前 5 秒与该条混合里各说话人独自说话部分（标注无他人、每段 ≥0.3 秒、合计 ≥1.0 秒）的余弦；impostor 取非目标中的最大值，sim_margin = target − impostor，目标缺席时 target 与 margin 为空。目标在场且 sim_margin ≤ 0.3 的另列入 <划分>-hard（子集，badcase 的 margin 为 0.25）。统计见 source/<版本>/report.json。生成脚本 scripts/ts_real/first_speaker_near.py。只用于评测，不进训练
- `ts_asr_nearfar@firstother-v4-20261210`：ts_asr_nearfar@firstother-v3-20261105 去掉划分内重复的 41 条样本：有的会议窗口被用不同窗口编号取了两次；在场划分里两次的目标不同，缺席划分里有时两次抽到同一个缺席注册人，于是出现混合音频逐字节相同、注册人相同的两条。每个划分按记录顺序保留第一条，其余记录、ID 与音频不变（音频索引指向 firstother-v3-20261105 的文件）。去掉的记录与它重复的记录见 source/firstother-v4-20261210/dropped.jsonl，统计见 report.json。只用于评测，不进训练。生成脚本 scripts/ts_real/firstother_dedup.py
- `ts_asr_nearfar@listening-review-v1-20261022`：ts_asr_nearfar@v1-20261014 中被人工听审过的 8 条数据行（父版本数据行原样照抄，录音和音频索引沿用父版本），每行的 metadata.listening_review（Lhotse custom.listening_review）是关于这条记录的听审答案列表：问题、选项、回答、备注、回答日期、听审名称、片段起止和选项含义（resolved_to）。共 8 条答案（listen-1021-vs-1022 8 条），8 条已挂到数据行。证据文件 listening_review.jsonl.gz 含该版本全部答案。只含被听过的记录，不是完整数据版本，不用于训练。脚本 scripts/label_registration/register_listening_review.py
- `ts_asr_nearfar@v1-20261014`：AliMeeting 测试集窗口的近场与远场对照：同一窗口、同一条注册语句，注册取远场或说话人的头戴麦，混合取远场通道 0 或各头戴麦之和（电平对齐远场混合）。基于 ts_asr_real@v2-20261013 的 AliMeeting 窗口。只用于评测，不进训练
- `ts_asr_nearfar@v2-20261022`：ts_asr_nearfar@v1-20261014 的修正版，窗口和混合音频不变：每条记录加注册前 3 秒里他人说话的秒数（labels.enroll_others_s），不少于 0.3 秒的记为注册含他人声（enroll_condition = others_speech）并移入同名加 -enrollmix 的划分；生成脚本 scripts/ts_real/enroll_overlap.py
- `ts_asr_nearfar@v3-20261022`：ts_asr_nearfar@v2-20261022 的 5 秒注册版，窗口和混合音频不变：注册与其 ts_asr_real@v4-20261022 源样本同样的语句片段（远场取通道 0，近场取本人头戴麦），共存 10 秒；他人说话秒数按前 5 秒计，不少于 0.3 秒的在 -enrollmix 划分。生成脚本 scripts/ts_real/enroll_long.py
- `ts_asr_nearfar@v3-hotword-labels-20261102`：ts_asr_nearfar@v3-20261022 的全部记录，附目标转写和其他说话人转写的热词标注（metadata.hotword_labels：target 为目标转写的标注，others 按顺序对应合成记录的 metadata.interferers[*].utts[*] 或真实记录 metadata.window_utts 里非目标说话人的段落；每条含文本、最终热词、模型抽取、复核结果）。这些标注是评测集 ts_asr_hotwords@v1-20261102 的来源。只是标注载体：除 metadata.hotword_labels 外记录不变，音频索引沿用源版本；评测集仍固定引用源版本。脚本 scripts/ts_hotwords/register_eval_hotword_labels.py
- 已并入的旧版本：`ts_asr_nearfar@firstother-pair-v1-20261207`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearfar/`）、`ts_asr_nearfar@firstother-simband-v1-20261207`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearfar/`）、`ts_asr_nearfar@firstother-v3-20261105`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearfar/`）

### ts_asr_playback

目标说话人评测：外放播放的干扰声

语言：zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_asr_playback@v1-20261022](../../catalog/ts_asr_playback.yaml#L1) | 3.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_playback/` |

- `ts_asr_playback@v1-20261022`：目标说话人 ASR 评测集：由 AISHELL-3、KeSpeech、MagicData、AISHELL-2、AISHELL-1 的官方 test 划分合成，覆盖注册音频劣化、目标说话人进场离场与缺席、纯噪声、环境与设备。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe.yaml

### tsasr_cross_speaker_diag

目标说话人识别串人诊断集

语言：zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [tsasr_cross_speaker_diag@v1-20261116](../../catalog/tsasr_cross_speaker_diag.yaml#L2) | — | 未登记 | 没有 |

- `tsasr_cross_speaker_diag@v1-20261116`：AmphionASR 目标说话人识别"目标人不在场时输出在场别人的话"的诊断包（2026-11-16），交给模型侧复现。取 AISHELL-4 测试集（Hugging Face argmaxinc/aishell-4）13 场会议远场第 0 通道，按 speaker-enroll 服务回放时实际发出的请求切段，并配干净的 5 秒注册音频。12 场留出会议里，不在场请求 8,787 次中有 335 次（3.8%）有输出；202 条 case 的输出和在场另一人的框相同，其中 198 条两人同性别。case 分四类：absent_dup 202、absent_other 166、overlap_dup 65、control 180。来自测试会议，只用于诊断和评测，不进训练。按原路径登记，文件不搬。AISHELL-4 许可 CC BY-SA 4.0

### vcb_bench

VCB-Bench 常识题：中文真人事实问答

语言：zh · 任务：spoken_qa

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [vcb_bench@gk-20261216](../../catalog/vcb_bench.yaml#L65) | 1.5 | 已登记 | 没有 |
| [vcb_bench@hf-c0a083c3](../../catalog/vcb_bench.yaml#L1) | — | 未登记 | 没有 |

- `vcb_bench@gk-20261216`：AmphionLive 下一代 S2 的 G7 中文真人事实问答（Flow AF-795、AF-894，需求单第 7 项）。1041 道题，真人朗读，target 是参考答案（短答案，判分要做同义和格式归一）； labels.question_text 是题面文字，labels.subject 是学科。记录直接指向发布包里的题目音频
- `vcb_bench@hf-c0a083c3`：VCB-Bench（腾讯，arXiv 2510.11098）是全部用真人语音录制的中文语音对话评测。这里只下载了常识（general_knowledge）子集：题目音频、题面文字和简短的参考答案， 覆盖数学、地理、政治、化学、生物、法律、物理、历史、医学、经济、体育、文化
- 含派生版本（与源数据可能重叠）

### vitw_zh_far_asr

VITW 中文远场转写训练数据

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [vitw_zh_far_asr@zh-far-replay-v1-20261009](../../catalog/zh_farfield.yaml#L376) | 49.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/zh_far_replay/` |

### wenetspeech

中文网络语音万余小时（WenetSpeech）；含清洗版

语言：zh · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [wenetspeech@clean-weak-v1-20260904](../../catalog/wenetspeech_weak.yaml#L49) | 2,409.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech@eval-20260804](../../catalog/open_audio_eval.yaml#L618) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech@eval-20261011](../../catalog/zh_asr_eval.yaml#L1) | 38.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/`、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/legacy_asr/`（原始数据） |
| [wenetspeech@eval-zhen-v1-20261117](../../catalog/zh_en_codeswitch_eval.yaml#L139) | 0.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech@icefall-20260908](../../catalog/icefall_runtime.yaml#L570) | 10,025.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech@legacy-20260804](../../catalog/icefall_base.yaml#L498) | 10,025.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech@punc-written-v1-20261029](../../catalog/zh_punc_written_v1.yaml#L662) | 10,005.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech@weak-source-20260904](../../catalog/wenetspeech_weak.yaml#L1) | 2,477.9 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech_clean@clean-v1-20260805](../../catalog/local_lhotse_derived.yaml#L265) | 10,005.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech_clean@clean-v3-20260828](../../catalog/local_lhotse_derived.yaml#L980) | 9,971.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech_clean@clean-v3-pass-20261027](../../catalog/wenetspeech_clean_pass.yaml#L1) | 9,971.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_clean/` |
| [wenetspeech_clean@clean-v3-triage-v1-20261214](../../catalog/wenetspeech_clean_triage.yaml#L2) | 9,971.1 | 已登记 | 没有 |
| [wenetspeech_clean@punc-gold-v1-20261029](../../catalog/punc_teacher_v1.yaml#L555) | 0.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_clean/` |
| [wenetspeech_clean@punc-teacher-v1-20261029](../../catalog/punc_teacher_v1.yaml#L2) | 44.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_clean/` |
| [wenetspeech_clean@punc-written-v1-20261029](../../catalog/zh_punc_written_v1.yaml#L792) | 9,971.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_clean/` |
| [wenetspeech_clean@train-punc-v1-20261102-final-v7-20261214](../../catalog/text_final_v7.yaml#L3) | 9,919.3 | 已登记 | 没有 |
| [wenetspeech_clean@train-punc-v1-20261102-final-v7-20261214-domainhw-v1-20261214](../../catalog/wenetspeech_domain_hotwords_v1.yaml#L89) | 2,182.4 | 已登记 | 没有 |
| [wenetspeech_clean@train-punc-v1-20261102-final-v7-20261214-hwconf-v1-20261214](../../catalog/text_final_v7.yaml#L129) | 270.3 | 已登记 | 没有 |
| [wenetspeech_test_meeting@eval-20260804](../../catalog/open_audio_eval.yaml#L764) | 15.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech_test_net@eval-20260804](../../catalog/open_audio_eval.yaml#L729) | 23.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech_traffic_snr0@icefall-20260908](../../catalog/icefall_runtime.yaml#L3918) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech_traffic_snr0@recipe-1](../../catalog/icefall_traffic_derived.yaml#L40) | 23.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech_traffic_snr10@icefall-20260908](../../catalog/icefall_runtime.yaml#L4126) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech_traffic_snr10@recipe-1](../../catalog/icefall_traffic_derived.yaml#L292) | 23.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech_traffic_snr15@icefall-20260908](../../catalog/icefall_runtime.yaml#L4230) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech_traffic_snr15@recipe-1](../../catalog/icefall_traffic_derived.yaml#L418) | 23.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech_traffic_snr20@icefall-20260908](../../catalog/icefall_runtime.yaml#L4334) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech_traffic_snr20@recipe-1](../../catalog/icefall_traffic_derived.yaml#L544) | 23.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech_traffic_snr5@icefall-20260908](../../catalog/icefall_runtime.yaml#L4022) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech_traffic_snr5@recipe-1](../../catalog/icefall_traffic_derived.yaml#L166) | 23.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech@legacy-20260804](../../catalog/icefall_base.yaml#L498) | 10,000.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |

- `wenetspeech@punc-written-v1-20261029`：wenetspeech@icefall-20260908 训练集原标注加书面化标点（GB/T 15834，逗号从紧）：微调后的 Qwen3-4B（Qwen3.8-27B 的 9.6 万条输出蒸馏）以 Qwen3-ASR-1.7B 听音频得到的带标点转写作语气提示，只往原标注里插标点。模型改动了原文的条目，把模型输出的标点按字对齐搬回原标注；每条以 。？！ 结尾；原标注的字、空格（首尾除外）和大小写不变。没有汉字的条目（英文句子、拼读字母）和标注为空的条目原样保留。文件与源 supervisions 条数、顺序相同，只换 text。试点 200 条人工参照上：WenetSpeech markF1 92.4、其他来源 88.9（老师 93.2 / 88.2，原 FireRedPunc 79.8）
- `wenetspeech_clean@clean-v3-pass-20261027`：wenetspeech_clean@clean-v3-20260828 训练集（WenetSpeech L）里上游清洗标记 custom.clean.pass=true 的分段，共 14568791 条 / 9971.1 小时（源 14625245 条，去掉未通过的 56454 条）；每行原样保留，包括 custom.clean，只用无标点文本。录音清单沿用源版本，不复制音频。用途：带 Lance 记录索引的 clean-only 版本，recipe_parameters.clean_pass_only 声明每行都已通过，open-audio-llm 据此让 require_clean_pass 的来源走 Lance 索引。脚本 scripts/wenetspeech_clean_pass.py
- `wenetspeech_clean@clean-v3-triage-v1-20261214`：clean-v3-20260828 留给人工的内容复核队列（content_review，1,217,311 条：两个清洗引擎一致、但和原标注不同，没有自动改写）用amphion-data triage（规则 content-triage-v3）分流：改成候选 429,892 条，保留原标注 257,973 条，仍留给人工 529,446 条。只差同音字（声调相同）或标点的保留原标注；只差开头结尾多出或少了的字（约三分之一是切段时截进来的相邻句首尾字）、增删的虚词或语气词，且 paraformer-zh 和 SenseVoiceSmall 两个额外引擎都更接近候选、候选的“儿”不比原标注少、没有重复字词变化的，改成候选，但只差同音字的位置保留原标注的字（她/他、地/的；投票和“儿”的检查都按实际写出的文本算）；句中换字或增减实词、数字变化、虚词互换、重复字词变化、额外引擎转写为空的仍留给人工。改写的条目在 custom.original_text 留原标注（带标点）；队列里每条都带 custom.clean.triage（决定、差异类别、各引擎投票、规则版本）。其余记录、字段、顺序与 clean-v3-20260828 逐条相同，custom.clean.pass 不变，时长相同。规则在 2,500 条分层抽样上定：其中人工听审 30 条，被改写的 7 条里 6 条候选对、1 条两份都不对，人判原标注对的 6 条都留给人工；gpt-6.3 校准 24 条里 23 条站候选
- `wenetspeech_clean@punc-gold-v1-20261029`：wenetspeech_clean@clean-v3-pass-20261027 的 train 监督片段里的 普通话标点试点的 120 句手写参照标点（规范 v1，逗号从紧）：custom.punctuation_gold.text 是参照，custom.punctuation_hint 记试点用的 Qwen3-ASR 与 FireRedPunc 带标点转写。只含这些句子，text 与父版本相同，不是标点后的文本；录音沿用父版本，不复制音频。中间产物，供复现和比较学生，不直接用于训练。脚本 scripts/punctuation/register_punc_intermediates.py
- `wenetspeech_clean@punc-teacher-v1-20261029`：wenetspeech_clean@clean-v3-pass-20261027 的 train 监督片段里的 Qwen3.8-27B 老师给 65000 句加的书面化标点（64406 句去掉标点后与输入一致，ok=true）：custom.punctuation_teacher 记输出 text、ok 和模型看到的无标点输入 input；custom.punctuation_hint.qwen 是提示用的 Qwen3-ASR 转写；其中 1309 句是留出的评测句，另带学生 v1 的输出 custom.punctuation_student。这批句子用来微调 Qwen3-4B 学生，抽样见 amphiondata scripts/punctuation/build_teacher_set.py。只含这些句子，text 与父版本相同，不是标点后的文本；录音沿用父版本，不复制音频。中间产物，供复现和比较学生，不直接用于训练。脚本 scripts/punctuation/register_punc_intermediates.py
- `wenetspeech_clean@punc-written-v1-20261029`：wenetspeech_clean@clean-v3-20260828 训练集原标注加书面化标点（GB/T 15834，逗号从紧）：微调后的 Qwen3-4B（Qwen3.8-27B 的 9.6 万条输出蒸馏）以 Qwen3-ASR-1.7B 听音频得到的带标点转写作语气提示，只往原标注里插标点。模型改动了原文的条目，把模型输出的标点按字对齐搬回原标注；每条以 。？！ 结尾；原标注的字、空格（首尾除外）和大小写不变。没有汉字的条目（英文句子、拼读字母）和标注为空的条目原样保留。文件与源 supervisions 条数、顺序相同，只换 text。试点 200 条人工参照上：WenetSpeech markF1 92.4、其他来源 88.9（老师 93.2 / 88.2，原 FireRedPunc 79.8）。本数据的条目与 wenetspeech（原始 L 标注）同序，标注不同的 244,507 条即 wenetspeech_disfluency，标点取自这两者的结果
- `wenetspeech_clean@train-punc-v1-20261102-final-v7-20261214`：wenetspeech_clean@train-punc-v1-20261102 的训练文本终版 v7：在 wenetspeech_clean@train-punc-v1-20261102-final-v6-20261201 上规则 10（复核队列改写，content-triage-v3）：wenetspeech_clean@clean-v3-triage-v1-20261214 的改写有 420,898 条在终版里，改 420,818 条（跳过 80 条：numbers_differ 74、final_v6_text_differs 6），按 audio-data-contract docs/reference/training-text.md（v7）。清洗时两个引擎一致、但和原标注不同的复核队列，按 amphiondata triage 规则只改开头结尾的字、虚词和语气词，且两个额外引擎（paraformer-zh、SenseVoiceSmall）都更接近候选；只差同音字的位置保留原标注的字。改写后的文本按规则 1 用标点学生模型重新加书面化标点（提示同当初加标点时的 Qwen3-ASR 转写），再做规则 5、7、9。终版 v6 文本已被规则 3、4 改过、或数字写法和 v6 不同的行跳过。原文本存进 custom.content_triage；其余字段、录音清单和音频照旧，引用起点版本的产物
- `wenetspeech_clean@train-punc-v1-20261102-final-v7-20261214-domainhw-v1-20261214`：wenetspeech_clean@train-punc-v1-20261102-final-v6-20261201-domainhw-v1-20261210 的领域热词标注换到训练文本终版 v7（wenetspeech_clean@train-punc-v1-20261102-final-v7-20261214）。选句规则不变，在 v7 文本上重做：5–30 秒的句子，去掉 v7 评测隔离名单（1,323 句），与 GigaSpeechBench Vertical-Domain 中文 12 个领域的全部 524 条原始录音（gsb_vd_zh、gsb_vd_zh_long 的来源）做文本隔离：10 字 n-gram 或 6–9 字整句包含即去掉，同一视频命中 3 句以上整段去掉（v7 文本下 1,836 句命中，34 个视频整段去掉）。只收旧版本标过的句子：旧版本 1,143,726 句里 1 句进了 v7 评测隔离名单、14 句改写后与 GSB 文本重合，不收；v7 下新符合条件、但旧版本没标的 299 句（主要是不再整段去掉的 2 个视频）也不收。标注（custom.hotwords、custom.domain、custom.hotword_labeling，Qwen3.8-27B）沿用旧版本，不重跑：v7 改了文字的 82,804 句只留仍原样出现在新文本里的热词（删 437 个，193 句因此没有热词，仍作无热词行保留），custom.hotword_labeling.text 仍是标注时看到的 v6 文本；文本没变的句子与旧版本逐字节相同。1,143,711 句中 646,866 句有热词（1,265.1 小时，105.6 万个词）。录音沿用父版本，不复制音频
- `wenetspeech_clean@train-punc-v1-20261102-final-v7-20261214-hwconf-v1-20261214`：wenetspeech_clean@train-punc-v1-20261102-final-v7-20261214 口语录音里有热词的行（198,118 条，270.27 h）的热词训练版本。选句：按录音统计含语气词或口头禅（啊、呃、嗯、吧、呢、就是、然后、那个等）的句子占比，取占比不低于 0.3 的录音（播客、访谈、热线、影视对白，不含新闻播报和朗读），每段录音最多 100 句、每句至少 10 个汉字，随机取 1,000,000 句送标；文本沿用父版本（保留语气词和数字写法，不书面化），v6 的评测隔离名单里的行不选。热词：Qwen3.8-27B 用 amphiondata 的 extract_hotword 提示词抽取（12 句一请求，不复核，同 hotwords-v1），只保留文本里出现的词，198,118 句有热词。热词是在 wenetspeech_clean@train-punc-v1-20261102-final-v6-20261201 的文本上标的；父版本改了文字的 42,095 行沿用原标注，只留仍原样出现在新文本里的词（69 个词不再出现，46 行因此没有热词、不收；labels/hotword-labels.jsonl.gz 里这些行的 hotwords 也只列新文本里的词，extracted 是模型原始输出）。父版本评测隔离名单里的行不收（0 行）。metadata.confusable_hotwords 是两类干扰词，metadata.confusable_kinds 标明类别和来源，metadata.confusable_targets 记它模仿的词： (a) 热词的近似词（sound / neighbor），每个热词最多 3 个，542,439 个；(b) 句中非热词片段的近似词（span_sound / span_neighbor），片段是按 jieba 词典最大匹配切出的 2–4 字词（去掉最常用的 300 个词和含虚词字的词），每句最多 3 个片段、每个片段 1 个（从最近的 3 个里随机取），386,986 个。两类候选都是术语而不是普通词：sound 为拼音近似的训练热词（各训练集热词标注里至少出现在两行的词，77,654 个；同音不同字保留，声调、平翘舌、前后鼻音、n/l 按代价计），neighbor 为检索器文本近邻表 zh.tsv。规则删去评测正确词 41,369 个、文字混杂 6,985 个、只差简繁写法的 6 个、只差标点空格大小写的 4 个、互相包含的 55,444 个、缩写 11,366 个；LLM 判为同指或同义的 10,188 个、同一个词换形式的 8,689 个、不是真实词的 67,819 个，没判过的 329,563 个不用（候选次数）。逐行再删与本行热词相同或出现在本行文本里的。评测正确词（hotword_bench 中文各 split（v1/v2/v3，含 SpeechIO）、ts_asr_hotwords、ts_benchmark_hotword_labels、tdtech_customer_bench（客户热词与警务词表）、RAG-ASR CV 中文端到端 hotwords_real）不进候选，重叠 0。录音不复制，audio_index 指向父版本的源文件。open-audio-llm-b2 第十轮热词抗干扰实验（Flow AF-474）要求。质检与 20 条样例见 qc.yaml
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`wenetspeech_clean@train-punc-v1-20261102-final-v6-20261201`（COS：没有）、`wenetspeech_clean@train-punc-v1-20261102-final-v6-20261201-domainhw-v1-20261210`（COS：没有）、`wenetspeech_clean@train-punc-v1-20261102-final-v6-20261201-hwconf-v1-20261207`（COS：没有）

### wenetspeech4tts

WenetSpeech 筛出的中文 TTS 语音

语言：zh · 任务：语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [wenetspeech4tts@icefall-20260908](../../catalog/icefall_runtime.yaml#L713) | 7,232.2 | 已登记 | 快照 20260914 |
| [wenetspeech4tts@legacy-20260804](../../catalog/icefall_base.yaml#L586) | 7,232.2 | 已登记 | 快照 20260914 |
| [wenetspeech4tts@tts-unified-v0.1](../../catalog/tts_unified.yaml#L1511) | 7,232.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/wenetspeech4tts/`、`amphion-tts-data-1373259071:WenetSpeech4TTS/`（原始数据） |
| [wenetspeech4tts@legacy-20260804](../../catalog/icefall_base.yaml#L586) | 7,700.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 快照 20260914 |

- `wenetspeech4tts@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等
- 含派生版本（与源数据可能重叠）

### wenetspeech_chuan

川渝方言网络语音（WenetSpeech-Chuan）

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [wenetspeech_chuan@clean-qwen3-asr-v1-20261023](../../catalog/wenetspeech_chuan_clean.yaml#L2) | 7,075.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_chuan/` |
| [wenetspeech_chuan@eval-20261012](../../catalog/zh_asr_eval.yaml#L103) | 9.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_chuan/` |
| [wenetspeech_chuan@extracted-20261021](../../catalog/wenetspeech_chuan_extracted.yaml#L2) | 10,259.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_chuan/` |
| [wenetspeech_chuan@icefall-20260908](../../catalog/icefall_runtime.yaml#L934) | 10,259.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_dialects/` |
| [wenetspeech_chuan@legacy-20260804](../../catalog/icefall_base.yaml#L625) | 10,259.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_dialects/` |
| [wenetspeech_chuan@listening-review-v1-20261026](../../catalog/listening_review.yaml#L905) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_chuan/` |
| [wenetspeech_chuan@qwen3-asr-full-v1-20261023](../../catalog/wenetspeech_chuan_qwen.yaml#L1) | 10,209.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_chuan/` |

- `wenetspeech_chuan@clean-qwen3-asr-v1-20261023`：WenetSpeech-Chuan 训练集（4,938,701 条 / 10,259.6 h）是机器标注，不带置信度。 用共享的 Qwen3-ASR-1.7B 逐条转写，按 SpeechIO TextNorm 算与原标注的字错误率（Qwen 在 WSC-Eval 上自身 12.1 / 21.1）， 保留错误率 < 30% 的 3,277,696 条 / 7,075.7 h（69.3%），原标注不改，不拿 Qwen 的文字替换。 规则经 6 轮听审（60 条 1–10 秒片段，每类 20 条）确定：Qwen 空输出的 20 条中 17 条没有人声； Qwen 输出 ≥ 原标注 2 倍的 20 条原标注全不可用（多人只标一人、漏标语音、音乐、人声太轻太远）； 错误率 30–100% 的 20 条中原标注对的只有 3 条。 错误率 ≥ 100% 的其余条目（333.8 h）和原标注规范化后为空的（103.7 h）未听审，按用户决定一并不用；超过约 157 秒、服务拒收的 795 条 / 50.0 h 未核对，也不在本版本内。 问题集中在 cut id 前缀 01316 的子来源（5,383 h，保留 55.3%）；cq*、sc* 等其余来源保留 79–88%
- `wenetspeech_chuan@extracted-20261021`：WenetSpeech-Chuan 训练集的 4,938,701 个音频从 DATA-TTS 的大 tar 中按字节范围取出，存为单个 wav，共 1.18 TB。 8 卡训练按 tar 偏移读音频时数据加载跟不上（约 1.7 秒/步），改读单文件后约 0.69 秒/步。 随机抽 550 条与 dd 读取结果逐字节相同
- `wenetspeech_chuan@listening-review-v1-20261026`：wenetspeech_chuan@extracted-20261021 中被人工听审过的 60 条数据行（父版本数据行原样照抄，录音和音频索引沿用父版本），每行的 metadata.listening_review（Lhotse custom.listening_review）是关于这条记录的听审答案列表：问题、选项、回答、备注、回答日期、听审名称、片段起止和选项含义（resolved_to）。共 60 条答案（wenetspeech-chuan-qwen-diff-20261024 10 条、wenetspeech-chuan-qwen-diff-20261025 10 条、wenetspeech-chuan-qwen-diff-20261026 10 条、wenetspeech-chuan-qwen-diff-20261027 10 条、wenetspeech-chuan-qwen-diff-20261028 10 条、wenetspeech-chuan-qwen-diff-20261029 10 条），60 条已挂到数据行。证据文件 listening_review.jsonl.gz 含该版本全部答案。只含被听过的记录，不是完整数据版本，不用于训练。脚本 scripts/label_registration/register_listening_review.py
- `wenetspeech_chuan@qwen3-asr-full-v1-20261023`：wenetspeech_chuan@icefall-20260908 里WenetSpeech-Chuan 川渝方言训练集的全部可转写条目（4,937,906 条 / 10209.5 h），原标注（机器标注，不带置信度）一字不改；每条加 custom.qwen_asr：共享的 Qwen3-ASR-1.7B 的转写（hypothesis）、Qwen 报告的语种（language）和与原标注的字错误率（SpeechIO TextNorm，按字，ref_tokens / hyp_tokens / errors / cer 百分数；原标注规范化后为空时 cer 为空）。整体 CER 21.47 %，Qwen 在 WSC-Eval Easy / Hard 上自身 CER 为 12.1 / 21.1；Qwen 空输出 223,268 条。源 4,938,701 条里 795 条（50.0 h，超过约 157 s，服务拒收）没有转写，不在本版本内。原标注里有多人只标一人、漏标语音、音乐、人声太轻太远的条目，CER 高不等于 Qwen 错；已听审的规则见 wenetspeech_chuan@clean-qwen3-asr-v1-20261023。录音沿用父版本，不复制音频。脚本 scripts/wenetspeech_qwen/
- 含派生版本（与源数据可能重叠）

### wenetspeech_diarize

WenetSpeech 长音频的说话人日志伪标签

语言：zh · 任务：diarization、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [wenetspeech_diarize@listening-review-v1-20261012](../../catalog/listening_review.yaml#L957) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_diarize/` |
| [wenetspeech_diarize@moss-transcribe-diarize-0.9B](../../catalog/wenetspeech_diarize.yaml#L2) | — | 未登记 | 没有 |
| [wenetspeech_diarize@teacher-labels-v1-20261012](../../catalog/diarization_raw_wenetspeech-l.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_diarize/` |

- `wenetspeech_diarize@listening-review-v1-20261012`：wenetspeech_diarize@moss-transcribe-diarize-0.9B 中被人工听审过的 0 条数据行（父版本数据行原样照抄，录音和音频索引沿用父版本），每行的 metadata.listening_review（Lhotse custom.listening_review）是关于这条记录的听审答案列表：问题、选项、回答、备注、回答日期、听审名称、片段起止和选项含义（resolved_to）。共 7 条答案（listen-review-20261012 7 条），0 条已挂到数据行。其中 7 条没有记录 ID 或记录不在父版本数据行里，无法挂到行上，只在证据文件里。证据文件 listening_review.jsonl.gz 含该版本全部答案。只含被听过的记录，不是完整数据版本，不用于训练。脚本 scripts/label_registration/register_listening_review.py
- `wenetspeech_diarize@moss-transcribe-diarize-0.9B`：WenetSpeech L 训练集原始长音频（≥120 秒，51,358 条 / 22,174 h）的说话人日志伪标签，流程同 emilia2_zh_dialogue_diarize： 本地 MOSS-Transcribe-Diarize 0.9B 整条打说话人和文本，粗筛多人录音（≥2 人且每人 ≥5 秒，保留 37,153 条 / 19,970.4 h）， 在停顿处切 30–120 秒窗口，Qwen3-ASR 整窗识别，文字差异 ≤ 15% 的窗口整体保留（607,243 个 / 17,185.5 h，丢 2,754 h，主要是 text_check_mismatch 2,330.8 h）。 WenetSpeech 没有带说话人的上游标注，不做说话人检查。按试跑（以 MOSS Pro 为参照）与听审的方案 B 分两个划分： train_120s 是本地 MOSS 判为 2 人的窗口（170,418 个 / 4,626.3 h，试跑好窗口约 91%），作为主数据； train_120s_lowconf 是其余窗口（1 人 2,300.3 h、3 人 3,502.1 h、4 人以上 6,756.8 h；试跑好窗口 54–74%），不并入主数据，按需选用。 音频直接引用 wenetspeech@legacy-20260804 的原始 opus，记录按 cut_id + start/duration 引用。试跑、听审、被拒样本见 run_dir README
- `wenetspeech_diarize@teacher-labels-v1-20261012`：占位登记，未完成，不转正、不进训练：WenetSpeech L 长音频（≥120 秒，51,358 条 / 22,174 h）的说话人日志伪标签。2026-10-14 用户决定停止全量打标，只保留前 41 批（共 52 批）的整条本机 MOSS-Transcribe-Diarize 0.9B 标注和粗筛结果，Qwen3-ASR 整窗核对 b000–b040 都做完，但不并入训练、不发布为可用训练版本；是否改为定向打标要看音色相近数据的效果再定。train_supervisions_windows_0：通过整窗核对的 398,633 个窗口（11,275 h）的片段，共 12,640,449 条 Lhotse supervision，说话人为 <录音>#S<编号>，custom.window_check 记窗口和字错误率；window_check_records：全部 454,358 个窗口的核对结果（含被拒窗口和原因、Qwen3-ASR 的 check_text）；local_moss_records：41,000 条录音的整条标注；qwen3_asr_window_records：Qwen3-ASR 整窗识别；pilot_*：试跑 100 条录音的本地标注和 MOSS Pro 对 300 个窗口片段的标注（用于定门槛）。已知局限：WenetSpeech 没有带说话人的上游标注，做不了说话人检查；试跑中好窗口比例 71%，不合格窗口多半是说话人分错，文字核对管不住。录音沿用 wenetspeech@legacy-20260804 train_rec_0。未登记：逐块原始响应 raw/、window-plan、远端对齐检查 remote-compare。脚本 scripts/diarization_raw_labels/register_raw_labels.py

### wenetspeech_disfluency

WenetSpeech L 保留口语不流利词的转写

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [wenetspeech_disfluency@icefall-20260908](../../catalog/icefall_runtime.yaml#L680) | 182.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech/` |
| [wenetspeech_disfluency@punc-written-v1-20261029](../../catalog/zh_punc_written_v1.yaml#L727) | 182.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_disfluency/` |

- `wenetspeech_disfluency@punc-written-v1-20261029`：wenetspeech_disfluency@icefall-20260908 训练集原标注加书面化标点（GB/T 15834，逗号从紧）：微调后的 Qwen3-4B（Qwen3.8-27B 的 9.6 万条输出蒸馏）以 Qwen3-ASR-1.7B 听音频得到的带标点转写作语气提示，只往原标注里插标点。模型改动了原文的条目，把模型输出的标点按字对齐搬回原标注；每条以 。？！ 结尾；原标注的字、空格（首尾除外）和大小写不变。没有汉字的条目（英文句子、拼读字母）和标注为空的条目原样保留。文件与源 supervisions 条数、顺序相同，只换 text。试点 200 条人工参照上：WenetSpeech markF1 92.4、其他来源 88.9（老师 93.2 / 88.2，原 FireRedPunc 79.8）
- 含派生版本（与源数据可能重叠）

### wenetspeech_podcast

WenetSpeech L 中的播客部分

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [wenetspeech_podcast@l-20261014](../../catalog/amphionasr_v4.yaml#L3735) | 3,892.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_podcast/` |
| [wenetspeech_podcast@l-20261014-ctxclean-20261110](../../catalog/context_correction_clean_zh.yaml#L675) | 3,840.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_podcast/` |

- `wenetspeech_podcast@l-20261014`：WenetSpeech L 集按录音路径分成 YouTube 或 podcast。这是全集，不是 replay 的 3000 小时抽样
- `wenetspeech_podcast@l-20261014-ctxclean-20261110`：在 wenetspeech_podcast@l-20261014 上做的上下文纠偏清洗：说话人讲字怎么写（组词、拆字、偏旁、否定对比）而标注写成同音别字的， 按说明改正；拿不准的窗口整窗去掉；context_correction_zh 评测用过的录音整条去掉。判定依据见 context_correction_clean_zh@v1-20261110。 改正抽检 45 段文本，明确改错 2 段、改后仍矛盾或存疑 4 段，均已改判为隔离；未抽到的改正估计约 4% 改错
- 含派生版本（与源数据可能重叠）

### wenetspeech_wu

吴语网络语音（WenetSpeech-Wu）

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [wenetspeech_wu@icefall-20260908](../../catalog/icefall_runtime.yaml#L958) | 8,740.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_dialects/` |
| [wenetspeech_wu@legacy-20260804](../../catalog/icefall_base.yaml#L650) | 8,740.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_dialects/` |
| [wenetspeech_wu@qwen3-asr-pilot-v1-20261025](../../catalog/wenetspeech_wu_qwen.yaml#L1) | 4.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_wu/` |
| [wenetspeech_wu@stepaudio2-wu-asr-full-v1-20261109](../../catalog/wenetspeech_wu_step.yaml#L61) | 8,740.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_wu/` |
| [wenetspeech_wu@stepaudio2-wu-asr-v1-20261109](../../catalog/wenetspeech_wu_step.yaml#L1) | 6,804.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_wu/` |

- `wenetspeech_wu@qwen3-asr-pilot-v1-20261025`：wenetspeech_wu@icefall-20260908 里WenetSpeech-Wu 吴语训练集的随机抽样（2,000 条 / 4.1 h），原标注（吴语写法的机器标注，带置信度和普通话译文）一字不改；每条加 custom.qwen_asr：共享的 Qwen3-ASR-1.7B 的转写（hypothesis）、Qwen 报告的语种（language）和与原标注的字错误率（SpeechIO TextNorm，按字，ref_tokens / hyp_tokens / errors / cer 百分数；原标注规范化后为空时 cer 为空）。整体 CER 35.84 %，Qwen 在 WenetSpeech-Wu-Bench 上自身 CER 为 24.2；Qwen 空输出 0 条。试跑：从 wenetspeech_wu@icefall-20260908 训练集按种子 42 随机抽 2000 条，不是全量，整体 CER 35.8 %，不可用于训练。两边文字都很乱，核对价值低。录音沿用父版本，不复制音频。脚本 scripts/wenetspeech_qwen/
- `wenetspeech_wu@stepaudio2-wu-asr-full-v1-20261109`：wenetspeech_wu@icefall-20260908 里 WenetSpeech-Wu 吴语训练集的全部条目（4,241,226 条 / 8740.7 h），原标注（吴语写法的机器标注，带置信度和普通话译文）一字不改；每条 supervision 加 custom.step_audio2_asr：Step-Audio2-Wu-ASR（ASLP-lab 在 Step-Audio-2-mini 上微调的吴语 ASR，贪心解码）的转写（hypothesis）、是否达到生成上限被截断（truncated，多为重复输出）和与原标注的字错误率（SpeechIO TextNorm，按字，ref_tokens / hyp_tokens / errors / cer 百分数；原标注规范化后为空时 cer 为空）。整体 CER 16.20 %，Step 在 WenetSpeech-Wu-Bench 抽样 1,000 条上自身 CER 为 12.3（Qwen3-ASR 24.2）；空输出 5,292 条，截断 5,121 条。Step-Audio2-Wu-ASR 在 WenetSpeech-Wu 上训练过，与原标注的一致程度可能偏高。误杀按 Wu-Bench 人工标注估计：Wu-Bench 上 Step 自身落到 CER ≥ 30 % 的时长占 8.4 %，训练集为 22.2 %，据此被丢的部分约 38 % 其实标注是对的（偏粗，可能高估）；分歧集中在原标注低置信度的条目。录音沿用父版本，不复制音频。脚本 scripts/wenetspeech_wu_step/
- `wenetspeech_wu@stepaudio2-wu-asr-v1-20261109`：WenetSpeech-Wu 吴语训练集（wenetspeech_wu@icefall-20260908）用 Step-Audio2-Wu-ASR 逐条核对后保留的部分：原标注规范化后非空、生成未截断且字错误率 < 30 % 的 3,281,389 条 / 6804.5 h（占全部时长的 77.8 %）。原标注不改，不拿 Step 的文字替换。每行的 custom.step_audio2_asr 与 wenetspeech_wu@stepaudio2-wu-asr-full-v1-20261109 中相同；被去掉的条目和全部转写见该版本。Step-Audio2-Wu-ASR 在 WenetSpeech-Wu 上训练过，与原标注的一致程度可能偏高。误杀按 Wu-Bench 人工标注估计：Wu-Bench 上 Step 自身落到 CER ≥ 30 % 的时长占 8.4 %，训练集为 22.2 %，据此被丢的部分约 38 % 其实标注是对的（偏粗，可能高估）；分歧集中在原标注低置信度的条目。录音沿用父版本，不复制音频。脚本 scripts/wenetspeech_wu_step/
- 含派生版本（与源数据可能重叠）

### wenetspeech_wu_bench

吴语多任务评测集（WenetSpeech-Wu-Bench）

语言：zh · 任务：语音识别、语音翻译、语音情感识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [wenetspeech_wu_bench@hf-36f67e0276ce](../../catalog/wenetspeech_wu_bench.yaml#L1) | 9.8 | 已登记 | 没有 |

- `wenetspeech_wu_bench@hf-36f67e0276ce`：西工大 ASLP 随 WenetSpeech-Wu 发布的人工整理吴语评测集（总时长只计 ASR 子集和 TTS 提示音频，其余子集的音频取自 ASR 子集，登记为它的子划分）：ASR 4,851 句 9.75 小时（上海话、苏州话及与普通话混说）， 吴语到普通话翻译 3,000 句，情感 1,000 句，性别 3,000 句，年龄 1,500 句，均为 16 kHz 单声道、Parquet 内嵌 WAV； 另有 TTS 与 instruct TTS 的测试文本和提示音频。翻译、情感、性别、年龄子集的源句全部取自 ASR 子集（部分再切成更短片段，ID 带 _seg 后缀），不是独立的录音。 与本项目 wenetspeech_wu 训练数据的关系：评测句本身不在训练集里，但 ASR 的 4,851 句来自 2,979 段长录音，其中 4,850 句 所在录音的其他片段在 wenetspeech_wu@stepaudio2-wu-asr-full-v1-20261109 的训练切片里（共 573,287 条、1,174.4 小时， 占训练 8,740.7 小时的 13%），说话人和话题与训练集重叠，用 WenetSpeech-Wu 训练过的模型在这里的成绩会偏乐观。 Apache-2.0

### wenetspeech_youtube

WenetSpeech L 中的 YouTube 部分

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [wenetspeech_youtube@l-20261014](../../catalog/amphionasr_v4.yaml#L3787) | 6,113.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_youtube/` |
| [wenetspeech_youtube@l-20261014-ctxclean-20261110](../../catalog/context_correction_clean_zh.yaml#L1818) | 6,112.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_youtube/` |

- `wenetspeech_youtube@l-20261014`：WenetSpeech L 集按录音路径分成 YouTube 或 podcast。这是全集，不是 replay 的 3000 小时抽样
- `wenetspeech_youtube@l-20261014-ctxclean-20261110`：在 wenetspeech_youtube@l-20261014 上做的上下文纠偏清洗：说话人讲字怎么写（组词、拆字、偏旁、否定对比）而标注写成同音别字的，按说明改正；拿不准的窗口整窗去掉。判定依据见 context_correction_clean_zh@v1-20261110。标注是机器转写；隔离里约 6 成是误杀（多为字谜和照实写的结构说明），总量 0.55 h；2026-11-12 捞回 86 段，仍去掉 630 段（0.49 h）
- 含派生版本（与源数据可能重叠）

### wenetspeech_yue_all

粤语网络语音（WenetSpeech-Yue）；含清洗版

语言：yue · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [wenetspeech_yue@clean-qwen3-asr-full-v1-20261024](../../catalog/wenetspeech_yue_clean.yaml#L69) | 4,333.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_yue/` |
| [wenetspeech_yue@clean-qwen3-asr-v1-20261024](../../catalog/wenetspeech_yue_clean.yaml#L2) | 4,324.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_yue/` |
| [wenetspeech_yue@icefall-20260908](../../catalog/icefall_runtime.yaml#L2402) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS/WenetSpeech-Yue/data/manifests/` |
| [wenetspeech_yue@legacy-20260804](../../catalog/icefall_base.yaml#L2009) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS/WenetSpeech-Yue/data/manifests/` |
| [wenetspeech_yue@nonclean-qwen3-asr-full-v1-20261025](../../catalog/wenetspeech_yue_nonclean.yaml#L69) | 17,373.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_yue/` |
| [wenetspeech_yue@nonclean-qwen3-asr-v1-20261025](../../catalog/wenetspeech_yue_nonclean.yaml#L1) | 15,909.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wenetspeech_yue/` |
| [wenetspeech_yue_all@icefall-20260908](../../catalog/icefall_runtime.yaml#L2459) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS/WenetSpeech-Yue/data/manifests/` |
| [wenetspeech_yue_all@legacy-20260804](../../catalog/icefall_base.yaml#L2067) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS/WenetSpeech-Yue/data/manifests/` |

- `wenetspeech_yue@clean-qwen3-asr-full-v1-20261024`：wenetspeech_yue@icefall-20260908 里WenetSpeech-Yue 粤语训练集 clean 部分的全部可转写条目（1,244,949 条 / 4333.1 h），原标注（发布方多系统融合（ROVER）的机器标注，每条置信度 ≥ 0.9）一字不改；每条加 custom.qwen_asr：共享的 Qwen3-ASR-1.7B 的转写（hypothesis）、Qwen 报告的语种（language）和与原标注的字错误率（SpeechIO TextNorm，按字，ref_tokens / hyp_tokens / errors / cer 百分数；原标注规范化后为空时 cer 为空）。整体 CER 6.15 %，Qwen 在 WSYue-ASR-eval short 上自身 CER 为 6.2；Qwen 空输出 1 条。粤语保留规则沿用川渝（CER < 30 %），未单独听审。录音沿用父版本，不复制音频。脚本 scripts/wenetspeech_qwen/
- `wenetspeech_yue@clean-qwen3-asr-v1-20261024`：WenetSpeech-Yue 粤语训练集 clean 部分（wenetspeech_yue@icefall-20260908）用 Qwen3-ASR-1.7B 逐条核对后保留的部分：原标注规范化后非空且与 Qwen 的字错误率 < 30 % 的 1,240,512 条 / 4324.5 h（占可转写 1,244,949 条的 99.6 %），规则同 wenetspeech_chuan@clean-qwen3-asr-v1-20261023；原标注不改，不拿 Qwen 的文字替换。每行保留 custom.qwen_asr（Qwen 转写、语种、CER），与 wenetspeech_yue@clean-qwen3-asr-full-v1-20261024 中的相同；被去掉的条目和全部转写见 wenetspeech_yue@clean-qwen3-asr-full-v1-20261024。粤语保留规则沿用川渝（CER < 30 %），未单独听审。录音沿用父版本，不复制音频。脚本 scripts/wenetspeech_qwen/
- `wenetspeech_yue@nonclean-qwen3-asr-full-v1-20261025`：wenetspeech_yue_all@icefall-20260908 里WenetSpeech-Yue 粤语训练集里 clean 以外的部分的全部可转写条目（5,592,487 条 / 17373.9 h），原标注（发布方多系统融合（ROVER）的机器标注，置信度 0.6–1.0）一字不改；每条加 custom.qwen_asr：共享的 Qwen3-ASR-1.7B 的转写（hypothesis）、Qwen 报告的语种（language）和与原标注的字错误率（SpeechIO TextNorm，按字，ref_tokens / hyp_tokens / errors / cer 百分数；原标注规范化后为空时 cer 为空）。整体 CER 13.49 %，Qwen 在 WSYue-ASR-eval short 上自身 CER 为 6.2；试跑 2,000 条整体 13.2%，置信度越低差异越大；Qwen 空输出 2,582 条。粤语保留规则沿用川渝（CER < 30 %），未单独听审。录音沿用父版本，不复制音频。脚本 scripts/wenetspeech_qwen/
- `wenetspeech_yue@nonclean-qwen3-asr-v1-20261025`：WenetSpeech-Yue 粤语训练集里 clean 以外的部分（wenetspeech_yue_all@icefall-20260908）用 Qwen3-ASR-1.7B 逐条核对后保留的部分：原标注规范化后非空且与 Qwen 的字错误率 < 30 % 的 5,049,806 条 / 15909.1 h（占可转写 5,592,487 条的 90.3 %），规则同 wenetspeech_chuan@clean-qwen3-asr-v1-20261023；原标注不改，不拿 Qwen 的文字替换。每行保留 custom.qwen_asr（Qwen 转写、语种、CER），与 wenetspeech_yue@nonclean-qwen3-asr-full-v1-20261025 中的相同；被去掉的条目和全部转写见 wenetspeech_yue@nonclean-qwen3-asr-full-v1-20261025。粤语保留规则沿用川渝（CER < 30 %），未单独听审。录音沿用父版本，不复制音频。脚本 scripts/wenetspeech_qwen/
- 含派生版本（与源数据可能重叠）

### wildelder

真实场景中文老年人语音（WildElder）

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [wildelder@hf-643c4fb5c6e2](../../catalog/wildelder.yaml#L1) | 33.7 | 已登记 | 没有 |

- `wildelder@hf-643c4fb5c6e2`：南开大学（NKU-HLT）发布的中文老年人真实场景语音：从网络视频（9 个视频博主频道和 7 组 YouTube 视频，目录名有养老院、北京、上海知青、 华侨等主题）中切出老人说话片段并人工转写，共 23,700 句、33.7 小时，16 kHz 单声道 WAV，平均约 5 秒。train/dev/test 按视频划分， 三者之间没有重复视频，但 dev 和 test 只来自 9 个博主频道和两组养老院视频，这 11 个来源在 train 里也都有，同一位老人可能出现在 不同划分中。data_split 下是 Kaldi 风格 wav.scp 和 text（wav.scp 路径带 WildElder/ 前缀，读取时要去掉）；每个 WAV 旁有同名 txt 转写，根目录 train/validation/test.csv 是给 HF 预览用的同一份清单。test/wav.scp 比 text 多一条没有转写的条目。 许可证标为 CC BY-NC-SA 4.0；数据卡同时说明音频取自第三方平台，版权归原权利人，只供学术研究和内部测试，不授权再分发或商用

### zh_first_char_quiet

首词偏轻、后接停顿的中文识别评测集

语言：zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [zh_first_char_quiet@eval-v2-20261201](../../catalog/zh_first_char_quiet.yaml#L275) | 2.1 | 已登记 | 没有 |
| [zh_first_char_quiet@train-v2-20261201](../../catalog/zh_first_char_quiet.yaml#L189) | 23.9 | 已登记 | 没有 |

- `zh_first_char_quiet@eval-v2-20261201`：首词偏轻、后接停顿的中文识别评测集，205 句 × 5 档 = 1,025 条、2.1 小时。警务 TTS 测试集和开发集里以“喂，”“收到，”“您好，”这类短词加逗号开头、首词后有停顿、没在训练文本出现过的句子，同一句分别降 0/6/12/18/24 dB（0 dB 即原音频），标注不变；每句降 24 dB 后首词仍比底噪高至少 10 dB。按 custom.base_id 配对比较各档首词是否保留。不用于训练
- `zh_first_char_quiet@train-v2-20261201`：首词偏轻、后接停顿的中文识别训练数据，19,998 条、23.9 小时。标注以“好，”“喂，”“老何，”这类 1–2 个字的词加逗号开头、对齐后首词和下一个字之间有至少 80 ms 且比首词轻 10 dB 以上的停顿，只把首词降 6–24 dB（每 2 dB 一档、各档条数相同），标注不变；降完后首词仍比该条底噪高至少 10 dB。和下游 FourHz 样本“八，今天……”同一结构
- 已并入的旧版本：`zh_first_char_quiet@eval-v1-20261201`（COS：没有）、`zh_first_char_quiet@train-v1-20261201`（COS：没有）

## 混合语言及多语数据

### BAAI/CS-Dialogue long_wav (ModelScope master)

中英语码转换双人对话（CS-Dialogue）

语言：en、zh、zh-en · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [cs_dialogue@clean-dual-qwen-moss-v1-20261009](../../catalog/zh_source_clean_20261009.yaml#L664) | 30.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/cs_dialogue/` |
| [cs_dialogue@icefall-20260908](../../catalog/icefall_runtime.yaml#L2054) | 46.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cs_dialogue/` |
| [cs_dialogue@legacy-20260804](../../catalog/icefall_base.yaml#L1649) | 46.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cs_dialogue/` |
| [cs_dialogue@long-mix-v1-20261010](../../catalog/zh_dialogue.yaml#L1) | 98.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/cs_dialogue/` |
| [cs_dialogue@punc-written-v1-20261029](../../catalog/zh_punc_written_v1.yaml#L411) | 30.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/cs_dialogue/` |

- `cs_dialogue@clean-dual-qwen-moss-v1-20261009`：cs_dialogue@icefall-20260908 的 train 监督片段，经 Qwen3-ASR-1.7B 与 MOSS-Transcribe-Diarize 双引擎一致性清洗（与 2026-10-08 的 primewords、aishell3、aidatatang、magicdata、magicdata_ramc 同一流程）；逐条写入 custom.clean（pass、reason、action、engine_status、两引擎各自和互相的 CER、MOSS 说话人段），不删除记录，读取时按 require_clean_pass 过滤。音频沿用源版本，不复制。规则 consensus-v6 / wenetspeech-faithful-v5：13992 条中 pass 13948、reject 44。少于 2 个字的 too_short 共 3265 条按规则不经引擎直接 pass。restore_disfluency 改写了 165 条的 text（原文留在 custom.original_text）；无标点清单另把 13986 条的标点和撇号去掉。引擎原始结果和复核清单在 evidence/。脚本 scripts/zh_source_clean/register_clean_dual.py
- `cs_dialogue@punc-written-v1-20261029`：cs_dialogue@icefall-20260908 训练集原标注加书面化标点（GB/T 15834，逗号从紧）：微调后的 Qwen3-4B（Qwen3.8-27B 的 9.6 万条输出蒸馏）以 Qwen3-ASR-1.7B 听音频得到的带标点转写作语气提示，只往原标注里插标点。模型改动了原文的条目，把模型输出的标点按字对齐搬回原标注；每条以 。？！ 结尾；原标注的字、空格（首尾除外）和大小写不变。没有汉字的条目（英文句子、拼读字母）和标注为空的条目原样保留。文件与源 supervisions 条数、顺序相同，只换 text。试点 200 条人工参照上：WenetSpeech markF1 92.4、其他来源 88.9（老师 93.2 / 88.2，原 FireRedPunc 79.8）。原标注自带的人工标点（每 100 字约 9.4 个）和 <FIL/>、<SPK/> 等标签：标点按新规范重加，标签原样保留，标点可能紧挨标签
- 含派生版本（与源数据可能重叠）

### ami

英文会议远场版（AMI SDM）；含轮流说话混合版

语言：en、zh · 任务：语音识别、说话人分段与归属、目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ami@diarization-benchmark-v1-20261021](../../catalog/diarization_benchmark.yaml#L206) | 11.8 | 已登记 | 没有 |
| [ami_sdm@asr-20261014](../../catalog/amphionasr_v4.yaml#L1219) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ami_sdm/` |
| [ami_sdm@asr-20261014-punc-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L2834) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ami_sdm/` |
| [ami_sdm@icefall-20260908](../../catalog/icefall_runtime.yaml#L2934) | 92.1 | 已登记：单远场麦克风标注片段 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/ami_sdm/` |
| [ami_sdm@turn-taking-20261014](../../catalog/amphionasr_v4.yaml#L871) | 259.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ami_sdm/` |
| [ami_sdm@turn-taking-20261014-utts](../../catalog/ts_window_utts.yaml#L228) | 45.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ami_sdm/` |
| [ami_sdm@turn-taking-20261014-utts-punc-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L1177) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ami_sdm/` |

- `ami@diarization-benchmark-v1-20261021`：Frozen local evaluation slice; audio and RTTM bytes copied unchanged. Not a claim of official release equivalence or training disjointness.
- `ami_sdm@asr-20261014`：会议普通转写。每条 supervision 一条，时长 0.5～30 秒，文本非空。多通道只取第 0 路
- `ami_sdm@asr-20261014-punc-20261102-final-v1-20261120`：ami_sdm@asr-20261014-punc-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ami_sdm@asr-20261014-punc-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ami_sdm@icefall-20260908`：标注片段时长，重叠语音或多麦克风可能重复计时。训练集缺少 2 场会议（134/136）
- `ami_sdm@turn-taking-20261014`：会议 turn-taking。整句拼成 2/3 人混合窗，时长 0.5～30 秒。注册音是窗外另一句，1～30 秒。有近场时远场:近场 = 3:1
- `ami_sdm@turn-taking-20261014-utts`：ami_sdm@turn-taking-20261014 的 train 划分（不含 eval/test），时间线取自 ami_sdm@icefall-20260908 的 train 人工标注。加 metadata.window_utts（窗口内每句的说话人与相对混合起点的起止，取自来源标注并截到窗口，截断的标 clipped）与同一命名空间的 metadata.target_speaker，供 open-audio-llm 帧级说话人活动标签（objective.ts_activity_weight）；其余字段不变，音频引用改指本版本，音频索引与原版逐行相同。正样本的目标语句与转写逐字一致（忽略空白和标点；窗口边缘截断的句子允许只转写一部分）才写时间线，负样本只有注册人确实不在窗口里说话才写；其余记录不写时间线（不出帧级标签）。负样本中注册人按标注其实在窗口内说话的记录 ID 列在 excluded-records-<split>.txt，训练配方用 exclude_records 排除。生成脚本 audio-data-contract scripts/ts_robust/add_window_utts.py，逐划分统计见 report.json
- `ami_sdm@turn-taking-20261014-utts-punc-20261102-final-v1-20261120`：ami_sdm@turn-taking-20261014-utts-punc-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ami_sdm@turn-taking-20261014-utts-punc-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`ami_sdm@asr-20261014-punc-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ami_sdm/`）、`ami_sdm@turn-taking-20261014-utts-punc-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ami_sdm/`）

### ascend

香港中英混说自然对话（ASCEND）

语言：en、zh · 任务：语音识别、语码转换语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ascend@clean-zhen-v1-20261117](../../catalog/zhen_cs_clean.yaml#L2) | 8.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ascend/` |
| [ascend@eval-zhen-v1-20261117](../../catalog/zh_en_codeswitch_eval.yaml#L93) | 0.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ascend/` |
| [ascend@hf-737e9800ae31](../../catalog/ascend.yaml#L1) | 10.6 | 已登记 | 没有 |

- `ascend@clean-zhen-v1-20261117`：ascend@hf-737e9800ae31 train 的中英混说清洗版本。音频解到本版本目录 audio/（16 kHz 单声道 PCM16，float 或多声道源转换），lhotse 清单在 manifests/；转写统一为 zhen-norm-v1（opencc 逐字繁转简，不做词汇替换；汉字之间、中英交界不留空格；英文单词之间一个空格；英文大小写保持源文本），原文存 custom.original_text。再用 Qwen3-ASR-1.7B 与 MOSS-Transcribe-Diarize 双引擎一致性清洗（与 TALCS、CS-Dialogue 的 clean-dual-qwen-moss-v1-20261009 同一组合和门槛），之后执行 zhen-post-v1 规则。逐条写入 custom.clean，不删除记录，读取时按 custom.clean.pass 过滤：9,869 句中 pass 9,340（8.1935 h）、reject 529。ASCEND 香港中英混说自然对话 train。post 规则丢弃 367 句含 [UNK] 的句子（标注员没听出的词，多为英文词，文本不完整）。英文多为小写。试跑抽检和规则依据见 run_dir 的 README
- `ascend@hf-737e9800ae31`：CAiRE 在香港录制的中英语码转换自然多轮对话，共 12,314 句、10.6 小时，16 kHz 单声道，专家转写。 每句标出语言（中文 6,139、英文 2,850、中英混说 3,325 句）、说话人、话题（教育、科技、人设、体育等）。train/validation/test 的说话人互不重叠（18/3/2 人），测试集只有 2 位说话人，结果方差会比较大。适合评测普通话-英语混说的真实对话识别。CC BY-SA 4.0
- 含派生版本（与源数据可能重叠）

### asr_1205_qc

—

语言：ar、en、es、zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [asr_1205_qc@asr-qc-scale-v1-20261226](../../catalog/asr_qc_scale_20261226.yaml#L1) | — | 未登记 | 没有 |

### asr_babble_bench

普通 ASR 背景人声评测集（中英），仅评测

语言：ar、en、es、id、ja、ko、pt、ru、th、zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [asr_babble_bench@ar-v1-20261127](../../catalog/asr_babble_bench.yaml#L1379) | 3.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_babble_bench/` |
| [asr_babble_bench@es-v1-20261111](../../catalog/asr_babble_bench.yaml#L1019) | 4.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_babble_bench/` |
| [asr_babble_bench@id-v1-20261203](../../catalog/asr_babble_bench.yaml#L2092) | 3.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_babble_bench/` |
| [asr_babble_bench@ja-v2-20261211](../../catalog/asr_babble_bench.yaml#L2450) | 3.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_babble_bench/` |
| [asr_babble_bench@ko-v1-20261203](../../catalog/asr_babble_bench.yaml#L2270) | 4.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_babble_bench/` |
| [asr_babble_bench@pt-v1-20261117](../../catalog/asr_babble_bench.yaml#L1199) | 3.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_babble_bench/` |
| [asr_babble_bench@ru-v1-20261203](../../catalog/asr_babble_bench.yaml#L1736) | 4.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_babble_bench/` |
| [asr_babble_bench@th-v1-20261203](../../catalog/asr_babble_bench.yaml#L1914) | 3.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_babble_bench/` |
| [asr_babble_bench@v1-20261023](../../catalog/asr_babble_bench.yaml#L1) | 10.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_babble_bench/` |
| [asr_babble_bench@v2-20261023](../../catalog/asr_babble_bench.yaml#L399) | 8.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_babble_bench/` |
| [asr_babble_bench@v3-20261104](../../catalog/asr_babble_bench.yaml#L757) | 1.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_babble_bench/` |

- `asr_babble_bench@ar-v1-20261127`：阿拉伯语普通 ASR 背景人声评测集（与西语版 es-v1-20261111、葡语版 pt-v1-20261117 同一做法，对应中英 v2-20261023 的背景人声切分，同一渲染函数与参数）： 只有阿拉伯语背景人声的片段（期望输出为空），以及一句话前后和说话时都有阿拉伯语背景人声的片段（与无背景人声的对照逐条配对）。 目标语音是 Common Voice 24.0 ar test 的一句话；背景人声由不进训练、也不与目标重叠的 Common Voice 24.0 ar dev（64 人）说话人在模拟房间里混成 （CV 24.0 ar 各划分说话人不重叠；阿拉伯语训练版本须去掉 dev / test 的说话人和句子，见 catalog/ar_eval_v1.yaml）。 只用于评测，不进训练。配方 scripts/asr_babble_bench/recipe-ar.yaml
- `asr_babble_bench@es-v1-20261111`：西班牙语普通 ASR 背景人声评测集（对应中英 v2-20261023 的背景人声切分，同一渲染函数与参数）：只有西语背景人声的片段（期望输出为空）， 以及一句话前后和说话时都有西语背景人声的片段（与无背景人声的对照逐条配对）。目标语音是 Common Voice es test 的一句话； 背景人声由不进训练、也不与目标重叠的 Common Voice es dev（约 3,200 人）和 MLS es dev / test（40 人）说话人在模拟房间里混成 （训练用的西语背景人声 babble_noise_train@es-v1-20261110 取自 CV es / MLS es 的 train）。只用于评测，不进训练。 配方 scripts/asr_babble_bench/recipe-es.yaml
- `asr_babble_bench@id-v1-20261203`：印尼语普通 ASR 背景人声评测集（与阿拉伯语版 ar-v1-20261127、西语版 es-v1-20261111、葡语版 pt-v1-20261117 同一做法，对应中英 v2-20261023 的背景人声切分，同一渲染函数与参数）： 只有印尼语背景人声的片段（期望输出为空），以及一句话前后和说话时都有印尼语背景人声的片段（与无背景人声的对照逐条配对）。 目标语音是 Common Voice 17.0 id test 的一句话；背景人声由不进训练、也不与目标重叠的 Common Voice 17.0 id dev（31 人） 说话人在模拟房间里混成 （印尼语训练版本须去掉这些说话人和句子，见 catalog/ml_eval_v1.yaml 与 ml-benchmarks-20261203/eval-speakers/id.txt）。 只用于评测，不进训练。配方 scripts/asr_babble_bench/recipe-id.yaml
- `asr_babble_bench@ja-v2-20261211`：asr_babble_bench@ja-v1-20261203 去掉 20 条有问题的记录：四句 Common Voice 日语目标句的录音没有念参考句（三句近乎静音，一句只念了开头），这四句在 clean 与四个背景人声列各出现一次。其余记录、ID、文本与音频不变（音频索引指向 ja-v1-20261203 的文件），可与 ja-v1-20261203 逐条对照；去掉的记录与原因见 dropped.jsonl。各划分统计按保留的记录重算。生成脚本 scripts/eval_audit/drop_records.py。原说明：日语普通 ASR 背景人声评测集（与阿拉伯语版 ar-v1-20261127、西语版 es-v1-20261111、葡语版 pt-v1-20261117 同一做法，对应中英 v2-20261023 的背景人声切分，同一渲染函数与参数）： 只有日语背景人声的片段（期望输出为空），以及一句话前后和说话时都有日语背景人声的片段（与无背景人声的对照逐条配对）。 目标语音是 Common Voice 24.0 ja test 的一句话；背景人声由不进训练、也不与目标重叠的 Common Voice 24.0 ja dev（1,137 人） 说话人在模拟房间里混成 （日语训练版本须去掉这些说话人和句子，见 catalog/ml_eval_v1.yaml 与 ml-benchmarks-20261203/eval-speakers/ja.txt）。 只用于评测，不进训练。配方 scripts/asr_babble_bench/recipe-ja.yaml
- `asr_babble_bench@ko-v1-20261203`：韩语普通 ASR 背景人声评测集（与阿拉伯语版 ar-v1-20261127、西语版 es-v1-20261111、葡语版 pt-v1-20261117 同一做法，对应中英 v2-20261023 的背景人声切分，同一渲染函数与参数）： 只有韩语背景人声的片段（期望输出为空），以及一句话前后和说话时都有韩语背景人声的片段（与无背景人声的对照逐条配对）。 目标语音是 Common Voice 24.0 ko test 与 Zeroth-Korean test 的一句话；背景人声由不进训练、也不与目标重叠的 Zeroth-Korean 留出的 105 人（zeroth_korean@ko-eval-v1-20261203 heldout，安静环境朗读新闻句子，整份留作评测；CV 24.0 ko dev 只有 9 人，凑不够 16–24 人的背景人声）说话人在模拟房间里混成 （韩语训练版本须去掉这些说话人和句子，见 catalog/ml_eval_v1.yaml 与 ml-benchmarks-20261203/eval-speakers/ko.txt）。 只用于评测，不进训练。配方 scripts/asr_babble_bench/recipe-ko.yaml
- `asr_babble_bench@pt-v1-20261117`：葡萄牙语普通 ASR 背景人声评测集（与西语版 es-v1-20261111 同一做法，对应中英 v2-20261023 的背景人声切分，同一渲染函数与参数）： 只有葡语背景人声的片段（期望输出为空），以及一句话前后和说话时都有葡语背景人声的片段（与无背景人声的对照逐条配对）。 目标语音是 Common Voice 27.0 pt test 的一句话；背景人声由不进训练、也不与目标重叠的 Common Voice 27.0 pt dev 和 MLS pt dev / test（20 人） 说话人在模拟房间里混成（葡语训练 common_voice_pt / mls_pt @pt-train-v1-20261117 只用 train，且与这些划分说话人、句子零重叠）。 只用于评测，不进训练。配方 scripts/asr_babble_bench/recipe-pt.yaml
- `asr_babble_bench@ru-v1-20261203`：俄语普通 ASR 背景人声评测集（与阿拉伯语版 ar-v1-20261127、西语版 es-v1-20261111、葡语版 pt-v1-20261117 同一做法，对应中英 v2-20261023 的背景人声切分，同一渲染函数与参数）： 只有俄语背景人声的片段（期望输出为空），以及一句话前后和说话时都有俄语背景人声的片段（与无背景人声的对照逐条配对）。 目标语音是 Common Voice 24.0 ru test 的一句话；背景人声由不进训练、也不与目标重叠的 Common Voice 24.0 ru dev（499 人） 说话人在模拟房间里混成 （俄语训练版本须去掉这些说话人和句子，见 catalog/ml_eval_v1.yaml 与 ml-benchmarks-20261203/eval-speakers/ru.txt）。 只用于评测，不进训练。配方 scripts/asr_babble_bench/recipe-ru.yaml
- `asr_babble_bench@th-v1-20261203`：泰语普通 ASR 背景人声评测集（与阿拉伯语版 ar-v1-20261127、西语版 es-v1-20261111、葡语版 pt-v1-20261117 同一做法，对应中英 v2-20261023 的背景人声切分，同一渲染函数与参数）： 只有泰语背景人声的片段（期望输出为空），以及一句话前后和说话时都有泰语背景人声的片段（与无背景人声的对照逐条配对）。 目标语音是 Common Voice 17.0 th test 的一句话；背景人声由不进训练、也不与目标重叠的 Common Voice 17.0 th dev（1,754 人） 说话人在模拟房间里混成 （泰语训练版本须去掉这些说话人和句子，见 catalog/ml_eval_v1.yaml 与 ml-benchmarks-20261203/eval-speakers/th.txt）。 只用于评测，不进训练。配方 scripts/asr_babble_bench/recipe-th.yaml
- `asr_babble_bench@v1-20261023`：普通 ASR 背景人声评测集：只有背景人声的片段（合成的中文、英文背景人声和真实录音的人群声，期望输出为空），以及一句话前后和说话时都有背景人声的片段（与无背景人声的对照逐条配对）。合成背景人声由不进训练、也不与目标语音重叠的 test/dev 说话人混成。只用于评测，不进训练。配方 scripts/asr_babble_bench/recipe.yaml
- `asr_babble_bench@v2-20261023`：普通 ASR 背景人声评测集：只有背景人声的片段（合成的中文、英文背景人声和真实录音的人群声，期望输出为空），以及一句话前后和说话时都有背景人声的片段（与无背景人声的对照逐条配对）。合成背景人声由不进训练、也不与目标语音重叠的 test/dev 说话人在模拟房间里混成。只用于评测，不进训练。配方 scripts/asr_babble_bench/recipe.yaml
- `asr_babble_bench@v3-20261104`：普通 ASR 空白 / 非人声评测切分（参考全部为空，看误输出率）：鼎桥设备真实录音里三个说话人老师（local-moss, moss-pro, ali）都判为无人说话、FSMN-VAD 也未检出语音的区间（按时长分四档，原电平）；合成的近静音、底噪、50 Hz 电流嗡声；FSD50K 评测划分的稳态噪声、突发声、咳嗽呼吸（不含人声和音乐）；0.3–1.5 秒混合短片段。自动质检隔离 301 条（tdtech-quarantine），未发起人工听审。只用于评测，不进训练。配方 scripts/asr_babble_bench/recipe-blank.yaml；原 16 个背景人声切分仍在 v2-20261023
- 已并入的旧版本：`asr_babble_bench@ja-v1-20261203`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_babble_bench/`）

### asr_babble_speech_pool

带房间背景人声的中英 ASR 训练句

语言：ar、en、es、id、ja、ko、pt、ru、th、zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [asr_babble_speech_pool@ar-v1-20261129](../../catalog/asr_babble_speech_pool.yaml#L186) | 30.4 | 已登记 | 没有 |
| [asr_babble_speech_pool@ar-v1-20261129-cohere-20261230v2](../../catalog/af941_ar_cohere_v2_20261230.yaml#L1226) | 27.7 | 已登记 | 没有 |
| [asr_babble_speech_pool@es-v1-20261110-final-v1-20261120](../../catalog/text_final_v1_es.yaml#L3) | 33.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_babble_speech_pool/` |
| [asr_babble_speech_pool@id-v1-20261203](../../catalog/asr_babble_speech_pool.yaml#L324) | 28.5 | 已登记 | 没有 |
| [asr_babble_speech_pool@ja-v1-20261203](../../catalog/asr_babble_speech_pool.yaml#L428) | 32.0 | 已登记 | 没有 |
| [asr_babble_speech_pool@ko-v1-20261203](../../catalog/asr_babble_speech_pool.yaml#L479) | 29.5 | 已登记 | 没有 |
| [asr_babble_speech_pool@pt-v1-20261117](../../catalog/asr_babble_speech_pool.yaml#L138) | 30.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_babble_speech_pool/` |
| [asr_babble_speech_pool@pt-v2-20261129](../../catalog/asr_babble_speech_pool.yaml#L272) | 30.3 | 已登记 | 没有 |
| [asr_babble_speech_pool@ru-v1-20261203](../../catalog/asr_babble_speech_pool.yaml#L377) | 33.9 | 已登记 | 没有 |
| [asr_babble_speech_pool@th-v1-20261203](../../catalog/asr_babble_speech_pool.yaml#L532) | 30.4 | 已登记 | 没有 |
| [asr_babble_speech_pool@v1-20261024](../../catalog/asr_babble_speech_pool.yaml#L1) | 85.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_babble_speech_pool/` |
| [asr_babble_speech_pool@v1-20261024-punc-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L1046) | — | 未登记 | 没有 |

- `asr_babble_speech_pool@ar-v1-20261129`：阿拉伯语普通 ASR 的语句，前后和下方叠加房间背景人声（对应葡语 pt-v1-20261117、西语 es-v1-20261110，同一渲染参数）：每条的目标是 common_voice_ar@ar-train-v1-20261128 train 的一句话（1–15 s，训练文本 ar-v1），前后各有 0–5 s 背景人声，语句下方的 SNR 为 0–20 dB。79% 用阿语背景人声（babble_noise_train@ar-v1-20261129），其余 2,477 条随机用中文或英文的（v2-20261024）。已剔除与阿语测试集句子相同的目标（含 asr_babble_bench@ar-v1-20261127 的目标句）。评测隔离（ts_eval_isolation.py，规则同阿语训练版本：open-audio-llm PR #175）另命中 2 条，名单为 train_exclude_records（训练时作 exclude_records，记录保留）。共 12,000 条 / 30.37 h。脚本 scripts/ts_robust/build_babble_speech_pool.py --languages ar
- `asr_babble_speech_pool@ar-v1-20261129-cohere-20261230v2`：AF-941 V2 阿语 Cohere Transcribe 2.0 同步标签版（asr_babble_speech_pool@ar-v1-20261129 派生，消除 AF-1150 普通与指定人标签冲突）：保留 10,925 条（正 10,925 / 负 0，约 27.737 h），已完整剔除 common_voice_ar@ar-holdout-v1-20261228 留出键与场景掩码（剔除 149 条，零留出重合），全正样本池，正样本文本与热词同步替换为通过 lp_p10 >= -0.3 / ctc_cover <= 4.0 / 双评测隔离的 Cohere 2.0 转写
- `asr_babble_speech_pool@es-v1-20261110-final-v1-20261120`：asr_babble_speech_pool@es-v1-20261110 的西语训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1，西语 es-v1） 规整，替代原版本：单字母词旧写法 á/é/ó 改为 a/e/o（es-2）2 条。同一行里的场景文本、热词标注文本和热词列表一起改；其余字段、录音清单和音频照旧，引用原版本的产物
- `asr_babble_speech_pool@id-v1-20261203`：印尼语普通 ASR 的语句，前后和下方叠加房间背景人声（对应阿语 ar-v1-20261129，同一渲染参数）：每条的目标是 common_voice_id@id-train-v1-20261203 与 gigaspeech2_id@id-train-v1-20261203（CV id train 太少） train 的一句话（1–15 s，训练文本），前后各有 0–5 s 背景人声，语句下方的 SNR 为 0–20 dB。80% 用印尼语背景人声（babble_noise_train@id-v1-20261203），其余 2,412 条随机用中文或英文的（v2-20261024）。已剔除与印尼语评测句相同的目标（含 asr_babble_bench@id-v1-20261203 的目标句）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203）没有命中。共 12,000 条 / 28.5 h。脚本 scripts/ts_robust/build_babble_speech_pool.py --languages id
- `asr_babble_speech_pool@ja-v1-20261203`：日语普通 ASR 的语句，前后和下方叠加房间背景人声（对应阿语 ar-v1-20261129，同一渲染参数）：每条的目标是 common_voice_ja@ja-train-v1-20261203 train 的一句话（1–15 s，训练文本），前后各有 0–5 s 背景人声，语句下方的 SNR 为 0–20 dB。80% 用日语背景人声（babble_noise_train@ja-v1-20261203），其余 2,437 条随机用中文或英文的（v2-20261024）。已剔除与日语评测句相同的目标（含 asr_babble_bench@ja-v1-20261203 的目标句）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203）没有命中。共 12,000 条 / 31.98 h。脚本 scripts/ts_robust/build_babble_speech_pool.py --languages ja
- `asr_babble_speech_pool@ko-v1-20261203`：韩语普通 ASR 的语句，前后和下方叠加房间背景人声（对应阿语 ar-v1-20261129，同一渲染参数）：每条的目标是 common_voice_ko@ko-train-v1-20261203 与 emilia2@ko-train-v1-20261203（CV ko train 太少） train 的一句话（1–15 s，训练文本），前后各有 0–5 s 背景人声，语句下方的 SNR 为 0–20 dB。80% 用韩语背景人声（babble_noise_train@ko-v1-20261203），其余 2,407 条随机用中文或英文的（v2-20261024）。已剔除与韩语评测句相同的目标（含 asr_babble_bench@ko-v1-20261203 的目标句）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203）没有命中。共 12,000 条 / 29.54 h。脚本 scripts/ts_robust/build_babble_speech_pool.py --languages ko
- `asr_babble_speech_pool@pt-v1-20261117`：葡萄牙语普通 ASR 的语句，前后和下方叠加房间背景人声（对应西语 es-v1-20261110、中英 v1-20261024，同一渲染参数）：每条的目标是 common_voice_pt@pt-train-v1-20261117 train 的一句话（1–15 s，书面文本），前后各有 0–5 s 背景人声，语句下方的 SNR 为 0–20 dB。80% 用葡语背景人声（babble_noise_train@pt-v1-20261117），其余 20%（2,398 条）随机用中文或英文的（v2-20261024）。已剔除与葡语测试集句子相同的目标（含 asr_babble_bench@pt-v1-20261117 的目标句）。共 12,000 条 / 30.3 h。脚本 scripts/ts_robust/build_babble_speech_pool.py --languages pt
- `asr_babble_speech_pool@pt-v2-20261129`：葡萄牙语普通 ASR 的语句，前后和下方叠加房间背景人声，第二版（同 pt-v1-20261117 的目标与渲染参数，换用 babble_noise_train@pt-v2-20261129）：每条的目标是 common_voice_pt@pt-train-v1-20261117 train 的一句话（1–15 s，书面文本），前后各有 0–5 s 背景人声，语句下方的 SNR 为 0–20 dB。80% 用葡语背景人声（babble_noise_train@pt-v2-20261129：说话人含 Emilia2 pt，去掉声音像评测说话人的 CV pt ID），其余 2,398 条随机用中文或英文的（v2-20261024）。已剔除与葡语测试集句子相同的目标（含 asr_babble_bench@pt-v1-20261117 的目标句）。评测隔离（ts_eval_isolation.py，规则同 pt-train-v2：open-audio-llm PR #175，6 词及以上的评测参考句，目标或其中一句相同）没有命中。共 12,000 条 / 30.28 h。pt-v1-20261117 不变。脚本 scripts/ts_robust/build_babble_speech_pool.py --version pt-v2-20261129 --languages pt
- `asr_babble_speech_pool@ru-v1-20261203`：俄语普通 ASR 的语句，前后和下方叠加房间背景人声（对应阿语 ar-v1-20261129，同一渲染参数）：每条的目标是 common_voice_ru@ru-train-v1-20261203 train 的一句话（1–15 s，训练文本），前后各有 0–5 s 背景人声，语句下方的 SNR 为 0–20 dB。80% 用俄语背景人声（babble_noise_train@ru-v1-20261203），其余 2,366 条随机用中文或英文的（v2-20261024）。已剔除与俄语评测句相同的目标（含 asr_babble_bench@ru-v1-20261203 的目标句）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203）没有命中。共 12,000 条 / 33.86 h。脚本 scripts/ts_robust/build_babble_speech_pool.py --languages ru
- `asr_babble_speech_pool@th-v1-20261203`：泰语普通 ASR 的语句，前后和下方叠加房间背景人声（对应阿语 ar-v1-20261129，同一渲染参数）：每条的目标是 common_voice_th@th-train-v1-20261203 train 的一句话（1–15 s，训练文本），前后各有 0–5 s 背景人声，语句下方的 SNR 为 0–20 dB。80% 用泰语背景人声（babble_noise_train@th-v1-20261203），其余 2,413 条随机用中文或英文的（v2-20261024）。已剔除与泰语评测句相同的目标（含 asr_babble_bench@th-v1-20261203 的目标句）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203）另命中 8 条，名单为 train_exclude_records（训练时作 exclude_records，记录保留）。共 12,000 条 / 30.45 h。脚本 scripts/ts_robust/build_babble_speech_pool.py --languages th
- `asr_babble_speech_pool@v1-20261024`：普通 ASR 语音前后和说话时都有房间背景人声（babble）：每条是一句训练划分的话（中文 AISHELL-2、KeSpeech train，英文 LibriSpeech train；1–15 秒，剔除与 asr_babble_bench 目标句同文本的句子），前后各 0–5 秒背景人声，说话时背景人声信噪比 0–20 dB（在说话区间内计算），语音电平 −35 到 −18 dBFS，加 −65 到 −55 dBFS 的白/粉红噪声底；背景人声取自 babble_noise_train@v2-20261024（80% 同语言，不用该说话人在其中说话的片段）。目标为该句原文。与 ts_nonspeech_pool@babble-20261024（只有背景人声、目标为空）配对使用，教模型背景人声中间的话照常转写。中英文各 12,000 条。脚本 scripts/ts_robust/build_babble_speech_pool.py
- `asr_babble_speech_pool@v1-20261024-punc-20261102-final-v4-20261127`：asr_babble_speech_pool@v1-20261024-punc-20261102 的训练文本终版 v4：在 asr_babble_speech_pool@v1-20261024-punc-20261102-final-v1-20261120 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）1,743 条，value 1,082 处、digits 476 处、date 261 处、decimal 132 处、percent 50 处、time 25 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`asr_babble_speech_pool@es-v1-20261110`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_babble_speech_pool/`）、`asr_babble_speech_pool@v1-20261024-punc-20261102-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_babble_speech_pool/`）

### asr_distant_talk_pool

远处背景人声训练池：S2 正例划分

语言：en、zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [asr_distant_talk_pool@s2-split-20261215](../../catalog/asr_distant_talk_pool.yaml#L142) | 14.1 | 已登记 | 没有 |
| [asr_distant_talk_pool@v1-20261102](../../catalog/asr_distant_talk_pool.yaml#L1) | 55.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_distant_talk_pool/` |
| [asr_distant_talk_pool@v1-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L1331) | 55.2 | 已登记 | 没有 |
| [asr_distant_talk_pool@v1-20261102-punc-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L1169) | — | 未登记 | 没有 |

- `asr_distant_talk_pool@s2-split-20261215`：AmphionLive 下一代 S2 的“听得清的远处或旁人说话”正例（目标是原转写，不是空），给转写回放和 G2 误拒识切片用（Flow AF-795、AF-894，需求单第 2 项）。记录照抄交付线在训的版本：中文取 v1-20261102-punc-20261102-final-v4-20261127 的 text_zh（MagicData-RAMC 人工转写，标点由模型补、再按规则成终版），英文取 v1-20261102-final-v4-20261127 的 text_en（ICSI 人工转写）；两者都是 Qwen3-ASR-1.7B 与 FireRedASR2-AED 都接近原转写（字错率 ≤0.3）的片段，交付线排除名单里没有这两个划分的记录。按原对话留出：中文 RAMC 场次、英文 ICSI 会议按种子哈希顺序取，直到覆盖 10% 的记录，留出不截断；英文只有 11 个会议，留出 2 个（Bed006、Bed008，107 条）。约 30% 片段叠了第二段对话，第二段的场次没有记录，按场次划分只对主对话成立。没有声明全局 provenance.holdout，理由同 ts_nonspeech_pool@s2-split-20261215
- `asr_distant_talk_pool@v1-20261102`：普通 ASR 用的「远处背景人声」训练池：把真实对话（中文 MagicData-RAMC train，英文 ICSI 非评测会议的耳麦混音）渲染成房间另一头的说话声，约 30% 片段同时有两段对话；SLR28 模拟房间冲激响应（中、大房间）并削弱直达声 0–15 dB，高频衰减，叠真实会议室底噪，信噪比 −8 到 8 dB，帧级 p95 −36 到 −21 dBFS。目标不由渲染决定：由基线 Qwen3-ASR-1.7B 与 FireRedASR2-AED 独立转写，对照原转写判定。empty_*：两者都跟不上（都为空，或都偏离原转写且彼此不一致），目标为空；text_*：两者都接近原转写（字错率不超过 0.3），目标为原转写，作为对照，防止安静的真实远场语音也被学成空。其余丢弃。脚本 scripts/ts_robust/{build,label,finalize}_distant_talk_pool.py
- `asr_distant_talk_pool@v1-20261102-final-v4-20261127`：asr_distant_talk_pool@v1-20261102 的训练文本终版 v4：在 asr_distant_talk_pool@v1-20261102-final-v1-20261120 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）294 条，value 251 处、digits 90 处、latin 57 处、date 49 处、time 23 处、percent 10 处、decimal 6 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本和热词列表一起改；其余字段、录音清单和音频照旧，引用起点版本的产物
- `asr_distant_talk_pool@v1-20261102-punc-20261102-final-v4-20261127`：asr_distant_talk_pool@v1-20261102-punc-20261102 的训练文本终版 v4：在 asr_distant_talk_pool@v1-20261102-punc-20261102-final-v1-20261120 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）292 条，value 253 处、digits 90 处、latin 56 处、date 49 处、time 23 处、percent 10 处、decimal 6 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本和热词列表一起改；其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`asr_distant_talk_pool@v1-20261102-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_distant_talk_pool/`）、`asr_distant_talk_pool@v1-20261102-punc-20261102-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/asr_distant_talk_pool/`）

### babble_noise_synth

合成中英背景人声噪声（5–20 人叠加）

语言：en、zh · 任务：noise

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [babble_noise_synth@v1-20261013](../../catalog/babble_noise_synth.yaml#L1) | 50.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/noise_open/` |

- `babble_noise_synth@v1-20261013`：合成背景人声（babble）噪声：每条 30 秒，叠加 5–20 个不同说话人，中英文各 3000 条（train 2600、dev 200、test 200）；train/dev/test 的说话人互不重叠。每条的说话人、增益和来源句子见 manifest.jsonl

### babble_noise_train

训练用合成背景人声噪声（中英）

语言：ar、en、es、id、ja、ko、pt、ru、th、zh · 任务：noise

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [babble_noise_train@ar-v1-20261129](../../catalog/babble_noise_train.yaml#L190) | 25.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/babble_noise_train/` |
| [babble_noise_train@es-v1-20261110](../../catalog/babble_noise_train.yaml#L118) | 25.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/babble_noise_train/` |
| [babble_noise_train@id-v1-20261203](../../catalog/babble_noise_train.yaml#L263) | 25.0 | 已登记 | 没有 |
| [babble_noise_train@ja-v1-20261203](../../catalog/babble_noise_train.yaml#L371) | 25.0 | 已登记 | 没有 |
| [babble_noise_train@ko-v1-20261203](../../catalog/babble_noise_train.yaml#L335) | 25.0 | 已登记 | 没有 |
| [babble_noise_train@pt-v1-20261117](../../catalog/babble_noise_train.yaml#L154) | 25.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/babble_noise_train/` |
| [babble_noise_train@pt-v2-20261129](../../catalog/babble_noise_train.yaml#L226) | 25.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/babble_noise_train/` |
| [babble_noise_train@ru-v1-20261203](../../catalog/babble_noise_train.yaml#L299) | 25.0 | 已登记 | 没有 |
| [babble_noise_train@th-v1-20261203](../../catalog/babble_noise_train.yaml#L407) | 25.0 | 已登记 | 没有 |
| [babble_noise_train@v1-20261017](../../catalog/babble_noise_train.yaml#L1) | 43.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/babble_noise_train/` |
| [babble_noise_train@v2-20261024](../../catalog/babble_noise_train.yaml#L51) | 50.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/babble_noise_train/` |

- `babble_noise_train@ar-v1-20261129`：训练用阿拉伯语房间背景人声（babble）：与 v2-20261024、es-v1-20261110、pt-v1-20261117 同一渲染函数与参数（30 秒、16–24 人同时说话、SLR28 中/大模拟房间），说话人取自 common_voice_ar 与 emilia2 @ar-train-v1-20261128 train（这两个版本已去掉 CV 24.0 / 17.0 ar dev/test 说话人；与阿语评测集 asr_babble_bench@ar-v1-20261127 的背景人声说话人零重叠，构建时检查），另去掉 3 个声音像评测说话人的 CV 训练标签（ts_scene_pool/source/ar-voice-identities-20261128 identities.json 的 drop，与评测说话人 cosine ≥ 0.8；--exclude-speakers）。只有 ar 划分；用作普通 ASR 空目标片段（ts_nonspeech_pool@ar-babble-20261129）和背景人声语音池（asr_babble_speech_pool@ar-v1-20261129）的来源。脚本 scripts/ts_robust/build_babble_noise_room.py --languages ar
- `babble_noise_train@es-v1-20261110`：训练用西班牙语房间背景人声（babble）：与 v2-20261024 同一渲染函数与参数（30 秒、16–24 人同时说话、SLR28 中/大模拟房间），说话人取自 Common Voice es（es-train-v1-20261108）与 MLS es train。只有 es 划分；用作普通 ASR 空目标片段（ts_nonspeech_pool babble）和背景人声语音池（asr_babble_speech_pool）的来源。脚本 scripts/ts_robust/build_babble_noise_room.py --languages es
- `babble_noise_train@id-v1-20261203`：训练用印尼语房间背景人声（babble）：与 v2-20261024、es/pt/ar 各版同一渲染函数与参数（30 秒、16–24 人同时说话、SLR28 中/大模拟房间），说话人取自 common_voice_id 与 gigaspeech2_id @id-train-v1-20261203 train（这两个版本已去掉印尼语评测集说话人；与印尼语评测集 asr_babble_bench@id-v1-20261203 的背景人声说话人零重叠，构建时检查），并去掉声音像评测说话人的标签（ts_scene_pool/source/id-voice-identities-20261203 identities.json 的 drop，余弦 ≥ 0.8；--exclude-speakers）。只有 id 划分；用作普通 ASR 空目标片段（ts_nonspeech_pool@id-babble-20261203）和背景人声语音池（asr_babble_speech_pool@id-v1-20261203）的来源。脚本 scripts/ts_robust/build_babble_noise_room.py --languages id
- `babble_noise_train@ja-v1-20261203`：训练用日语房间背景人声（babble）：与 v2-20261024、es/pt/ar 各版同一渲染函数与参数（30 秒、16–24 人同时说话、SLR28 中/大模拟房间），说话人取自 common_voice_ja 与 emilia2 @ja-train-v1-20261203 train（这两个版本已去掉日语评测集说话人；与日语评测集 asr_babble_bench@ja-v1-20261203 的背景人声说话人零重叠，构建时检查），并去掉声音像评测说话人的标签（ts_scene_pool/source/ja-voice-identities-20261203 identities.json 的 drop，余弦 ≥ 0.8；--exclude-speakers）。只有 ja 划分；用作普通 ASR 空目标片段（ts_nonspeech_pool@ja-babble-20261203）和背景人声语音池（asr_babble_speech_pool@ja-v1-20261203）的来源。脚本 scripts/ts_robust/build_babble_noise_room.py --languages ja
- `babble_noise_train@ko-v1-20261203`：训练用韩语房间背景人声（babble）：与 v2-20261024、es/pt/ar 各版同一渲染函数与参数（30 秒、16–24 人同时说话、SLR28 中/大模拟房间），说话人取自 common_voice_ko 与 emilia2 @ko-train-v1-20261203 train（这两个版本已去掉韩语评测集说话人；与韩语评测集 asr_babble_bench@ko-v1-20261203 的背景人声说话人零重叠，构建时检查），并去掉声音像评测说话人的标签（ts_scene_pool/source/ko-voice-identities-20261203 identities.json 的 drop，余弦 ≥ 0.8；--exclude-speakers）。只有 ko 划分；用作普通 ASR 空目标片段（ts_nonspeech_pool@ko-babble-20261203）和背景人声语音池（asr_babble_speech_pool@ko-v1-20261203）的来源。脚本 scripts/ts_robust/build_babble_noise_room.py --languages ko
- `babble_noise_train@pt-v1-20261117`：训练用葡萄牙语房间背景人声（babble）：与 v2-20261024、es-v1-20261110 同一渲染函数与参数（30 秒、16–24 人同时说话、SLR28 中/大模拟房间），说话人取自 common_voice_pt 与 mls_pt @pt-train-v1-20261117 train（与葡语评测集 asr_babble_bench@pt-v1-20261117 的背景人声说话人、CV 27.0 pt dev/test、MLS pt dev/test 零重叠，构建时检查）。只有 pt 划分；用作普通 ASR 空目标片段（ts_nonspeech_pool@pt-babble-20261117）和背景人声语音池（asr_babble_speech_pool@pt-v1-20261117）的来源。脚本 scripts/ts_robust/build_babble_noise_room.py --languages pt
- `babble_noise_train@pt-v2-20261129`：训练用葡萄牙语房间背景人声（babble）第二版：与 v2-20261024、pt-v1-20261117、ar-v1-20261129 同一渲染函数与参数（30 秒、16–24 人同时说话、SLR28 中/大模拟房间），说话人取自 common_voice_pt / mls_pt @pt-train-v1-20261117 与 emilia2@pt-train-v2-20261129 train（与葡语评测集 asr_babble_bench@pt-v1-20261117 的背景人声说话人零重叠，构建时检查），另去掉声音像评测说话人的 CV pt 训练 ID（ts_scene_pool/source/pt-voice-identities-20261129 identities.json 的 drop：与 CV 27.0 / MLS pt dev/test 说话人 cosine ≥ 0.8，含 eval_overlap@pt-voice-v1-20261129 的 71 个；--exclude-speakers）。只有 pt 划分；用作普通 ASR 空目标片段（ts_nonspeech_pool@pt-babble-v2-20261129）和背景人声语音池（asr_babble_speech_pool@pt-v2-20261129）的来源。pt-v1-20261117 不变。脚本 scripts/ts_robust/build_babble_noise_room.py --languages pt --pt-emilia2
- `babble_noise_train@ru-v1-20261203`：训练用俄语房间背景人声（babble）：与 v2-20261024、es/pt/ar 各版同一渲染函数与参数（30 秒、16–24 人同时说话、SLR28 中/大模拟房间），说话人取自 common_voice_ru 与 emilia2 @ru-train-v1-20261203 train（这两个版本已去掉俄语评测集说话人；与俄语评测集 asr_babble_bench@ru-v1-20261203 的背景人声说话人零重叠，构建时检查），并去掉声音像评测说话人的标签（ts_scene_pool/source/ru-voice-identities-20261203 identities.json 的 drop，余弦 ≥ 0.8；--exclude-speakers）。只有 ru 划分；用作普通 ASR 空目标片段（ts_nonspeech_pool@ru-babble-20261203）和背景人声语音池（asr_babble_speech_pool@ru-v1-20261203）的来源。脚本 scripts/ts_robust/build_babble_noise_room.py --languages ru
- `babble_noise_train@th-v1-20261203`：训练用泰语房间背景人声（babble）：与 v2-20261024、es/pt/ar 各版同一渲染函数与参数（30 秒、16–24 人同时说话、SLR28 中/大模拟房间），说话人取自 common_voice_th 与 emilia2 @th-train-v1-20261203 train（这两个版本已去掉泰语评测集说话人；与泰语评测集 asr_babble_bench@th-v1-20261203 的背景人声说话人零重叠，构建时检查），并去掉声音像评测说话人的标签（ts_scene_pool/source/th-voice-identities-20261203 identities.json 的 drop，余弦 ≥ 0.8；--exclude-speakers）。只有 th 划分；用作普通 ASR 空目标片段（ts_nonspeech_pool@th-babble-20261203）和背景人声语音池（asr_babble_speech_pool@th-v1-20261203）的来源。脚本 scripts/ts_robust/build_babble_noise_room.py --languages th
- `babble_noise_train@v1-20261017`：训练用合成背景人声（babble）：babble_noise_synth 的 zh、en 训练划分（每种语言 2,600 条，30 秒，5–20 位说话人同时说，16 kHz 单声道 FLAC），按 Lhotse 录音清单登记，可作为 noise_sources 或空目标的 nonspeech_sources。评测的 babble 用 dev/test 说话人，与训练说话人互不重叠。脚本 scripts/ts_robust/register_babble_noise.py
- `babble_noise_train@v2-20261024`：训练用房间背景人声（babble）：按 asr_babble_bench@v2-20261023 的合成方法（同一个渲染函数）用训练划分的说话人生成，每段 30 秒、16–24 人同时连续说话、每人站在 SLR28 中/大模拟房间的不同位置，听不出某一个人说的内容；中文说话人取自 AISHELL-2、KeSpeech train，英文取自 LibriSpeech train，与评测的背景人声和目标说话人互不重叠。按 Lhotse 录音清单登记，可作为 noise_sources、nonspeech_sources 或普通 ASR 空目标片段的来源。v1-20261017 是 5–20 人、无混响，可能听得清某句话。脚本 scripts/ts_robust/build_babble_noise_room.py

### basque_parliament

巴斯克议会全会西语/巴斯克语发言

语言：es、eu · 任务：语音识别、语码转换语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [basque_parliament@hf-46208b3001c5](../../catalog/basque_parliament.yaml#L1) | 1,462.3 | 已登记 | 没有 |

- `basque_parliament@hf-46208b3001c5`：巴斯克大学 GTTS 组整理的巴斯克议会全会录音（Basque Parliament Speech Corpus 1.0，论文 doi:10.3390/app14051951）：2013–2022 年 全会发言切成 3–10 秒的段，共 759,192 段、约 1,462 小时，MP3。以西班牙语为主（train 1,018.6 h），巴斯克语 409.5 h， 两种语言夹着说的约 17 h；每段带语种标签（es / eu / bi）、说话人编号和 PRR（转写和音频的音素匹配率，作者用来筛可靠段）。 train 来自 2013–2021 年 725 场会议、189 位说话人，转写由议会会议记录对齐而来；train_clean 是其中 PRR ≥ 95 的子集（661,871 段、1,315.5 h， 只是 train.tsv 的子集，音频不另存）；dev、test 取自 2022 年 2 月，转写经人工核对。tar 里另有 445 段 MP3（train 441、dev 1、test 3）在 TSV 里没有记录，按 TSV 使用即可。 AmphionASR 只用西语：按 language 列取 es（必要时加 bi），巴斯克语不在支持语种里，和西语打在同一批 tar 里无法单独删除。CC0

### ce_selection

—

语言：ja、th · 任务：语音识别、目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ce_selection@af1329-th-ja-v1-20261230](../../catalog/af1329_th_ja_selection.yaml#L1) | 463.5 | 部分划分 | 没有 |

- `ce_selection@af1329-th-ja-v1-20261230`：AF-1329 六语 CE 使用的记录 ID 清单。原文、音频和索引沿用父版本。配方按父版本和 split 应用各自白名单

### codecfake_ucas

CodecFake 中英文编解码器重合成训练集

语言：en、zh · 任务：deepfake_detection

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [codecfake_ucas@zenodo-13838106](../../catalog/codecfake_ucas.yaml#L1) | 706.5 | 已登记 | 没有 |

- `codecfake_ucas@zenodo-13838106`：CodecFake（UCAS）训练集，train_aishell3 为中文 AISHELL-3，train_vctk 为英文 VCTK。标签只取 label.zip 中的 label/train.txt。官方清单含 105,821 条原录音，每条对应 6 种编解码器的重合成结果，共 740,747 条。real 记为 bonafide，fake 记为 spoof。labels.generator 保留 F01–F06 编号或 bonafide，metadata.original_file 为对应的真人录音文件名。未下载开发集和测试集音频。与 speech_deepfake_bench 没有音频 SHA256 重合，但全部训练记录都与其 codecfake 划分同源。若要对该划分做源语句隔离的盲测，训练时必须排除本版本的两个划分。 AF-642 第四批：开发机直接从官方源下载（不经 COS 暂存目录），每个文件和发布方公布的校验值核对。许可原样为非商用（CC BY-NC-ND 4.0）；创始人 12-15 决定可入库并用于训练。 评测隔离：按语料原始语句编号（LibriTTS、VCTK、AISHELL-1/3、LJSpeech）和 speech_deepfake_bench 比对，源语句被评测集用到的记录登记为 bench-overlap-<划分> 名单（codecfake 740,747；dfadd 4,235；xmad-bench 5,509），记录仍留在 train，要报某个评测集的盲测成绩时用对应名单作 exclude_records

### cs_dialogue_meeting_sot

CS-Dialogue 中英对话切窗的按人转写数据

语言：zh、zh-en · 任务：带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [cs_dialogue_meeting_sot@meeting-v1-20261010](../../catalog/zh_dialogue.yaml#L88) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/cs_dialogue_meeting_sot/` |
| [cs_dialogue_meeting_sot@similar-voice-v1-20261014](../../catalog/similar_voice.yaml#L543) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/cs_dialogue_meeting_sot/` |

- `cs_dialogue_meeting_sot@similar-voice-v1-20261014`：cs_dialogue_meeting_sot@meeting-v1-20261010 的“音色相近”子集：每个训练窗口里最相近两位说话人的声纹余弦相似度，各划分（窗口长度）取前 1/3。声纹模型 ERes2NetV2（iic/speech_eres2netv2_sv_zh-cn_16k-common），每人取不与他人重叠的语音（片段 ≥0.3 秒，合计 ≥1.5 秒，最多 10 秒）；30/300/600 秒窗口用对应 120 秒窗口里同一说话人的声纹均值。少于两个有声纹说话人的窗口不入选。标注不改，记录逐行照抄源版本，音频仍指向源版本。源版本训练排除名单里的记录（选模留出集、目标为空窗口）已剔除。用途：下一轮训练额外加采相近音色的窗口

### cs_dialogue_mix

CS-Dialogue 对话中的中英混说语句

语言：en、zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [cs_dialogue_mix@clean-dual-qwen-moss-v1-20261009](../../catalog/zh_source_clean_20261009.yaml#L824) | 20.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/cs_dialogue_mix/` |
| [cs_dialogue_mix@eval-zhen-v1-20261117](../../catalog/zh_en_codeswitch_eval.yaml#L48) | 3.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/cs_dialogue_mix/` |
| [cs_dialogue_mix@icefall-20260908](../../catalog/icefall_runtime.yaml#L2182) | 31.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cs_dialogue_mix/` |
| [cs_dialogue_mix@legacy-20260804](../../catalog/icefall_base.yaml#L1781) | 31.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cs_dialogue_mix/` |

- `cs_dialogue_mix@clean-dual-qwen-moss-v1-20261009`：cs_dialogue_mix@icefall-20260908 的 train 监督片段，经 Qwen3-ASR-1.7B 与 MOSS-Transcribe-Diarize 双引擎一致性清洗（与 2026-10-08 的 primewords、aishell3、aidatatang、magicdata、magicdata_ramc 同一流程）；逐条写入 custom.clean（pass、reason、action、engine_status、两引擎各自和互相的 CER、MOSS 说话人段），不删除记录，读取时按 require_clean_pass 过滤。音频沿用源版本，不复制。规则 consensus-v6 / wenetspeech-faithful-v5：4953 条中 pass 4941、reject 12。少于 2 个字的 too_short 共 2 条按规则不经引擎直接 pass。restore_disfluency 改写了 65 条的 text（原文留在 custom.original_text）；无标点清单另把 4953 条的标点和撇号去掉。引擎原始结果和复核清单在 evidence/。脚本 scripts/zh_source_clean/register_clean_dual.py
- 含派生版本（与源数据可能重叠）

### cumix2017

粤英语码转换语音（CUMIX2017）

语言：en、yue · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [cumix2017@icefall-20260908](../../catalog/icefall_runtime.yaml#L2247) | 10.9 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cumix2017/` |
| [cumix2017@legacy-20260804](../../catalog/icefall_base.yaml#L1847) | 10.9 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cumix2017/` |

- 含派生版本（与源数据可能重叠）

### duplex_causal

中英真人判停、不流畅与模拟旁人干扰

语言：en、zh · 任务：full_duplex_dialogue

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [duplex_causal@bilingual-v1-20261230](../../catalog/duplex_causal.yaml#L1) | 0.6 | 已登记 | 没有 |
| [duplex_causal@bilingual-v2-20261230](../../catalog/duplex_causal.yaml#L95) | 4.0 | 已登记 | 没有 |

### duplex_multitool

中英六域双轨工具对话与因果判停切点

语言：en、zh · 任务：full_duplex_dialogue

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [duplex_multitool@scale-v3-20261229](../../catalog/duplex_multitool.yaml#L1) | 10.2 | 已登记 | 没有 |
| [duplex_multitool@scale-v4-omni-20261229](../../catalog/duplex_multitool.yaml#L84) | 64.0 | 已登记 | 没有 |
| [duplex_multitool@v5-disfluency](../../catalog/duplex_multitool.yaml#L167) | 0.1 | 已登记 | 没有 |
| [duplex_multitool@v5-disfluency-scale-20261230](../../catalog/duplex_multitool.yaml#L283) | — | 未登记 | 没有 |

### educs

网络英语教学课中英混说讲解（EduCS）

语言：en、zh · 任务：语音识别、语码转换语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [educs@modelscope-b6c52cbad94d](../../catalog/educs.yaml#L1) | 1,456.7 | 已登记 | 没有 |
| [educs@train-label-v1-20261211](../../catalog/educs.yaml#L62) | 1,265.5 | 已登记 | 没有 |

- `educs@modelscope-b6c52cbad94d`：EduCS Batch 1：网络英语教学视频里老师用中文讲解英文单词、句子和读音的录音，中英混说密集，部分转写带国际音标（IPA）。 共 306,055 段、1,456.7 小时，每段 4–37 秒，只有 train 一个划分。音频是 48 kHz 单声道 Ogg/Opus（128 kbps VBR），整段文件字节直接存在 169 个 Parquet 分片的 audio 列里；另有 text、duration、speaker、language（全部写成 zh-CN，不代表每句只有中文）和 extra_json（原始音频的 DNSMOS P.808 预测分，2.18–4.49，中位数 3.73，未据此过滤）。文本是 Gemini 生成后检查过的转写（gemini_checked_text），不是人工转写，全部非空；约 81% 的句子同时含汉字和英文单词， 16% 只有汉字，3% 只有英文。说话人标签只有 21 个，都是网络英语老师（最多的一位 175.3 小时，前 5 位合计约 49%），说话人多样性有限。CC BY-NC 4.0，原始音频和视频的版权仍归原权利人； README 写明仅用于学术交流、严禁商用，申请即视为同意。ModelScope 上需要申请访问，由用户本人账号申请获批后下载
- `educs@train-label-v1-20261211`：EduCS Batch 1（网络英语教学课，老师用中文讲解英文单词、句子和读音；306,055 段 / 1,456.6 h，只有 train）逐段按音频核对上游文本。上游文本是 Gemini 生成后检查过的转写（不是人工），带标点。每段用 Qwen3-ASR-1.7B（自动判语种）转写，Qwen 对不上的再用 FireRedASR2-AED（中英都写，不会把中文讲解直接译成英文）。比较按字（中文）和词（英文）算混合错误率，两边先统一数字写法、去掉语气词、合并紧挨着的重复。规则：标签用上游文本；含国际音标或按音拼写的段丢（不能作训练文本）；上游与 Qwen 或 FireRed 任一 ≤10% 保留，否则丢。门槛在 1,015 段 / 4.86 h 试跑上定（按时长保留 88.2%，门槛 15 为 90.4%）；被丢的段读 8 段，上游对和模型对的都有，门槛不放宽。引擎输入按试跑方式用 ffmpeg 解成 16 kHz（直接送 48 kHz 会让 Qwen 判定在 3.8% 的试跑段上变化）。全量保留 265,676 段 / 1,265.5 h（按时长 86.9%）：含汉字 258,705 段 / 1,244.8 h（其中夹英文 220,564 段 / 1,095.0 h，metadata.code_switch），纯英文 6,971 段 / 20.7 h；丢音标 29,107 段 / 148.7 h，丢对不上 11,272 段 / 42.4 h。文本：含汉字的段 language 记 zh，繁转简，做规则 7（空格）、9（阿拉伯数字），句末补句号（以英文 . ? ! 结尾的不补，同 ASCEND）；不做规则 5（字母连写）：这里用空格隔开的大写字母是老师逐个字母拼单词（D A Y、B U I L D I N G，约 1.3% 的含汉字段），连写会读成单词本身，按上游原样保留。不含汉字的段 language 记 en，按规则 2 标点集合确定性规整，词不改。metadata 留上游 id、说话人、DNSMOS 和两个错误率。说话人只有 21 位网络英语老师（最多的一位约 175 h），多样性有限。音频是版本目录 audio/ 下每段原始 48 kHz Ogg/Opus。CC BY-NC 4.0，原始音视频版权归原权利人，README 写明仅用于学术交流、严禁商用。训练时用 train_exclude_records 排除 9 段（评测隔离）
- 含派生版本（与源数据可能重叠）

### emilia

日语普通识别训练 v1（清洗 + 热词）

语言：de、en、fr、ja、ko、zh · 任务：语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [emilia@ja-train-v1-20261203](../../catalog/ja_train_v1.yaml#L117) | 432.6 | 已登记 | 没有 |
| [emilia@ko-train-v1-20261203](../../catalog/ko_train_v1.yaml#L259) | 67.7 | 已登记 | 没有 |
| [emilia@refined-metadata-20261010](../../catalog/emilia_refined.yaml#L1) | 78,091.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia/` |
| [emilia@tts-unified-v0.1](../../catalog/tts_unified.yaml#L145) | 101,655.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/emilia/`、`amphion-tts-data-1373259071:Emilia/`（原始数据） |

- `emilia@ja-train-v1-20261203`：Emilia（原版）日语训练版本：emilia@tts-unified-v0.1 中 language = 'ja' 的行，重采样为 16 kHz FLAC（scripts/build_emilia_ml.py），按源文件以同一比例 0.2633 抽取。文本是 Emilia 自带的转写，两个引擎都是独立核对。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点照原样），整理成书面形式但不改词：去掉零宽字符，句末没有 。？！…（及半角 ? ! .）时补「。」（句末的逗号类先去掉）（finalize_ml.written）。去掉与日语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 6 个字，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的（去掉 2 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉；不带括号直接写出的笑声（ㅋㅋ、Ха-ха、hahaha 等）整行去掉（1 句）。保留 220,306 句 / 432.59 h（源 227,545 句 / 447.94 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按 NFKC 后去空格的子串在文本里出现才保留（57,387 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）命中 6 条，列入 train_exclude_records。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/ja/emilia.json
- `emilia@ko-train-v1-20261203`：Emilia（原版）韩语训练版本：emilia@tts-unified-v0.1 中 language = 'ko' 的行，重采样为 16 kHz FLAC（scripts/build_emilia_ml.py），按源文件以同一比例 0.326 抽取。文本是 Emilia 自带的转写，两个引擎都是独立核对。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点照原样），整理成书面形式但不改词：去掉零宽字符，标点前不留空格，句末没有 . ? ! … 时补句号（finalize_ml.written）。去掉与韩语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 3 个词，scripts/ml_eval_text.py）、评测说话人（CV dev/test，以及 Zeroth-Korean 全部说话人）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的（去掉 0 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉；不带括号直接写出的笑声（ㅋㅋ、Ха-ха、hahaha 等）整行去掉（2 句）。保留 28,894 句 / 67.66 h（源 29,862 句 / 70.54 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按 NFKC 后去空格的子串在文本里出现才保留（9,509 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/ko/emilia.json
- `emilia@refined-metadata-20261010`：TTS 团队对 Emilia 的文本精修元数据，只含文本、时间戳和质量分数，不含音频；音频按 id 从 emilia@tts-unified-v0.1 读取。统计值取 final（31275879 条、78091.0 小时）；refined_full 覆盖全部 101655.6 小时
- `emilia@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等
- 含派生版本（与源数据可能重叠）

### emilia2

多语种视频野外语音（Emilia2）；含中英解包版

语言：ar、as、bn、cs、da、de、el、en、es、fa、fi、fil、fr、gu、hi、hu、it、ja、kn、ko、mk、ml、mr、ne、nl、pa、pl、pt、ro、ru、sa、sd、sv、ta、te、th、tr、ur、vi、yue、zh · 任务：语音识别、语码转换语音识别、diarization、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [emilia2@ar-asr-clean-v1-20261227](../../catalog/af151_emilia2_ar_clean.yaml#L1) | 447.1 | 已登记 | 没有 |
| [emilia2@ar-asr-linked-long-v1-20261228](../../catalog/af151_emilia2_ar_linked.yaml#L102) | 48.6 | 已登记 | 没有 |
| [emilia2@ar-asr-linked-short-v1-20261228](../../catalog/af151_emilia2_ar_linked.yaml#L1) | 36.7 | 已登记 | 没有 |
| [emilia2@ar-asr-short-v1-20261228](../../catalog/af151_emilia2_ar_short.yaml#L1) | 357.3 | 已登记 | 没有 |
| [emilia2@ar-teacher-cohere-1000h-20261218](../../catalog/ar_train_v1.yaml#L963) | 816.6 | 已登记 | 没有 |
| [emilia2@ar-teacher-cohere-full-20261230v2](../../catalog/af941_ar_cohere_v2_20261230.yaml#L606) | 7,500.5 | 已登记 | 没有 |
| [emilia2@ar-teacher-orig-1000h-20261218](../../catalog/ar_train_v1.yaml#L851) | 816.6 | 已登记 | 没有 |
| [emilia2@ar-train-v1-20261128](../../catalog/ar_train_v1.yaml#L702) | 8,333.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2/` |
| [emilia2@asr-qc-scale-v1-20261226](../../catalog/asr_qc_scale_20261226.yaml#L533) | 51.4 | 已登记 | 没有 |
| [emilia2@dialogue-asr-v2-20261227](../../catalog/af1112_dialogue_expansion.yaml#L1) | 120.9 | 已登记 | 没有 |
| [emilia2@dialogue-asr-v3-20261228](../../catalog/af1112_dialogue_zh_tail.yaml#L1) | 9.8 | 已登记 | 没有 |
| [emilia2@dialogue-asr-v4-20261228](../../catalog/af1112_dialogue_recovery.yaml#L1) | 16.7 | 已登记 | 没有 |
| [emilia2@dialogue-asr-v5-20261228](../../catalog/af1112_dialogue_more_turns.yaml#L1) | 733.0 | 已登记 | 没有 |
| [emilia2@dialogue-asr-v6-20261228](../../catalog/af1112_dialogue_sibling_turns.yaml#L1) | 62.1 | 已登记 | 没有 |
| [emilia2@dialogue-asr-v7-20261228](../../catalog/af1112_dialogue_long_turns.yaml#L1) | 3.5 | 已登记 | 没有 |
| [emilia2@dialogue-gap-qc-v1-20261228](../../catalog/af1112_dialogue_gap_pilot.yaml#L1) | 84.6 | 已登记 | 没有 |
| [emilia2@dialogue-long-zh-qc-v1-20261228](../../catalog/af1112_dialogue_long_review.yaml#L1) | — | 未登记 | 没有 |
| [emilia2@extracted-enzh-flac16k-20261012](../../catalog/emilia2_extracted.yaml#L140) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2/` |
| [emilia2@ja-train-v1-20261203](../../catalog/ja_train_v1.yaml#L2) | 3,914.5 | 已登记 | 没有 |
| [emilia2@ko-train-v1-20261203](../../catalog/ko_train_v1.yaml#L2) | 2,536.3 | 已登记 | 没有 |
| [emilia2@pt-train-v3-20261204](../../catalog/pt_train_v3.yaml#L3) | 468.0 | 已登记 | 没有 |
| [emilia2@ru-train-v1-20261203](../../catalog/ru_train_v1.yaml#L2) | 2,693.1 | 已登记 | 没有 |
| [emilia2@th-train-v1-20261203](../../catalog/th_train_v1.yaml#L2) | 358.8 | 已登记 | 没有 |
| [emilia2@tts-unified-v0.1](../../catalog/tts_unified.yaml#L281) | 146,325.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/emilia2/`、`amphion-tts-data-1373259071:Emilia2/`（原始数据） |
| [emilia2_zhen@clean-zhen-v1-20261117](../../catalog/zhen_cs_clean.yaml#L637) | 1,282.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2_zhen/` |

- `emilia2@ar-asr-clean-v1-20261227`、`emilia2@ar-asr-linked-long-v1-20261228`、`emilia2@ar-asr-linked-short-v1-20261228`、`emilia2@ar-asr-short-v1-20261228`：普通阿语 ASR 训练子集，保留父版音频、切点与机器转写，去掉说话人和热词字段。只作同源父版对应部分的替代，不与原记录叠加。未做人听逐词核验
- `emilia2@ar-teacher-cohere-1000h-20261218`：emilia2@ar-train-v1-20261128 的 1,000 小时子集，文字换成 Cohere Transcribe 2.0 的转写（2026-12-18，AF-941 第 3 步：阿语老师模型训练对照的实验组；对照组 emilia2@ar-teacher-orig-1000h-20261218 行与本版本完全相同，保留原文字）。原文字是 Emilia2 自带的 Qwen3-ASR 伪标签。文字是 Cohere 输出按 ar-v1 规整（去元音符号与延长符、东阿拉伯数字改西式、阿拉伯标点且句末有标点），custom.original_text 是原文字，custom.teacher 记模型、解码、原始输出、规整规则、lp_p10、lp_mean、ctc_cover。子集：按交付线 AF-943 冻结配置（m2-20261217/ce-data.yaml）的 Emilia2 一行取可用行（清洗通过、去掉排除名单 r7、0.3–30 秒，9,531,066 条 / 7,996.65 h），按 sha256（盐 ar-teacher-emilia2-1000h-v1:）排序取前 1,000 h（1,190,484 条）。重标：Cohere Transcribe 2.0（CohereLabs/cohere-transcribe-2.0，transformers 5.27.1，强制 language=ar，贪心解码，bf16，ACP 4 卡约 1.6 小时，失败 0 条），同一次推理记下词元对数概率的第 10 百分位（lp_p10）和模型自带 CTC 头的对齐覆盖度（ctc_cover）。保留规则在重标前写死：输出非空且以结束符收尾、lp_p10 ≥ −0.1、ctc_cover ≤ 4；按 ar-v1 规整后去掉 ar-4 / ar-5 行；Cohere 文字与阿拉伯语评测句相同的去掉（build_manifests.norm，以及 open-audio-llm PR #175 规则、测试句至少 5 个词）。去掉 193,878 条（Cohere lp_p10 < -0.1 189,229、Cohere ctc_cover > 4 4,198、Cohere text is an eval sentence 383、Cohere decoding without eos 66、Cohere text empty 1、ar-5 other script 1），保留 996,606 条 / 816.626 h，两个版本的行完全相同。依据（AF-941 第 2 步）：用与 Cohere、Qwen 不同源的 NVIDIA stt_ar_fastconformer_hybrid_large_pc_v1.0 当裁判，Emilia2 试点 2,420 条里两种文字不同的 1,590 条判 Cohere 更对 74.7%、原文字 12.3%（其中抽检 200 条为 74.3% / 11.4%）；按裁判在 asr/ar-asr-test 上量出的偏向换算，估计至少 76% 的分歧行 Cohere 更对，门限 −0.1 时保留行错误率约 8–10%。没有人听审。custom.hotwords 去掉（没有训练流读 Emilia2 热词）。录音清单引用原版本的音频文件
- `emilia2@ar-teacher-cohere-full-20261230v2`：AF-941 V2 全量 Emilia2 阿语 Cohere Transcribe 2.0 重标版（emilia2@ar-train-v1-20261128 派生，合并 4 波次 9,537,367 条推理结果）：保留 8,944,254 条 / 7500.481 h（占全部可用 Emilia2 阿语 93.8%），规则为非空、hit_eos、lp_p10 >= -0.3、ctc_cover <= 4.0、ar-v1 规整、剔除 ar-4/ar-5、R7 排除表（3,388 条）及双评测集同句隔离（拦截 3,430 条）
- `emilia2@ar-teacher-orig-1000h-20261218`：emilia2@ar-train-v1-20261128 的 1,000 小时子集，文字不变（2026-12-18，AF-941 第 3 步：阿语老师模型训练对照的对照组；实验组 emilia2@ar-teacher-cohere-1000h-20261218 行与本版本完全相同，只是文字换成 Cohere Transcribe 2.0 的转写）。只删不改：保留的行与父版本逐字相同，只去掉 custom.hotwords；文字仍是 Emilia2 自带的机器转写（实质是 Qwen3-ASR 伪标签）。子集：按交付线 AF-943 冻结配置（m2-20261217/ce-data.yaml）的 Emilia2 一行取可用行（清洗通过、去掉排除名单 r7、0.3–30 秒，9,531,066 条 / 7,996.65 h），按 sha256（盐 ar-teacher-emilia2-1000h-v1:）排序取前 1,000 h（1,190,484 条）。重标：Cohere Transcribe 2.0（CohereLabs/cohere-transcribe-2.0，transformers 5.27.1，强制 language=ar，贪心解码，bf16，ACP 4 卡约 1.6 小时，失败 0 条），同一次推理记下词元对数概率的第 10 百分位（lp_p10）和模型自带 CTC 头的对齐覆盖度（ctc_cover）。保留规则在重标前写死：输出非空且以结束符收尾、lp_p10 ≥ −0.1、ctc_cover ≤ 4；按 ar-v1 规整后去掉 ar-4 / ar-5 行；Cohere 文字与阿拉伯语评测句相同的去掉（build_manifests.norm，以及 open-audio-llm PR #175 规则、测试句至少 5 个词）。去掉 193,878 条（Cohere lp_p10 < -0.1 189,229、Cohere ctc_cover > 4 4,198、Cohere text is an eval sentence 383、Cohere decoding without eos 66、Cohere text empty 1、ar-5 other script 1），保留 996,606 条 / 816.626 h，两个版本的行完全相同。依据（AF-941 第 2 步）：用与 Cohere、Qwen 不同源的 NVIDIA stt_ar_fastconformer_hybrid_large_pc_v1.0 当裁判，Emilia2 试点 2,420 条里两种文字不同的 1,590 条判 Cohere 更对 74.7%、原文字 12.3%（其中抽检 200 条为 74.3% / 11.4%）；按裁判在 asr/ar-asr-test 上量出的偏向换算，估计至少 76% 的分歧行 Cohere 更对，门限 −0.1 时保留行错误率约 8–10%。没有人听审。custom.hotwords 去掉（没有训练流读 Emilia2 热词）。录音清单引用原版本的音频文件
- `emilia2@ar-train-v1-20261128`：Emilia2 阿拉伯语训练版本：emilia2@tts-unified-v0.1 中 language = 'ar' 的行（tts-asr-rules/v1 读取，排除原始 dev/test 等），44.1 kHz 重采样为 16 kHz FLAC。文本是 Emilia2 自带的机器转写，与 Qwen3-ASR-1.7B 的输出高度一致（试跑 3,000 条规整后完全相同 77%，whisper-large-v3 41%），实质是 Qwen3-ASR 的伪标签，宜单独定权重。去掉阿拉伯语评测集（ar-eval-v1-20261127）的 Common Voice 24.0 / 17.0 dev+test 说话人（1,081 人），以及去元音符号、统一 alef / ya / ta marbuta、去标点后与评测句相同的句子（37,204 句：CV 24.0 dev/test、MGB-2 dev/test、FLEURS test、Casablanca、CV 17.0 test）；时长 0.3–30 秒。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9：阿拉伯语按 AmphionEval 原生打分口径统一写法后再比较），先抽样试跑、看过被拒样本；双引擎里只有 whisper 是独立的校验。训练文本 ar-v1：去元音符号与延长符、东阿拉伯数字改西式、阿拉伯标点（، ؛ ؟）且句末有标点，与 AmphionEval 原生打分口径一致；含波斯 / 乌尔都字母的行（ar-4）和含阿拉伯、拉丁以外文字的行（ar-5）去掉。保留 10,366,492 句 / 8333.71 h（源 10,412,946 句 / 8376.18 h）。许可：发布方没有写明（emilia2@tts-unified-v0.1 未登记许可）；用户 2026-11-28 决定使用，风险自担。只含清洗通过的行；custom.hotwords 是 Qwen3.8-27B 标的热词（1,942,171 句有），custom.source_text 是规整前的原文。规则、试跑与质检见 run_dir README 和 finalize-v2.json
- `emilia2@asr-qc-scale-v1-20261226`：中英文对话普通识别训练子集。中文 17,703 条，英文 28,318 条。沿用父版内部训练范围
- `emilia2@dialogue-asr-v2-20261227`：中英文对话普通识别第二批。中文 74,558 条，英文 25,024 条。沿用父版内部训练范围
- `emilia2@dialogue-asr-v3-20261228`：中文对话普通识别第三批，共 7,949 条。沿用父版内部训练范围
- `emilia2@dialogue-asr-v4-20261228`：中英文对话普通识别第四批，中文 12,980 句，英文 2,863 句。来自此前因同录其他句与训练文本相似而暂缓的记录，沿用父版内部训练范围
- `emilia2@dialogue-asr-v5-20261228`：中英文对话普通识别第五批，中文 195,662 条，英文 346,657 条。沿用父版内部训练范围
- `emilia2@dialogue-asr-v6-20261228`：中英文对话普通识别第六批，中文 24,226 条，英文 21,803 条。沿用父版内部训练范围
- `emilia2@dialogue-asr-v7-20261228`：第五、六批未收录的中文对话长句。只供普通识别训练，沿用父版授权
- `emilia2@dialogue-gap-qc-v1-20261228`：中英文普通对话双稿一致子集，中文 25,615 轮、英文 42,890 轮。仅供普通语音识别训练
- `emilia2@dialogue-long-zh-qc-v1-20261228`：中文长句音文分歧复核。只用于普通识别数据质量检查，尚未计入训练可用量
- `emilia2@extracted-enzh-flac16k-20261012`：基于 extracted-enzh-20261012 的 dialog 和 long（standalone short 已在 emilia2@tts-unified-v0.1 中，不转）：每个 m4a 用与 DATA-TTS-UNIFIED Emilia2 接入相同的 FFmpeg 7.0.2 静态版完整解码（应用 edit list）， soxr 重采样到 16 kHz 单声道，按 round(gain*x*32768) 量化为 FLAC PCM16，峰值超出时整条降增益、不削波，写后逐样本回读核对。 目的：训练读取可随机跳转、不依赖 ffmpeg（原 m4a 读一个 120 秒窗口需 1–5 秒，16 kHz FLAC 约 0.03–0.3 秒）。 这份解包数据不用于 TTS（TTS 用 emilia2@tts-unified-v0.1）。 2026-10-17 转码完成：2,101,933 个文件、112,444 h 全部成功，FLAC 共 7.29 TB，20,240 个降了增益（最小 0.64）。 2026-10-18 删除原 m4a：逐个核对 FLAC 字节数与帧数后删除，保留 23 个仍被训练读取的 m4a（见 extracted-enzh-20261012 的 m4a_removed）。 emilia2_mix、emilia2_dialog、emilia2_zh_dialogue_diarize 的音频索引仍写 .m4a 路径，open-audio-llm（#63 起）读取时自动改读同名 .flac； 其他读取方需要自行把路径换成 .flac
- `emilia2@ja-train-v1-20261203`：Emilia2 日语训练版本：emilia2@tts-unified-v0.1 中 language = 'ja' 的行（tts-asr-rules/v1 读取），重采样为 16 kHz FLAC（scripts/build_emilia_ml.py）；按录音以同一比例 0.2633 抽取（日语第一版约 5,000 h，打散抽，不取前 N 小时）。文本是 Emilia2 自带的机器转写，与 Qwen3-ASR-1.7B 的输出高度一致（试跑 1,500 条规整后完全相同 76.6%），实质是 Qwen3-ASR 的伪标签，宜单独定权重；双引擎里只有 whisper 是独立的校验。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点照原样），整理成书面形式但不改词：去掉零宽字符，句末没有 。？！…（及半角 ? ! .）时补「。」（句末的逗号类先去掉）（finalize_ml.written）。去掉与日语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 6 个字，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的（去掉 0 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉。保留 2,747,895 句 / 3914.53 h（源 2,758,693 句 / 3922.19 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按 NFKC 后去空格的子串在文本里出现才保留（748,088 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/ja/emilia2.json
- `emilia2@ko-train-v1-20261203`：Emilia2 韩语训练版本：emilia2@tts-unified-v0.1 中 language = 'ko' 的行（tts-asr-rules/v1 读取），重采样为 16 kHz FLAC（scripts/build_emilia_ml.py）；按录音以同一比例 0.326 抽取（韩语第一版约 5,000 h，打散抽，不取前 N 小时）。文本是 Emilia2 自带的机器转写，与 Qwen3-ASR-1.7B 的输出高度一致（试跑 1,500 条规整后完全相同 78.3%），实质是 Qwen3-ASR 的伪标签，宜单独定权重；双引擎里只有 whisper 是独立的校验。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点照原样），整理成书面形式但不改词：去掉零宽字符，标点前不留空格，句末没有 . ? ! … 时补句号（finalize_ml.written）。去掉与韩语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 3 个词，scripts/ml_eval_text.py）、评测说话人（CV dev/test，以及 Zeroth-Korean 全部说话人）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的（去掉 1 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉。保留 1,331,330 句 / 2536.33 h（源 1,334,110 句 / 2539.04 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按 NFKC 后去空格的子串在文本里出现才保留（392,602 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）命中 98 条，列入 train_exclude_records。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/ko/emilia2.json
- `emilia2@pt-train-v3-20261204`：Emilia2 机器转写。在 emilia2@pt-train-v2-20261129 上删去 18,709 条、3.96 h，改写 1 条，保留 404,804 条 / 467.97 h。删去：清洗时因太短直接放行、没有引擎与标注完全一致的行；只剩事件标注的行；删完标注后不到 2 个词、又没有引擎读对的行；删完标注后与葡语评测句（≥3 词）相同的行。改写：删去括号里的事件标注（(Risos)、(Aplausos)、(Música) 等）。改过的行在 custom.text_revision 里保留原文和删掉的内容。评测隔离名单沿用 v2（v2 的 2 条里 1 条已被本版本删去，余 1 条，ID 已改写为本版本），训练时作 exclude_records。起因：open-audio-llm-23 12-04 反馈葡语第一轮训练后，模型在没有人声的片段上输出 aham、não、Riso.、(Risos) (Aplausos) 等，和这两类训练行的文本一致。录音清单沿用上一版。被删、被改的每一行见 revision_log；抽检与误杀估计见运行目录 README
- `emilia2@ru-train-v1-20261203`：Emilia2 俄语训练版本：emilia2@tts-unified-v0.1 中 language = 'ru' 的行（tts-asr-rules/v1 读取），重采样为 16 kHz FLAC（scripts/build_emilia_ml.py），可用行全取。文本是 Emilia2 自带的机器转写，与 Qwen3-ASR-1.7B 的输出高度一致（试跑 1,500 条规整后完全相同 82.1%），实质是 Qwen3-ASR 的伪标签，宜单独定权重；双引擎里只有 whisper 是独立的校验。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点、大小写照原样），整理成书面形式但不改词：去掉零宽字符，标点前不留空格，首字母大写，句末没有 . ? ! … 时补句号（finalize_ml.written）。去掉与俄语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 3 个词，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的（去掉 7,143 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉；不带括号直接写出的笑声（ㅋㅋ、Ха-ха、hahaha 等）整行去掉（91 句）。保留 1,806,157 句 / 2693.06 h（源 1,817,669 句 / 2698.25 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按整词在文本里出现才保留（400,306 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/ru/emilia2.json
- `emilia2@th-train-v1-20261203`：Emilia2 泰语训练版本：emilia2@tts-unified-v0.1 中 language = 'th' 的行（tts-asr-rules/v1 读取），重采样为 16 kHz FLAC（scripts/build_emilia_ml.py），可用行全取。文本是 Emilia2 自带的机器转写，与 Qwen3-ASR-1.7B 的输出高度一致（试跑 1,500 条规整后完全相同 63.3%），实质是 Qwen3-ASR 的伪标签，宜单独定权重；双引擎里只有 whisper 是独立的校验。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文，只去掉零宽字符、合并空格；元音 ำ 统一写成单个字符 U+0E33（原文常拆成 U+0E4D + U+0E32，中间可夹声调符号，prepare_text_ml.th_canon）；泰文句末不用标点，所以不补句号（finalize_ml.written）。去掉与泰语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 6 个字，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的（去掉 93 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉。保留 329,967 句 / 358.84 h（源 331,939 句 / 360.07 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按 NFKC 后去空格的子串在文本里出现才保留（74,552 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/th/emilia2.json
- `emilia2@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等
- `emilia2_zhen@clean-zhen-v1-20261117`：emilia2@tts-unified-v0.1 里上游 languages 恰为 zh+en 的录音（2026-10-12 解包只取纯中文、纯英文，这部分不在 v4 训练配方里）中带英文单词的中文短句，内容多是科技、编程、产品、教学类视频。音频从 Lance 解成 16 kHz 单声道 PCM16 WAV 放本版本目录 audio/，lhotse 清单在 manifests/；转写是 Emilia 上游的机器转写，统一为 zhen-norm-v1 写法（原文存 custom.original_text）。试跑 1,500 句显示这份文本基本就是 Qwen3-ASR 的输出（与 Qwen3-ASR-1.7B 的 CER 中位数 0、逐字相同 71%），双引擎一致性清洗近乎自证，所以没有跑全量清洗，按 Qwen3-ASR 蒸馏数据处理。依据：在 asr/zh-en-codeswitch@v1-20261117 上，Qwen3-ASR-1.7B 的英文术语命中率五个切片都高于 AmphionASR 11.06 包，合计 77.3% 对 73.9%（ae run run-20261118T111724Z-4c81add0 / run-20261118T111724Z-30d70a52，配对 bootstrap 95% 区间 +2.9～+4.0 点）。zhen-distill-v1 只去掉没有汉字的句子（424 句，含漏出的 `language Chinese<asr_text>` 标记和听成其他语种的乱码），读取时按 custom.clean.pass 过滤：429,298 句中 pass 428,874（1282.3065 h）。已知风险：Qwen3-ASR 判错语种时会把中文翻成英文；本数据按 language=zh 选取，抽看没有发现这类句子，但没有逐条核对。试跑抽检和对比见 run_dir 的 README
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`emilia2@extracted-enzh-20261012`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2/`）、`emilia2@pt-train-v2-20261129`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2/`）

### emilia2_dialog

Emilia2 中英对话的轮流说话目标说话人数据

语言：en、zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [emilia2_dialog@dialog-turn-taking-20261013-enroll-final-v4-20261127](../../catalog/text_final_v4.yaml#L2724) | 15,031.0 | 已登记 | 没有 |

- `emilia2_dialog@dialog-turn-taking-20261013-enroll-final-v4-20261127`：emilia2_dialog@dialog-turn-taking-20261013-enroll 的训练文本终版 v4：在 emilia2_dialog@dialog-turn-taking-20261013-enroll-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）86,204 条，value 88,696 处、digits 18,201 处、latin 15,250 处、date 6,295 处、decimal 5,341 处、time 4,771 处、percent 4,724 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`emilia2_dialog@dialog-turn-taking-20261013-enroll-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2_dialog/`）

### emilia2_mix

Emilia2 长音频合成的 2/3 人目标说话人混合

语言：en、zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [emilia2_mix@mix-20261013](../../catalog/amphionasr_v4.yaml#L2085) | 35,744.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2-mix/` |
| [emilia2_mix@mix-20261013-ctxclean-20261110](../../catalog/context_correction_clean_zh.yaml#L1974) | 35,692.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2-mix/` |
| [emilia2_mix@mix-20261013-utts-final-v4-20261127](../../catalog/text_final_v4.yaml#L2606) | 17,111.7 | 已登记 | 没有 |

- `emilia2_mix@mix-20261013`：Emilia2 long 合成的 2/3 人混合。目标可以晚开口、按 1～15 秒间隔断续，或在中间短插入。干扰人也可以断续。注册是同一录音上没用过的 1～30 秒片段
- `emilia2_mix@mix-20261013-ctxclean-20261110`：在 emilia2_mix@mix-20261013 上做的上下文纠偏清洗：说话人讲字怎么写（组词、拆字、偏旁、否定对比）而标注写成同音别字的，按说明改正；拿不准的整条去掉。判定依据见 context_correction_clean_zh@v1-20261110。音频核对读混音协议里目标说话人的干净原片段
- `emilia2_mix@mix-20261013-utts-final-v4-20261127`：emilia2_mix@mix-20261013-utts 的训练文本终版 v4：在 emilia2_mix@mix-20261013-utts-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）232,068 条，value 226,694 处、digits 65,437 处、latin 64,908 处、date 25,324 处、percent 22,206 处、decimal 20,531 处、time 8,818 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`emilia2_mix@mix-20261013-utts-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2_mix/`）

### emilia2_short

A 线英文合成对话（Emilia2 短句拼接）

语言：en、zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [dialog_synth_en@v1-20261129](../../catalog/aline_turn_taking_v1.yaml#L112) | — | 未登记 | 没有 |
| [emilia2_short@short-20261014](../../catalog/amphionasr_v4.yaml#L2458) | 5,102.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2_short/` |
| [emilia2_short@short-lance-20261023-final-v4-20261127](../../catalog/text_final_v4.yaml#L3565) | 5,096.7 | 已登记 | 没有 |

- `dialog_synth_en@v1-20261129`：用 emilia2_short final-v4 train_en 的真实单人短句拼成的英文多人对话，每段 2 或 3 个说话人（3 人概率 0.3），只配不同录音的说话人。S1 先说整句直到开场时长 U(3,25) s，之后每轮 1–2 句、同一人不连说，直到 U(30,60) s；每人音量 U(-6,0) dB，句间 U(0.15,0.8) s，底噪 -45 dB。每个说话人的句子不放回抽取。目标是各句 final-v4 文本按时间顺序用空格连接（不改写）。由 open-audio-llm-45 渲染，数据侧登记
- `emilia2_short@short-20261014`：Emilia2 已抽出的 m4a-128k short。每条短音频是一条普通转写，只保留语言标签为纯中文或纯英文、时长 0.5～30 秒的片段。不使用 m4a-64k 和 asmr
- `emilia2_short@short-lance-20261023-final-v4-20261127`：emilia2_short@short-lance-20261023 的训练文本终版 v4：在 emilia2_short@short-lance-20261023-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）131,373 条，value 107,948 处、digits 28,390 处、latin 24,117 处、date 11,858 处、percent 7,624 处、decimal 7,176 处、time 6,028 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`emilia2_short@short-lance-20261023-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia2_short/`）

### emilia_yodas

日语普通识别训练 v1（清洗 + 热词）

语言：de、en、fr、ja、ko、zh · 任务：语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [emilia_yodas@ja-train-v1-20261203](../../catalog/ja_train_v1.yaml#L247) | 286.4 | 已登记 | 没有 |
| [emilia_yodas@ko-train-v1-20261203](../../catalog/ko_train_v1.yaml#L132) | 2,312.7 | 已登记 | 没有 |
| [emilia_yodas@tts-unified-v0.1](../../catalog/tts_unified.yaml#L479) | 113,820.6 | 已登记 | `amphion-tts-data-1373259071:Emilia-YODAS/`（原始数据） |

- `emilia_yodas@ja-train-v1-20261203`：Emilia-YODAS 日语训练版本：emilia_yodas@tts-unified-v0.1 中 language = 'ja' 的行，重采样为 16 kHz FLAC（scripts/build_emilia_ml.py），按视频以同一比例 0.2633 抽取。文本出自 YouTube 字幕，两个引擎都是独立核对。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点照原样），整理成书面形式但不改词：去掉零宽字符，句末没有 。？！…（及半角 ? ! .）时补「。」（句末的逗号类先去掉）（finalize_ml.written）。去掉与日语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 6 个字，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的（去掉 0 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉；不带括号直接写出的笑声（ㅋㅋ、Ха-ха、hahaha 等）整行去掉（1 句）。保留 117,173 句 / 286.36 h（源 119,196 句 / 291.16 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按 NFKC 后去空格的子串在文本里出现才保留（49,975 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/ja/emilia_yodas.json
- `emilia_yodas@ko-train-v1-20261203`：Emilia-YODAS 韩语训练版本：emilia_yodas@tts-unified-v0.1 中 language = 'ko' 的行，重采样为 16 kHz FLAC（scripts/build_emilia_ml.py），按视频以同一比例 0.326 抽取。文本出自 YouTube 字幕，两个引擎都是独立核对。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点照原样），整理成书面形式但不改词：去掉零宽字符，标点前不留空格，句末没有 . ? ! … 时补句号（finalize_ml.written）。去掉与韩语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 3 个词，scripts/ml_eval_text.py）、评测说话人（CV dev/test，以及 Zeroth-Korean 全部说话人）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的（去掉 0 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉；不带括号直接写出的笑声（ㅋㅋ、Ха-ха、hahaha 等）整行去掉（97 句）。保留 895,248 句 / 2312.66 h（源 913,713 句 / 2357.6 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按 NFKC 后去空格的子串在文本里出现才保留（353,429 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）命中 2 条，列入 train_exclude_records。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/ko/emilia_yodas.json
- `emilia_yodas@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等
- 含派生版本（与源数据可能重叠）

### emiliaduplex

EmiliaDuplex 合成全双工对话双声道完整版

语言：de、en、es、fr、it、ja、ko、pt、ru、zh · 任务：full_duplex_dialogue

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [emiliaduplex@hf-ac3e8aa9ee71](../../catalog/emiliaduplex.yaml#L1) | 64,946.8 | 已登记 | 没有 |

- `emiliaduplex@hf-ac3e8aa9ee71`：AmphionLive 的十语种合成对话，16 kHz 双声道 FLAC，左用户、右助手。每行是一段完整会话，时长按每路帧数除以采样率计一次。 共 2,869,488 条，训练候选为 data 下的 delegation、qa、tool_use，合计 2,020,145 条。validation 只作选模，filtered_out 只作诊断。 读取 Parquet 时按 session_id 跳过各划分的 exclude_records 名单。302 条问答与验证集同源，另有 164 条会话与可读取的评测参考同句。 过滤与适用范围见 docs/datasets/emiliaduplex.md。与单声道 Compact 版的相同会话不能重复计数

### emiliaduplex_compact

合成全双工对话用户音轨（EmiliaDuplex）

语言：de、en、es、fr、it、ja、ko、pt、ru、zh · 任务：full_duplex_dialogue

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [emiliaduplex_compact@hf-2886d4dd33b0](../../catalog/emiliaduplex_compact.yaml#L1) | 64,784.2 | 已登记 | 没有 |

- `emiliaduplex_compact@hf-2886d4dd33b0`：AmphionLive 论文（arXiv 2612.13684）用来训练全双工 Thinker 的数据，是完整版 EmiliaDuplex 的精简版：只保留用户一侧的 16 kHz 单声道 MP3（32 kbps）， 没有助手音频。每行是一段会话，带用户和助手的逐轮文字（turns）、打字/贴图/工具事件（events），以及按 80 ms 帧对齐的训练时间线 （timeline_slots、training_timeline，含让话/抢话标签）。全部是合成语音：用户用 CosyVoice 3 随机音色、助手用 Qwen3-TTS 朗读 LLM 生成的脚本， 再排出停顿、打断、附和和背景噪声，不是真人对话。共 2,869,488 行、64,784 小时用户音频，分 default（可直接训练）、filtered_out（上游质检剔除）、 validation 三组。default 组 2,020,149 行、43,481 小时，全部 training_aligned 且 sampling_weight > 0；其中英文 32,875 小时、中文 8,606 小时， 另有德法西意日韩葡俄少量（合计约 2,000 小时，只在 delegation 和 tool_use 里）。训练用法照卡片：只取 timing_status 为 training_aligned 且 sampling_weight > 0 的行，用 compact_loader.py 还原训练样本。要助手音频（语音到语音、Talker、回声增强）需要完整立体声版 EmiliaDuplex（3.75 TB，需在 HF 申请）。 Apache 2.0；英文问答部分基于 FlexiSLM-Data，第三方素材按完整版卡片的条款

### eval_overlap

评测隔离名单（标出不删）：英文榜单

语言：ar、en、es、ja、pt、zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [eval_overlap@board-en-v2-20261130](../../catalog/eval_overlap.yaml#L3251) | — | 未登记 | 没有 |
| [eval_overlap@oal-text-v1-20261128](../../catalog/eval_overlap.yaml#L1) | — | 未登记 | 没有 |
| [eval_overlap@pt-voice-v1-20261129](../../catalog/eval_overlap.yaml#L2658) | — | 未登记 | 没有 |
| [eval_overlap@source-v1-20261128](../../catalog/eval_overlap.yaml#L2497) | — | 未登记 | 没有 |

- `eval_overlap@board-en-v2-20261130`：2026-11-30，取代 eval_overlap@board-en-v1-20261129。v1 的“≥13 词连续相同”规则有漏：一个 13 词窗口只记在参考句列表里第一个含它的测试句名下，两个测试句共用窗口时（同一本 LibriVox 书被 LibriSpeech test-clean 和 URGENT24 各读一段、SPGI 同场话术），后面的测试句拿不到命中。v2 改为窗口记下全部测试句（b1_contain.py），用同样的命令重扫：训练侧排除名单与 v1 完全相同；测试侧 b1 名单变化：GigaSpeech（gigaspeech-cleaned） 1150→1152、SPGISpeech 113→156、URGENT24 114→116、URGENT24 clean 114→116、LibriSpeech test-clean 230→231、LibriSpeech test-other 24→25（URGENT24 多的 fileid_607、609 是 LibriSpeech train 2764-36617 那本书里的句子）。另加 test-*-lineage：β 整条血统（open-audio-llm-45 的 lineage-beta.md 第 3 节，27 个数据配置的 train 与 interference_sources 并集，去掉西语 228 个来源，含 OPD1 的老师数据 spgispeech2）看过的测试记录；比 b1 多出的只有文本套话，没有新的同一录音。训练侧：open-audio-llm-ts-robust runs/ts-robust-acp-20261015/configs/train-data-b1-decontam.yaml 的 train 与 interference_sources（115 个来源，不含西语），另加 b1 未用的 voxpopuli_en、spgispeech2。测试侧：LibriSpeech test-clean/other（icefall-20260908）、open_asr_leaderboard@v1-20261124 的英文各集、TED-LIUM test（Open ASR Leaderboard revision 20a009a，仅文本）、Earnings-21 test。文本规则：同句（check_text.py）、≥13 词测试句与训练文本有连续 13 词相同、6–12 词测试句整句被包含；排除同句与 ≤100 词测试句的长句命中，短句只在该测试句全部训练源里最多命中 2 条记录时排除（其余是口语套话）。Earnings22 分块记录和 Earnings-21 参考是整场会议全文，只按同一录音判断。同一录音：训练录音与测试录音共享 ≥10 个罕见 13 词窗口的 214 对逐对比音频（指纹对齐与采样级波形相关），同一音频 36 对、只有文本且 ≥50 窗口 4 对，整条训练录音排除（26 条录音 / 13,322 条记录：GigaSpeech YOU0000007866 含 LibriSpeech test-clean 1089 号的两章、YOU0000012762 即 TED-LIUM Bill Gates 演讲、Emilia2 含 GigaSpeech test 的视频）；SPGISpeech2/SPGISpeech/Earnings22 与 SPGI、E21、E22 test 的相似全部是同公司其他季度的发言稿，音频不同。URGENT24：1000 条干净语音中 89 条与训练音频相同（指纹对齐 ≥7 或波形相关 ≥0.3；Common Voice 英文 train 82 条及其 hw_sft/vitw 副本、GigaSpeech 两个 YouTube 视频 7 条），b1 现有名单已排掉其作为 ASR 目标的副本，TS 场景池与干扰池中含这些 clip 的 170 条记录（作目标 6、注册 9、干扰约 150 次）和 GigaSpeech 同段 1 条列入训练侧名单；加噪版减干净版的噪声残差在全部加噪素材（229,403 个文件）里没有匹配。RIR：从每对加噪 / 干净估出 RIR 50 ms 以后的部分，与 b1 和 β 血统的全部 rir_sources 以及整个 DNS5 RIR 包（60,248 条）逐条比波形相关；URGENT24 认出 16 条（都是 SLR28 实测 RIR），只有 1 条在训练池里（test-urgent24-rir-in-training），其余带混响的样本 RIR 不在我们的池里。按 ID 核对：AMI 会议、GigaSpeech 音频号、SPGISpeech 通话号、LibriSpeech 说话人与章节在 b1 里与测试集无重叠。b1 各源排除 15,170 条（不在 b1 现有 exclude_records 中的 14,604 条）。test-*：各测试集被看过的记录（b1 / all / lineage 三种范围），用于报告干净子集。不删任何版本里的记录。脚本在运行目录 scripts/（b1_contain.py、same_recording.py、verify_pairs.py、recording_excl.py、fingerprint.py、clean_pairs.py、urgent_id_records.py、summarize.py、test_side.py、test_side_lineage.py、rir_match.py、register_board_v2.py），重扫命令 rescan-longfix.sh、downstream-longfix.sh
- `eval_overlap@oal-text-v1-20261128`：长期数据清洗计划 A 线第一次体检（2026-11-28）。训练侧：最近 7 天 /workspace/workspace/mingdong/repo/*/ 下修改过的 202 个训练配置的 572 个来源（88 个是注册表里没有的老 SOT 会议数据，读不到）；评测侧：amphion-eval 内置评测集的 2,028 个条目、353,043 句不同的参考。规则同 open-audio-llm PR #175：NFKC、小写、去掉非字词字符后整句相同，中文参考至少 8 字、其他语言至少 6 词。training-*：每个训练来源中与评测同句的记录 ID，配方按需用作 exclude_records（终版之间记录 ID 相同；lhotse 版本的 ID 带版本前缀，按版本给出）。test-*：测试集里句子出现在 11.17 任务混合与任务 29 回放（oal-clean-teacher runs/ts-overlap-20261119/configs/train-data-encreplay.yaml、-t29、train-data-asrreplay-t29.yaml 的来源并集）训练文本里的记录 ID，用于报告干净子集。主要重合：AISHELL-1 test 96%、AISHELL-3 test 74%、MagicData test 60% 的句子出现在训练里（朗读语料跨划分复用提示句：aishell2 train、hw_sft train_hotwords）。警务词条集（police_terms_single_train 与 police_terms_single test 共享词条）按设计如此，不算泄露。不删任何版本里的记录。运行目录 /workspace/workspace/mingdong/data/amphiondata/contamination-20261128（README.md、scan.py、summarize.py、coverage.py、test_side.py）
- `eval_overlap@pt-voice-v1-20261129`：葡语第二轮核对（2026-11-29）。Common Voice 匿名录音每次会话给新的说话人 ID，所以按 ID 隔离的 common_voice_pt@pt-train-v1-20261117 与 pt-eval-v1-20261117 仍可能是同一个人。用 ERes2NetV2 声纹（每人最多 10 句）比较 754 名 CV / MLS pt 训练说话人与 2,773 名评测说话人：71 名训练说话人与某个评测说话人的均值余弦 ≥0.8（26 名 ≥0.9，最高 0.938），对上 65 名评测说话人（test 47、dev 18）；同一 ID 两半句子之间的余弦 P1 为 0.827、中位数 0.931，≥0.9 基本是同一个人。这些声音在 test 有 151 条（1.6%）、dev 有 278 条（2.9%）。训练版本不改（这 71 人占 CV pt train 27,234 / 81,960 行）；报 asr/pt-asr-test 的 cv_pt_test 时全量与去掉 test-side 名单的分数并列，门槛按全量判。葡语 TS 第二版构建时去掉这些 CV 标签。ID 按 amphion-eval 对 lhotse 样本的命名 <数据集>@<版本>:<划分>:<id>。脚本 /workspace/workspace/mingdong/data/amphiondata/pt-train-20261129/scripts/pt_voice_check.py、register_voice_lists.py
- `eval_overlap@source-v1-20261128`：长期数据清洗计划 A 线（2026-11-28）。整句文本比对（oal-text-v1-20261128）查不出的三处已知重合，改按来源比。一、四川话：wenetspeech_chuan@eval-20261012 的 test_easy / test_hard 与 wenetspeech_chuan 各训练版本比，视频号取编号的第一段（测试 00959003782_4uZp9_2_10100、训练 1001_2680_32680）。测试集 4,827 个视频里 4,784 个在训练集里有切片；8,373 条测试语音中 665 条与训练切片是同一段音频（编号相同，其中 207 条两边文字也相同，其余训练侧是另一份自动标注），只有 45 条所属视频不在训练集里。训练侧每个版本列出来自测试视频的全部切片 （extracted-20261021：119,560 条 / 141.0 h，含同音频 665 条）。结论同 icefall 文档 finetune_small70m_police_v3_20261122.md：四川话的绝对字错率是"见过的视频"上的表现，偏乐观；用同一份训练数据的模型之间仍可比较；去掉同音频 665 条不改变比较结论。二、警务 V6：police_v6_test_instr_train@v1-20261123（及其 final-v4 版本）整份就是 V6 按语义指令组留在测试集的 5 条指令（dim_recorder、delay_300s、ai_distance_auto、infrared_off、volume_min，按 custom.split_group 对应），句子和说话人是新的。test-*.v6-test-instr 列出 police_v6_8h（9,146 条）、police_v6_expanded（583 条）、police_asr_unified（9,729 条）test 中这 5 组的记录；训练用了该集的模型，这几组要和其余组分开报。三、SPGISpeech 1.0 test：2026-11-25 构建 spgispeech2@hf-f4ce91de393c 时已按录音比过，没有同一录音，只有接线员开场白和安全港声明这类套话文本相同，记录在该版本的 metadata.spgispeech1_test_ids，这里不另列。评测侧 ID 按 amphion-eval 对 lhotse 样本的命名 <数据集>@<版本>:<划分>:<id>；训练侧为 lhotse 切片 ID。不删任何版本里的记录。脚本 /workspace/workspace/mingdong/data/amphiondata/contamination-20261128/source/source_lists.py、register_source.py
- 已并入的旧版本：`eval_overlap@board-en-v1-20261129`（COS：没有）

### farfield_speech_noise_1spk

1–3 人远场人声噪声（Emilia 干声加混响）

语言：en、zh · 任务：noise

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [farfield_speech_noise_1spk@20261014](../../catalog/amphionasr_v4.yaml#L3306) | 25.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/farfield_speech_noise_1spk/` |
| [farfield_speech_noise_2spk@20261014](../../catalog/amphionasr_v4.yaml#L3435) | 30.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/farfield_speech_noise_2spk/` |
| [farfield_speech_noise_3spk@20261014](../../catalog/amphionasr_v4.yaml#L3564) | 32.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/farfield_speech_noise_3spk/` |

- `farfield_speech_noise_1spk@20261014`：单人远场人声噪声。Emilia 中文或英文干声卷上一条远场房间冲激响应，16 kHz 单声道
- `farfield_speech_noise_2spk@20261014`：两人远场人声噪声。由两条不同说话人的 1spk 音频错开开口时间后叠加
- `farfield_speech_noise_3spk@20261014`：三人远场人声噪声。由三条不同说话人的 1spk 音频错开开口时间后叠加
- 含派生版本（与源数据可能重叠）

### financial_voice_archive

英语为主的多语种财报电话会和投资者活动短音频，配机器转写

语言：ar、en、hi、ja、ko、ru、th、und、zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [financial_voice_archive@asr-calibration-v1-20261221](../../catalog/af151_r10_calibration.yaml#L26) | — | 未登记 | 没有 |
| [financial_voice_archive@asr-qc-scale-v1-20261226](../../catalog/asr_qc_scale_20261226.yaml#L651) | — | 未登记 | 没有 |
| [financial_voice_archive@hf-8f38e7df5f13](../../catalog/financial_voice_archive.yaml#L1) | 4,029.1 | 已登记 | 没有 |

- `financial_voice_archive@asr-calibration-v1-20261221`：仅登记校准进度，运行目录以 state.json 的 metadata.run_dir 为准。暂无可交训材料
- `financial_voice_archive@hf-8f38e7df5f13`：OperyaAI/FinancialVoiceArchive 是 OperyaAI/FinancialVoice@d2aeddd254b9 的重新打包，音频和转写字节原样保留，另加索引和分组。 只下载 Archive 固定 revision 的 train/*.tar，共 412 个分包、493,126 个 30 秒左右的 WAV/TXT/JSON 样本，原始总时长约 4,029.0636 小时。 原样取 JSON 的 file_name 为 id，按 recording_id 追溯录音。491,359 条标为 16 kHz，1,767 条标为 24 kHz。 主要为 TENET 机器转写，另含其他模型及修订文本。按 speech_label 区分语音、静音和音乐等。未提供逐条语种，英语为主，另见中、日、韩、阿、印地、泰、俄等语种， 未确认语种归 und。补标前先核对语言和音频质量。许可只覆盖 OperyaAI 可授予的权利，发行方和原始录音权利人仍保留各自权利
- 含派生版本（与源数据可能重叠）

### flexivoice

—

语言：en、ja、ko、zh · 任务：语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [flexivoice@tts-unified-v0.1](../../catalog/tts_unified.yaml#L617) | 9,752.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/flexivoice/` |

- `flexivoice@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等

### genshin_voice

《原神》多语配音，TTS 用

语言：en-US、ja、ko、zh · 任务：语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [genshin_voice@tts-unified-v0.1](../../catalog/tts_unified.yaml#L749) | 1,039.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/genshin_voice/`、`amphion-tts-data-1373259071:genshin-voice/`（原始数据） |

- `genshin_voice@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等

### gigaspeech_bench

多方言多语种 ASR 评测（GigaSpeechBench）

语言：ar、en、fil、id、ja、ko、ms、th、vi、yue、zh · 任务：语音识别、语音翻译、带说话人标注的语音识别、说话人分段与归属

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [gigaspeech_bench@hf-55ce5222f21f](../../catalog/gigaspeech_bench.yaml#L1) | 903.6 | 已登记 | 没有 |
| [gigaspeech_bench@id-eval-v1-20261203](../../catalog/ml_eval_v1.yaml#L769) | — | 未登记 | 没有 |
| [gigaspeech_bench@ja-eval-v1-20261203](../../catalog/ml_eval_v1.yaml#L513) | — | 未登记 | 没有 |
| [gigaspeech_bench@ko-eval-v1-20261203](../../catalog/ml_eval_v1.yaml#L1315) | — | 未登记 | 没有 |
| [gigaspeech_bench@th-eval-v1.1-20261206](../../catalog/ml_eval_v1.yaml#L1111) | — | 未登记 | 没有 |

- `gigaspeech_bench@hf-55ce5222f21f`：SpeechColab 2026 年发布、2026-11-12 改为 WebDataset 打包的 ASR 评测集，只有 test，54 个配置、36,340 条录音、903.6 小时录音， 其中有标注的语音段 498,442 段、691.6 小时。四个模块：汉语方言与口音英语（12 组）、低资源语种（14 组）、老人与儿童（4 组）、 垂直领域（24 组，中英各 12 个领域）。录音保持原样不切分（16 kHz 单声道 WAV），同名 JSON 里给出整段的分段转写、起止时间， 多数配置还有说话人、性别、年龄段、情感；低资源语种每段另附英文和中文译文；部分英文转写用 (overlap) 标出重叠。 GigaSpeech 3 的数据卡称阿拉伯语方言部分为人工转写评测。与本项目已有评测的重叠：WU 配置的 4,851 段即 wenetspeech_wu_bench 的 ASR 子集（文本全部一致），YUE 配置的 8,807 段即 WSYue-ASR-eval（wenetspeech_yue 的 test_short/test_long，时长逐段对上 8,805 段， 文本转成了简体），横评时不要重复计入。各配置另附 Azure、Qwen3-ASR、Gemini 等十余个系统的转写结果（results/*.json）。 镜像对部分 JSON 返回了不实的 gzip 压缩头，这些文件用 curl 下载并按上游 git 哈希校验。CC BY 4.0
- `gigaspeech_bench@id-eval-v1-20261203`：GigaSpeechBench Low-Resource-Languages/IDN test 的 Lhotse 清单（gigaspeech_bench@hf-55ce5222f21f 的 WebDataset 分片原样取出长录音 wav，分段按 json 的 begin/end 时间给 start/duration）：真实视频与播客，人工转写；说话人只在一条录音内编号（录音 id:SpeakerN）。只用于评测，不进训练
- `gigaspeech_bench@ja-eval-v1-20261203`：GigaSpeechBench Low-Resource-Languages/JPN test 的 Lhotse 清单（gigaspeech_bench@hf-55ce5222f21f 的 WebDataset 分片原样取出长录音 wav，分段按 json 的 begin/end 时间给 start/duration）：真实视频与播客，人工转写；说话人只在一条录音内编号（录音 id:SpeakerN）。只用于评测，不进训练
- `gigaspeech_bench@ko-eval-v1-20261203`：GigaSpeechBench Low-Resource-Languages/KOR test 的 Lhotse 清单（gigaspeech_bench@hf-55ce5222f21f 的 WebDataset 分片原样取出长录音 wav，分段按 json 的 begin/end 时间给 start/duration）：真实视频与播客，人工转写；说话人只在一条录音内编号（录音 id:SpeakerN）。只用于评测，不进训练
- `gigaspeech_bench@th-eval-v1.1-20261206`：GigaSpeechBench Low-Resource-Languages/THA test 的 Lhotse 清单（gigaspeech_bench@hf-55ce5222f21f 的 WebDataset 分片原样取出长录音 wav，分段按 json 的 begin/end 时间给 start/duration）：真实视频与播客，人工转写；说话人只在一条录音内编号（录音 id:SpeakerN）。只用于评测，不进训练。v1.1（2026-12-06）替换 th-eval-v1-20261203：唯一改动是 THA_6c31b81f09b0_2415.892_2418.729 的 duration 2.837 → 2.791375 s，裁到录音结尾（原标注结束于 2418.729 s，录音只到 2418.683375 s，超出 0.0456 s，amphion-eval 的 cut_records 以 Supervision outside audio 拒跑整个评测集）；其余 19,425 条与录音清单不变，文本不变，评测隔离结论同 v1。五个语种 ml_eval_v1 的评测清单都查过，只有这一条超出 1 个采样点
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`gigaspeech_bench@th-eval-v1-20261203`（COS：没有）

### hard_hw_sft

热词难例 SFT 数据（ShareGPT 格式）

语言：en、zh · 任务：热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [hard_hw_sft@hard-20261014](../../catalog/amphionasr_v4.yaml#L2601) | 109.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/hard_hw_sft/` |
| [hard_hw_sft@hard-20261014-final-v4-20261127](../../catalog/text_final_v4.yaml#L4802) | 109.4 | 已登记 | 没有 |

- `hard_hw_sft@hard-20261014`：热词难例 ShareGPT。每条系统提示都带 Hotwords。音频指向已注册源文件
- `hard_hw_sft@hard-20261014-final-v4-20261127`：hard_hw_sft@hard-20261014 的训练文本终版 v4：在 hard_hw_sft@hard-20261014-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）1,608 条，value 574 处、date 260 处、digits 128 处、time 38 处、decimal 26 处、percent 24 处；其中 764 条只改了热词（热词表里不在 target 中的词各自按规则 9 转换），按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`hard_hw_sft@hard-20261014-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/hard_hw_sft/`）

### hotword_bench

中英热词评测集，仅评测

语言：ar、en、es、id、ja、ko、pt、ru、th、zh · 任务：热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [hotword_bench@ar-v1-20261127](../../catalog/hotword_bench.yaml#L1650) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/hotword_bench/` |
| [hotword_bench@es-v1-20261111](../../catalog/hotword_bench.yaml#L1353) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/hotword_bench/` |
| [hotword_bench@id-v2-20261211](../../catalog/hotword_bench.yaml#L2825) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/hotword_bench/` |
| [hotword_bench@ja-v2-20261211](../../catalog/hotword_bench.yaml#L2537) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/hotword_bench/` |
| [hotword_bench@ko-v1-20261203](../../catalog/hotword_bench.yaml#L2080) | — | 未登记 | 没有 |
| [hotword_bench@pt-v1-20261117](../../catalog/hotword_bench.yaml#L1508) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/hotword_bench/` |
| [hotword_bench@ru-v2-20261211](../../catalog/hotword_bench.yaml#L2681) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/hotword_bench/` |
| [hotword_bench@th-v1-20261203](../../catalog/hotword_bench.yaml#L2396) | — | 未登记 | 没有 |
| [hotword_bench@v1-20261018](../../catalog/hotword_bench.yaml#L1) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/hotword_bench/` |
| [hotword_bench@v2-20261019](../../catalog/hotword_bench.yaml#L409) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/hotword_bench/` |
| [hotword_bench@v3-20261020](../../catalog/hotword_bench.yaml#L820) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/hotword_bench/` |

- `hotword_bench@ar-v1-20261127`：阿拉伯语热词评测集，与西语 es-v1-20261111、葡语 pt-v1-20261117 同一做法（对应中英 v3-20261020 的 cv_zh / cv_en），只用于评测，不进训练。三个阿拉伯语测试集（Common Voice 24.0 ar、FLEURS ar_eg、MGB-2 广播）里含热词的句子，热词由 Qwen3.8-27B 抽取 + 复核 （label_hotwords.py，与西语、葡语同设置；原始标注 ts_asr_hotwords/versions/ar-v1-20261127/hotword-labels.jsonl）。每条记录存好固定的热词列表（metadata.bias_lists，已打乱顺序），评测器另跑不给列表的 none 条件：gold；k50 = 正确词 + 每个正确词最多 3 个近音词 + 同 split 正确词池随机词，补到 50 个；k50_no_gold 为同一批干扰词去掉正确词再补满。近音词是在 20,185 个阿拉伯语热词（测试集正确词 + MGB-2 train 与 CV 24.0 ar train 转写的热词标注）里按阿拉伯语读音键（强调音与普通音、ث/س、ذ/ز、ح/ه、ق/ك、غ/خ、ع/ا 等归为一类）的编辑距离检索出的真实词（检索只用 CPU）；只差元音符号或 hamza 写法的词算同一个词，不当近音词。原始候选见 source/ar-v1-20261127/mined/confusables.jsonl。生成脚本 scripts/hotword_bench/build_ar.py，配方 recipe-ar-v1.yaml
- `hotword_bench@es-v1-20261111`：西语热词评测集，对应中英 v3-20261020 的 cv_zh / cv_en，只用于评测，不进训练。三个西语测试集（Common Voice es、FLEURS es、MLS es）里含热词的句子，热词沿用已有标注（ts_asr_hotwords@es-v1-20261111 hotword-labels.jsonl，Qwen3.8-27B 抽取 + 复核）。每条记录存好固定的热词列表（metadata.bias_lists，已打乱顺序），评测器另跑不给列表的 none 条件：gold；k50 = 正确词 + 每个正确词最多 3 个近音词 + 同 split 正确词池随机词，补到 50 个；k50_no_gold 为同一批干扰词去掉正确词再补满。近音词是在 119,323 个西语热词（测试集正确词 + 西语训练集热词标注）里按西语读音键的编辑距离检索出的真实词（只用 CPU，不经 LLM），原始候选见 source/es-v1-20261111/mined/confusables.jsonl。生成脚本 scripts/hotword_bench/build_es.py，配方 recipe-es-v1.yaml
- `hotword_bench@id-v2-20261211`：hotword_bench@id-v1-20261203 去掉 1 条有问题的记录：一条 GigaSpeechBench 片段里没有参考句（两个识别引擎的结果都不到参考长度的 40%）。其余记录、ID、文本与音频不变（音频索引指向 id-v1-20261203 的文件），可与 id-v1-20261203 逐条对照；去掉的记录与原因见 dropped.jsonl。各划分统计按保留的记录重算。生成脚本 scripts/eval_audit/drop_records.py。原说明：印尼语热词评测集，与西语 es-v1-20261111、葡语 pt-v1-20261117、阿拉伯语 ar-v1-20261127 同一做法，只用于评测，不进训练。印尼语测试集（cv_id、fleurs_id、gsb_id）里含热词的句子，热词由 Qwen3.8-27B 抽取 + 复核（label_hotwords.py，同一设置；原始标注 ts_asr_hotwords/versions/id-v1-20261203/hotword-labels.jsonl）。每条记录存好固定的热词列表（metadata.bias_lists，已打乱顺序），评测器另跑不给列表的 none 条件：gold；k50 = 正确词 + 每个正确词最多 3 个近音词 + 同 split 正确词池随机词，补到 50 个；k50_no_gold 为同一批干扰词去掉正确词再补满。近音词是在 65,006 个印尼语热词（测试集正确词 + 训练候选转写的热词标注）里按印尼语读音键的编辑距离检索出的真实词（只用 CPU）。去掉附加符号、旧拼写（oe→u、dj→j、tj→c）统一后相同的词，以及只差附着词尾（-nya、-lah、-kah、-pun、-ku、-mu）的词算同一个词；读音键合并 f/v/p、z/j、q/k、kh/k、sy/s 与重复字母。原始候选见 source/id-v1-20261203/mined/confusables.jsonl。生成脚本 scripts/hotword_bench/build_ml.py，配方 recipe-id-v1.yaml
- `hotword_bench@ja-v2-20261211`：hotword_bench@ja-v1-20261203 去掉 98 条有问题的记录：Common Voice 日语有的录音没有念参考句：近乎静音（VAD 测不到人声、识别结果与参考无关）、只说了一两个字（两个识别引擎的结果都不到参考长度的 40%）、或念的是另一句话（两个引擎一致、与参考差 85% 以上）。其余记录、ID、文本与音频不变（音频索引指向 ja-v1-20261203 的文件），可与 ja-v1-20261203 逐条对照；去掉的记录与原因见 dropped.jsonl。各划分统计按保留的记录重算。生成脚本 scripts/eval_audit/drop_records.py。原说明：日语热词评测集，与西语 es-v1-20261111、葡语 pt-v1-20261117、阿拉伯语 ar-v1-20261127 同一做法，只用于评测，不进训练。日语测试集（cv_ja、fleurs_ja、gsb_ja）里含热词的句子，热词由 Qwen3.8-27B 抽取 + 复核（label_hotwords.py，同一设置；原始标注 ts_asr_hotwords/versions/ja-v1-20261203/hotword-labels.jsonl）。每条记录存好固定的热词列表（metadata.bias_lists，已打乱顺序），评测器另跑不给列表的 none 条件：gold；k50 = 正确词 + 每个正确词最多 3 个近音词 + 同 split 正确词池随机词，补到 50 个；k50_no_gold 为同一批干扰词去掉正确词再补满。近音词是在 12,022 个日语热词（测试集正确词 + 训练候选转写的热词标注）里按日语读音键的编辑距离检索出的真实词（只用 CPU）。全角半角、平假名片假名统一后相同的词，同一读音换写法（東京 / とうきょう、送り仮名不同）以及互相包含的词（大阪 / 大阪府）算同一个词；读音键为 UniDic 的发音（fugashi + unidic-lite，東京→トーキョー），去长音符和促音、ヅ/ヂ/ヲ 并入 ズ/ジ/オ；读音相同而汉字不同的词（橋 / 箸）是同音词，留作近音词。原始候选见 source/ja-v1-20261203/mined/confusables.jsonl。生成脚本 scripts/hotword_bench/build_ml.py，配方 recipe-ja-v1.yaml
- `hotword_bench@ko-v1-20261203`：韩语热词评测集，与西语 es-v1-20261111、葡语 pt-v1-20261117、阿拉伯语 ar-v1-20261127 同一做法，只用于评测，不进训练。韩语测试集（cv_ko、fleurs_ko、zeroth_ko、gsb_ko）里含热词的句子，热词由 Qwen3.8-27B 抽取 + 复核（label_hotwords.py，同一设置；原始标注 ts_asr_hotwords/versions/ko-v1-20261203/hotword-labels.jsonl）。每条记录存好固定的热词列表（metadata.bias_lists，已打乱顺序），评测器另跑不给列表的 none 条件：gold；k50 = 正确词 + 每个正确词最多 3 个近音词 + 同 split 正确词池随机词，补到 50 个；k50_no_gold 为同一批干扰词去掉正确词再补满。近音词是在 134,164 个韩语热词（测试集正确词 + 训练候选转写的热词标注）里按韩语读音键的编辑距离检索出的真实词（只用 CPU）。去掉空格后相同（서울 대학교 / 서울대학교）、只差词尾助词（서울 / 서울에서）或互相包含的词算同一个词；读音键把每个音节拆成字母，松音、紧音、送气音合并（ㄱㄲㅋ、ㄷㄸㅌ、ㅂㅃㅍ、ㅈㅉㅊ、ㅅㅆ），去掉不发音的初声 ㅇ，收音并成七个代表音，ㅐ/ㅔ、ㅒ/ㅖ、ㅙ/ㅚ/ㅞ 合并。原始候选见 source/ko-v1-20261203/mined/confusables.jsonl。生成脚本 scripts/hotword_bench/build_ml.py，配方 recipe-ko-v1.yaml
- `hotword_bench@pt-v1-20261117`：葡语热词评测集，与西语 es-v1-20261111 同一做法（对应中英 v3-20261020 的 cv_zh / cv_en），只用于评测，不进训练。三个葡语测试集（Common Voice 27.0 pt、FLEURS pt_br、MLS pt）里含热词的句子，热词由 Qwen3.8-27B 抽取 + 复核 （label_hotwords.py，与西语同设置；原始标注 ts_asr_hotwords/versions/pt-v1-20261117/hotword-labels.jsonl）。每条记录存好固定的热词列表（metadata.bias_lists，已打乱顺序），评测器另跑不给列表的 none 条件：gold；k50 = 正确词 + 每个正确词最多 3 个近音词 + 同 split 正确词池随机词，补到 50 个；k50_no_gold 为同一批干扰词去掉正确词再补满。近音词是在 79,894 个葡语热词（测试集正确词 + 葡语训练集热词标注 + YODAS 葡语字幕热词标注）里按葡语（巴西读法）读音键的编辑距离检索出的真实词（检索只用 CPU），原始候选见 source/pt-v1-20261117/mined/confusables.jsonl。生成脚本 scripts/hotword_bench/build_pt.py，配方 recipe-pt-v1.yaml
- `hotword_bench@ru-v2-20261211`：hotword_bench@ru-v1-20261203 去掉 4 条有问题的记录：两条 Common Voice 录音只念了参考句的开头（两个识别引擎的结果都不到参考长度的 40%，其中一条的热词正好在没念的部分），一条 Golos 录音测不到人声，一条 Golos 记录与另一条是同一段音频。其余记录、ID、文本与音频不变（音频索引指向 ru-v1-20261203 的文件），可与 ru-v1-20261203 逐条对照；去掉的记录与原因见 dropped.jsonl。各划分统计按保留的记录重算。生成脚本 scripts/eval_audit/drop_records.py。原说明：俄语热词评测集，与西语 es-v1-20261111、葡语 pt-v1-20261117、阿拉伯语 ar-v1-20261127 同一做法，只用于评测，不进训练。俄语测试集（cv_ru、fleurs_ru、golos_ru）里含热词的句子，热词由 Qwen3.8-27B 抽取 + 复核（label_hotwords.py，同一设置；原始标注 ts_asr_hotwords/versions/ru-v1-20261203/hotword-labels.jsonl）。每条记录存好固定的热词列表（metadata.bias_lists，已打乱顺序），评测器另跑不给列表的 none 条件：gold；k50 = 正确词 + 每个正确词最多 3 个近音词 + 同 split 正确词池随机词，补到 50 个；k50_no_gold 为同一批干扰词去掉正确词再补满。近音词是在 26,530 个俄语热词（测试集正确词 + 训练候选转写的热词标注）里按俄语读音键的编辑距离检索出的真实词（只用 CPU）。去掉重音符号、ё 并入 е 后相同的词，以及同一词干换格尾（Москва / Москве）算同一个词；读音键清浊音合并（б/п、в/ф、г/к、д/т、ж/ш、з/с）、易弱化的元音合并（о→а，е/э/и/ы→и）、去掉 ъ/ь、тся/ться→ца、重复字母合并。原始候选见 source/ru-v1-20261203/mined/confusables.jsonl。生成脚本 scripts/hotword_bench/build_ml.py，配方 recipe-ru-v1.yaml
- `hotword_bench@th-v1-20261203`：泰语热词评测集，与西语 es-v1-20261111、葡语 pt-v1-20261117、阿拉伯语 ar-v1-20261127 同一做法，只用于评测，不进训练。泰语测试集（cv_th、fleurs_th、gsb_th）里含热词的句子，热词由 Qwen3.8-27B 抽取 + 复核（label_hotwords.py，同一设置；原始标注 ts_asr_hotwords/versions/th-v1-20261203/hotword-labels.jsonl）。每条记录存好固定的热词列表（metadata.bias_lists，已打乱顺序），评测器另跑不给列表的 none 条件：gold；k50 = 正确词 + 每个正确词最多 3 个近音词 + 同 split 正确词池随机词，补到 50 个；k50_no_gold 为同一批干扰词去掉正确词再补满。近音词是在 91,173 个泰语热词（测试集正确词 + 训练候选转写的热词标注）里按泰语读音键的编辑距离检索出的真实词（只用 CPU）。NFKC（ำ = ํ + า）、去空格、泰文数字转阿拉伯数字后相同的词，以及互相包含的词算同一个词；读音键把辅音换成初声音类（ข ฃ ค ฅ ฆ→kh、ฐ ฑ ฒ ถ ท ธ→th、ซ ศ ษ ส→s、ร/ล/ฬ 合并等），去掉声调符号、็ 与 ์ 及其不发音的字母、响音前只管声调的 ห（หมู、หนู），元音按音质（长短合并、ใ = ไ）。原始候选见 source/th-v1-20261203/mined/confusables.jsonl。生成脚本 scripts/hotword_bench/build_ml.py，配方 recipe-th-v1.yaml
- `hotword_bench@v1-20261018`：热词评测集，只用于评测，不进训练。每条记录存好固定的热词列表（metadata.bias_lists，已打乱顺序），评测器另跑不给列表的 none 条件。中文列表 = 正确词 + doubao-seed-2-1-pro-260915 生成、deepseek-v4-pro-ga-260813 复核的易混词 + 同 split 热词池随机词，补到 50 个；*_no_gold 为同一批干扰词去掉正确词。AISHELL1-NE、LibriSpeech 另含官方列表。生成脚本 scripts/hotword_bench/
- `hotword_bench@v2-20261019`：热词评测集 v2，只用于评测，不进训练。记录、音频、正确词和其余条件与 v1-20261018 相同；中文切片的 k50 / k50_no_gold 换成从热词池检索的 pool50 / pool50_no_gold： 每个租户（约 200 句，按子集 / 领域语料分组）一个池 = 现网中文万词库（由现网 RAG 返回结果还原，8841 词）+ 租户句子的正确词及其复核易混词；以参考文本为查询，按 open-audio-llm 规则召回的打分公式取得分最高的 50 个（不设阈值）。pool50 = 正确词 + 检索出的干扰词，pool50_no_gold = 检索出的前 50 个干扰词；metadata.distractor_kinds 标出 confusable / tenant / base。各租户的池在 hotword-pools.jsonl.gz。生成脚本 scripts/hotword_bench/pool.py
- `hotword_bench@v3-20261020`：热词评测集 v3，只用于评测，不进训练。记录、音频、正确词和全部列表与 v2-20261019 相同（请求逐条一致，总指标可与 v2-20261019 直接比较），另加两种标签： metadata.hotword_types 为每个正确词按所在句子的意思标的类型（person / place / organization / product / work / term / other / common），contextasr_speech_zh 的 labels.domain_group 把 ContextASR 自带的自由文本领域归到 13 个大类，自由文本领域本身从 labels.domain 移到 metadata.domain （评测器按每个字符串标签分项，3,957 种取值会让 summary 超过 W&B 的 10 MB 上限）。doubao-seed-2-0-lite-260215 标注，deepseek-v4-pro-ga-260813 看着标注复核并以复核为准（类型复核后不变的占 98.5%）。生成脚本 scripts/hotword_bench/annotate.py，类型定义见 prompts.py
- 已并入的旧版本：`hotword_bench@id-v1-20261203`（COS：没有）、`hotword_bench@ja-v1-20261203`（COS：没有）、`hotword_bench@ru-v1-20261203`（COS：没有）

### hotword_bench_negative

八语种热词负例，机器空标注，固定干扰词，仅供评测

语言：ar、es、id、ja、ko、pt、ru、th · 任务：热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [hotword_bench_negative@v1-20261228](../../catalog/hotword_bench_negative.yaml#L1) | 4.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/hotword_bench_negative/` |

- `hotword_bench_negative@v1-20261228`：八语种 Common Voice test 原句，按来源和 ID 逐字核对参考。仅选 Qwen 抽取与热词字段均为空列表的记录。按旧版正例全集冻结词表，先定每语种 50 个干扰词，后排除全词表命中

### hungyi_lee_lectures

李宏毅 2025–2026 课程中英混说讲课

语言：en、zh · 任务：语音识别、语码转换语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [hungyi_lee_lectures@hf-4f17d601b7fd](../../catalog/hungyi_lee_lectures.yaml#L1) | 16.9 | 已登记 | 没有 |

- `hungyi_lee_lectures@hf-4f17d601b7fd`：李宏毅「機器學習2026」「生成式人工智慧與機器學習導論2025」两门课 15 个 YouTube 讲课视频，按配套的繁体中文字幕（VTT）切成 29,043 段、16.9 小时，单一讲者。内容是 AI Agent、上下文工程、注意力机制、大模型等，英文术语非常密集（token、agent、prompt、 context、embedding 等），34% 的中文句子含英文词，适合做“中文夹英文术语”的评测。字段带来源视频、标题、起止时间；文本就是视频 字幕，上传者说明字幕质量随来源、可能还需清洗。只有一个 train 划分。与 ntuml2021 是同一位讲者，不同年份、不同课程。 许可标 other 且没有写明条款，版权属课程方，仅用于内部研究评测

### hw_sft

热词 SFT 数据（ShareGPT 格式），含普通转写

语言：en、zh · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [hw_sft@hw-20261014-final-v4-20261127](../../catalog/text_final_v4.yaml#L4691) | 2,636.5 | 已登记 | 没有 |

- `hw_sft@hw-20261014-final-v4-20261127`：hw_sft@hw-20261014 的训练文本终版 v4：在 hw_sft@hw-20261014-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）201,575 条，value 46,107 处、date 11,989 处、time 10,219 处、digits 10,101 处、percent 5,740 处、decimal 4,109 处、latin 6 处；其中 128,408 条只改了热词（热词表里不在 target 中的词各自按规则 9 转换），按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`hw_sft@hw-20261014-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/hw_sft/`）

### indicvoices

22 种印度语言自然语音（IndicVoices）

语言：as、bn、brx、doi、gu、hi、kn、kok、ks、mai、ml、mni、mr、ne、or、pa、sa、sat、sd、ta、te、ur · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [indicvoices@hf-c96f9088f138](../../catalog/multilingual_multispeaker.yaml#L164) | — | 未登记 | 快照 20260914 |

### lookalike_table

TS 在线混合用的相近说话人查表

语言：en、zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [lookalike_table@v1-20261108](../../catalog/lookalike_table.yaml#L2) | — | 未登记 | 没有 |
| [lookalike_table@v2-samecorpus-20261108](../../catalog/lookalike_table.yaml#L54) | — | 未登记 | 没有 |

- `lookalike_table@v1-20261108`：每条注册音频在干扰人片段池里余弦最高的 32 个片段，供 open-audio-llm 在线 TS 混合挑"声音相近的干扰人"（训练配置的 lookalike_table，按文件路径引用，所以文件留在 /workspace/data/lookalike/v1-20261108/ 原处）。注册音频来自 librimix@960-current-audio-record-20260910-punc-20261102 与 aishellmix@pack3-current-audio-record-20260910-punc-20261102 的 train_1spk；候选来自 ts_interference_pool@v3-20261018 的 en / zh 划分（干扰人片段池）。嵌入用 WeSpeaker ECAPA-TDNN512-LM（ONNX，TS 评测集挑相近负样本用的同一模型），每段最多取前 6 秒；余弦 ≥ 0.75 的候选多半是同一人，跳过，避免目标缺席的混合被标错。构建脚本 open-audio-llm scripts/build_lookalike_table.py，读取代码 open_audio_llm.data.lookalike。2026-11-08 构建，2026-11-28 补登记；同目录 SHA256SUMS 与登记的 sha256 一致
- `lookalike_table@v2-samecorpus-20261108`：每条注册音频在同一语料其他说话人里余弦最高的 32 个片段，供 open-audio-llm 在线 TS 混合挑"声音相近的干扰人"（训练配置的 lookalike_table，按文件路径引用，所以文件留在 /workspace/data/lookalike/v2-samecorpus-20261108/ 原处）。注册音频来自 librimix@960-current-audio-record-20260910-punc-20261102 与 aishellmix@pack3-current-audio-record-20260910-punc-20261102 的 train_1spk；候选来自 同一语料本身（librimix / aishellmix train_1spk 的其他说话人，说话人按 `^([^_-]+)` 取）。嵌入用 WeSpeaker ECAPA-TDNN512-LM（ONNX，TS 评测集挑相近负样本用的同一模型），每段最多取前 6 秒；余弦 ≥ 0.75 的候选多半是同一人，跳过，避免目标缺席的混合被标错。构建脚本 open-audio-llm scripts/build_lookalike_table.py，读取代码 open_audio_llm.data.lookalike。2026-11-08 构建，2026-11-28 补登记；同目录 SHA256SUMS 与登记的 sha256 一致

### magichub_zh_en_codemix_conversation

中英混说双人自然对话分轨（MagicHub）

语言：en、zh · 任务：语音识别、语码转换语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_zh_en_codemix_conversation@magichub-20220926](../../catalog/magichub_conversation.yaml#L1) | 11.5 | 已登记 | 没有 |

- `magichub_zh_en_codemix_conversation@magichub-20220926`：Magic Data 在 MagicHub 开源的中英混说自然对话语料 ASR-SECoMiCSC：10 位 21–25 岁说话人（女 6 男 4）两两在室内用手机自由聊天，普通话夹英语词和短语， 每人一条独立音轨（16 kHz 单声道 WAV）。官方把全量约 22.5 小时分成 DEV（ASR-DevCECoMiCSC，12 段对话）和 TEST（9 段）两次发布，这里两部分都收：dev 6.32 小时对话（24 条音轨 12.44 h） 、test 5.20 小时对话（18 条音轨 10.10 h）。逐句人工转写带起止时间、说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、 [ENS] 等，SPKINFO.txt 记录说话人信息。官方称词正确率 99% 以上。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编）。 页面推荐用途为 ASR、对话机器人、TTS 和低资源研究

### mediaspeech

阿/西语 YouTube 媒体语音评测集

语言：ar、es · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [mediaspeech@openslr-108](../../catalog/mediaspeech.yaml#L1) | 20.0 | 已登记 | 没有 |

- `mediaspeech@openslr-108`：NTR Lab 发布的多语种 ASR 评测集 MediaSpeech（arXiv 2103.16193）：从 YouTube 上的新闻、访谈等媒体视频里自动切出短段，再人工转写， 每种语言约 10 小时。这里只保留阿拉伯语（2,505 段、10.00 h）和西班牙语（2,507 段、10.00 h），16 kHz 单声道 FLAC，每段一个同名 txt 转写， 小写、无标点，阿拉伯语未加音符。没有说话人和节目信息，也没有划分训练集，作者定位是评测用。 原始发布还有法语和土耳其语两个包，不在 AmphionASR 支持语种里，下载核对后已于 2026-12-08 删除，不在本版本内。原始音频版权归视频发布者，标注 CC BY 4.0

### meeting_benchmark

约 180 秒长度的中英会议转写评测集

语言：en、zh、zh-en · 任务：带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [meeting_180s_benchmark@v1-20261008](../../catalog/meeting_180s_benchmark.yaml#L1) | 21.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/meeting_180s_benchmark/` |

- `meeting_180s_benchmark@v1-20261008`：部署长度（约 180 秒）会议转写评测集：AISHELL-4 test、AliMeeting Test、AMI SDM test 各会议均匀取 6 个窗口，另有中文 / 英文 / 中英混合 6、8、10 人远场合成会议各 10 段；共 424 段 21.2 小时。仅用于评测

### meeting_selection_panel

会议模型选模面板（中英真实会议）

语言：en、zh · 任务：带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [meeting_selection_panel@v1-20261008](../../catalog/meeting_selection_panel.yaml#L1) | 12.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/meeting_selection_panel/` |

- `meeting_selection_panel@v1-20261008`：独立会议选模面板：AliMeeting 官方 Eval 8 场全部 120 秒窗口（中文）、NOTSOFAR 官方 dev 36 场每场一台设备的全部 120 秒窗口（英文 3–7 人）、CHiME-6 官方 dev 2 场全部 120 秒窗口（英文晚宴，仅报告）。不进训练，不按难度筛选

### meli

普英双语者访谈与朗读（MELI）

语言：en、zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [meli@dataverse-v1.2](../../catalog/meli.yaml#L1) | 42.5 | 已登记 | 没有 |

- `meli@dataverse-v1.2`：UBC 语言学系 Speech in Context Lab 的 MELI（LREC 2026）：2024 年在温哥华录制的 51 位普通话-英语双语者，每人分别用普通话和英语 做一场社会语言学访谈并朗读句子，普通话场次另有画地图任务。每人每种语言一个 44.1 kHz 16 bit 立体声 WAV，录音总长 42.5 小时 （含采访者，论文称被试语音约 30 小时）。每个 WAV 配 Praat TextGrid（task、utterance-corrected、words、phones 四层，人工校正后 用 Montreal Forced Aligner 对齐；普通话 TextGrid 是 UTF-16 编码），另有参与者语言背景表、地图扫描和文档。同一批说话人的 中英两种语言都有，适合双语者、口音和中英语音对比研究。许可证以 Dataverse 记录为准写 CC BY-NC-SA 4.0；语料自带 readme 写 CC BY 4.0，论文写 CC BY-NC 4.0，三处不一致，使用前需向作者确认。2026-11-14 起初直连源站只有约 10 KB/s，改经代理后下完

### mls_sidon

8 种语言有声书，音频经 Sidon 修复（MLS）

语言：de、en、es、fr、it、nl、pl、pt · 任务：语音识别、语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [mls_sidon@tts-unified-v0.1](../../catalog/tts_unified.yaml#L1089) | 50,834.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/mls_sidon/` |

- `mls_sidon@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等

### mtedx

TEDx 西语/葡语演讲（mTEDx，非商用）

语言：es、pt · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [mtedx@clean-v1-20261114](../../catalog/es_pt_spont_clean.yaml#L264) | 320.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/mtedx/` |
| [mtedx@hf-0b97ef40298d](../../catalog/mtedx.yaml#L1) | 334.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/mtedx/` |
| [mtedx@pt-train-v3-20261204](../../catalog/pt_train_v3.yaml#L444) | 146.1 | 已登记 | 没有 |
| [mtedx@pt-train-v3-20261204-hwconf-v1-20261207](../../catalog/pt_train_v3.yaml#L1124) | 39.3 | 已登记 | 没有 |
| [mtedx@test-v1-20261114](../../catalog/mtedx_test.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/mtedx/` |

- `mtedx@clean-v1-20261114`：mTEDx 西语、葡语 train 划分（清单 mtedx_es、mtedx_pt）。标注是字幕，丢弃以字幕式缩写改写、错位到邻句、掌声音乐标签为主；保留部分仍可能有轻度改写。mtedx_pt 有 60 个演讲也在 coraa@clean-v1-20261114 的 TEDx 子集里，两者不要重复累计。188,996 句 / 327.49 h 经 Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v8：西/葡数字拼写、por que/porque 统一后比较）保留 184,453 句 / 319.98 h，丢弃 4,543 句 / 7.51 h（2.3% 时长）。首轮 Qwen 未固定语言，被拒句子用固定语言的 Qwen 复核后按同一规则重判。试跑、抽检和误杀估计见 run_dir README
- `mtedx@hf-0b97ef40298d`：Multilingual TEDx（OpenSLR 100）的 HF Parquet 转存，只下了西语和葡语的 ASR 部分；整段讲座按官方 segments 切成句子，未含 iwslt2021 划分。转存 README 称丢弃了短于 0.5 秒或长于 30 秒的句子，实测只去掉了短于 0.5 秒的，长于 30 秒的仍在（train 西语 639 句、葡语 511 句，最长约 284 秒）。条数比官方少 1–2%，时长比官方 statistics.txt 少约 17%，差异原因未核实；以本条统计为准。讲者口音未标注。CC BY-NC-ND，仅限非商用。OpenSLR 原包在国内镜像上太慢，改用此转存
- `mtedx@pt-train-v3-20261204`：mTEDx 葡语演讲字幕（圆括号都是标注，方括号是译者补的词）。在 mtedx@pt-train-v2-20261129 上删去 1,707 条、2.64 h，改写 1,951 条，保留 84,741 条 / 146.05 h。删去：清洗时因太短直接放行、没有引擎与标注完全一致的行；只剩事件标注的行；带方括号（译者补的词，481 处里只有 45 处有引擎听到）或带外语、唱歌、引述类圆括号的行；v2 已登记的非葡语与只有标注的 1,052 条；删完标注后不到 2 个词、又没有引擎读对的行；删完标注后与葡语评测句（≥3 词）相同的行。改写：删去括号里的事件标注（(Risos)、(Aplausos)、(Música) 等；mTEDx 的圆括号都是标注，全部删去），以及句末单独成句、引擎都没听到的标注词（如演讲结尾的 "Aplausos."）。改过的行在 custom.text_revision 里保留原文和删掉的内容。起因：open-audio-llm-23 12-04 反馈葡语第一轮训练后，模型在没有人声的片段上输出 aham、não、Riso.、(Risos) (Aplausos) 等，和这两类训练行的文本一致。录音清单沿用上一版。被删、被改的每一行见 revision_log；抽检与误杀估计见运行目录 README
- `mtedx@pt-train-v3-20261204-hwconf-v1-20261207`：mtedx@pt-train-v3-20261204 里有热词的行（15,928 条）的热词训练版本，做法同 es-train-hwconf-v1：每行一条 asr_hotwords 记录，记录 ID、文本、热词与父版本相同，metadata.confusable_hotwords 为干扰词（训练时按 hotword_confusable_prob 放进列表），metadata.confusable_kinds 标明来源。每个热词最多 3 个，两种来源交替取： sound 为读音相近的真实葡语热词（hotword_bench 的葡语读音键与编辑距离，词库是各训练集的热词标注、至少出现两次，42,667 个）；neighbor 为检索器文本近邻表里的词，先删掉评测正确词 41,778 个、其他文字乱码 633 个、只差标点空格大小写和重音（重音）的 4,778 个、互相包含的 246,732 个、简单词形变化（复数词尾）的 1,194 个、读音键相同的拼写变体 11,692 个、缩写 505 个；再由 LLM 判断（judge_confusables.py：qwen-plus 判每个词的前 8 个候选，可用的不足 3 个时补判下一批 8 个，qwen3.7-plus 复核 qwen-plus 留下的），任一轮判为同指、同义或译名的 61,543 个、同一个词换形式的 77,696 个、不是真实词的 268,066 个删掉，没送 LLM 判过的 787,318 个不用，留下 386,924 个（各数字是全部来源合计的候选次数）；sound 候选做同样的检查。逐行再删与本行热词只是写法不同的、出现在本行文本里的。评测正确词（hotword_bench@pt-v1-20261117）不进候选，重叠 0。14,912 条（93.6%）有干扰词，平均每条 3.492 个。录音不复制，audio_index 指向父版本的源文件。open-audio-llm-b2 第十轮热词抗干扰实验（Flow AF-474）要求。质检与 20 条样例见 qc.yaml
- `mtedx@test-v1-20261114`：mtedx@hf-0b97ef40298d 的 es、pt test 划分，转成评测用的 AudioRecord：TEDx 演讲，自发、半即兴，补朗读测试集（FLEURS、Common Voice）之外的自发语音。音频为上游 Parquet 里的 FLAC，原样写出；转写取上游 transcript。只用于评测，不进训练
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`mtedx@pt-train-v2-20261129`（COS：没有）

### multi-talker-sd

AISHELL-1、LibriSpeech 合成的多人对话

语言：en、zh · 任务：语音识别、语码转换语音识别、连续语音分离、重叠语音检测、带说话人标注的语音识别、说话人分段与归属

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [multi-talker-sd@hf-be2d372003fd](../../catalog/multilingual_multispeaker.yaml#L223) | — | 未登记 | 快照 20260914 |

### multilingual_asr_bench

十二种语言公开 ASR 测试集（只用于评测）

语言：ar、de、en、es、fr、hi、id、ja、ko、pt、ru、zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [multilingual_asr_bench@v1-20261110](../../catalog/multilingual_asr_bench.yaml#L1) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/multilingual_asr_bench/` |
| [multilingual_asr_bench@v2-20261110](../../catalog/multilingual_asr_bench.yaml#L759) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/multilingual_asr_bench/` |

- `multilingual_asr_bench@v1-20261110`：FLEURS 与 Common Voice 17.0 的 test 划分覆盖中、英、阿、西、法、德、葡、日、韩、印地、俄、印尼十二种语言，另有 GigaSpeech 2 印尼语 test（YouTube）与 Casablanca 八种阿拉伯语方言 test（电视剧）。音频从各自登记的上游快照原样取出，不重编码；转写取上游原文（FLEURS 用 raw transcription）。只用于评测，不进训练
- `multilingual_asr_bench@v2-20261110`：FLEURS 与 Common Voice 17.0 的 test 划分覆盖中、英、阿、西、法、德、葡、日、韩、印地、俄、印尼十二种语言，另有 GigaSpeech 2 印尼语 test（YouTube）、Casablanca 八种阿拉伯语方言 test（电视剧）、Kathbath 印地语 test（手机朗读，已知/未知说话人）、VoxPopuli 法语和德语 test（欧洲议会发言）与 Golos 俄语 test（语音助手指令，众包/远场）。音频从各自登记的上游快照原样取出，只有 Kathbath 的 m4a 解码为 FLAC；转写取上游原文（FLEURS 用 raw transcription，VoxPopuli 用 raw_text）。v1-20261110 是不含 Kathbath、VoxPopuli、Golos 的前一版，两版共用 source/ 下的音频。只用于评测，不进训练

### nonverbalspeech38k

—

语言：en、zh · 任务：语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [nonverbalspeech38k@tts-unified-v0.1](../../catalog/tts_unified.yaml#L1141) | 130.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/nonverbalspeech38k/` |

- `nonverbalspeech38k@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等

### ntuml2021

台大机器学习课中英混说讲课（ML2021）

语言：en、zh · 任务：语音识别、语码转换语音识别、speech_translation

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ntuml2021@clean-zhen-v1-20261117](../../catalog/zhen_cs_clean.yaml#L212) | 10.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ntuml2021/` |
| [ntuml2021@eval-zhen-v1-20261117](../../catalog/zh_en_codeswitch_eval.yaml#L207) | 8.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ntuml2021/` |
| [ntuml2021@hf-1e121cc419e8](../../catalog/ntuml2021.yaml#L1) | 21.5 | 已登记 | 没有 |

- `ntuml2021@clean-zhen-v1-20261117`：ntuml2021@hf-1e121cc419e8 train 的中英混说清洗版本。音频解到本版本目录 audio/（16 kHz 单声道 PCM16，float 或多声道源转换），lhotse 清单在 manifests/；转写统一为 zhen-norm-v1（opencc 逐字繁转简，不做词汇替换；汉字之间、中英交界不留空格；英文单词之间一个空格；英文大小写保持源文本），原文存 custom.original_text。再用 Qwen3-ASR-1.7B 与 MOSS-Transcribe-Diarize 双引擎一致性清洗（与 TALCS、CS-Dialogue 的 clean-dual-qwen-moss-v1-20261009 同一组合和门槛），之后执行 zhen-post-v1 规则。逐条写入 custom.clean，不删除记录，读取时按 custom.clean.pass 过滤：17,779 句中 pass 17,384（10.4773 h）、reject 395。李宏毅 2021 机器学习课程中文讲课（台湾华语夹英文术语）人工字幕。源文本英文全小写，保持原样。post 规则把两个引擎都认错英文术语、参考正确的 bad_annotation 句收回（中文句含英文词、无数字和数学符号、两个引擎长度都在参考的 0.7–1.4 倍），全量 37 句，抽看约 95% 正确。试跑抽检和规则依据见 run_dir 的 README
- `ntuml2021@hf-1e121cc419e8`：台湾大学李宏毅 2021 年机器学习课的课堂录音（ICASSPW 2024 论文发布，作者含李宏毅），台湾普通话讲课，夹大量英文机器学习术语， 如 network、gradient、self-attention、discriminator、reward；每段带繁体中文转写和英文翻译，可做中英混说识别和语音翻译。 共 35,692 段、21.5 小时，几乎都是同一位讲者；转写里汉字之间以空格分隔，英文小写。约四成中文句子含英文词（train 39.6%、 test 39.0%）。train 20 讲、test 14 讲互不重叠；dev 的 2,997 段全部也在 test 里（同一批片段，不是独立划分），评测时只用 test 即可。音频是 16 kHz 双声道 float WAV。数据卡未说明转写方式。数据集信息标 MIT
- 含派生版本（与源数据可能重叠）

### open_asr_leaderboard

Open ASR 榜公开测试集的 HF 快照

语言：de、en、es、fr、it、nl、pt、zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [open_asr_leaderboard@hf-snapshots-20261124](../../catalog/open_asr_leaderboard.yaml#L2) | — | 未登记 | 没有 |
| [open_asr_leaderboard@v1-20261124](../../catalog/open_asr_leaderboard.yaml#L79) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/open_asr_leaderboard/` |

- `open_asr_leaderboard@hf-snapshots-20261124`：https://huggingface.co/spaces/hf-audio/open_asr_leaderboard（v1.16.2，2026-11-20）评分用到的公开数据，按 https://github.com/huggingface/open_asr_leaderboard (commit c4696193a333) 的评测脚本（qwen/submit_jobs.sh、submit_jobs_ml.sh）列出的仓库和配置下载，每个仓库固定一个 revision，文件原样保存。印地语（Voice Arena 私有集与 lattice 打分）和英文私有集不在其中
- `open_asr_leaderboard@v1-20261124`：open_asr_leaderboard@hf-snapshots-20261124 转成的 AudioRecord：英文 7 个默认公开集加 URGENT24 Clean，多语种 7 种语言的 FLEURS、Common Voice、MLS 和 AISHELL-1。音频取自 Parquet 原样写出；target 是上游原始文本，不做规范化。只用于评测，不进训练
- 含派生版本（与源数据可能重叠）

### opendatalab_multilingual

8 个语种的语音识别数据（OpenDataLab）

语言：ar、cs、hu、ko、ru、sr、th、vi · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [opendatalab_multilingual@ar-teacher-cohere-20261230v2](../../catalog/af941_ar_cohere_v2_20261230.yaml#L504) | 997.6 | 已登记 | 没有 |
| [opendatalab_multilingual@ar-train-v1-20261128](../../catalog/ar_train_v1.yaml#L1075) | 1,038.0 | 已登记 | 没有 |
| [opendatalab_multilingual@ar-train-v1-20261128-hwconf-v1-20261207](../../catalog/ar_train_v1.yaml#L1850) | 382.7 | 已登记 | 没有 |
| [opendatalab_multilingual@computer-2-20261009](../../catalog/opendatalab_multilingual.yaml#L1) | 8,588.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/opendatalab_multilingual/`、`amphion-audio-backup-1373259071:computer-2/audio/`（原始数据）、`amphion-audio-backup-1373259071:opendatalab-multilingual/`（原始数据） |
| [opendatalab_multilingual@th-train-v1-20261203](../../catalog/th_train_v1.yaml#L472) | 1,048.9 | 已登记 | 没有 |

- `opendatalab_multilingual@ar-teacher-cohere-20261230v2`：AF-941 V2 阿语 Cohere Transcribe 2.0 全量清洗版（opendatalab_multilingual@ar-train-v1-20261128 派生）：保留 323,330 条 / 997.577 h（含热词行 78,872 条），规则为非空、hit_eos、lp_p10 >= -0.3（较 V1 -0.1 放宽以保留方言与带噪语料）、ctc_cover <= 4.0、ar-v1 规整、剔除 ar-4/ar-5 及双评测集同句隔离。配套热词白名单 train_hotwords_include_records 已随版本登记
- `opendatalab_multilingual@ar-train-v1-20261128`：OpenDataLab 阿拉伯语训练版本：opendatalab_multilingual@computer-2-20261009 的 ar（ar-all.jsonl，16 kHz 单声道 WAV，录音清单直接指向源 WAV；源 ar 目录 2026-11-28 从 COS 恢复）。去掉阿拉伯语评测集（ar-eval-v1-20261127）的 Common Voice 24.0 / 17.0 dev+test 说话人（1,081 人），以及去元音符号、统一 alef / ya / ta marbuta、去标点后与评测句相同的句子（37,204 句：CV 24.0 dev/test、MGB-2 dev/test、FLEURS test、Casablanca、CV 17.0 test）；时长 0.3–30 秒。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9：阿拉伯语按 AmphionEval 原生打分口径统一写法后再比较），先抽样试跑、看过被拒样本。原转写同 MASC 规整过（hamza 写成光 alef、词尾 ة 写成 ه、没有标点）：先按两个引擎的写法还原拼写再按同一规则重判（还原 1,550,685 个词，重判后多保留 2,324 句），没有引擎依据的词尾 ه 按词表改为 ة（27,489 处；词表取第一批最终文本与 OpenDataLab 全部引擎输出）；ى 按原文（试跑里改写 ى 多出错）。训练文本 ar-v1：去元音符号与延长符、东阿拉伯数字改西式、阿拉伯标点（، ؛ ؟）且句末有标点，与 AmphionEval 原生打分口径一致；含波斯 / 乌尔都字母的行（ar-4）和含阿拉伯、拉丁以外文字的行（ar-5）去掉。保留 345,656 句 / 1037.96 h（源 346,828 句 / 1039.47 h）。许可：发布方没有写明（opendatalab_multilingual@computer-2-20261009 未登记许可）；用户 2026-11-28 决定使用，风险自担。只含清洗通过的行；custom.hotwords 是 Qwen3.8-27B 标的热词（92,192 句有），custom.source_text 是规整前的原文。规则、试跑与质检见 run_dir README 和 finalize-v2.json
- `opendatalab_multilingual@ar-train-v1-20261128-hwconf-v1-20261207`：opendatalab_multilingual@ar-train-v1-20261128 里有热词的行（92,192 条）的热词训练版本，做法同 es-train-hwconf-v1：每行一条 asr_hotwords 记录，记录 ID、文本、热词与父版本相同，metadata.confusable_hotwords 为干扰词（训练时按 hotword_confusable_prob 放进列表），metadata.confusable_kinds 标明来源。每个热词最多 3 个，两种来源交替取： sound 为读音相近的真实阿语热词（hotword_bench 的阿语读音键与编辑距离，词库是各训练集的热词标注、至少出现两次，35,979 个）；neighbor 为检索器文本近邻表里的词，先删掉评测正确词 16,502 个、其他文字乱码 56,192 个、只差标点空格大小写和重音（元音符号、hamza 写法）的 10,591 个、互相包含的 264,777 个、简单词形变化（冠词与前缀、复数与阴性词尾）的 14,262 个、读音键相同的拼写变体 10,161 个、缩写 31 个；再由 LLM 判断（judge_confusables.py：qwen-plus 判每个词的前 8 个候选，可用的不足 3 个时补判下一批 8 个，qwen3.7-plus 复核 qwen-plus 留下的），任一轮判为同指、同义或译名的 82,841 个、同一个词换形式的 165,614 个、不是真实词的 285,623 个删掉，没送 LLM 判过的 532,469 个不用，留下 198,953 个（各数字是全部来源合计的候选次数）；sound 候选做同样的检查。逐行再删与本行热词只是写法不同的、出现在本行文本里的。评测正确词（hotword_bench@ar-v1-20261127、ts_asr_hotwords@ar-v1-20261127）不进候选，重叠 0。76,096 条（82.5%）有干扰词，平均每条 3.597 个。录音不复制，audio_index 指向父版本的源文件。open-audio-llm-b2 第十轮热词抗干扰实验（Flow AF-474）要求。质检与 20 条样例见 qc.yaml
- `opendatalab_multilingual@computer-2-20261009`：OpenDataLab 多语言语音识别数据，8 个语种（ar 阿拉伯语、cs 捷克语、hu 匈牙利语、ko 韩语、ru 俄语、sr 塞尔维亚语、th 泰语、vi 越南语），每语种约 1000 小时。16 kHz 单声道 WAV 切片，每个语种一份 JSONL 清单（id、audio.path/duration/snr、text.content/lang、pjwk_cates 内容分类）。清单中 audio.path 相对于本版本目录。不分 train/dev/test
- `opendatalab_multilingual@th-train-v1-20261203`：OpenDataLab 泰语训练版本（opendatalab_multilingual@computer-2-20261009 的 th，12-03 从 COS 恢复；音频不复制，清单指向源 WAV；scripts/build_odl_th.py）。没有说话人标签，custom 保留 pjwk 内容类别和 SNR。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文，只去掉零宽字符、合并空格；元音 ำ 统一写成单个字符 U+0E33（原文常拆成 U+0E4D + U+0E32，中间可夹声调符号，prepare_text_ml.th_canon）；泰文句末不用标点，所以不补句号（finalize_ml.written）。去掉与泰语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 6 个字，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的（去掉 4 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉。保留 491,002 句 / 1048.87 h（源 491,570 句 / 1049.51 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按 NFKC 后去空格的子串在文本里出现才保留（165,009 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/th/opendatalab_multilingual.json
- 含派生版本（与源数据可能重叠）

### opendialog

网络真实音频中挖出的中英双人对话（OpenDialog）

语言：en、zh · 任务：语音识别、带说话人标注的语音识别、说话人分段与归属

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [opendialog@hf-be9e48fbc34b](../../catalog/opendialog.yaml#L1) | 6,832.5 | 已登记 | 没有 |
| [opendialog@train-label-v1-20261203](../../catalog/opendialog.yaml#L60) | 6,705.0 | 已登记 | 没有 |

- `opendialog@hf-be9e48fbc34b`：小米 k2-fsa 团队（ZipVoice-Dialog 论文）从大规模网络真实音频中挖掘的双人口语对话：经人声检测、转写和多阶段筛选得到对话片段，共 1,045,350 段、6,832.5 小时， 其中英语 766,628 段 5,073.9 小时、中文 278,722 段 1,758.6 小时，每段 1–30 秒。manifest.en.jsonl、manifest.zh.jsonl 每行一段 24 kHz mp3 对话，给出带 [S1]/[S2] 说话人标记的自动转写（不是人工转写）和 DNSMOS 分；音频打包在 audio/en 的 77 个、audio/zh 的 28 个 tar 里。按条目 id 前缀看来源：英语 YouTube 3,873.5 h、 B 站 948.5 h、喜马拉雅 251.9 h（抽样里有动画片配音）；中文喜马拉雅 1,450.1 h、B 站 289.7 h、YouTube 18.8 h。论文未另写来源。英语 tar 里另有 35 个文件不在清单中。 ModelScope 有同名镜像。CC BY-NC 4.0
- `opendialog@train-label-v1-20261203`：OpenDialog（ZipVoice-Dialog 的双人对话片段，每段不超过 30 秒，共 1,045,350 段 / 6,832.5 h：en 5,073.9 h、zh 1,758.6 h）逐段按音频核对上游文本。上游是 WhisperD 模型转写（不是人工），带 [S1]/[S2] 说话人轮次。每段用 Qwen3-ASR-1.7B（en/zh）转写。zh：上游与 Qwen 统一写法后比无调拼音，CER ≤15 保留上游。en：上游是逐字转写（重复、截断词、叠说附和），先去掉不流畅成分（丢截断词、合并重复、whisper 规整器），替换加插入 ≤10% 且总编辑 ≤30% 保留上游；试跑 1,000 段直接按 WER 比，被拒的约七成是误杀。没过的段跑第二引擎（en whisper-large-v3，zh FireRedASR2-AED）：en 上游与 whisper 通过同一检验仍保留上游；否则 Qwen 与第二引擎 ≤10 改用 Qwen 文本（train_en_qwen、train_zh_qwen，不分说话人，metadata 留上游原文和第二引擎文本）；都不过的丢。保留：train_en 751,484 段 / 4,986.7 h，train_en_qwen 3,480 / 18.6 h，train_zh 250,245 / 1,584.2 h，train_zh_qwen 19,008 / 115.5 h。丢弃 en 68.6 h、zh 58.8 h。各抽 20 条：en 约 8 条是上游真错，约 7 条误杀（人名列表、’em/them 等口语缩写、叠说顺序）；zh 多是上游漏写半段、方言听错，或外语教学片段把外语写成中文音译，约 4 条误杀。说话人轮次在 metadata.turns，未核对。自动语种抽查保留段各 2,000 段：zh 有 20 段判英语，都是中英夹杂的英语教学；en 有 1 段法语。en 文本约 0.02% 是法语、德语教学对话，照写外语原文，未处理。文本：去掉 [LAUGHS] 等事件标记。英文截断连字符改逗号，按规则 2 标点集合确定性规整，词不改，含非拉丁字母的段丢。中文繁转简，做规则 7（空格）、5（字母连写）、9（阿拉伯数字），句末补句号。音频是版本目录 audio/ 下从上游 tar 原样取出的 24 kHz 单声道 mp3。CC BY-NC 4.0，用户 2026-12-01 确认所有授权都可用于训练
- 含派生版本（与源数据可能重叠）

### real_t

真实会议目标说话人提取评测（REAL-T）

语言：en、zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [real_t@hf-39ca3b88ffd4](../../catalog/real_t.yaml#L1) | 11.3 | 已登记 | 没有 |

- `real_t@hf-39ca3b88ffd4`：REAL-TSE 挑战赛（IEEE SLT 2026 卫星挑战赛）的目标说话人提取评测包：给定真实多人对话的混合片段和目标说话人的注册语音， 恢复目标说话人的语音；没有干净参考，用目标说话人的转写算识别错误率评估。每个试次是一对混合片段和注册片段，多个试次可共用 同一段混合音频；混合片段平均 17–18 秒，约一半时间有两人以上同时说话。dev 与 Interspeech 2025 论文的 PRIMARY 划分试次相同， eval1 取自同一批公开语料但会话不重叠，eval2 是新录制的中英文会议。全部为 16 kHz 单声道 16 bit WAV，每个试次附目标说话人 转写（eval 的转写已按 Whisper large-v2 分词器重新规范化）和重叠时段 JSON。本发布 v1.0.1 只新增了挑战赛剔除样本表，音频和 元数据与 v1.0.0（2026-08-23）相同。CC BY-SA 4.0；dev 和 eval1 派生自 AISHELL-4、AliMeeting、CHiME-6（CC BY-SA 4.0）、 AMI（CC BY 4.0）、DiPCo（CDLA-Permissive-1.0），使用时需同时引用来源语料

### replaydf

ReplayDF 扬声器重放录音（伪造检测）

语言：de、en、es、fr、it、pl · 任务：deepfake_detection

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [replaydf@hf-7e9b41244104](../../catalog/replaydf.yaml#L1) | 133.8 | 已登记 | 没有 |

- `replaydf@hf-7e9b41244104`：ReplayDF（Müller et al., Interspeech 2025）：把真人语音（M-AILABS 有声书）和 MLAAD v5 的 TTS 伪造语音用不同的扬声器播放、再用不同的麦克风录回来，研究重放攻击对伪造检测的影响。发布方说明为 109 种扬声器-麦克风组合、4 种 TTS 模型，目录里是 110 个录制编号（labels.setup，labels.mic、labels.loudspeaker 为设备），6 种语言（en、de、fr、es、it、pl），全部是重新录制的音频，没有原始未重放的文件。标签取各组合目录下的 meta.csv（bona-fide / spoof，labels.generator 为 TTS 架构或 bonafide，metadata.original_file 为被重放的原始文件）。共 52,800 条、133.77 小时（22.05 kHz，其中 6,240 条是双声道），真人 26,400、伪造 26,400（bark、vits、xtts_v1.1、xtts_v2 各 6,600），每种语言 8,800 条。上游有一处元数据错误：录制编号 0129dbe27753 目录里的 meta.csv 是 09252b6aeda2 的副本（uid 和设备列写的是后者，音频哈希两边不同），所以标签按目录内的相对路径对应 meta.csv，设备改取 aux/<编号>/info.txt（第一行扬声器、第二行麦克风）。发布方没有划分，全部放在 train。另含每个组合的录制说明、扫频与房间冲激响应（aux/，不生成记录）和 MOS 打分（mos/），原样保留在 source 目录。本地鉴伪评测集里没有 ReplayDF，两边音频哈希没有重合。 AF-642 第四批：开发机经 hf-mirror 直接从 Hugging Face 下载（不经 COS 暂存目录），每个文件和固定提交的 LFS SHA256 / git blob SHA1 核对。许可原样为非商用（CC BY-NC 4.0）；创始人 12-15 决定可入库并用于训练

### retention_replay

原版 Qwen3-ASR 标注的多语种保持数据

语言：ar、de、fr、it、ja、ko、nl、pt、ru · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [retention_replay@qwen3-base-v1-20261124](../../catalog/retention_replay.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/retention_replay/` |

- `retention_replay@qwen3-base-v1-20261124`：9 种语言（德、法、葡、意、荷、日、韩、俄、阿）的训练音频，每种抽 6,000 条 2–20 秒，目标为冻结的 Qwen3-ASR-1.7B 强制语言后的转写，用于训练时保持原版在这些语言上的能力（KL 保持）。Common Voice、MLS 引用原文件；mls_sidon 的意、荷只取原始 MLS train 划分，转成 16 kHz FLAC 存在本版本 audio/。与语料原文的错误率超过 0.5 的条目丢弃，原文保留在 metadata.corpus_text

### sot_many_speaker_word_zh_en

—

语言：en、zh · 任务：带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [sot_many_speaker_word_zh_en@pilot-v1-20261008](../../catalog/sot_many_speaker_word_zh_en.yaml#L8055) | 46.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/sot_many_speaker_word_zh_en/` |
| [sot_many_speaker_word_zh_en@word-v1-20261008](../../catalog/sot_many_speaker_word_zh_en.yaml#L2) | 2,128.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/sot_many_speaker_word_zh_en/` |

- `sot_many_speaker_word_zh_en@pilot-v1-20261008`：6-12 人词级长混音的小规模验证（2026-10-08），占位登记，不用于训练：r1（±5 dB 增益、轮次 SINR -8 dB）strong 档低 SNR 被筛掉过多，只作校准证据；r2（±3 dB、-10 dB）364 条；control-noclean 是不带 clean 过滤的对照池，196 条。全量数据见 word-v1-20261008，它取代了这三组。三组各在一个子目录里，records 和 audio 与生成目录硬链接，没有复制。任务和配方不要引用此版本。脚本 scripts/label_registration/register_many_speaker.py
- `sot_many_speaker_word_zh_en@word-v1-20261008`：6-12 人词级长混音（2026-10-08，amphiondata feat/many-speaker-word-level-synthesis）：每条 180 秒，由多个说话人的词段交替、重叠拼成，加模拟房间脉冲响应和噪声；训练 42,000 条、dev 280、test 280（中文和英文各占一部分），共约 2128 小时（混音时长，不是独立语音时长）。录音是 audio/ 下的 flac，audio-index 指向它们；records 在 shards/，每条含说话人归属、词级时间戳和声学参数。中文来源的词级对齐见各来源数据集的 alignment-v1-20261008。自动验收（时间线、分区、token 数、SNR、波形重建）0 项失败，未经人工听审；词时间是自动强制对齐，说话人身份只在单个语料内成立。audio 与 shards 由生成目录硬链接而来，没有复制。生成日志和代码快照在 build_logs/。脚本 scripts/label_registration/register_many_speaker.py

### sot_multispeaker_zh_en

1–5 人中英合成混音，按人完整转写

语言：en、zh、zh-en · 任务：带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [sot_multispeaker_zh_en@synthetic-v2-20260915](../../catalog/sot_multispeaker_zh_en.yaml#L1) | 7,664.4 | 已登记 | 没有 |
| [sot_multispeaker_zh_en@synthetic-v2-timestamps-v1-20260919](../../catalog/sot_multispeaker_zh_en.yaml#L33219) | — | 未登记 | 没有 |

- `sot_multispeaker_zh_en@synthetic-v2-20260915`：1～5 人中英混音，完整按人转写；200 万 train、1 万 dev、1 万 test。原版没有字词对齐时间戳
- `sot_multispeaker_zh_en@synthetic-v2-timestamps-v1-20260919`：时间戳版本已登记、尚在准备：复用 v2 原混音，新增每次发言起止时间。源对齐和质检未全部完成，尚未发布可训练记录；不将计划条数计为已完成数据
- 含派生版本（与源数据可能重叠）

### speech_deepfake_bench

伪造语音检测评测集（SpoofRadar、DF-Arena）

语言：ar、de、en、es、ro、ru、zh · 任务：deepfake_detection

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [speech_deepfake_bench@v1-20261103](../../catalog/speech_deepfake_bench.yaml#L1) | 3,463.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/speech_deepfake_bench/` |

- `speech_deepfake_bench@v1-20261103`：SpoofRadar v1.0 与 Speech-DF-Arena 两个伪造语音检测排行榜使用的 16 个公开评测集，只用于评测，不进训练。每条记录的 target 为 bonafide（真人）或 spoof（伪造），metadata.protocols 保留两个榜单 protocol 中的原始样本 ID，可直接生成提交用的打分文件。官方 protocol 原样保存在 source/protocols/。各数据集许可证不同（ADD、Codecfake 为 CC BY-NC-ND 4.0，XMAD-Bench 为 CC BY-NC-SA 4.0），仅限内部研究评测，不得再分发

### speechfake

SpeechFake 双语伪造训练集（BD 部分）

语言：en、es、et、fa、fi、fr、gl、he、hi、hu、id、is、it、ja、ka、ko、lv、zh · 任务：deepfake_detection

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [speechfake@modelscope-master-20261215](../../catalog/speechfake.yaml#L1) | 1,098.0 | 已登记 | 没有 |

- `speechfake@modelscope-master-20261215`：SpeechFake（Ant Group 2025）：大规模伪造语音检测数据。这里只收官方 baseline 实验的训练清单 metadata/experiments/baseline/train_all.csv 用到的双语（BD）部分和真人部分，再加上传方训练配方额外用的 Real/CommonVoice：共 869,790 条 16 kHz 单声道 wav（1 条 32 kHz）、1,097.95 小时，真人 240,636、伪造 629,154。伪造按生成方式分 TTS 276,422、语音转换 VC 192,210、神经声码器重合成 NV 160,522，来自 30 个模型（CosyVoice、OpenVoice、HiFiGAN、Tortoise、MeloTTS、ChatTTS、Seed-VC、FireRedTTS 等），labels.generator 为 TTS / VC / NV 或 bonafide，labels.model 为模型名，labels.speaker 为清单里的说话人编号（873 个）。语言以英文（475,622）和中文（326,596）为主，Common Voice 真人另有 16 种语言各约 5,000 条（不在 train_all.csv 里，labels.note 注明）。baseline 的 dev / test 和多语（MD）部分没有下载，完整元数据（metadata.zip）、README、LICENSE 存在 record/。 经 COS 暂存目录 incoming/majunjie/20261210-deepfake/ 入库（AF-642，马浚杰从官方源下载上传，每个文件上传后读回比对 SHA256；开发机拉取后逐个文件对照上传清单 partial-batch-*.json 的 SHA256 和字节数核对）。 评测隔离：按语料原始语句编号（LibriTTS、VCTK、AISHELL-1/3、LJSpeech）和 speech_deepfake_bench 比对，源语句被评测集用到的记录登记为 bench-overlap-<划分> 名单（codecfake 333,576；dfadd 9,297；librisevoc-all 134,625；librisevoc-test 23,187；xmad-bench 3,818），记录仍留在 train，要报某个评测集的盲测成绩时用对应名单作 exclude_records

### starrail_voice

《崩坏：星穹铁道》多语配音，TTS 用

语言：en、ja、ko、zh-CN · 任务：语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [starrail_voice@tts-unified-v0.1](../../catalog/tts_unified.yaml#L1336) | 692.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/starrail_voice/`、`amphion-tts-data-1373259071:starrail-voice/`（原始数据） |

- `starrail_voice@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等

### talcs

中英语码转换课堂语音（TALCS）；含热词和加噪版

语言：en、zh · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [talcs@clean-dual-qwen-moss-v1-20261009](../../catalog/zh_source_clean_20261009.yaml#L500) | 553.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/talcs/` |
| [talcs@eval-20260804](../../catalog/open_audio_eval.yaml#L187) | 23.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/talcs/` |
| [talcs@eval-zhen-v1-20261117](../../catalog/zh_en_codeswitch_eval.yaml#L3) | 23.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/talcs/` |
| [talcs@icefall-20260908](../../catalog/icefall_runtime.yaml#L1971) | 587.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/talcs/` |
| [talcs@legacy-20260804](../../catalog/icefall_base.yaml#L1576) | 587.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/talcs/` |
| [talcs@punc-written-v1-20261029](../../catalog/zh_punc_written_v1.yaml#L348) | 555.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/talcs/` |
| [talcs_hotwords@hotwords-v1-20260805](../../catalog/local_lhotse_derived.yaml#L222) | 555.9 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/talcs_hotwords/` |
| [talcs_traffic_snr0@icefall-20260908](../../catalog/icefall_runtime.yaml#L3967) | 23.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/talcs_traffic_snr0/` |
| [talcs_traffic_snr0@recipe-1](../../catalog/icefall_traffic_derived.yaml#L99) | 23.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/talcs_traffic_snr0/` |
| [talcs_traffic_snr10@icefall-20260908](../../catalog/icefall_runtime.yaml#L4175) | 23.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/talcs_traffic_snr10/` |
| [talcs_traffic_snr10@recipe-1](../../catalog/icefall_traffic_derived.yaml#L351) | 23.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/talcs_traffic_snr10/` |
| [talcs_traffic_snr15@icefall-20260908](../../catalog/icefall_runtime.yaml#L4279) | 23.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/talcs_traffic_snr15/` |
| [talcs_traffic_snr15@recipe-1](../../catalog/icefall_traffic_derived.yaml#L477) | 23.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/talcs_traffic_snr15/` |
| [talcs_traffic_snr20@icefall-20260908](../../catalog/icefall_runtime.yaml#L4383) | 23.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/talcs_traffic_snr20/` |
| [talcs_traffic_snr20@recipe-1](../../catalog/icefall_traffic_derived.yaml#L603) | 23.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/talcs_traffic_snr20/` |
| [talcs_traffic_snr5@icefall-20260908](../../catalog/icefall_runtime.yaml#L4071) | 23.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/talcs_traffic_snr5/` |
| [talcs_traffic_snr5@recipe-1](../../catalog/icefall_traffic_derived.yaml#L225) | 23.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/talcs_traffic_snr5/` |
| [talcs@legacy-20260804](../../catalog/icefall_base.yaml#L1576) | 300.0 | [参考表](https://ccnuebbmik1f.feishu.cn/wiki/CEXFwEjPoi2bIukVjk9c5FdOn12?sheet=3d4d23) | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/talcs/` |

- `talcs@clean-dual-qwen-moss-v1-20261009`：talcs@icefall-20260908 的 train 监督片段，经 Qwen3-ASR-1.7B 与 MOSS-Transcribe-Diarize 双引擎一致性清洗（与 2026-10-08 的 primewords、aishell3、aidatatang、magicdata、magicdata_ramc 同一流程）；逐条写入 custom.clean（pass、reason、action、engine_status、两引擎各自和互相的 CER、MOSS 说话人段），不删除记录，读取时按 require_clean_pass 过滤。音频沿用源版本，不复制。规则 consensus-v6 / wenetspeech-faithful-v5：350000 条中 pass 347533、reject 2467。少于 2 个字的 too_short 共 541 条按规则不经引擎直接 pass。restore_disfluency 改写了 2039 条的 text（原文留在 custom.original_text）；无标点清单另把 8281 条的标点和撇号去掉。引擎原始结果和复核清单在 evidence/。脚本 scripts/zh_source_clean/register_clean_dual.py
- `talcs@punc-written-v1-20261029`：talcs@icefall-20260908 训练集原标注加书面化标点（GB/T 15834，逗号从紧）：微调后的 Qwen3-4B（Qwen3.8-27B 的 9.6 万条输出蒸馏）以 Qwen3-ASR-1.7B 听音频得到的带标点转写作语气提示，只往原标注里插标点。模型改动了原文的条目，把模型输出的标点按字对齐搬回原标注；每条以 。？！ 结尾；原标注的字、空格（首尾除外）和大小写不变。没有汉字的条目（英文句子、拼读字母）和标注为空的条目原样保留。文件与源 supervisions 条数、顺序相同，只换 text。试点 200 条人工参照上：WenetSpeech markF1 92.4、其他来源 88.9（老师 93.2 / 88.2，原 FireRedPunc 79.8）
- 含派生版本（与源数据可能重叠）

### task43_train_exclusions

—

语言：ar、en、und、zh · 任务：语音识别、noise、目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [task43_train_exclusions@round8-20261216](../../catalog/task43_train_exclusions.yaml#L1) | — | 未登记 | 没有 |

- `task43_train_exclusions@round8-20261216`：核对整窗转写、声纹、方言来源和声音类别。候选名单已登记到各自的源版本。RAMC 应答及粤语名单各有包含关系，场景池两例仅作诊断。原记录和正在训练的配置保持不变

### ts_asr_benchmark

合成的中文目标说话人 ASR 评测集

语言：ar、en、es、id、ja、ko、pt、ru、th、zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_asr_benchmark@ar-v1-20261127](../../catalog/ts_asr_benchmark.yaml#L13655) | 42.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@ar-v1-audit-20261210](../../catalog/ts_asr_benchmark.yaml#L29425) | 33.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@ar-v1-enroll-fix-20261209](../../catalog/ts_asr_benchmark.yaml#L27235) | 2.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@en-v1-20261031](../../catalog/ts_asr_benchmark.yaml#L7106) | 44.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@en-v1-audit-20261210](../../catalog/ts_asr_benchmark.yaml#L28440) | 20.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@en-v1-enroll-fix-20261209](../../catalog/ts_asr_benchmark.yaml#L26806) | 2.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@en-v1-hotword-labels-20261102](../../catalog/ts_benchmark_hotword_labels.yaml#L5793) | 44.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@en-v1-silence-20261210](../../catalog/ts_asr_benchmark.yaml#L28161) | 1.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@en-xsession-v1-20261210](../../catalog/ts_asr_benchmark.yaml#L28333) | 1.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@es-v1-20261110](../../catalog/ts_asr_benchmark.yaml#L9371) | 43.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@es-v1-audit-20261210](../../catalog/ts_asr_benchmark.yaml#L31128) | 43.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@es-v1-enroll-fix-20261209](../../catalog/ts_asr_benchmark.yaml#L26951) | 2.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@id-v1-20261203](../../catalog/ts_asr_benchmark.yaml#L20084) | 42.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@id-v1-audit-20261211](../../catalog/ts_asr_benchmark.yaml#L37518) | 42.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@id-v1-enroll-fix-20261209](../../catalog/ts_asr_benchmark.yaml#L27664) | 2.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@ja-v1-20261203](../../catalog/ts_asr_benchmark.yaml#L15798) | 42.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@ja-v1-audit-20261211](../../catalog/ts_asr_benchmark.yaml#L39641) | 42.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@ja-v1-enroll-fix-20261209](../../catalog/ts_asr_benchmark.yaml#L27378) | 2.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@ko-v1-20261203](../../catalog/ts_asr_benchmark.yaml#L22227) | 43.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@ko-v1-audit-20261211](../../catalog/ts_asr_benchmark.yaml#L41784) | 21.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@ko-v1-enroll-fix-20261209](../../catalog/ts_asr_benchmark.yaml#L27807) | 2.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@listening-review-v1-20261026](../../catalog/listening_review.yaml#L303) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@pt-v1-20261117](../../catalog/ts_asr_benchmark.yaml#L11513) | 42.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@pt-v1-audit-20261210](../../catalog/ts_asr_benchmark.yaml#L33270) | 42.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@pt-v1-enroll-fix-20261209](../../catalog/ts_asr_benchmark.yaml#L27093) | 2.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@ru-v1-20261203](../../catalog/ts_asr_benchmark.yaml#L24372) | 42.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@ru-v1-audit-20261211](../../catalog/ts_asr_benchmark.yaml#L42789) | 38.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@ru-v1-enroll-fix-20261209](../../catalog/ts_asr_benchmark.yaml#L27952) | 2.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@th-v1-20261203](../../catalog/ts_asr_benchmark.yaml#L17941) | 42.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@th-v1-audit-20261211](../../catalog/ts_asr_benchmark.yaml#L44752) | 38.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@th-v1-enroll-fix-20261209](../../catalog/ts_asr_benchmark.yaml#L27521) | 2.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@tts-enroll-v1-20261207](../../catalog/ts_asr_benchmark.yaml#L26515) | 2.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@v1-20261013](../../catalog/ts_asr_benchmark.yaml#L1) | 25.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@v2-20261013](../../catalog/ts_asr_benchmark.yaml#L1228) | 26.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@v3-20261013](../../catalog/ts_asr_benchmark.yaml#L2534) | 43.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@v4-20261022](../../catalog/ts_asr_benchmark.yaml#L4760) | 46.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@v4-audit-20261210](../../catalog/ts_asr_benchmark.yaml#L35412) | 41.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@v4-enroll-fix-20261209](../../catalog/ts_asr_benchmark.yaml#L26660) | 2.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@v4-hotword-labels-20261102](../../catalog/ts_benchmark_hotword_labels.yaml#L1) | 46.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@v4-silence-20261210](../../catalog/ts_asr_benchmark.yaml#L28095) | 1.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_benchmark@xsession-v1-20261210](../../catalog/ts_asr_benchmark.yaml#L28226) | 1.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_benchmark/` |

- `ts_asr_benchmark@ar-v1-20261127`：阿拉伯语目标说话人 ASR 评测集（ts_asr_benchmark）：与葡语版 pt-v1-20261117、西语版 es-v1-20261110、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ar dev+test（众包朗读，句子以标准阿拉伯语为主，各自设备）；与西语版一样没有英文版的手机对话（CS-Dialogue）与录音棚（VCTK）两组设备场景和 dyn-short。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-ar.yaml
- `ts_asr_benchmark@ar-v1-audit-20261210`：ts_asr_benchmark ar-v1-20261127 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 ar-v1-20261127（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-ar.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_benchmark@ar-v1-enroll-fix-20261209`：ts_asr_benchmark ar-v1-20261127 的注册修正版：只含 enroll-short1-pos/neg、enroll-lead_silence-pos/neg、stress-office-pos/neg 六个拆分，场景、混合音、记录 ID 与 ar-v1-20261127 逐条相同，只重新生成注册音。short1 原来取“裁掉开头静音后的第 1 秒”，录音开头的咔哒声或呼吸被当成说话起点，约一半注册的这 1 秒里人声不足 0.8 秒；现在取首句中能量最高的 1 秒。lead_silence（stress-office 也用它）的说话起点改为连续 0.1 秒在最响帧 25 dB 以内，前面不再多出静音。其余拆分仍用 ar-v1-20261127。由 scripts/ts_benchmark/recipe-ar.yaml（version 换成本版本）加 --only '^(enroll-(short1\|lead_silence)-\|stress-office-)' 生成。只用于评测，不进训练
- `ts_asr_benchmark@en-v1-20261031`：英文目标说话人 ASR 评测集（ts_asr_benchmark）：与中文版同一配方与随机种子，说话人换成 VCTK、CS-Dialogue 英文 test、LibriSpeech test-clean/test-other；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-en.yaml
- `ts_asr_benchmark@en-v1-audit-20261210`：ts_asr_benchmark en-v1-20261031 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 en-v1-20261031（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-en.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_benchmark@en-v1-enroll-fix-20261209`：ts_asr_benchmark en-v1-20261031 的注册修正版：只含 enroll-short1-pos/neg、enroll-lead_silence-pos/neg、stress-office-pos/neg 六个拆分，场景、混合音、记录 ID 与 en-v1-20261031 逐条相同，只重新生成注册音。short1 原来取“裁掉开头静音后的第 1 秒”，录音开头的咔哒声或呼吸被当成说话起点，约一半注册的这 1 秒里人声不足 0.8 秒；现在取首句中能量最高的 1 秒。lead_silence（stress-office 也用它）的说话起点改为连续 0.1 秒在最响帧 25 dB 以内，前面不再多出静音。其余拆分仍用 en-v1-20261031。由 scripts/ts_benchmark/recipe-en.yaml（version 换成本版本）加 --only '^(enroll-(short1\|lead_silence)-\|stress-office-)' 生成。只用于评测，不进训练
- `ts_asr_benchmark@en-v1-hotword-labels-20261102`：ts_asr_benchmark@en-v1-20261031 的全部记录，附目标转写和其他说话人转写的热词标注（metadata.hotword_labels：target 为目标转写的标注，others 按顺序对应合成记录的 metadata.interferers[*].utts[*] 或真实记录 metadata.window_utts 里非目标说话人的段落；每条含文本、最终热词、模型抽取、复核结果）。这些标注是评测集 ts_asr_hotwords@v1-20261102 的来源。只是标注载体：除 metadata.hotword_labels 外记录不变，音频索引沿用源版本；评测集仍固定引用源版本。脚本 scripts/ts_hotwords/register_eval_hotword_labels.py
- `ts_asr_benchmark@en-v1-silence-20261210`：ts_asr_benchmark en-v1-20261031 的目标沉默区间标注版：只含 ^dyn-(enter\|leave)-k2$ 匹配的拆分，场景、混合音、注册音、记录 ID 与 en-v1-20261031 逐条相同，记录 labels 多了 target_segments（目标每句话的起止秒数和文本）和 target_silence（目标不说话、别人在说的区间），供打分单独统计“目标沉默时输出了别人的话”。起止按干净源句的说话起点规则（连续 0.1 秒在最响帧 25 dB 以内）从两端取。由 scripts/ts_benchmark/recipe-en.yaml（version 换成本版本）加 --only '^dyn-(enter\|leave)-k2$' 生成。只用于评测，不进训练
- `ts_asr_benchmark@en-xsession-v1-20261210`：英文：目标说话人取 LibriSpeech test-clean / test-other 里读过两个以上章节的说话人（场次 = 章节，与 LibriSpeechMix 相同），干扰人来自 en-v1 的全部英文池（不会是目标本人）。同语言、跨录音场次注册的目标在场子集（补公开 LibriSpeechMix 上看到的短板：注册句和目标句来自不同场次时漏识明显更多）。每条混合音频里目标只说一句话；xsess-* 的注册取同一说话人另一场次的录音，samesess-* 取目标句所在场次的其他句子，两组场景、混合音频逐条相同，只有注册不同。注册保留源录音与目标句的电平差（labels.enroll_minus_target_db，注册减目标，dB），可按电平差分档。注册存 10 秒，客户端取前 5 秒。只用于评测，不进训练。 场景见 scripts/ts_benchmark/recipe-xsession-en.yaml
- `ts_asr_benchmark@es-v1-20261110`：西班牙语目标说话人 ASR 评测集（ts_asr_benchmark）：与英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice es dev（众包朗读、多口音、各自设备）；没有英文版的手机对话（CS-Dialogue）与录音棚（VCTK）两组设备场景，西语没有对应语料。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-es.yaml
- `ts_asr_benchmark@es-v1-audit-20261210`：ts_asr_benchmark es-v1-20261110 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 es-v1-20261110（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-es.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_benchmark@es-v1-enroll-fix-20261209`：ts_asr_benchmark es-v1-20261110 的注册修正版：只含 enroll-short1-pos/neg、enroll-lead_silence-pos/neg、stress-office-pos/neg 六个拆分，场景、混合音、记录 ID 与 es-v1-20261110 逐条相同，只重新生成注册音。short1 原来取“裁掉开头静音后的第 1 秒”，录音开头的咔哒声或呼吸被当成说话起点，约一半注册的这 1 秒里人声不足 0.8 秒；现在取首句中能量最高的 1 秒。lead_silence（stress-office 也用它）的说话起点改为连续 0.1 秒在最响帧 25 dB 以内，前面不再多出静音。其余拆分仍用 es-v1-20261110。由 scripts/ts_benchmark/recipe-es.yaml（version 换成本版本）加 --only '^(enroll-(short1\|lead_silence)-\|stress-office-)' 生成。只用于评测，不进训练
- `ts_asr_benchmark@id-v1-20261203`：印尼语目标说话人 ASR 评测集（ts_asr_benchmark）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 17.0 id dev+test（众包朗读，各自设备）；与西语版一样没有英文版的手机对话（CS-Dialogue）与录音棚（VCTK）两组设备场景和 dyn-short。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-id.yaml
- `ts_asr_benchmark@id-v1-audit-20261211`：ts_asr_benchmark id-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 id-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-id.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_benchmark@id-v1-enroll-fix-20261209`：ts_asr_benchmark id-v1-20261203 的注册修正版：只含 enroll-short1-pos/neg、enroll-lead_silence-pos/neg、stress-office-pos/neg 六个拆分，场景、混合音、记录 ID 与 id-v1-20261203 逐条相同，只重新生成注册音。short1 原来取“裁掉开头静音后的第 1 秒”，录音开头的咔哒声或呼吸被当成说话起点，约一半注册的这 1 秒里人声不足 0.8 秒；现在取首句中能量最高的 1 秒。lead_silence（stress-office 也用它）的说话起点改为连续 0.1 秒在最响帧 25 dB 以内，前面不再多出静音。其余拆分仍用 id-v1-20261203。由 scripts/ts_benchmark/recipe-id.yaml（version 换成本版本）加 --only '^(enroll-(short1\|lead_silence)-\|stress-office-)' 生成。只用于评测，不进训练
- `ts_asr_benchmark@ja-v1-20261203`：日语目标说话人 ASR 评测集（ts_asr_benchmark）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ja dev+test（众包朗读，各自设备）；与西语版一样没有英文版的手机对话（CS-Dialogue）与录音棚（VCTK）两组设备场景和 dyn-short。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-ja.yaml
- `ts_asr_benchmark@ja-v1-audit-20261211`：ts_asr_benchmark ja-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 ja-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-ja.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_benchmark@ja-v1-enroll-fix-20261209`：ts_asr_benchmark ja-v1-20261203 的注册修正版：只含 enroll-short1-pos/neg、enroll-lead_silence-pos/neg、stress-office-pos/neg 六个拆分，场景、混合音、记录 ID 与 ja-v1-20261203 逐条相同，只重新生成注册音。short1 原来取“裁掉开头静音后的第 1 秒”，录音开头的咔哒声或呼吸被当成说话起点，约一半注册的这 1 秒里人声不足 0.8 秒；现在取首句中能量最高的 1 秒。lead_silence（stress-office 也用它）的说话起点改为连续 0.1 秒在最响帧 25 dB 以内，前面不再多出静音。其余拆分仍用 ja-v1-20261203。由 scripts/ts_benchmark/recipe-ja.yaml（version 换成本版本）加 --only '^(enroll-(short1\|lead_silence)-\|stress-office-)' 生成。只用于评测，不进训练
- `ts_asr_benchmark@ko-v1-20261203`：韩语目标说话人 ASR 评测集（ts_asr_benchmark）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ko dev+test 与 Zeroth-Korean 全部 115 人（CV 韩语够条件的只有 34 人；Zeroth 为安静环境朗读，句子取自新闻，多人读同一批句子）；与西语版一样没有英文版的手机对话（CS-Dialogue）与录音棚（VCTK）两组设备场景和 dyn-short。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-ko.yaml
- `ts_asr_benchmark@ko-v1-audit-20261211`：ts_asr_benchmark ko-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 ko-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-ko.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_benchmark@ko-v1-enroll-fix-20261209`：ts_asr_benchmark ko-v1-20261203 的注册修正版：只含 enroll-short1-pos/neg、enroll-lead_silence-pos/neg、stress-office-pos/neg 六个拆分，场景、混合音、记录 ID 与 ko-v1-20261203 逐条相同，只重新生成注册音。short1 原来取“裁掉开头静音后的第 1 秒”，录音开头的咔哒声或呼吸被当成说话起点，约一半注册的这 1 秒里人声不足 0.8 秒；现在取首句中能量最高的 1 秒。lead_silence（stress-office 也用它）的说话起点改为连续 0.1 秒在最响帧 25 dB 以内，前面不再多出静音。其余拆分仍用 ko-v1-20261203。由 scripts/ts_benchmark/recipe-ko.yaml（version 换成本版本）加 --only '^(enroll-(short1\|lead_silence)-\|stress-office-)' 生成。只用于评测，不进训练
- `ts_asr_benchmark@listening-review-v1-20261026`：ts_asr_benchmark@v4-20261022 中被人工听审过的 9 条数据行（父版本数据行原样照抄，录音和音频索引沿用父版本），每行的 metadata.listening_review（Lhotse custom.listening_review）是关于这条记录的听审答案列表：问题、选项、回答、备注、回答日期、听审名称、片段起止和选项含义（resolved_to）。共 9 条答案（ts-asr-hard-cases-20261026 9 条），9 条已挂到数据行。证据文件 listening_review.jsonl.gz 含该版本全部答案。只含被听过的记录，不是完整数据版本，不用于训练。脚本 scripts/label_registration/register_listening_review.py
- `ts_asr_benchmark@pt-v1-20261117`：葡萄牙语目标说话人 ASR 评测集（ts_asr_benchmark）：与西语版 es-v1-20261110、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 27.0 pt dev（众包朗读，多为巴西口音，各自设备）；与西语版一样没有英文版的手机对话（CS-Dialogue）与录音棚（VCTK）两组设备场景和 dyn-short。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-pt.yaml
- `ts_asr_benchmark@pt-v1-audit-20261210`：ts_asr_benchmark pt-v1-20261117 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 pt-v1-20261117（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-pt.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_benchmark@pt-v1-enroll-fix-20261209`：ts_asr_benchmark pt-v1-20261117 的注册修正版：只含 enroll-short1-pos/neg、enroll-lead_silence-pos/neg、stress-office-pos/neg 六个拆分，场景、混合音、记录 ID 与 pt-v1-20261117 逐条相同，只重新生成注册音。short1 原来取“裁掉开头静音后的第 1 秒”，录音开头的咔哒声或呼吸被当成说话起点，约一半注册的这 1 秒里人声不足 0.8 秒；现在取首句中能量最高的 1 秒。lead_silence（stress-office 也用它）的说话起点改为连续 0.1 秒在最响帧 25 dB 以内，前面不再多出静音。其余拆分仍用 pt-v1-20261117。由 scripts/ts_benchmark/recipe-pt.yaml（version 换成本版本）加 --only '^(enroll-(short1\|lead_silence)-\|stress-office-)' 生成。只用于评测，不进训练
- `ts_asr_benchmark@ru-v1-20261203`：俄语目标说话人 ASR 评测集（ts_asr_benchmark）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ru dev+test（众包朗读，各自设备）；与西语版一样没有英文版的手机对话（CS-Dialogue）与录音棚（VCTK）两组设备场景和 dyn-short。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-ru.yaml
- `ts_asr_benchmark@ru-v1-audit-20261211`：ts_asr_benchmark ru-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 ru-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-ru.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_benchmark@ru-v1-enroll-fix-20261209`：ts_asr_benchmark ru-v1-20261203 的注册修正版：只含 enroll-short1-pos/neg、enroll-lead_silence-pos/neg、stress-office-pos/neg 六个拆分，场景、混合音、记录 ID 与 ru-v1-20261203 逐条相同，只重新生成注册音。short1 原来取“裁掉开头静音后的第 1 秒”，录音开头的咔哒声或呼吸被当成说话起点，约一半注册的这 1 秒里人声不足 0.8 秒；现在取首句中能量最高的 1 秒。lead_silence（stress-office 也用它）的说话起点改为连续 0.1 秒在最响帧 25 dB 以内，前面不再多出静音。其余拆分仍用 ru-v1-20261203。由 scripts/ts_benchmark/recipe-ru.yaml（version 换成本版本）加 --only '^(enroll-(short1\|lead_silence)-\|stress-office-)' 生成。只用于评测，不进训练
- `ts_asr_benchmark@th-v1-20261203`：泰语目标说话人 ASR 评测集（ts_asr_benchmark）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 17.0 th dev+test（众包朗读，各自设备）；与西语版一样没有英文版的手机对话（CS-Dialogue）与录音棚（VCTK）两组设备场景和 dyn-short。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-th.yaml
- `ts_asr_benchmark@th-v1-audit-20261211`：ts_asr_benchmark th-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 th-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-th.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_benchmark@th-v1-enroll-fix-20261209`：ts_asr_benchmark th-v1-20261203 的注册修正版：只含 enroll-short1-pos/neg、enroll-lead_silence-pos/neg、stress-office-pos/neg 六个拆分，场景、混合音、记录 ID 与 th-v1-20261203 逐条相同，只重新生成注册音。short1 原来取“裁掉开头静音后的第 1 秒”，录音开头的咔哒声或呼吸被当成说话起点，约一半注册的这 1 秒里人声不足 0.8 秒；现在取首句中能量最高的 1 秒。lead_silence（stress-office 也用它）的说话起点改为连续 0.1 秒在最响帧 25 dB 以内，前面不再多出静音。其余拆分仍用 th-v1-20261203。由 scripts/ts_benchmark/recipe-th.yaml（version 换成本版本）加 --only '^(enroll-(short1\|lead_silence)-\|stress-office-)' 生成。只用于评测，不进训练
- `ts_asr_benchmark@tts-enroll-v1-20261207`：TTS 克隆注册 TS-ASR 评测补充：混合段为测试划分真人录音，注册分别取本人真实录音（对照）或 Qwen3-TTS 克隆本人音色的合成语句，场景逐条相同；含目标在场（单人、1 个干扰人）与目标缺席。只用于评测，不进训练。配方见 scripts/ts_benchmark/recipe-tts-enroll.yaml
- `ts_asr_benchmark@v1-20261013`、`ts_asr_benchmark@v2-20261013`、`ts_asr_benchmark@v3-20261013`、`ts_asr_benchmark@v4-20261022`：目标说话人 ASR 评测集：由 AISHELL-3、KeSpeech、MagicData、AISHELL-2、AISHELL-1 的官方 test 划分合成，覆盖注册音频劣化、目标说话人进场离场与缺席、纯噪声、环境与设备。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe.yaml
- `ts_asr_benchmark@v4-audit-20261210`：ts_asr_benchmark v4-20261022 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 v4-20261022（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_benchmark@v4-enroll-fix-20261209`：ts_asr_benchmark v4-20261022 的注册修正版：只含 enroll-short1-pos/neg、enroll-lead_silence-pos/neg、stress-office-pos/neg 六个拆分，场景、混合音、记录 ID 与 v4-20261022 逐条相同，只重新生成注册音。short1 原来取“裁掉开头静音后的第 1 秒”，录音开头的咔哒声或呼吸被当成说话起点，约一半注册的这 1 秒里人声不足 0.8 秒；现在取首句中能量最高的 1 秒。lead_silence（stress-office 也用它）的说话起点改为连续 0.1 秒在最响帧 25 dB 以内，前面不再多出静音。其余拆分仍用 v4-20261022。由 scripts/ts_benchmark/recipe.yaml（version 换成本版本）加 --only '^(enroll-(short1\|lead_silence)-\|stress-office-)' 生成。只用于评测，不进训练
- `ts_asr_benchmark@v4-hotword-labels-20261102`：ts_asr_benchmark@v4-20261022 的全部记录，附目标转写和其他说话人转写的热词标注（metadata.hotword_labels：target 为目标转写的标注，others 按顺序对应合成记录的 metadata.interferers[*].utts[*] 或真实记录 metadata.window_utts 里非目标说话人的段落；每条含文本、最终热词、模型抽取、复核结果）。这些标注是评测集 ts_asr_hotwords@v1-20261102 的来源。只是标注载体：除 metadata.hotword_labels 外记录不变，音频索引沿用源版本；评测集仍固定引用源版本。脚本 scripts/ts_hotwords/register_eval_hotword_labels.py
- `ts_asr_benchmark@v4-silence-20261210`：ts_asr_benchmark v4-20261022 的目标沉默区间标注版：只含 ^dyn-(enter\|leave)-k2$ 匹配的拆分，场景、混合音、注册音、记录 ID 与 v4-20261022 逐条相同，记录 labels 多了 target_segments（目标每句话的起止秒数和文本）和 target_silence（目标不说话、别人在说的区间），供打分单独统计“目标沉默时输出了别人的话”。起止按干净源句的说话起点规则（连续 0.1 秒在最响帧 25 dB 以内）从两端取。由 scripts/ts_benchmark/recipe.yaml（version 换成本版本）加 --only '^dyn-(enter\|leave)-k2$' 生成。只用于评测，不进训练
- `ts_asr_benchmark@xsession-v1-20261210`：中文：目标说话人取 MagicData test 里在两天以上录过音的说话人（场次 = 录音日期），干扰人来自 v4 的全部中文池（不会是目标本人）。同语言、跨录音场次注册的目标在场子集（补公开 LibriSpeechMix 上看到的短板：注册句和目标句来自不同场次时漏识明显更多）。每条混合音频里目标只说一句话；xsess-* 的注册取同一说话人另一场次的录音，samesess-* 取目标句所在场次的其他句子，两组场景、混合音频逐条相同，只有注册不同。注册保留源录音与目标句的电平差（labels.enroll_minus_target_db，注册减目标，dB），可按电平差分档。注册存 10 秒，客户端取前 5 秒。只用于评测，不进训练。 场景见 scripts/ts_benchmark/recipe-xsession.yaml

### ts_asr_crosslingual

—

语言：ar、en、es、id、ja、ko、pt、ru、th、zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_asr_crosslingual@ar-paired-audit-v2-20261228](../../catalog/af941_ts_crosslingual_20261228.yaml#L437) | 0.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@ar-v1-20261127](../../catalog/ts_asr_crosslingual.yaml#L1312) | 3.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@ar-v1-audit-20261210](../../catalog/ts_asr_crosslingual.yaml#L2432) | 3.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@en-paired-audit-v2-20261228](../../catalog/af941_ts_crosslingual_20261228.yaml#L131) | 1.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@en-paired-base-v2-20261228](../../catalog/af941_ts_crosslingual_20261228.yaml#L311) | 1.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@en-v1-20261109](../../catalog/ts_asr_crosslingual.yaml#L427) | 6.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@en-v1-audit-20261210](../../catalog/ts_asr_crosslingual.yaml#L2880) | 5.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@es-paired-base-v2-20261228](../../catalog/af941_ts_crosslingual_20261228.yaml#L515) | 2.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@es-v1-20261111](../../catalog/ts_asr_crosslingual.yaml#L853) | 3.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@es-v1-audit-20261210](../../catalog/ts_asr_crosslingual.yaml#L3226) | 0.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@id-paired-audit-v2-20261228](../../catalog/af941_ts_crosslingual_20261228.yaml#L696) | 0.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@id-v1-20261203](../../catalog/ts_asr_crosslingual.yaml#L1984) | 3.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@id-v1-audit-20261211](../../catalog/ts_asr_crosslingual.yaml#L3676) | 3.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@ja-paired-base-v2-20261228](../../catalog/af941_ts_crosslingual_20261228.yaml#L774) | 1.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@ja-v1-20261203](../../catalog/ts_asr_crosslingual.yaml#L1760) | 3.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@ko-v1-20261228](../../catalog/ko_crosslingual_20261228.yaml#L1) | 0.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@pt-v1-20261117](../../catalog/ts_asr_crosslingual.yaml#L1088) | 3.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@pt-v1-audit-20261210](../../catalog/ts_asr_crosslingual.yaml#L2656) | 3.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@ru-v1-20261203](../../catalog/ts_asr_crosslingual.yaml#L1536) | 3.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@ru-v1-audit-20261211](../../catalog/ts_asr_crosslingual.yaml#L3900) | 2.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@th-paired-audit-v2-20261228](../../catalog/af941_ts_crosslingual_20261228.yaml#L904) | 1.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@th-v1-20261203](../../catalog/ts_asr_crosslingual.yaml#L2208) | 3.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@th-v1-audit-20261211](../../catalog/ts_asr_crosslingual.yaml#L4084) | 3.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@zh-paired-audit-v2-20261228](../../catalog/af941_ts_crosslingual_20261228.yaml#L1) | 1.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@zh-paired-v2-20261228](../../catalog/af941_ts_pairing_20261228.yaml#L1) | 3.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@zh-v1-20261109](../../catalog/ts_asr_crosslingual.yaml#L1) | 6.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_crosslingual@zh-v1-audit-20261210](../../catalog/ts_asr_crosslingual.yaml#L3290) | 5.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_crosslingual/` |

- `ts_asr_crosslingual@ar-paired-audit-v2-20261228`：由 ts_asr_crosslingual@ar-v1-audit-20261210 原样选取。同语言和跨语言注册逐对核对混音、目标说话人、目标句与干扰人，排除不配对的两侧
- `ts_asr_crosslingual@ar-v1-20261127`：跨语言注册 TS-ASR 评测集（混合段阿拉伯语）：Common Voice 同一账号既录阿拉伯语（24.0 dev/test）又录英文、从未作为 TS 训练目标、两种语言都核对过是同一人声（ECAPA，每种语言至少 5 句）的 32 人；每个场景配同语言（阿拉伯语）与跨语言（英文）两种注册。没有合成音色部分（Common Voice 里没有同时录阿拉伯语和中文的说话人）。与西语版 es-v1-20261111、葡语版 pt-v1-20261117 同一配方与随机种子。只用于评测，不进训练。配方见 scripts/ts_benchmark/recipe-crosslingual-ar.yaml
- `ts_asr_crosslingual@ar-v1-audit-20261210`：ts_asr_crosslingual ar-v1-20261127 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 ar-v1-20261127（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-crosslingual-ar.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_crosslingual@en-paired-audit-v2-20261228`：由 ts_asr_crosslingual@en-v1-audit-20261210 原样选取。同语言和跨语言注册逐对核对混音、目标说话人、目标句与干扰人，排除不配对的两侧
- `ts_asr_crosslingual@en-paired-base-v2-20261228`：由 ts_asr_crosslingual@en-v1-20261109 原样选取。同语言和跨语言注册逐对核对混音、目标说话人、目标句与干扰人，排除不配对的两侧
- `ts_asr_crosslingual@en-v1-20261109`：跨语言注册 TS-ASR 评测集（混合段英文）：Common Voice 同一账号既录中文又录英文、从未作为 TS 训练目标的 78 人，以及 Qwen3-TTS-12Hz-1.7B-Base 跨语言克隆的 50 个合成音色（注册与混合段都是合成音）；每个场景配同语言与跨语言两种注册。只用于评测，不进训练。配方见 scripts/ts_benchmark/recipe-crosslingual-en.yaml
- `ts_asr_crosslingual@en-v1-audit-20261210`：ts_asr_crosslingual en-v1-20261109 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 en-v1-20261109（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-crosslingual-en.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_crosslingual@es-paired-base-v2-20261228`：由 ts_asr_crosslingual@es-v1-20261111 原样选取。同语言和跨语言注册逐对核对混音、目标说话人、目标句与干扰人，排除不配对的两侧
- `ts_asr_crosslingual@es-v1-20261111`：跨语言注册 TS-ASR 评测集（混合段西班牙语）：Common Voice 同一账号既录西语（dev/test）又录英文、从未作为 TS 训练目标、两种语言都核对过是同一人声（ECAPA，每种语言至少 5 句）的 35 人；每个场景配同语言（西语）与跨语言（英文）两种注册。没有合成音色部分（Common Voice 里没有同时录西语和中文的说话人）。只用于评测，不进训练。配方见 scripts/ts_benchmark/recipe-crosslingual-es.yaml
- `ts_asr_crosslingual@es-v1-audit-20261210`：ts_asr_crosslingual es-v1-20261111 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 es-v1-20261111（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-crosslingual-es.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_crosslingual@id-paired-audit-v2-20261228`：由 ts_asr_crosslingual@id-v1-audit-20261211 原样选取。同语言和跨语言注册逐对核对混音、目标说话人、目标句与干扰人，排除不配对的两侧
- `ts_asr_crosslingual@id-v1-20261203`：跨语言注册 TS-ASR 评测集（混合段印尼语）：Common Voice 同一账号既录印尼语（17.0 dev/test）又录英文、从未作为 TS 训练目标、两种语言都核对过是同一人声（ECAPA，每种语言至少 5 句）的 31 人；每个场景配同语言（印尼语）与跨语言（英文）两种注册。没有合成音色部分。与阿拉伯语版 ar-v1-20261127、西语版 es-v1-20261111、葡语版 pt-v1-20261117 同一配方与随机种子。只用于评测，不进训练。配方见 scripts/ts_benchmark/recipe-crosslingual-id.yaml
- `ts_asr_crosslingual@id-v1-audit-20261211`：ts_asr_crosslingual id-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 id-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-crosslingual-id.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_crosslingual@ja-paired-base-v2-20261228`：由 ts_asr_crosslingual@ja-v1-20261203 原样选取。同语言和跨语言注册逐对核对混音、目标说话人、目标句与干扰人，排除不配对的两侧
- `ts_asr_crosslingual@ja-v1-20261203`：跨语言注册 TS-ASR 评测集（混合段日语）：Common Voice 同一账号既录日语（24.0 dev/test）又录英文、从未作为 TS 训练目标、两种语言都核对过是同一人声（ECAPA，每种语言至少 5 句）的 17 人；每个场景配同语言（日语）与跨语言（英文）两种注册。没有合成音色部分。与阿拉伯语版 ar-v1-20261127、西语版 es-v1-20261111、葡语版 pt-v1-20261117 同一配方与随机种子。只用于评测，不进训练。配方见 scripts/ts_benchmark/recipe-crosslingual-ja.yaml
- `ts_asr_crosslingual@ko-v1-20261228`：韩语跨语言注册小样本配对集。2 位 ECAPA 核验的真人双语目标，排除已知 TS 训练目标。韩语只取 CV 24.0 dev/test，计分句不复用，英文 CV train 仅用于注册。每组每人 5 对，混合音频逐对相同。限配对回归，不能外推到韩语人群，不能声称英文注册对普通 ASR 训练未见。只用于评测
- `ts_asr_crosslingual@pt-v1-20261117`：跨语言注册 TS-ASR 评测集（混合段葡萄牙语）：Common Voice 同一账号既录葡语（27.0 dev/test）又录英文、从未作为 TS 训练目标、两种语言都核对过是同一人声（ECAPA，每种语言至少 5 句）的 44 人；每个场景配同语言（葡语）与跨语言（英文）两种注册。没有合成音色部分（Common Voice 里没有同时录葡语和中文的说话人）。与西语版 es-v1-20261111 同一配方与随机种子。只用于评测，不进训练。配方见 scripts/ts_benchmark/recipe-crosslingual-pt.yaml
- `ts_asr_crosslingual@pt-v1-audit-20261210`：ts_asr_crosslingual pt-v1-20261117 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 pt-v1-20261117（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-crosslingual-pt.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_crosslingual@ru-v1-20261203`：跨语言注册 TS-ASR 评测集（混合段俄语）：Common Voice 同一账号既录俄语（24.0 dev/test）又录英文、从未作为 TS 训练目标、两种语言都核对过是同一人声（ECAPA，每种语言至少 5 句）的 87 人；每个场景配同语言（俄语）与跨语言（英文）两种注册。没有合成音色部分。与阿拉伯语版 ar-v1-20261127、西语版 es-v1-20261111、葡语版 pt-v1-20261117 同一配方与随机种子。只用于评测，不进训练。配方见 scripts/ts_benchmark/recipe-crosslingual-ru.yaml
- `ts_asr_crosslingual@ru-v1-audit-20261211`：ts_asr_crosslingual ru-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 ru-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-crosslingual-ru.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_crosslingual@th-paired-audit-v2-20261228`：由 ts_asr_crosslingual@th-v1-audit-20261211 原样选取。同语言和跨语言注册逐对核对混音、目标说话人、目标句与干扰人，排除不配对的两侧
- `ts_asr_crosslingual@th-v1-20261203`：跨语言注册 TS-ASR 评测集（混合段泰语）：Common Voice 同一账号既录泰语（17.0 dev/test）又录英文、从未作为 TS 训练目标、两种语言都核对过是同一人声（ECAPA，每种语言至少 5 句）的 18 人；每个场景配同语言（泰语）与跨语言（英文）两种注册。没有合成音色部分。与阿拉伯语版 ar-v1-20261127、西语版 es-v1-20261111、葡语版 pt-v1-20261117 同一配方与随机种子。只用于评测，不进训练。配方见 scripts/ts_benchmark/recipe-crosslingual-th.yaml
- `ts_asr_crosslingual@th-v1-audit-20261211`：ts_asr_crosslingual th-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 th-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-crosslingual-th.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_crosslingual@zh-paired-audit-v2-20261228`、`ts_asr_crosslingual@zh-paired-v2-20261228`：由 ts_asr_crosslingual@zh-v1-audit-20261210 原样选取。同语言和跨语言注册逐对核对混音、目标说话人、目标句与干扰人，排除不配对的两侧
- `ts_asr_crosslingual@zh-v1-20261109`：跨语言注册 TS-ASR 评测集（混合段中文）：Common Voice 同一账号既录中文又录英文、从未作为 TS 训练目标的 78 人，以及 Qwen3-TTS-12Hz-1.7B-Base 跨语言克隆的 50 个合成音色（注册与混合段都是合成音）；每个场景配同语言与跨语言两种注册。只用于评测，不进训练。配方见 scripts/ts_benchmark/recipe-crosslingual-zh.yaml
- `ts_asr_crosslingual@zh-v1-audit-20261210`：ts_asr_crosslingual zh-v1-20261109 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 zh-v1-20261109（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-crosslingual-zh.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练

### ts_asr_farfield

目标说话人评测：远场与混响

语言：ar、en、es、id、ja、ko、pt、ru、th、zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_asr_farfield@ar-v1-20261127](../../catalog/ts_asr_farfield.yaml#L1523) | 5.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@ar-v1-audit-20261210](../../catalog/ts_asr_farfield.yaml#L3343) | 5.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@en-v1-20261031](../../catalog/ts_asr_farfield.yaml#L614) | 5.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@en-v1-audit-20261210](../../catalog/ts_asr_farfield.yaml#L3646) | 2.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@en-v1-hotword-labels-20261102](../../catalog/ts_benchmark_hotword_labels.yaml#L8176) | 5.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@es-v1-20261111](../../catalog/ts_asr_farfield.yaml#L919) | 5.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@es-v1-audit-20261210](../../catalog/ts_asr_farfield.yaml#L3811) | 5.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@id-v1-20261203](../../catalog/ts_asr_farfield.yaml#L2432) | 5.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@id-v1-audit-20261211](../../catalog/ts_asr_farfield.yaml#L4721) | 5.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@ja-v1-20261203](../../catalog/ts_asr_farfield.yaml#L1826) | 5.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@ja-v1-audit-20261211](../../catalog/ts_asr_farfield.yaml#L5024) | 5.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@ko-v1-20261203](../../catalog/ts_asr_farfield.yaml#L2735) | 5.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@pt-v1-20261117](../../catalog/ts_asr_farfield.yaml#L1221) | 5.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@pt-v1-audit-20261210](../../catalog/ts_asr_farfield.yaml#L4113) | 5.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@ru-v1-20261203](../../catalog/ts_asr_farfield.yaml#L3040) | 5.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@ru-v1-audit-20261211](../../catalog/ts_asr_farfield.yaml#L5327) | 5.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@th-v1-20261203](../../catalog/ts_asr_farfield.yaml#L2129) | 5.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@th-v1-audit-20261211](../../catalog/ts_asr_farfield.yaml#L5630) | 5.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@v1-20261014](../../catalog/ts_asr_farfield.yaml#L1) | 5.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@v2-20261022](../../catalog/ts_asr_farfield.yaml#L308) | 5.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@v2-audit-20261210](../../catalog/ts_asr_farfield.yaml#L4415) | 5.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_farfield@v2-hotword-labels-20261102](../../catalog/ts_benchmark_hotword_labels.yaml#L2468) | 5.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_farfield/` |

- `ts_asr_farfield@ar-v1-20261127`：阿拉伯语目标说话人 ASR 评测集（ts_asr_farfield）：与葡语版 pt-v1-20261117、西语版 es-v1-20261111、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ar dev+test（众包朗读，句子以标准阿拉伯语为主，各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-farfield-ar.yaml
- `ts_asr_farfield@ar-v1-audit-20261210`：ts_asr_farfield ar-v1-20261127 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 ar-v1-20261127（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-farfield-ar.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_farfield@en-v1-20261031`：英文目标说话人 ASR 评测集（ts_asr_farfield）：与中文版同一配方与随机种子，说话人换成 VCTK、CS-Dialogue 英文 test、LibriSpeech test-clean/test-other；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-farfield-en.yaml
- `ts_asr_farfield@en-v1-audit-20261210`：ts_asr_farfield en-v1-20261031 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 en-v1-20261031（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-farfield-en.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_farfield@en-v1-hotword-labels-20261102`：ts_asr_farfield@en-v1-20261031 的全部记录，附目标转写和其他说话人转写的热词标注（metadata.hotword_labels：target 为目标转写的标注，others 按顺序对应合成记录的 metadata.interferers[*].utts[*] 或真实记录 metadata.window_utts 里非目标说话人的段落；每条含文本、最终热词、模型抽取、复核结果）。这些标注是评测集 ts_asr_hotwords@v1-20261102 的来源。只是标注载体：除 metadata.hotword_labels 外记录不变，音频索引沿用源版本；评测集仍固定引用源版本。脚本 scripts/ts_hotwords/register_eval_hotword_labels.py
- `ts_asr_farfield@es-v1-20261111`：西班牙语目标说话人 ASR 评测集（ts_asr_farfield）：与英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice es dev（众包朗读、多口音、各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-farfield-es.yaml
- `ts_asr_farfield@es-v1-audit-20261210`：ts_asr_farfield es-v1-20261111 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 es-v1-20261111（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-farfield-es.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_farfield@id-v1-20261203`：印尼语目标说话人 ASR 评测集（ts_asr_farfield）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 17.0 id dev+test（众包朗读，各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-farfield-id.yaml
- `ts_asr_farfield@id-v1-audit-20261211`：ts_asr_farfield id-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 id-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-farfield-id.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_farfield@ja-v1-20261203`：日语目标说话人 ASR 评测集（ts_asr_farfield）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ja dev+test（众包朗读，各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-farfield-ja.yaml
- `ts_asr_farfield@ja-v1-audit-20261211`：ts_asr_farfield ja-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 ja-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-farfield-ja.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_farfield@ko-v1-20261203`：韩语目标说话人 ASR 评测集（ts_asr_farfield）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ko dev+test 与 Zeroth-Korean 全部 115 人（CV 韩语够条件的只有 34 人；Zeroth 为安静环境朗读，句子取自新闻，多人读同一批句子）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-farfield-ko.yaml
- `ts_asr_farfield@pt-v1-20261117`：葡萄牙语目标说话人 ASR 评测集（ts_asr_farfield）：与西语版 es-v1-20261111、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 27.0 pt dev（众包朗读，多为巴西口音，各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-farfield-pt.yaml
- `ts_asr_farfield@pt-v1-audit-20261210`：ts_asr_farfield pt-v1-20261117 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 pt-v1-20261117（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-farfield-pt.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_farfield@ru-v1-20261203`：俄语目标说话人 ASR 评测集（ts_asr_farfield）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ru dev+test（众包朗读，各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-farfield-ru.yaml
- `ts_asr_farfield@ru-v1-audit-20261211`：ts_asr_farfield ru-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 ru-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-farfield-ru.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_farfield@th-v1-20261203`：泰语目标说话人 ASR 评测集（ts_asr_farfield）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 17.0 th dev+test（众包朗读，各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-farfield-th.yaml
- `ts_asr_farfield@th-v1-audit-20261211`：ts_asr_farfield th-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 th-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-farfield-th.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_farfield@v1-20261014`、`ts_asr_farfield@v2-20261022`：目标说话人 ASR 评测集：由 AISHELL-3、KeSpeech、MagicData、AISHELL-2、AISHELL-1 的官方 test 划分合成，覆盖注册音频劣化、目标说话人进场离场与缺席、纯噪声、环境与设备。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe.yaml
- `ts_asr_farfield@v2-audit-20261210`：ts_asr_farfield v2-20261022 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 v2-20261022（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-farfield.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_farfield@v2-hotword-labels-20261102`：ts_asr_farfield@v2-20261022 的全部记录，附目标转写和其他说话人转写的热词标注（metadata.hotword_labels：target 为目标转写的标注，others 按顺序对应合成记录的 metadata.interferers[*].utts[*] 或真实记录 metadata.window_utts 里非目标说话人的段落；每条含文本、最终热词、模型抽取、复核结果）。这些标注是评测集 ts_asr_hotwords@v1-20261102 的来源。只是标注载体：除 metadata.hotword_labels 外记录不变，音频索引沿用源版本；评测集仍固定引用源版本。脚本 scripts/ts_hotwords/register_eval_hotword_labels.py

### ts_asr_handover

目标说话人评测：与他人交替说话

语言：ar、en、es、id、ja、ko、pt、ru、th、zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_asr_handover@ar-v1-20261127](../../catalog/ts_asr_handover.yaml#L823) | 1.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@ar-v1-audit-20261210](../../catalog/ts_asr_handover.yaml#L1918) | 1.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@en-v1-20261031](../../catalog/ts_asr_handover.yaml#L454) | 1.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@en-v1-hotword-labels-20261102](../../catalog/ts_benchmark_hotword_labels.yaml#L8501) | 1.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@en-v1-silence-20261210](../../catalog/ts_asr_handover.yaml#L1649) | 0.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@es-v1-20261111](../../catalog/ts_asr_handover.yaml#L579) | 1.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@es-v1-audit-20261210](../../catalog/ts_asr_handover.yaml#L1734) | 0.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@id-v1-20261203](../../catalog/ts_asr_handover.yaml#L1192) | 1.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@id-v1-audit-20261211](../../catalog/ts_asr_handover.yaml#L2107) | 1.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@ja-v1-20261203](../../catalog/ts_asr_handover.yaml#L946) | 1.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@ja-v1-audit-20261211](../../catalog/ts_asr_handover.yaml#L2230) | 1.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@ko-v1-20261203](../../catalog/ts_asr_handover.yaml#L1315) | 1.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@ko-v1-audit-20261211](../../catalog/ts_asr_handover.yaml#L2353) | 0.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@pt-v1-20261117](../../catalog/ts_asr_handover.yaml#L701) | 1.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@pt-v1-audit-20261210](../../catalog/ts_asr_handover.yaml#L1796) | 1.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@ru-v1-20261203](../../catalog/ts_asr_handover.yaml#L1440) | 1.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@ru-v1-audit-20261211](../../catalog/ts_asr_handover.yaml#L2438) | 1.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@th-v1-20261203](../../catalog/ts_asr_handover.yaml#L1069) | 1.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@th-v1-audit-20261211](../../catalog/ts_asr_handover.yaml#L2561) | 1.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@v1-20261020](../../catalog/ts_asr_handover.yaml#L1) | 3.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@v2-20261022](../../catalog/ts_asr_handover.yaml#L228) | 3.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@v2-audit-20261210](../../catalog/ts_asr_handover.yaml#L2041) | 0.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@v2-hotword-labels-20261102](../../catalog/ts_benchmark_hotword_labels.yaml#L2793) | 3.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_handover@v2-silence-20261210](../../catalog/ts_asr_handover.yaml#L1563) | 0.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_handover/` |

- `ts_asr_handover@ar-v1-20261127`：阿拉伯语目标说话人 ASR 评测集（ts_asr_handover）：与葡语版 pt-v1-20261117、西语版 es-v1-20261111、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ar dev+test（众包朗读，句子以标准阿拉伯语为主，各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-handover-ar.yaml
- `ts_asr_handover@ar-v1-audit-20261210`：ts_asr_handover ar-v1-20261127 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 ar-v1-20261127（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-handover-ar.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_handover@en-v1-20261031`：英文目标说话人 ASR 评测集（ts_asr_handover）：与中文版同一配方与随机种子，说话人换成 VCTK、CS-Dialogue 英文 test、LibriSpeech test-clean/test-other；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-handover-en.yaml
- `ts_asr_handover@en-v1-hotword-labels-20261102`：ts_asr_handover@en-v1-20261031 的全部记录，附目标转写和其他说话人转写的热词标注（metadata.hotword_labels：target 为目标转写的标注，others 按顺序对应合成记录的 metadata.interferers[*].utts[*] 或真实记录 metadata.window_utts 里非目标说话人的段落；每条含文本、最终热词、模型抽取、复核结果）。这些标注是评测集 ts_asr_hotwords@v1-20261102 的来源。只是标注载体：除 metadata.hotword_labels 外记录不变，音频索引沿用源版本；评测集仍固定引用源版本。脚本 scripts/ts_hotwords/register_eval_hotword_labels.py
- `ts_asr_handover@en-v1-silence-20261210`：ts_asr_handover en-v1-20261031 的目标沉默区间标注版：只含 ^handover- 匹配的拆分，场景、混合音、注册音、记录 ID 与 en-v1-20261031 逐条相同，记录 labels 多了 target_segments（目标每句话的起止秒数和文本）和 target_silence（目标不说话、别人在说的区间），供打分单独统计“目标沉默时输出了别人的话”。起止按干净源句的说话起点规则（连续 0.1 秒在最响帧 25 dB 以内）从两端取。由 scripts/ts_benchmark/recipe-handover-en.yaml（version 换成本版本）加 --only '^handover-' 生成。只用于评测，不进训练
- `ts_asr_handover@es-v1-20261111`：西班牙语目标说话人 ASR 评测集（ts_asr_handover）：与英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice es dev（众包朗读、多口音、各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-handover-es.yaml
- `ts_asr_handover@es-v1-audit-20261210`：ts_asr_handover es-v1-20261111 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 es-v1-20261111（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-handover-es.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_handover@id-v1-20261203`：印尼语目标说话人 ASR 评测集（ts_asr_handover）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 17.0 id dev+test（众包朗读，各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-handover-id.yaml
- `ts_asr_handover@id-v1-audit-20261211`：ts_asr_handover id-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 id-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-handover-id.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_handover@ja-v1-20261203`：日语目标说话人 ASR 评测集（ts_asr_handover）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ja dev+test（众包朗读，各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-handover-ja.yaml
- `ts_asr_handover@ja-v1-audit-20261211`：ts_asr_handover ja-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 ja-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-handover-ja.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_handover@ko-v1-20261203`：韩语目标说话人 ASR 评测集（ts_asr_handover）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ko dev+test 与 Zeroth-Korean 全部 115 人（CV 韩语够条件的只有 34 人；Zeroth 为安静环境朗读，句子取自新闻，多人读同一批句子）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-handover-ko.yaml
- `ts_asr_handover@ko-v1-audit-20261211`：ts_asr_handover ko-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 ko-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-handover-ko.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_handover@pt-v1-20261117`：葡萄牙语目标说话人 ASR 评测集（ts_asr_handover）：与西语版 es-v1-20261111、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 27.0 pt dev（众包朗读，多为巴西口音，各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-handover-pt.yaml
- `ts_asr_handover@pt-v1-audit-20261210`：ts_asr_handover pt-v1-20261117 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 pt-v1-20261117（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-handover-pt.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_handover@ru-v1-20261203`：俄语目标说话人 ASR 评测集（ts_asr_handover）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ru dev+test（众包朗读，各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-handover-ru.yaml
- `ts_asr_handover@ru-v1-audit-20261211`：ts_asr_handover ru-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 ru-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-handover-ru.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_handover@th-v1-20261203`：泰语目标说话人 ASR 评测集（ts_asr_handover）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 17.0 th dev+test（众包朗读，各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-handover-th.yaml
- `ts_asr_handover@th-v1-audit-20261211`：ts_asr_handover th-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 th-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-handover-th.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_handover@v1-20261020`、`ts_asr_handover@v2-20261022`：目标说话人 ASR 评测集：由 AISHELL-3、KeSpeech、MagicData、AISHELL-2、AISHELL-1 的官方 test 划分合成，覆盖注册音频劣化、目标说话人进场离场与缺席、纯噪声、环境与设备。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe.yaml
- `ts_asr_handover@v2-audit-20261210`：ts_asr_handover v2-20261022 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 v2-20261022（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-handover.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_handover@v2-hotword-labels-20261102`：ts_asr_handover@v2-20261022 的全部记录，附目标转写和其他说话人转写的热词标注（metadata.hotword_labels：target 为目标转写的标注，others 按顺序对应合成记录的 metadata.interferers[*].utts[*] 或真实记录 metadata.window_utts 里非目标说话人的段落；每条含文本、最终热词、模型抽取、复核结果）。这些标注是评测集 ts_asr_hotwords@v1-20261102 的来源。只是标注载体：除 metadata.hotword_labels 外记录不变，音频索引沿用源版本；评测集仍固定引用源版本。脚本 scripts/ts_hotwords/register_eval_hotword_labels.py
- `ts_asr_handover@v2-silence-20261210`：ts_asr_handover v2-20261022 的目标沉默区间标注版：只含 ^handover- 匹配的拆分，场景、混合音、注册音、记录 ID 与 v2-20261022 逐条相同，记录 labels 多了 target_segments（目标每句话的起止秒数和文本）和 target_silence（目标不说话、别人在说的区间），供打分单独统计“目标沉默时输出了别人的话”。起止按干净源句的说话起点规则（连续 0.1 秒在最响帧 25 dB 以内）从两端取。由 scripts/ts_benchmark/recipe-handover.yaml（version 换成本版本）加 --only '^handover-' 生成。只用于评测，不进训练

### ts_asr_hotwords

—

语言：ar、en、es、id、ja、ko、pt、ru、th、zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_asr_hotwords@ar-v2-20261210](../../catalog/ts_asr_hotwords.yaml#L962) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_hotwords/` |
| [ts_asr_hotwords@es-v2-20261210](../../catalog/ts_asr_hotwords.yaml#L822) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_hotwords/` |
| [ts_asr_hotwords@id-v2-20261211](../../catalog/ts_asr_hotwords.yaml#L1242) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_hotwords/` |
| [ts_asr_hotwords@ja-v2-20261211](../../catalog/ts_asr_hotwords.yaml#L1102) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_hotwords/` |
| [ts_asr_hotwords@ko-v2-20261211](../../catalog/ts_asr_hotwords.yaml#L1172) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_hotwords/` |
| [ts_asr_hotwords@pt-v2-20261210](../../catalog/ts_asr_hotwords.yaml#L892) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_hotwords/` |
| [ts_asr_hotwords@ru-v2-20261211](../../catalog/ts_asr_hotwords.yaml#L1032) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_hotwords/` |
| [ts_asr_hotwords@th-v2-20261211](../../catalog/ts_asr_hotwords.yaml#L1312) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_hotwords/` |
| [ts_asr_hotwords@v2-20261210](../../catalog/ts_asr_hotwords.yaml#L671) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_hotwords/` |

- `ts_asr_hotwords@ar-v2-20261210`：ts_asr_hotwords@ar-v1-20261127 换上 12-10 质检修正后的 TS 样本：源版本里用到缺陷源数据的样本已在 *-audit-20261210 重抽（同 ID），enroll-quiet 的注册已重混。逐条与质检版本比对：重抽的 43 条换成质检版本的样本，热词、偏置词表和 hotword_case 按 build_eval_set.py 重算（随机词用按记录 ID 播种的随机数，新句子先用同一模型与复核补标热词，见 hotword-labels-audit.jsonl）；只换了注册音的 210 条只改音频指向，热词不变；其余 2766 条与 ar-v1-20261127 相同（只有版本字段不同）。记录 ID 与条数不变，逐条改动见 changes.jsonl。生成脚本 scripts/ts_hotwords/audit_refresh.py
- `ts_asr_hotwords@es-v2-20261210`：ts_asr_hotwords@es-v1-20261111 换上 12-10 质检修正后的 TS 样本：源版本里用到缺陷源数据的样本已在 *-audit-20261210 重抽（同 ID），enroll-quiet 的注册已重混。逐条与质检版本比对：重抽的 296 条换成质检版本的样本，热词、偏置词表和 hotword_case 按 build_eval_set.py 重算（随机词用按记录 ID 播种的随机数，新句子先用同一模型与复核补标热词，见 hotword-labels-audit.jsonl）；只换了注册音的 349 条只改音频指向，热词不变；其余 4715 条与 es-v1-20261111 相同（只有版本字段不同）。记录 ID 与条数不变，逐条改动见 changes.jsonl。生成脚本 scripts/ts_hotwords/audit_refresh.py
- `ts_asr_hotwords@id-v2-20261211`：ts_asr_hotwords@id-v1-20261203 换上 12-11 质检修正后的 TS 样本：源版本里用到缺陷源数据的样本已在 *-audit-20261211 重抽（同 ID），enroll-quiet 的注册已重混。逐条与质检版本比对：重抽的 158 条换成质检版本的样本，热词、偏置词表和 hotword_case 按 build_eval_set.py 重算（随机词用按记录 ID 播种的随机数，新句子先用同一模型与复核补标热词，见 hotword-labels-audit.jsonl）；只换了注册音的 241 条只改音频指向，热词不变；其余 3170 条与 id-v1-20261203 相同（只有版本字段不同）。记录 ID 与条数不变，逐条改动见 changes.jsonl。生成脚本 scripts/ts_hotwords/audit_refresh.py
- `ts_asr_hotwords@ja-v2-20261211`：ts_asr_hotwords@ja-v1-20261203 换上 12-11 质检修正后的 TS 样本：源版本里用到缺陷源数据的样本已在 *-audit-20261211 重抽（同 ID），enroll-quiet 的注册已重混。逐条与质检版本比对：重抽的 327 条换成质检版本的样本，热词、偏置词表和 hotword_case 按 build_eval_set.py 重算（随机词用按记录 ID 播种的随机数，新句子先用同一模型与复核补标热词，见 hotword-labels-audit.jsonl）；只换了注册音的 313 条只改音频指向，热词不变；其余 3468 条与 ja-v1-20261203 相同（只有版本字段不同）。记录 ID 与条数不变，逐条改动见 changes.jsonl。生成脚本 scripts/ts_hotwords/audit_refresh.py
- `ts_asr_hotwords@ko-v2-20261211`：ts_asr_hotwords@ko-v1-20261203 换上 12-11 质检修正后的 TS 样本：源版本里用到缺陷源数据的样本已在 *-audit-20261211 重抽（同 ID），enroll-quiet 的注册已重混。逐条与质检版本比对：重抽的 13 条换成质检版本的样本，热词、偏置词表和 hotword_case 按 build_eval_set.py 重算（随机词用按记录 ID 播种的随机数，新句子先用同一模型与复核补标热词，见 hotword-labels-audit.jsonl）；只换了注册音的 356 条只改音频指向，热词不变；其余 3930 条与 ko-v1-20261203 相同（只有版本字段不同）。记录 ID 与条数不变，逐条改动见 changes.jsonl。生成脚本 scripts/ts_hotwords/audit_refresh.py
- `ts_asr_hotwords@pt-v2-20261210`：ts_asr_hotwords@pt-v1-20261117 换上 12-10 质检修正后的 TS 样本：源版本里用到缺陷源数据的样本已在 *-audit-20261210 重抽（同 ID），enroll-quiet 的注册已重混。逐条与质检版本比对：重抽的 170 条换成质检版本的样本，热词、偏置词表和 hotword_case 按 build_eval_set.py 重算（随机词用按记录 ID 播种的随机数，新句子先用同一模型与复核补标热词，见 hotword-labels-audit.jsonl）；只换了注册音的 303 条只改音频指向，热词不变；其余 3787 条与 pt-v1-20261117 相同（只有版本字段不同）。记录 ID 与条数不变，逐条改动见 changes.jsonl。生成脚本 scripts/ts_hotwords/audit_refresh.py
- `ts_asr_hotwords@ru-v2-20261211`：ts_asr_hotwords@ru-v1-20261203 换上 12-11 质检修正后的 TS 样本：源版本里用到缺陷源数据的样本已在 *-audit-20261211 重抽（同 ID），enroll-quiet 的注册已重混。逐条与质检版本比对：重抽的 34 条换成质检版本的样本，热词、偏置词表和 hotword_case 按 build_eval_set.py 重算（随机词用按记录 ID 播种的随机数，新句子先用同一模型与复核补标热词，见 hotword-labels-audit.jsonl）；只换了注册音的 242 条只改音频指向，热词不变；其余 2790 条与 ru-v1-20261203 相同（只有版本字段不同）。记录 ID 与条数不变，逐条改动见 changes.jsonl。生成脚本 scripts/ts_hotwords/audit_refresh.py
- `ts_asr_hotwords@th-v2-20261211`：ts_asr_hotwords@th-v1-20261203 换上 12-11 质检修正后的 TS 样本：源版本里用到缺陷源数据的样本已在 *-audit-20261211 重抽（同 ID），enroll-quiet 的注册已重混。逐条与质检版本比对：重抽的 74 条换成质检版本的样本，热词、偏置词表和 hotword_case 按 build_eval_set.py 重算（随机词用按记录 ID 播种的随机数，新句子先用同一模型与复核补标热词，见 hotword-labels-audit.jsonl）；只换了注册音的 272 条只改音频指向，热词不变；其余 3265 条与 th-v1-20261203 相同（只有版本字段不同）。记录 ID 与条数不变，逐条改动见 changes.jsonl。生成脚本 scripts/ts_hotwords/audit_refresh.py
- `ts_asr_hotwords@v2-20261210`：ts_asr_hotwords@v1-20261102 换上 12-10 质检修正后的 TS 样本：源版本里用到缺陷源数据的样本已在 *-audit-20261210 重抽（同 ID），enroll-quiet 的注册已重混。逐条与质检版本比对：重抽的 109 条换成质检版本的样本，热词、偏置词表和 hotword_case 按 build_eval_set.py 重算（随机词用按记录 ID 播种的随机数，新句子先用同一模型与复核补标热词，见 hotword-labels-audit.jsonl）；只换了注册音的 593 条只改音频指向，热词不变；其余 11681 条与 v1-20261102 相同（只有版本字段不同）。记录 ID 与条数不变，逐条改动见 changes.jsonl。生成脚本 scripts/ts_hotwords/audit_refresh.py
- 已并入的旧版本：`ts_asr_hotwords@ar-v1-20261127`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_hotwords/`）、`ts_asr_hotwords@es-v1-20261111`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_hotwords/`）、`ts_asr_hotwords@id-v1-20261203`（COS：没有）、`ts_asr_hotwords@ja-v1-20261203`（COS：没有）、`ts_asr_hotwords@ko-v1-20261203`（COS：没有）、`ts_asr_hotwords@pt-v1-20261117`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_hotwords/`）、`ts_asr_hotwords@ru-v1-20261203`（COS：没有）、`ts_asr_hotwords@th-v1-20261203`（COS：没有）、`ts_asr_hotwords@v1-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_hotwords/`）

### ts_asr_nearshort

目标说话人评测：他人只说一句约 1 秒短话

语言：en、zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_asr_nearshort@en-v1-20261031](../../catalog/ts_asr_nearshort.yaml#L660) | 2.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearshort/` |
| [ts_asr_nearshort@en-v1-audit-20261210](../../catalog/ts_asr_nearshort.yaml#L885) | 1.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearshort/` |
| [ts_asr_nearshort@en-v1-hotword-labels-20261102](../../catalog/ts_benchmark_hotword_labels.yaml#L8637) | 2.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearshort/` |
| [ts_asr_nearshort@en-v2-20261210](../../catalog/ts_asr_nearshort.yaml#L1136) | 2.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearshort/` |
| [ts_asr_nearshort@v1-20261021](../../catalog/ts_asr_nearshort.yaml#L1) | 1.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearshort/` |
| [ts_asr_nearshort@v2-20261022](../../catalog/ts_asr_nearshort.yaml#L128) | 2.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearshort/` |
| [ts_asr_nearshort@v3-20261022](../../catalog/ts_asr_nearshort.yaml#L394) | 2.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearshort/` |
| [ts_asr_nearshort@v3-audit-20261210](../../catalog/ts_asr_nearshort.yaml#L1070) | 0.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearshort/` |
| [ts_asr_nearshort@v3-hotword-labels-20261102](../../catalog/ts_benchmark_hotword_labels.yaml#L4073) | 2.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_nearshort/` |

- `ts_asr_nearshort@en-v1-20261031`：英文目标说话人 ASR 评测集（ts_asr_nearshort）：与中文版同一配方与随机种子，说话人换成 VCTK、CS-Dialogue 英文 test、LibriSpeech test-clean/test-other；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-nearshort-en.yaml
- `ts_asr_nearshort@en-v1-audit-20261210`：ts_asr_nearshort en-v1-20261031 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 en-v1-20261031（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-nearshort-en.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_nearshort@en-v1-hotword-labels-20261102`：ts_asr_nearshort@en-v1-20261031 的全部记录，附目标转写和其他说话人转写的热词标注（metadata.hotword_labels：target 为目标转写的标注，others 按顺序对应合成记录的 metadata.interferers[*].utts[*] 或真实记录 metadata.window_utts 里非目标说话人的段落；每条含文本、最终热词、模型抽取、复核结果）。这些标注是评测集 ts_asr_hotwords@v1-20261102 的来源。只是标注载体：除 metadata.hotword_labels 外记录不变，音频索引沿用源版本；评测集仍固定引用源版本。脚本 scripts/ts_hotwords/register_eval_hotword_labels.py
- `ts_asr_nearshort@en-v2-20261210`：英文目标说话人 ASR 评测集（ts_asr_nearshort）：与中文版同一配方与随机种子，说话人换成 VCTK、CS-Dialogue 英文 test、LibriSpeech test-clean/test-other；不含业务真实注册录音条件。en-v2 起短句按实际人声时长选（VCTK 短句去掉前后静音，短句池从 14 人约 30 句扩到 100 多人、上千句），并避开 12-10 质检查出的源数据问题。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-nearshort-en.yaml
- `ts_asr_nearshort@v1-20261021`、`ts_asr_nearshort@v2-20261022`、`ts_asr_nearshort@v3-20261022`：目标说话人 ASR 评测集：由 AISHELL-3、KeSpeech、MagicData、AISHELL-2、AISHELL-1 的官方 test 划分合成，覆盖注册音频劣化、目标说话人进场离场与缺席、纯噪声、环境与设备。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe.yaml
- `ts_asr_nearshort@v3-audit-20261210`：ts_asr_nearshort v3-20261022 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 v3-20261022（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-nearshort.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_nearshort@v3-hotword-labels-20261102`：ts_asr_nearshort@v3-20261022 的全部记录，附目标转写和其他说话人转写的热词标注（metadata.hotword_labels：target 为目标转写的标注，others 按顺序对应合成记录的 metadata.interferers[*].utts[*] 或真实记录 metadata.window_utts 里非目标说话人的段落；每条含文本、最终热词、模型抽取、复核结果）。这些标注是评测集 ts_asr_hotwords@v1-20261102 的来源。只是标注载体：除 metadata.hotword_labels 外记录不变，音频索引沿用源版本；评测集仍固定引用源版本。脚本 scripts/ts_hotwords/register_eval_hotword_labels.py

### ts_asr_noise

目标说话人评测：噪声与背景人声

语言：ar、en、es、id、ja、ko、pt、ru、th、zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_asr_noise@ar-v1-20261127](../../catalog/ts_asr_noise.yaml#L1543) | 3.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@ar-v1-audit-20261210](../../catalog/ts_asr_noise.yaml#L3236) | 2.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@en-v1-20261031](../../catalog/ts_asr_noise.yaml#L734) | 5.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@en-v1-audit-20261210](../../catalog/ts_asr_noise.yaml#L2969) | 0.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@en-v1-hotword-labels-20261102](../../catalog/ts_benchmark_hotword_labels.yaml#L8878) | 5.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@es-v1-20261111](../../catalog/ts_asr_noise.yaml#L1099) | 3.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@es-v1-audit-20261210](../../catalog/ts_asr_noise.yaml#L3014) | 3.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@id-v1-20261203](../../catalog/ts_asr_noise.yaml#L2212) | 3.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@id-v1-audit-20261211](../../catalog/ts_asr_noise.yaml#L4033) | 3.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@ja-v1-20261203](../../catalog/ts_asr_noise.yaml#L1766) | 3.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@ja-v1-audit-20261211](../../catalog/ts_asr_noise.yaml#L4256) | 3.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@ko-v1-20261203](../../catalog/ts_asr_noise.yaml#L2435) | 3.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@pt-v1-20261117](../../catalog/ts_asr_noise.yaml#L1321) | 3.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@pt-v1-audit-20261210](../../catalog/ts_asr_noise.yaml#L3379) | 3.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@ru-v1-20261203](../../catalog/ts_asr_noise.yaml#L2660) | 3.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@ru-v1-audit-20261211](../../catalog/ts_asr_noise.yaml#L4479) | 3.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@th-v1-20261203](../../catalog/ts_asr_noise.yaml#L1989) | 3.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@th-v1-audit-20261211](../../catalog/ts_asr_noise.yaml#L4702) | 3.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@v1-20261013](../../catalog/ts_asr_noise.yaml#L1) | 5.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@v2-20261022](../../catalog/ts_asr_noise.yaml#L368) | 5.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@v2-audit-20261210](../../catalog/ts_asr_noise.yaml#L3581) | 5.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@v2-hotword-labels-20261102](../../catalog/ts_benchmark_hotword_labels.yaml#L4356) | 5.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@vocal-events-v1-20261207](../../catalog/ts_asr_noise.yaml#L2883) | 0.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_noise@vocal-events-v1-audit-20261210](../../catalog/ts_asr_noise.yaml#L3947) | 0.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_noise/` |

- `ts_asr_noise@ar-v1-20261127`：阿拉伯语目标说话人 ASR 评测集（ts_asr_noise）：与葡语版 pt-v1-20261117、西语版 es-v1-20261111、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ar dev+test（众包朗读，句子以标准阿拉伯语为主，各自设备）；与西语版一样没有英文版的背景人声（babble）各列：已登记的背景人声里没有阿拉伯语评测版（阿拉伯语背景人声评测见 asr_babble_bench@ar-v1-20261127，说话人与本集目标同为 CV ar dev，不混用）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-noise-ar.yaml
- `ts_asr_noise@ar-v1-audit-20261210`：ts_asr_noise ar-v1-20261127 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 ar-v1-20261127（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-noise-ar.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_noise@en-v1-20261031`：英文目标说话人 ASR 评测集（ts_asr_noise）：与中文版同一配方与随机种子，说话人换成 VCTK、CS-Dialogue 英文 test、LibriSpeech test-clean/test-other；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-noise-en.yaml
- `ts_asr_noise@en-v1-audit-20261210`：ts_asr_noise en-v1-20261031 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 en-v1-20261031（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-noise-en.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_noise@en-v1-hotword-labels-20261102`：ts_asr_noise@en-v1-20261031 的全部记录，附目标转写和其他说话人转写的热词标注（metadata.hotword_labels：target 为目标转写的标注，others 按顺序对应合成记录的 metadata.interferers[*].utts[*] 或真实记录 metadata.window_utts 里非目标说话人的段落；每条含文本、最终热词、模型抽取、复核结果）。这些标注是评测集 ts_asr_hotwords@v1-20261102 的来源。只是标注载体：除 metadata.hotword_labels 外记录不变，音频索引沿用源版本；评测集仍固定引用源版本。脚本 scripts/ts_hotwords/register_eval_hotword_labels.py
- `ts_asr_noise@es-v1-20261111`：西班牙语目标说话人 ASR 评测集（ts_asr_noise）：与英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice es dev（众包朗读、多口音、各自设备）；没有英文版的背景人声（babble）各列：已登记的西语 babble 都由训练划分的说话人合成，评测不能用；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-noise-es.yaml
- `ts_asr_noise@es-v1-audit-20261210`：ts_asr_noise es-v1-20261111 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 es-v1-20261111（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-noise-es.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_noise@id-v1-20261203`：印尼语目标说话人 ASR 评测集（ts_asr_noise）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 17.0 id dev+test（众包朗读，各自设备）；与西语版一样没有英文版的背景人声（babble）各列：已登记的背景人声里没有印尼语评测版（印尼语背景人声评测见 asr_babble_bench@id-v1-20261203，说话人与本集同为评测说话人，不混用）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-noise-id.yaml
- `ts_asr_noise@id-v1-audit-20261211`：ts_asr_noise id-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 id-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-noise-id.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_noise@ja-v1-20261203`：日语目标说话人 ASR 评测集（ts_asr_noise）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ja dev+test（众包朗读，各自设备）；与西语版一样没有英文版的背景人声（babble）各列：已登记的背景人声里没有日语评测版（日语背景人声评测见 asr_babble_bench@ja-v1-20261203，说话人与本集同为评测说话人，不混用）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-noise-ja.yaml
- `ts_asr_noise@ja-v1-audit-20261211`：ts_asr_noise ja-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 ja-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-noise-ja.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_noise@ko-v1-20261203`：韩语目标说话人 ASR 评测集（ts_asr_noise）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ko dev+test 与 Zeroth-Korean 全部 115 人（CV 韩语够条件的只有 34 人；Zeroth 为安静环境朗读，句子取自新闻，多人读同一批句子）；与西语版一样没有英文版的背景人声（babble）各列：已登记的背景人声里没有韩语评测版（韩语背景人声评测见 asr_babble_bench@ko-v1-20261203，说话人与本集同为评测说话人，不混用）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-noise-ko.yaml
- `ts_asr_noise@pt-v1-20261117`：葡萄牙语目标说话人 ASR 评测集（ts_asr_noise）：与西语版 es-v1-20261111、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 27.0 pt dev（众包朗读，多为巴西口音，各自设备）；与西语版一样没有英文版的背景人声（babble）各列：已登记的背景人声里没有葡语评测版（葡语背景人声评测见 asr_babble_bench@pt-v1-20261117，说话人与本集目标同为 CV pt dev，不混用）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-noise-pt.yaml
- `ts_asr_noise@pt-v1-audit-20261210`：ts_asr_noise pt-v1-20261117 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 pt-v1-20261117（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-noise-pt.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_noise@ru-v1-20261203`：俄语目标说话人 ASR 评测集（ts_asr_noise）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ru dev+test（众包朗读，各自设备）；与西语版一样没有英文版的背景人声（babble）各列：已登记的背景人声里没有俄语评测版（俄语背景人声评测见 asr_babble_bench@ru-v1-20261203，说话人与本集同为评测说话人，不混用）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-noise-ru.yaml
- `ts_asr_noise@ru-v1-audit-20261211`：ts_asr_noise ru-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 ru-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-noise-ru.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_noise@th-v1-20261203`：泰语目标说话人 ASR 评测集（ts_asr_noise）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 17.0 th dev+test（众包朗读，各自设备）；与西语版一样没有英文版的背景人声（babble）各列：已登记的背景人声里没有泰语评测版（泰语背景人声评测见 asr_babble_bench@th-v1-20261203，说话人与本集同为评测说话人，不混用）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-noise-th.yaml
- `ts_asr_noise@th-v1-audit-20261211`：ts_asr_noise th-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 th-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-noise-th.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_noise@v1-20261013`、`ts_asr_noise@v2-20261022`：目标说话人 ASR 评测集：由 AISHELL-3、KeSpeech、MagicData、AISHELL-2、AISHELL-1 的官方 test 划分合成，覆盖注册音频劣化、目标说话人进场离场与缺席、纯噪声、环境与设备。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe.yaml
- `ts_asr_noise@v2-audit-20261210`：ts_asr_noise v2-20261022 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 v2-20261022（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-noise.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_noise@v2-hotword-labels-20261102`：ts_asr_noise@v2-20261022 的全部记录，附目标转写和其他说话人转写的热词标注（metadata.hotword_labels：target 为目标转写的标注，others 按顺序对应合成记录的 metadata.interferers[*].utts[*] 或真实记录 metadata.window_utts 里非目标说话人的段落；每条含文本、最终热词、模型抽取、复核结果）。这些标注是评测集 ts_asr_hotwords@v1-20261102 的来源。只是标注载体：除 metadata.hotword_labels 外记录不变，音频索引沿用源版本；评测集仍固定引用源版本。脚本 scripts/ts_hotwords/register_eval_hotword_labels.py
- `ts_asr_noise@vocal-events-v1-20261207`：目标说话人 ASR 评测集补充：注册人没说话，混合音频里只有人发出的非语言声（笑声、掌声欢呼、咳嗽喷嚏），期望输出为空；来源 FSD50K 评测划分，按自带标签挑选，带说话、歌声、音乐、广播电视标签的片段不用（训练的 ts_nonspeech_pool@events-fsd50k-20261205 来自 FSD50K dev 划分）。注册音频取自 AISHELL-3、KeSpeech、MagicData、AISHELL-2、AISHELL-1 的官方 test 划分，噪声底同 v2-20261022。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-noise-vocal.yaml
- `ts_asr_noise@vocal-events-v1-audit-20261210`：ts_asr_noise vocal-events-v1-20261207 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 vocal-events-v1-20261207（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-noise-vocal.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练

### ts_asr_real

真实会议对话的目标说话人评测集

语言：en、zh · 任务：语音识别、目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_asr_real@dev-v1-20261017](../../catalog/ts_asr_real.yaml#L1085) | 6.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/` |
| [ts_asr_real@en-v2-20261031](../../catalog/ts_asr_real.yaml#L2942) | 6.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/` |
| [ts_asr_real@en-v2-hotword-labels-20261102](../../catalog/ts_benchmark_hotword_labels.yaml#L9266) | 6.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/` |
| [ts_asr_real@filler-own-v2-20261208](../../catalog/ts_asr_real.yaml#L5151) | 0.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/` |
| [ts_asr_real@filler-v2-20261208](../../catalog/ts_asr_real.yaml#L5068) | 0.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/` |
| [ts_asr_real@listening-review-v1-20261022](../../catalog/listening_review.yaml#L667) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/` |
| [ts_asr_real@listening-review-v1-20261026](../../catalog/listening_review.yaml#L849) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/` |
| [ts_asr_real@meeting-v3-20261117](../../catalog/ts_asr_real.yaml#L4297) | 60.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/` |
| [ts_asr_real@meeting-v5-20261125](../../catalog/ts_asr_real.yaml#L4631) | 96.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/` |
| [ts_asr_real@meeting-xrec-v6-20261228](../../catalog/af941_ts_pairing_20261228.yaml#L281) | 5.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/` |
| [ts_asr_real@overlap-v1-20261017](../../catalog/ts_asr_real.yaml#L822) | 12.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/` |
| [ts_asr_real@owner-real-gate-v1-20261218](../../catalog/ts_asr_real.yaml#L5928) | 7.0 | 已登记 | 没有 |
| [ts_asr_real@ownerprobe-allspk-v1-20261213](../../catalog/ts_asr_real.yaml#L5774) | 8.3 | 已登记 | 没有 |
| [ts_asr_real@ownerprobe-read-v1-20261213](../../catalog/ts_asr_real.yaml#L5594) | 11.6 | 已登记 | 没有 |
| [ts_asr_real@ownerprobe-tts-v1-20261212](../../catalog/ts_asr_real.yaml#L5351) | 17.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/` |
| [ts_asr_real@ownerprobe-v1-20261212](../../catalog/ts_asr_real.yaml#L5234) | 5.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/` |
| [ts_asr_real@v1-20261013](../../catalog/ts_asr_real.yaml#L1) | 3.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/` |
| [ts_asr_real@v2-20261013](../../catalog/ts_asr_real.yaml#L345) | 5.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/` |
| [ts_asr_real@v3-20261022](../../catalog/ts_asr_real.yaml#L1309) | 5.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/` |
| [ts_asr_real@v4-20261022](../../catalog/ts_asr_real.yaml#L2115) | 5.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/` |
| [ts_asr_real@v4-hotword-labels-20261102](../../catalog/ts_benchmark_hotword_labels.yaml#L4744) | 5.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/` |

- `ts_asr_real@dev-v1-20261017`：真实对话的目标说话人开发集（选模型和阈值用）：从 AliMeeting 远场、MagicData-RAMC 手机通话的人工标注 dev 划分里 以目标说话人为锚切窗口，按目标被重叠的比例分档（RAMC 标注没有重叠，只有 o0），去掉在 train 划分出现过的说话人所在的录音； 同一窗口配一条目标在场和一条目标缺席的样本。不进训练，也不作最终评测
- `ts_asr_real@en-v2-20261031`：英文真实对话的目标说话人窗口（ts_asr_real 中文版的英文对照，规则相同）：从 AMI 单远场麦、NOTSOFAR-1 单通道设备、 CHiME-6 家庭聚会（所在房间参考阵列通道 1，窗口内所有人在同一房间）、DiPCo 晚宴（远场设备通道 1，时间轴按近讲麦对齐）的 人工标注 test/eval 划分，以及 ICSI 会议测试会议（官方近讲耳麦混音，不是远场）里按完整语句切出 8–22 秒窗口，不做任何混合； 同一窗口配一条目标在场（注册取窗外同一人的语句）和一条目标缺席的样本。参考文本为目标在窗口内各句按时间顺序用空格拼接， 去掉了笑声、噪声、截断词等标注；含听不清、外语、被消音或数字朗读的语句算作有人说话，但不作目标、不作注册。注册存 10 秒、 客户端取前 5 秒，前 5 秒里他人说话不少于 0.3 秒的在 -enrollmix 划分；每条注册都过声纹核对（与本人在本录音其他语句比 与其他人更像，有近讲麦的语料用近讲麦之和），不过的换一句或剔除，见 source/<版本>/report.json。只用于评测，不进训练
- `ts_asr_real@en-v2-hotword-labels-20261102`：ts_asr_real@en-v2-20261031 的全部记录，附目标转写和其他说话人转写的热词标注（metadata.hotword_labels：target 为目标转写的标注，others 按顺序对应合成记录的 metadata.interferers[*].utts[*] 或真实记录 metadata.window_utts 里非目标说话人的段落；每条含文本、最终热词、模型抽取、复核结果）。这些标注是评测集 ts_asr_hotwords@v1-20261102 的来源。只是标注载体：除 metadata.hotword_labels 外记录不变，音频索引沿用源版本；评测集仍固定引用源版本。脚本 scripts/ts_hotwords/register_eval_hotword_labels.py
- `ts_asr_real@filler-own-v2-20261208`：ts_asr_real@filler-own-v1-20261208 去掉 29 个有问题的窗口（filler-v2 与 filler-own-v2 共用窗口，两边同时去掉），其余记录、ID 与音频不变（音频索引指向 filler-own-v1-20261208 的文件）。人工听审 54 个窗口后定的规则：听不到语气词（远场混合音频 Silero VAD 峰值 < 0.1 且 RMS < -53.5 dBFS；说话人耳麦里有，远场录不到）、有标注外的说话（Qwen3-ASR-1.7B 转写里有语气词以外的汉字；很小声的背景说话抓不到）、听审听不出；听过的窗口以人工判断为准。输入在 source/filler-v2-20261208/qc/，去掉的窗口与证据见 source/filler-v2-20261208/quarantine.jsonl，统计见 report.json。只用于评测，不进训练。生成脚本 scripts/ts_real/filler_screen.py
- `ts_asr_real@filler-v2-20261208`：ts_asr_real@filler-v1-20261207 去掉 29 个有问题的窗口（filler-v2 与 filler-own-v2 共用窗口，两边同时去掉），其余记录、ID 与音频不变（音频索引指向 filler-v1-20261207 的文件）。人工听审 54 个窗口后定的规则：听不到语气词（远场混合音频 Silero VAD 峰值 < 0.1 且 RMS < -53.5 dBFS；说话人耳麦里有，远场录不到）、有标注外的说话（Qwen3-ASR-1.7B 转写里有语气词以外的汉字；很小声的背景说话抓不到）、听审听不出；听过的窗口以人工判断为准。输入在 source/filler-v2-20261208/qc/，去掉的窗口与证据见 source/filler-v2-20261208/quarantine.jsonl，统计见 report.json。只用于评测，不进训练。生成脚本 scripts/ts_real/filler_screen.py
- `ts_asr_real@listening-review-v1-20261022`：ts_asr_real@v2-20261013 中被人工听审过的 12 条数据行（父版本数据行原样照抄，录音和音频索引沿用父版本），每行的 metadata.listening_review（Lhotse custom.listening_review）是关于这条记录的听审答案列表：问题、选项、回答、备注、回答日期、听审名称、片段起止和选项含义（resolved_to）。共 12 条答案（listen-1021-vs-1022 12 条），12 条已挂到数据行。证据文件 listening_review.jsonl.gz 含该版本全部答案。只含被听过的记录，不是完整数据版本，不用于训练。脚本 scripts/label_registration/register_listening_review.py
- `ts_asr_real@listening-review-v1-20261026`：ts_asr_real@v4-20261022 中被人工听审过的 1 条数据行（父版本数据行原样照抄，录音和音频索引沿用父版本），每行的 metadata.listening_review（Lhotse custom.listening_review）是关于这条记录的听审答案列表：问题、选项、回答、备注、回答日期、听审名称、片段起止和选项含义（resolved_to）。共 1 条答案（ts-asr-hard-cases-20261026 1 条），1 条已挂到数据行。证据文件 listening_review.jsonl.gz 含该版本全部答案。只含被听过的记录，不是完整数据版本，不用于训练。脚本 scripts/label_registration/register_listening_review.py
- `ts_asr_real@meeting-v3-20261117`：ts_asr_real@meeting-v2-20261117 去掉落在别人话里的插话段（该段上的全部请求），其余记录、ID 与音频不变（音频索引指向 meeting-v1-20261117 的文件）。按人分段时，别人长句中间的短插话也成了单独一段，同一段音频被发两次；下游 speaker-enroll 的 MOSS 分段沿一条时间轴、互不重叠，不会这样发。规则：段内另一个人的某一句话占本段时长 ≥0.5，就去掉这段（下游 badcase 包 344 段里只有 4 段达到，没有一段达到 0.7）。插话本身仍在外层长段里，作为插话人在场的请求保留。去掉的段见 source/<版本>/nested.jsonl，统计见 source/<版本>/report.json。只用于评测，不进训练。生成脚本 scripts/ts_real/meeting_nested.py
- `ts_asr_real@meeting-v5-20261125`：ts_asr_real@meeting-v4-20261125 去掉文本核对判定标注漏字的段（该段在所有对照里的全部请求），其余记录、ID 与音频不变（音频索引指向 meeting-v4-20261125 的文件）。核对同 meeting_quarantine.py：AmphionASR 11.17 交付包普通识别模式（temperature 0）转写每段，段内只标了一个人时，转写里有连续 ≥3 个字标注里没有（只比字母、数字和汉字），判为标注漏了说话。输入在 source/<版本>/qc/，去掉的段与原因见 quarantine.jsonl，统计见 report.json。说话人核对已在 meeting-v4 生成时做过。只用于评测，不进训练。生成脚本 scripts/ts_real/meeting_text_check.py
- `ts_asr_real@meeting-xrec-v6-20261228`：由 ts_asr_real@meeting-v5-20261125 原样选取。按实际注册音和混音摘要移除同一划分内参考相同的重复请求，保留原编号排序首项
- `ts_asr_real@overlap-v1-20261017`：真实会议的目标重叠窗口：从 AliMeeting 远场、AISHELL-4 远场的人工标注测试集里以目标说话人为锚切 8–26 秒窗口 （目标的语句完整，别人的语句截到窗口边界），按目标语音被别人重叠的比例分 5–20%、20–50%、50% 以上三档， 不做任何混合；同一窗口配一条目标在场和一条目标缺席的样本。只用于评测，不进训练
- `ts_asr_real@owner-real-gate-v1-20261218`：ts_asr_real@ownerprobe-v1-20261212（机主模式串人探针）只留真人录音的版本，用来替换 tdtech_badcase@v4-20261210:owner 的 17 条人工拼接模拟音频（同一段 65 秒拼接录音配 17 种注册音，旁人句疑为 TTS）作机主门槛。去掉 MagicHub 重口音和中英混说两个来源（两人各用一部手机，窗口是两轨相加，属模拟混音）；留下的测试混音都按一条真实录音的时间线切出，原样不变，没有拼接或叠加：MagicData-RAMC dev/test（两人共用一部手机）、MagicHub 普通话面对面对话 ASR-CCSC、多设备对话 ASR-MultiDeviCCSC 的安卓手机那一路、AliMeeting Test/Eval 与AISHELL-4 test 远场通道 0。owner-pos 227 个窗口（116 段录音）沿用 v1 的记录、id、注册与答案；owner-neg 225 条：v1 的同 id 记录之外，按 v1 同一规则给其余每个窗口补一条（注册换成同来源另一段录音的人，说话人编号不同，注册前 5 秒与窗口内每个人独说的 ECAPA 余弦 <0.5，从本版同一半窗口的注册音里按种子抽；答案为空），新 id 接在 v1 之后。与 v1 相同，独说不到 1 秒的人不算声纹，10 条缺席记录里有这样的人，不能证明他们与注册人的余弦也 <0.5（名单见 report.json 的 neg_unscored_speakers）。注册音同 v1 按部署规则取：目标本人最早一句合格的话，连同其后的干净语句存到 10 秒，所以注册音本身可能由同一人不相邻的几句话连成。labels.replay_half 按录音把窗口分成 A/B 两半（每个来源按正样本窗口数平衡，同一录音的两种记录在同一半），labels.enroll_half 是注册音所在录音的那一半（该录音没有入选窗口时为空，不属于任何一半）；新补的缺席记录只用同一半的注册音，v1 原有的缺席记录中有 15 条注册人来自另一半（labels.enroll_half 与 replay_half 不同），要两半完全独立时去掉这些记录。可以在一半上定阈值、另一半上复核，也可整版重复回放。其余标签与 v1 相同（窗口结构、泄漏分母 leak_*、声纹相似度、labels.train_split_speaker 标出也出现在 RAMC train 里的人）。没有写新音频，音频索引指向 v1 的文件。统计与抽样记录见 source/owner-real-gate-v1-20261218/report.json。生成脚本 scripts/ts_real/owner_real_gate.py。只用于评测，不进训练；MagicHub 与 MagicData 数据为 CC BY-NC-ND 4.0，仅内部评测使用
- `ts_asr_real@ownerprobe-allspk-v1-20261213`：交付线任务 42 请求 4：真实对话上的“全转”普通识别评测（task asr，无注册音），用来查普通识别会不会丢掉后开口的人。答案为窗口内所有人的话按开始时间拼接（人工标注）。allspk-clear / allspk-unclear：ownerprobe-v1-20261212 的 317 个正样本窗口，混音与 v1 相同（音频索引指向 v1 的文件），按窗口里有没有 v1 标 excluded 的不清楚句子分开。longopen：同来源（RAMC dev/test、MagicHub 四个对话集、AliMeeting Test/Eval 和 AISHELL-4 test 远场通道 0）每段录音补一个按 v1 方法切的完整窗口（40–70 s，2–3 人），要求第一个人先单独说 ≥10 s 后才有别人开口、后开口的人至少 10 个字，不与 v1 窗口重叠。metadata.segments 每句写说话人、起止、文本、speaker_order（窗口里第几个开口）、later_speaker、overlap_s 和 excluded；labels 写 opening_s（第二个人开口前的秒数）和 opening_bin（scene_opening_report.py 的分档）、later_utts / later_chars、overlap_s / has_overlap
- `ts_asr_real@ownerprobe-read-v1-20261213`：ownerprobe-v1-20261212 的念稿插话对照（任务 42 请求 3）：窗口、注册音和记录 id 与 v1 一一对应，拼接流程与 ownerprobe-tts-v1-20261212 的原声拼接组（refill）相同（同样的挖除范围、底噪、每人每窗的小房间混响和电平对齐），只换插话内容。每组两份划分（<组>-pos 目标在场、<组>-neg 目标缺席，后者与前者共用同一混音）。read 组：机主的话逐样本不变；别人连续单独说的一段话换成 office_group_reading（同事在办公室当面念的工作汇报式稿件，录音时多人同时念，每支麦克风里都串着别人的念稿声）里同一朗读人的整句，从原起点放入，总长接近原段、不超过到下一句话前的空隙，不变速、不截半句；放不下一整句的短段保留原声。朗读人按原说话人的性别选，与机主注册音的 ECAPA 相似度 <0.5，同窗两人不同。句子的平台转写经 Qwen3-ASR 回读核对（字词错误率 ≤0.1）。readtpl 组：在 read 组基础上，机主每次说话（≥1 s）换成机主在同一录音里窗口外单独说过的同一句话（电平对齐到机主在本窗口的原话），不到 1 s 的应答删除，答案为该句重复相应次数；与机主 0.2 s 内的别人的话（单声道里分不开）也换成念稿，放不下的删除；模板句放不下时其后内容整体后移（labels.shift_s）。window_utts 写实际起止和 audio（original / read / template）、kind_v1 / kind（leak_segments.py 的分类）
- `ts_asr_real@ownerprobe-tts-v1-20261212`：ownerprobe-v1-20261212 的合成插话对照（任务 42 请求 2）：窗口、注册音、目标和记录 id 与 v1 一一对应，机主的话逐样本不变，只把别人单独说的话换掉。每组两份划分（<组>-pos 目标在场、<组>-neg 目标缺席，后者与前者共用同一混音）。stock 组：换成同文本的 Qwen3-TTS-12Hz-1.7B-CustomVoice 自带音色（每窗每人一种，按性别选，取与机主注册音 ECAPA 较远者），从原句起点放入，长于可用时长时最多加速 1.25 倍；refill 组：放回原句真人录音，处理相同，用来区分拼接本身和合成的影响。两组都加同一套小房间混响（sim_rir_slr26，会议远场来源用中房间），按原句电平对齐，其余部分用本窗口自身无人说话段的底噪填充。与机主重叠（0.2 s 内）、不到 2 个字、v1 标 excluded 的句子，以及与它们重叠的句子保留原声，数量见 labels.others_kept_*。window_utts 写实际起止和 audio（tts/refill/original）、kind_v1/kind（leak_segments.py 的分类）。clone 组（clone-pos / clone-neg）：换成 Fun-CosyVoice3-0.5B-2512 克隆本人声音的合成音，参考音是这个人在本窗口里单独说的一句原声（3–10 秒、≥8 字的里面取最长的，没有就取最长的一句），时长和挑选办法与 stock 组相同
- `ts_asr_real@ownerprobe-v1-20261212`：机主模式串人探针（交付线任务 42）。客户机主模式串人目前只有一条真实录音能测（tdtech_badcase@v4-20261210:owner，65 秒，机主说 5 次短句，另一个人在机主的话之间和之后说长段；17 条是同一段录音配不同注册音），相邻存档点在 14/17、5/17、10/17 之间跳，分不开信号和波动。本版从不进任何训练的真实中文对话里切出同样结构的窗口：来源（labels.corpus）为 MagicData-RAMC dev/test 手机面对面对话（有人也出现在 RAMC train 的录音保留，labels.train_split_speaker 为真）、MagicHub 普通话面对面对话 ASR-CCSC（30 段，2017–2019，非 RAMC）、MagicHub 多设备对话 ASR-MultiDeviCCSC 的安卓手机那一路（与两人近讲音轨核对时间轴，偏差超过 30 ms 的 7 段不用）、MagicHub 重口音普通话和中英混说对话（两人各用一部手机、互无串音，混合为两轨相加）、AliMeeting Test/Eval 与 AISHELL-4 test 远场通道 0。单靠 RAMC dev/test 只有 62 段录音，凑不到 300 个窗口。窗口由完整语句组成，40–70 秒；目标的“轮次”（中间没有别人语句的连续语句）至少 3 次实际说话 ≥1 秒、每次连停顿不超过 8 秒，说话不到 1 秒的短应答（嗯、对等）允许出现、计入答案（labels.target_backchannels）；目标每两次说话之间和最后一句之后都有别人不碰目标语音（前后 0.2 秒，与 leak_segments.py 相同）的独说；别人在目标语音之外的说话占窗口 ≥40%；目标最后一句之后有一段 ≥5 秒的他人连续说话（语句间隔 ≤0.5 秒算一段）；窗口里 2–3 人说话，目标的语句都听得清、转写完整；目标在窗口里的独说语音与本人在本录音其余部分的声纹，比与窗口里其他人的更像（labels.target_profile_own / target_profile_other），不满足的换同一录音的下一个候选窗口（RAMC 与 ASR-CCSC 两人共用一部手机，个别片段说话人标错或两人声音分不开）。注册按部署规则（meeting_segments.enroll，同训练计划的 pos_first）：目标在本录音最早一句可作注册的话（≥3 秒、他人重叠 ≤20%、前 5 秒他人 <0.3 秒）连同其后的干净语句存到 10 秒（客户端取 5 秒），须过声纹核对，不过换下一句；与注册片段相距不到 1 秒的窗口不用。RAMC 的最早一句常是采集员念的“爱数智慧语音采集”开头，labels.enroll_header 标出。每段录音最多 3 个互不重叠的窗口，目标在两人之间轮换。owner-neg：从每个来源的正样本窗口里随机抽约 15%，注册换成同来源另一段录音的人（说话人编号不同，且声纹与窗口内每个人的余弦 <0.5），答案为空。每条记录有 metadata.window_utts（speaker/start/duration/text）、metadata.target_speaker、labels.kind，以及目标句数 target_utts、轮次 target_turns、他人独说语句数 other_solo_utts 与时长 other_solo_s、目标最后一句之后的他人时长 other_after_s 和最长连续段 after_stretch_s、按 leak_segments.py 分类的他人语句数 leak_before/leak_between/leak_after/leak_overlap（≥4 字，即泄漏率的分母）、target_sim/impostor_sim/sim_margin（注册前 5 秒与窗口内各人独说的 ECAPA 余弦）。统计见 source/<版本>/report.json。生成脚本 scripts/ts_real/owner_probe.py。只用于评测，不进训练；MagicHub 与 MagicData 数据为 CC BY-NC-ND 4.0，仅内部评测使用
- `ts_asr_real@v1-20261013`：真实对话的目标说话人窗口：从 AliMeeting 远场、AISHELL-4 远场、MagicData-RAMC 手机通话的人工标注测试集里按完整语句切出 8–22 秒窗口，不做任何混合；同一窗口配一条目标在场（注册取窗外的另一条语句）和一条目标缺席的样本。只用于评测，不进训练
- `ts_asr_real@v2-20261013`：真实对话的目标说话人窗口：从 AliMeeting 远场、AISHELL-4 远场、MagicData-RAMC 手机通话的人工标注测试集，以及 Emilia2 网络爬取的对话（MOSS 说话人日志伪标签）里按完整语句切出 8–22 秒窗口，不做任何混合；同一窗口配一条目标在场（注册取窗外的另一条语句）和一条目标缺席的样本。只用于评测，不进训练；所用 Emilia2 录音列在 source/<版本>/excluded-recordings.txt，训练必须排除
- `ts_asr_real@v3-20261022`：ts_asr_real@v2-20261013 的修正版，窗口和混合音频不变：每条记录加注册前 3 秒里他人说话的秒数（labels.enroll_others_s），不少于 0.3 秒的记为注册含他人声（enroll_condition = others_speech）并移入同名加 -enrollmix 的划分；AISHELL-4 有 3 条目标在场样本的注册其实是同场另一个人，改取目标的另一条语句，1 条无法确认目标而删除。生成脚本 scripts/ts_real/enroll_overlap.py
- `ts_asr_real@v4-20261022`：ts_asr_real@v3-20261022 的 5 秒注册版，窗口和混合音频不变：注册保留原第一句，后接同一人在窗口外、无他人重叠的其他语句，共存 10 秒（labels.enroll_seconds，metadata.enrollment_pieces）；他人说话秒数改按前 5 秒计（labels.enroll_others_s），不少于 0.3 秒的在 -enrollmix 划分。生成脚本 scripts/ts_real/enroll_long.py
- `ts_asr_real@v4-hotword-labels-20261102`：ts_asr_real@v4-20261022 的全部记录，附目标转写和其他说话人转写的热词标注（metadata.hotword_labels：target 为目标转写的标注，others 按顺序对应合成记录的 metadata.interferers[*].utts[*] 或真实记录 metadata.window_utts 里非目标说话人的段落；每条含文本、最终热词、模型抽取、复核结果）。这些标注是评测集 ts_asr_hotwords@v1-20261102 的来源。只是标注载体：除 metadata.hotword_labels 外记录不变，音频索引沿用源版本；评测集仍固定引用源版本。脚本 scripts/ts_hotwords/register_eval_hotword_labels.py
- 已并入的旧版本：`ts_asr_real@filler-own-v1-20261208`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/`）、`ts_asr_real@filler-v1-20261207`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/`）、`ts_asr_real@meeting-v2-20261117`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/`）、`ts_asr_real@meeting-v4-20261125`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_real/`）

### ts_asr_shortseg

目标说话人评测：他人说话的 1–6 秒短片段

语言：ar、en、es、id、ja、ko、pt、ru、th、zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_asr_shortseg@ar-v1-20261127](../../catalog/ts_asr_shortseg.yaml#L683) | 0.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@ar-v1-audit-20261210](../../catalog/ts_asr_shortseg.yaml#L1570) | 0.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@en-v1-20261031](../../catalog/ts_asr_shortseg.yaml#L334) | 0.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@en-v1-audit-20261210](../../catalog/ts_asr_shortseg.yaml#L1403) | 0.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@en-v1-hotword-labels-20261102](../../catalog/ts_benchmark_hotword_labels.yaml#L10557) | 0.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@es-v1-20261111](../../catalog/ts_asr_shortseg.yaml#L459) | 0.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@es-v1-audit-20261210](../../catalog/ts_asr_shortseg.yaml#L1468) | 0.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@id-v1-20261203](../../catalog/ts_asr_shortseg.yaml#L1052) | 0.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@id-v1-audit-20261211](../../catalog/ts_asr_shortseg.yaml#L1881) | 0.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@ja-v1-20261203](../../catalog/ts_asr_shortseg.yaml#L806) | 0.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@ja-v1-audit-20261211](../../catalog/ts_asr_shortseg.yaml#L2004) | 0.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@ko-v1-20261203](../../catalog/ts_asr_shortseg.yaml#L1175) | 0.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@ko-v1-audit-20261211](../../catalog/ts_asr_shortseg.yaml#L2127) | 0.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@pt-v1-20261117](../../catalog/ts_asr_shortseg.yaml#L561) | 0.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@pt-v1-audit-20261210](../../catalog/ts_asr_shortseg.yaml#L1693) | 0.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@ru-v1-20261203](../../catalog/ts_asr_shortseg.yaml#L1280) | 0.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@ru-v1-audit-20261211](../../catalog/ts_asr_shortseg.yaml#L2212) | 0.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@th-v1-20261203](../../catalog/ts_asr_shortseg.yaml#L929) | 0.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@th-v1-audit-20261211](../../catalog/ts_asr_shortseg.yaml#L2335) | 0.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@v1-20261017](../../catalog/ts_asr_shortseg.yaml#L1) | 0.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@v2-20261022](../../catalog/ts_asr_shortseg.yaml#L168) | 0.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@v2-audit-20261210](../../catalog/ts_asr_shortseg.yaml#L1795) | 0.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_shortseg@v2-hotword-labels-20261102](../../catalog/ts_benchmark_hotword_labels.yaml#L5615) | 0.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_shortseg/` |

- `ts_asr_shortseg@ar-v1-20261127`：阿拉伯语目标说话人 ASR 评测集（ts_asr_shortseg）：与葡语版 pt-v1-20261117、西语版 es-v1-20261111、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ar dev+test（众包朗读，句子以标准阿拉伯语为主，各自设备）；含英文版的对照 solo-mid（西语版没有）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-shortseg-ar.yaml
- `ts_asr_shortseg@ar-v1-audit-20261210`：ts_asr_shortseg ar-v1-20261127 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 ar-v1-20261127（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-shortseg-ar.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_shortseg@en-v1-20261031`：英文目标说话人 ASR 评测集（ts_asr_shortseg）：与中文版同一配方与随机种子，说话人换成 VCTK、CS-Dialogue 英文 test、LibriSpeech test-clean/test-other；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-shortseg-en.yaml
- `ts_asr_shortseg@en-v1-audit-20261210`：ts_asr_shortseg en-v1-20261031 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 en-v1-20261031（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-shortseg-en.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_shortseg@en-v1-hotword-labels-20261102`：ts_asr_shortseg@en-v1-20261031 的全部记录，附目标转写和其他说话人转写的热词标注（metadata.hotword_labels：target 为目标转写的标注，others 按顺序对应合成记录的 metadata.interferers[*].utts[*] 或真实记录 metadata.window_utts 里非目标说话人的段落；每条含文本、最终热词、模型抽取、复核结果）。这些标注是评测集 ts_asr_hotwords@v1-20261102 的来源。只是标注载体：除 metadata.hotword_labels 外记录不变，音频索引沿用源版本；评测集仍固定引用源版本。脚本 scripts/ts_hotwords/register_eval_hotword_labels.py
- `ts_asr_shortseg@es-v1-20261111`：西班牙语目标说话人 ASR 评测集（ts_asr_shortseg）：与英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice es dev（众包朗读、多口音、各自设备）；没有英文版的对照 solo-mid（CV es dev 的句子太长，排不出 2–6 秒的单句片段）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-shortseg-es.yaml
- `ts_asr_shortseg@es-v1-audit-20261210`：ts_asr_shortseg es-v1-20261111 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 es-v1-20261111（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-shortseg-es.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_shortseg@id-v1-20261203`：印尼语目标说话人 ASR 评测集（ts_asr_shortseg）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 17.0 id dev+test（众包朗读，各自设备）；含英文版的对照 solo-mid（西语版没有）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-shortseg-id.yaml
- `ts_asr_shortseg@id-v1-audit-20261211`：ts_asr_shortseg id-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 id-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-shortseg-id.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_shortseg@ja-v1-20261203`：日语目标说话人 ASR 评测集（ts_asr_shortseg）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ja dev+test（众包朗读，各自设备）；含英文版的对照 solo-mid（西语版没有）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-shortseg-ja.yaml
- `ts_asr_shortseg@ja-v1-audit-20261211`：ts_asr_shortseg ja-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 ja-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-shortseg-ja.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_shortseg@ko-v1-20261203`：韩语目标说话人 ASR 评测集（ts_asr_shortseg）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ko dev+test 与 Zeroth-Korean 全部 115 人（CV 韩语够条件的只有 34 人；Zeroth 为安静环境朗读，句子取自新闻，多人读同一批句子）；没有英文版的对照 solo-mid（≤3.6 秒的句子太少，排不出 2–6 秒的单句片段，同西语版）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-shortseg-ko.yaml
- `ts_asr_shortseg@ko-v1-audit-20261211`：ts_asr_shortseg ko-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 ko-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-shortseg-ko.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_shortseg@pt-v1-20261117`：葡萄牙语目标说话人 ASR 评测集（ts_asr_shortseg）：与西语版 es-v1-20261111、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 27.0 pt dev（众包朗读，多为巴西口音，各自设备）；含英文版的对照 solo-mid（西语版没有）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-shortseg-pt.yaml
- `ts_asr_shortseg@pt-v1-audit-20261210`：ts_asr_shortseg pt-v1-20261117 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 pt-v1-20261117（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-shortseg-pt.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_shortseg@ru-v1-20261203`：俄语目标说话人 ASR 评测集（ts_asr_shortseg）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ru dev+test（众包朗读，各自设备）；含英文版的对照 solo-mid（西语版没有）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-shortseg-ru.yaml
- `ts_asr_shortseg@ru-v1-audit-20261211`：ts_asr_shortseg ru-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 ru-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-shortseg-ru.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_shortseg@th-v1-20261203`：泰语目标说话人 ASR 评测集（ts_asr_shortseg）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 17.0 th dev+test（众包朗读，各自设备）；含英文版的对照 solo-mid（西语版没有）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-shortseg-th.yaml
- `ts_asr_shortseg@th-v1-audit-20261211`：ts_asr_shortseg th-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 th-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-shortseg-th.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_shortseg@v1-20261017`、`ts_asr_shortseg@v2-20261022`：目标说话人 ASR 评测集：由 AISHELL-3、KeSpeech、MagicData、AISHELL-2、AISHELL-1 的官方 test 划分合成，覆盖注册音频劣化、目标说话人进场离场与缺席、纯噪声、环境与设备。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe.yaml
- `ts_asr_shortseg@v2-audit-20261210`：ts_asr_shortseg v2-20261022 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 v2-20261022（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-shortseg.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_shortseg@v2-hotword-labels-20261102`：ts_asr_shortseg@v2-20261022 的全部记录，附目标转写和其他说话人转写的热词标注（metadata.hotword_labels：target 为目标转写的标注，others 按顺序对应合成记录的 metadata.interferers[*].utts[*] 或真实记录 metadata.window_utts 里非目标说话人的段落；每条含文本、最终热词、模型抽取、复核结果）。这些标注是评测集 ts_asr_hotwords@v1-20261102 的来源。只是标注载体：除 metadata.hotword_labels 外记录不变，音频索引沿用源版本；评测集仍固定引用源版本。脚本 scripts/ts_hotwords/register_eval_hotword_labels.py

### ts_asr_singing

目标说话人评测：歌声干扰

语言：ar、en、es、id、ja、ko、pt、ru、th、zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_asr_singing@ar-v1-20261127](../../catalog/ts_asr_singing.yaml#L263) | 0.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_asr_singing@ar-v1-audit-20261210](../../catalog/ts_asr_singing.yaml#L523) | 0.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_asr_singing@en-v1-20261031](../../catalog/ts_asr_singing.yaml#L134) | 0.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_asr_singing@es-v1-20261111](../../catalog/ts_asr_singing.yaml#L179) | 0.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_asr_singing@es-v1-audit-20261210](../../catalog/ts_asr_singing.yaml#L566) | 0.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_asr_singing@id-v1-20261203](../../catalog/ts_asr_singing.yaml#L392) | 0.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_asr_singing@id-v1-audit-20261211](../../catalog/ts_asr_singing.yaml#L696) | 0.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_asr_singing@ja-v1-20261203](../../catalog/ts_asr_singing.yaml#L306) | 0.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_asr_singing@ja-v1-audit-20261211](../../catalog/ts_asr_singing.yaml#L739) | 0.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_asr_singing@ko-v1-20261203](../../catalog/ts_asr_singing.yaml#L435) | 0.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_asr_singing@pt-v1-20261117](../../catalog/ts_asr_singing.yaml#L221) | 0.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_asr_singing@pt-v1-audit-20261210](../../catalog/ts_asr_singing.yaml#L608) | 0.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_asr_singing@ru-v1-20261203](../../catalog/ts_asr_singing.yaml#L480) | 0.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_asr_singing@ru-v1-audit-20261211](../../catalog/ts_asr_singing.yaml#L782) | 0.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_asr_singing@th-v1-20261203](../../catalog/ts_asr_singing.yaml#L349) | 0.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_asr_singing@th-v1-audit-20261211](../../catalog/ts_asr_singing.yaml#L825) | 0.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_asr_singing@v1-20261017](../../catalog/ts_asr_singing.yaml#L1) | 0.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_asr_singing@v2-20261022](../../catalog/ts_asr_singing.yaml#L68) | 0.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_asr_singing@v2-audit-20261210](../../catalog/ts_asr_singing.yaml#L650) | 0.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_asr_singing/` |

- `ts_asr_singing@ar-v1-20261127`：阿拉伯语目标说话人 ASR 评测集（ts_asr_singing）：与葡语版 pt-v1-20261117、西语版 es-v1-20261111、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ar dev+test（众包朗读，句子以标准阿拉伯语为主，各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-singing-ar.yaml
- `ts_asr_singing@ar-v1-audit-20261210`：ts_asr_singing ar-v1-20261127 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 ar-v1-20261127（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-singing-ar.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_singing@en-v1-20261031`：英文目标说话人 ASR 评测集（ts_asr_singing）：与中文版同一配方与随机种子，说话人换成 VCTK、CS-Dialogue 英文 test、LibriSpeech test-clean/test-other；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-singing-en.yaml
- `ts_asr_singing@es-v1-20261111`：西班牙语目标说话人 ASR 评测集（ts_asr_singing）：与英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice es dev（众包朗读、多口音、各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-singing-es.yaml
- `ts_asr_singing@es-v1-audit-20261210`：ts_asr_singing es-v1-20261111 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 es-v1-20261111（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-singing-es.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_singing@id-v1-20261203`：印尼语目标说话人 ASR 评测集（ts_asr_singing）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 17.0 id dev+test（众包朗读，各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-singing-id.yaml
- `ts_asr_singing@id-v1-audit-20261211`：ts_asr_singing id-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 id-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-singing-id.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_singing@ja-v1-20261203`：日语目标说话人 ASR 评测集（ts_asr_singing）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ja dev+test（众包朗读，各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-singing-ja.yaml
- `ts_asr_singing@ja-v1-audit-20261211`：ts_asr_singing ja-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 ja-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-singing-ja.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_singing@ko-v1-20261203`：韩语目标说话人 ASR 评测集（ts_asr_singing）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ko dev+test 与 Zeroth-Korean 全部 115 人（CV 韩语够条件的只有 34 人；Zeroth 为安静环境朗读，句子取自新闻，多人读同一批句子）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-singing-ko.yaml
- `ts_asr_singing@pt-v1-20261117`：葡萄牙语目标说话人 ASR 评测集（ts_asr_singing）：与西语版 es-v1-20261111、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 27.0 pt dev（众包朗读，多为巴西口音，各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-singing-pt.yaml
- `ts_asr_singing@pt-v1-audit-20261210`：ts_asr_singing pt-v1-20261117 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 pt-v1-20261117（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-singing-pt.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_singing@ru-v1-20261203`：俄语目标说话人 ASR 评测集（ts_asr_singing）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 24.0 ru dev+test（众包朗读，各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-singing-ru.yaml
- `ts_asr_singing@ru-v1-audit-20261211`：ts_asr_singing ru-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 ru-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-singing-ru.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_singing@th-v1-20261203`：泰语目标说话人 ASR 评测集（ts_asr_singing）：与阿拉伯语版 ar-v1-20261127、葡语版 pt-v1-20261117、西语版、英文版 en-v1-20261031 同一配方与随机种子，说话人换成 Common Voice 17.0 th dev+test（众包朗读，各自设备）；不含业务真实注册录音条件。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe-singing-th.yaml
- `ts_asr_singing@th-v1-audit-20261211`：ts_asr_singing th-v1-20261203 的质检修正版（20261211）：只含下列拆分，未受影响的记录与 th-v1-20261203（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-singing-th.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练
- `ts_asr_singing@v1-20261017`、`ts_asr_singing@v2-20261022`：目标说话人 ASR 评测集：由 AISHELL-3、KeSpeech、MagicData、AISHELL-2、AISHELL-1 的官方 test 划分合成，覆盖注册音频劣化、目标说话人进场离场与缺席、纯噪声、环境与设备。只用于评测，不进训练。场景见 scripts/ts_benchmark/recipe.yaml
- `ts_asr_singing@v2-audit-20261210`：ts_asr_singing v2-20261022 的质检修正版（20261210）：只含下列拆分，未受影响的记录与 v2-20261022（注册修正的拆分与 *-enroll-fix-20261209）逐条相同。受影响的记录用同一随机种子重抽场景，避开质检查出的源数据问题：一个说话人标签下其实是两个人、句子里没有人声、注册和目标句不是同一个声音、缺席样本里的干扰人疑似就是注册人（换了标签）；成对的拆分一起重抽，仍然共用场景。enroll-quiet 的 −25 dB 改在加底噪之后，与干净注册同样的信噪比（原来先降音量再加底噪，约四分之一的注册被底噪盖住）。新记录带 target_segments / target_silence。由 scripts/ts_benchmark/recipe-singing.yaml（version 换成本版本）加 --exclude 和 --only 生成。只用于评测，不进训练

### ts_hw_test

目标说话人加热词评测（LibriSpeech 风格）

语言：en、zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_hw_test_libristyle@eval-20260804](../../catalog/open_audio_eval.yaml#L1218) | 7.7 | 已登记 | 快照 20260914 |

- 当前仅登记评测入口

### ts_interference_pool

在线混合用的干扰人语音素材池

语言：ar、en、es、id、ja、ko、pt、ru、th、zh · 任务：ts_asr_interference

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_interference_pool@ar-v1-20261129](../../catalog/ts_interference_pool.yaml#L514) | 46.9 | 已登记 | 没有 |
| [ts_interference_pool@es-v1-20261110](../../catalog/ts_interference_pool.yaml#L220) | 176.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_interference_pool/` |
| [ts_interference_pool@es-v1.1-20261215](../../catalog/ts_interference_pool.yaml#L271) | 176.6 | 已登记 | 没有 |
| [ts_interference_pool@es-v2-20261110](../../catalog/ts_interference_pool.yaml#L335) | 225.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_interference_pool/` |
| [ts_interference_pool@es-v2.1-20261215](../../catalog/ts_interference_pool.yaml#L400) | 225.2 | 已登记 | 没有 |
| [ts_interference_pool@id-v1-20261203](../../catalog/ts_interference_pool.yaml#L635) | 29.7 | 已登记 | 没有 |
| [ts_interference_pool@isolation-20261216](../../catalog/ts_interference_af151.yaml#L1) | 2,876.2 | 已登记 | 没有 |
| [ts_interference_pool@ja-v1-20261203](../../catalog/ts_interference_pool.yaml#L737) | 50.9 | 已登记 | 没有 |
| [ts_interference_pool@ja-v1.1-20261214](../../catalog/ts_interference_pool.yaml#L796) | 50.9 | 已登记 | 没有 |
| [ts_interference_pool@ko-v1-20261203](../../catalog/ts_interference_pool.yaml#L860) | 51.1 | 已登记 | 没有 |
| [ts_interference_pool@pt-v1-20261117](../../catalog/ts_interference_pool.yaml#L465) | 60.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_interference_pool/` |
| [ts_interference_pool@pt-v2-20261129](../../catalog/ts_interference_pool.yaml#L581) | 53.1 | 已登记 | 没有 |
| [ts_interference_pool@ru-v1-20261203](../../catalog/ts_interference_pool.yaml#L685) | 41.1 | 已登记 | 没有 |
| [ts_interference_pool@th-v1-20261203](../../catalog/ts_interference_pool.yaml#L911) | 25.1 | 已登记 | 没有 |
| [ts_interference_pool@v1-20261015](../../catalog/ts_interference_pool.yaml#L1) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_interference_pool/` |
| [ts_interference_pool@v2-20261016](../../catalog/ts_interference_pool.yaml#L38) | 656.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_interference_pool/` |
| [ts_interference_pool@v3-20261018](../../catalog/ts_interference_pool.yaml#L130) | 656.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_interference_pool/` |

- `ts_interference_pool@ar-v1-20261129`：阿拉伯语干扰人素材池（对应葡语 pt-v1-20261117，同一构建脚本与质量门槛）：MGB-2 train 段落 8,000 条 / 16.7 h（2,175 组），MASC train 8,000 条 / 7.8 h（4,378 组），YODAS ar（v1.1） 8,000 条 / 8.2 h（2,420 组），Emilia2 另一侧标签 8,000 条 / 6.3 h（6,313 组），Common Voice ar train 非目标说话人 6,500 条 / 7.9 h（171 组）。CV 声音约占 17%，所以 CV 的声音并不总是目标（西语 v70 的错误）。阿语 TS 目标（ts_scene_pool ar-*-20261129、ar-1spk-v1-20261129）是 ar-voice-identities-20261128 对半分的目标侧：这里的 Emilia2 与 CV 只取另一侧（不含目标侧标签和与评测说话人相像而剔除的标签），并逐条声纹核对（ERes2NetV2）：与任一目标声音余弦 ≥0.7、与 CV 24.0 ar dev/test 说话人余弦 ≥0.8 的片段丢掉（没有说话人标签的 MGB-2 / MASC / YODAS 同样核对），每条记 target_cosine_max / eval_cosine_max。CV 24.0 / 17.0 ar dev/test 说话人不在 train；与阿语测试句相同的片段已剔除。评测隔离（ts_eval_isolation.py，规则同阿语训练版本）命中 0 条。共 38,500 条 / 46.9 h。生成脚本 scripts/ts_robust/build_interference_pool.py --languages ar --version ar-v1-20261129 --voice-check
- `ts_interference_pool@es-v1-20261110`：西班牙语干扰人素材池（只有 es 划分，与 zh/en 的 v3-20261018 并列使用）：YODAS es（YouTube 句子，每视频最多 10 条，100,000 条 / 134.8 h / 23,605 个视频）与 MLS es train（有声书，按说话人每人最多 400 条，12,000 条 / 41.8 h / 81 人），1–15 秒，质量门槛同 v2（有声比例 ≥ 0.5、响度 ≥ −50 dBFS）。Common Voice es 不进池：西语 TS 目标（ts_scene_pool es-*）都来自它，同 LibriSpeech / AISHELL-2 不进 zh/en 池的原因。生成脚本 scripts/ts_robust/build_interference_pool.py --languages es --version es-v1-20261110
- `ts_interference_pool@es-v1.1-20261215`：ts_interference_pool@es-v1-20261110 的修正版：去掉 14 条 wav 被截短的 YODAS es 片段，其余 111,986 条与 es-v1-20261110 相同（记录里的版本号改成本版本，并加 labels.reference_kind: none）。es-v1-20261110 有 14 条 YODAS es 片段（短 0.028–0.484 秒）wav 文件比清单声明的短：这些片段都延伸到所在 YouTube 视频的结尾，字幕时间超过了音频结尾，wav 只有实际存在的部分，清单却按字幕区间声明时长。Lhotse 读取时报 AudioLoadingError（声明的样本数与读到的不符）；日语同一问题曾让 S1 训练中途崩溃（见 ts_interference_pool@ja-v1.1-20261214）。去掉的 cut id：yodas_es:06NkpJf9yNM-00015-00010755-00011144, yodas_es:1pCIhF1GNx0-00030-00014126-00015256, yodas_es:2xBWhF4frcE-00117-00050330-00050920, yodas_es:4E9m6qzWCwQ-00013-00026327-00026952, yodas_es:6mghnjGrH4k-00042-00030427-00031110, yodas_es:91eo-15Mtbo-00059-00079977-00080333, yodas_es:BMY9Tab9syc-00012-00006695-00007033, yodas_es:CsDNMuHPLK8-00071-00054237-00054888, yodas_es:HteR8qUU0gM-00171-00065992-00066188, yodas_es:I1I4C-MXndk-00066-00028095-00028626, yodas_es:J3gPf4U0Asc-00015-00008448-00008836, yodas_es:dPpA3pQEuVY-00030-00014630-00015136, yodas_es:qtoMwGLcmJc-00038-00020700-00021000, yodas_es:v02NnJn_2v4-00033-00020838-00021219。原版本说明：西班牙语干扰人素材池（只有 es 划分，与 zh/en 的 v3-20261018 并列使用）：YODAS es（YouTube 句子，每视频最多 10 条，100,000 条 / 134.8 h / 23,605 个视频）与 MLS es train（有声书，按说话人每人最多 400 条，12,000 条 / 41.8 h / 81 人），1–15 秒，质量门槛同 v2（有声比例 ≥ 0.5、响度 ≥ −50 dBFS）。Common Voice es 不进池：西语 TS 目标（ts_scene_pool es-*）都来自它，同 LibriSpeech / AISHELL-2 不进 zh/en 池的原因。生成脚本 scripts/ts_robust/build_interference_pool.py --languages es --version es-v1-20261110
- `ts_interference_pool@es-v2-20261110`：西班牙语干扰人素材池 v2 = es-v1-20261110 的全部 112,000 条（YODAS es + MLS es，不变）+ Common Voice es train 里没有口音标注的说话人（30,000 条 / 48.5 h / 2,702 人，每人最多 20 句，质量门槛同 v2）。西语 TS 目标是有口音标注的 CV es 说话人（西语场景池与 ts_scene_pool@es-1spk-v2-20261110），两者不共用说话人。es-v1 里没有 CV 的声音、CV 声音在训练里永远是目标，用它训练的 v70 西语 TS 误报 102 -> 587（ts-asr-benchmark-es 的他人是 CV es dev 说话人）。生成脚本 scripts/ts_robust/build_interference_pool.py --languages es --version es-v2-20261110
- `ts_interference_pool@es-v2.1-20261215`：ts_interference_pool@es-v2-20261110 的修正版：去掉 14 条 wav 被截短的 YODAS es 片段，其余 141,986 条与 es-v2-20261110 相同（记录里的版本号改成本版本，并加 labels.reference_kind: none）。es-v2-20261110 有 14 条 YODAS es 片段（短 0.028–0.484 秒）wav 文件比清单声明的短：这些片段都延伸到所在 YouTube 视频的结尾，字幕时间超过了音频结尾，wav 只有实际存在的部分，清单却按字幕区间声明时长。Lhotse 读取时报 AudioLoadingError（声明的样本数与读到的不符）；日语同一问题曾让 S1 训练中途崩溃（见 ts_interference_pool@ja-v1.1-20261214）。去掉的 cut id：yodas_es:06NkpJf9yNM-00015-00010755-00011144, yodas_es:1pCIhF1GNx0-00030-00014126-00015256, yodas_es:2xBWhF4frcE-00117-00050330-00050920, yodas_es:4E9m6qzWCwQ-00013-00026327-00026952, yodas_es:6mghnjGrH4k-00042-00030427-00031110, yodas_es:91eo-15Mtbo-00059-00079977-00080333, yodas_es:BMY9Tab9syc-00012-00006695-00007033, yodas_es:CsDNMuHPLK8-00071-00054237-00054888, yodas_es:HteR8qUU0gM-00171-00065992-00066188, yodas_es:I1I4C-MXndk-00066-00028095-00028626, yodas_es:J3gPf4U0Asc-00015-00008448-00008836, yodas_es:dPpA3pQEuVY-00030-00014630-00015136, yodas_es:qtoMwGLcmJc-00038-00020700-00021000, yodas_es:v02NnJn_2v4-00033-00020838-00021219。原版本说明：西班牙语干扰人素材池 v2 = es-v1-20261110 的全部 112,000 条（YODAS es + MLS es，不变）+ Common Voice es train 里没有口音标注的说话人（30,000 条 / 48.5 h / 2,702 人，每人最多 20 句，质量门槛同 v2）。西语 TS 目标是有口音标注的 CV es 说话人（西语场景池与 ts_scene_pool@es-1spk-v2-20261110），两者不共用说话人。es-v1 里没有 CV 的声音、CV 声音在训练里永远是目标，用它训练的 v70 西语 TS 误报 102 -> 587（ts-asr-benchmark-es 的他人是 CV es dev 说话人）。生成脚本 scripts/ts_robust/build_interference_pool.py --languages es --version es-v2-20261110
- `ts_interference_pool@id-v1-20261203`：印尼语干扰人素材池（对应阿语 ar-v1-20261129，同一构建脚本与质量门槛）：GigaSpeech 2 id 另一侧视频 24,000 条 / 22.1 h（6,991 组），Common Voice id train 非目标说话人 2,000 条 / 3.1 h（4 组），FLEURS id 1,500 条 / 4.5 h（1,500 组）。CV 声音约占 7%。印尼语 TS 目标（ts_scene_pool id-*-20261203、id-1spk-v1-20261203）是 ts_scene_pool/source/id-voice-identities-20261203 对半分的目标侧：这里的 GigaSpeech 2 id 与 CV 只取另一侧（不含目标侧标签和与评测说话人相像而剔除的标签），并逐条声纹核对（ERes2NetV2）：与任一目标声音余弦 ≥0.7、与印尼语评测说话人余弦 ≥0.8 的片段丢掉（没有说话人标签的来源同样核对），每条记 target_cosine_max / eval_cosine_max。训练版本已剔除印尼语评测集说话人与评测句。评测隔离（ts_eval_isolation.py）命中 0 条。共 27,500 条 / 29.7 h。生成脚本 scripts/ts_robust/build_interference_pool.py --languages id --version id-v1-20261203 --voice-check
- `ts_interference_pool@isolation-20261216`：任务 43 干扰声专用。沿用西语修正版，按实际读取的首槽剔除命中的记录、同源语音及复用注册音或目标音的记录。六组共剔除 811 条，保留 1,299,391 条。无文字或监督目标。只供在线混音，不作训练主样本
- `ts_interference_pool@ja-v1-20261203`：日语干扰人素材池（对应阿语 ar-v1-20261129，同一构建脚本与质量门槛）：Emilia2 另一侧标签 8,000 条 / 6.4 h（6,466 组），Common Voice ja train 非目标说话人 4,500 条 / 6.0 h（806 组），Emilia 8,000 条 / 13.9 h（3,688 组），Emilia-YODAS 8,000 条 / 15.4 h（2,942 组），YODAS ja（按视频分组） 8,000 条 / 9.2 h（1,788 组）。CV 声音约占 12%。日语 TS 目标（ts_scene_pool ja-*-20261203、ja-1spk-v1-20261203）是 ts_scene_pool/source/ja-voice-identities-20261203 对半分的目标侧：这里的 Emilia2 与 CV 只取另一侧（不含目标侧标签和与评测说话人相像而剔除的标签），并逐条声纹核对（ERes2NetV2）：与任一目标声音余弦 ≥0.7、与日语评测说话人余弦 ≥0.8 的片段丢掉（没有说话人标签的来源同样核对），每条记 target_cosine_max / eval_cosine_max。训练版本已剔除日语评测集说话人与评测句。评测隔离（ts_eval_isolation.py）命中 0 条。共 36,500 条 / 50.9 h。生成脚本 scripts/ts_robust/build_interference_pool.py --languages ja --version ja-v1-20261203 --voice-check
- `ts_interference_pool@ja-v1.1-20261214`：ts_interference_pool@ja-v1-20261203 的修正版：去掉 3 条 wav 被截短的 YODAS ja 片段，其余 36,497 条与 ja-v1-20261203 相同（记录里的版本号改成本版本）。ja-v1-20261203 有 3 条 YODAS ja 片段（OLGLW07qJbE-00009-00000908-00001008, OYpkBUUXT14-00012-00003162-00003367, qnVFlSu-DwM-00061-00039084-00039613）wav 文件比清单声明的短：这些片段都是 YouTube 视频的最后一段，字幕时间超过了音频结尾，wav 只有实际存在的部分，清单却按字幕区间声明时长，转写也是整句。Lhotse 读取时报 AudioLoadingError（声明的样本数与读到的不符），训练中途崩溃（S1 对齐短跑第 ~150 步），标注也不对。原版本说明：日语干扰人素材池（对应阿语 ar-v1-20261129，同一构建脚本与质量门槛）：Emilia2 另一侧标签 8,000 条 / 6.4 h（6,466 组），Common Voice ja train 非目标说话人 4,500 条 / 6.0 h（806 组），Emilia 8,000 条 / 13.9 h（3,688 组），Emilia-YODAS 8,000 条 / 15.4 h（2,942 组），YODAS ja（按视频分组） 8,000 条 / 9.2 h（1,788 组）。CV 声音约占 12%。日语 TS 目标（ts_scene_pool ja-*-20261203、ja-1spk-v1-20261203）是 ts_scene_pool/source/ja-voice-identities-20261203 对半分的目标侧：这里的 Emilia2 与 CV 只取另一侧（不含目标侧标签和与评测说话人相像而剔除的标签），并逐条声纹核对（ERes2NetV2）：与任一目标声音余弦 ≥0.7、与日语评测说话人余弦 ≥0.8 的片段丢掉（没有说话人标签的来源同样核对），每条记 target_cosine_max / eval_cosine_max。训练版本已剔除日语评测集说话人与评测句。评测隔离（ts_eval_isolation.py）命中 0 条。共 36,500 条 / 50.9 h。生成脚本 scripts/ts_robust/build_interference_pool.py --languages ja --version ja-v1-20261203 --voice-check
- `ts_interference_pool@ko-v1-20261203`：韩语干扰人素材池（对应阿语 ar-v1-20261129，同一构建脚本与质量门槛）：Emilia2 另一侧标签 14,000 条 / 12.1 h（7,139 组），Common Voice ko train 非目标说话人 300 条 / 0.5 h（4 组），Emilia-YODAS 14,000 条 / 28.8 h（8,431 组），Emilia 5,000 条 / 9.7 h（2,913 组）。CV 声音约占 1%。韩语 TS 目标（ts_scene_pool ko-*-20261203、ko-1spk-v1-20261203）是 ts_scene_pool/source/ko-voice-identities-20261203 对半分的目标侧：这里的 Emilia2 与 CV 只取另一侧（不含目标侧标签和与评测说话人相像而剔除的标签），并逐条声纹核对（ERes2NetV2）：与任一目标声音余弦 ≥0.7、与韩语评测说话人余弦 ≥0.8 的片段丢掉（没有说话人标签的来源同样核对），每条记 target_cosine_max / eval_cosine_max。训练版本已剔除韩语评测集说话人与评测句。评测隔离（ts_eval_isolation.py）命中 0 条。共 33,300 条 / 51.1 h。生成脚本 scripts/ts_robust/build_interference_pool.py --languages ko --version ko-v1-20261203 --voice-check
- `ts_interference_pool@pt-v1-20261117`：葡萄牙语干扰人素材池（对应西语 es-v2-20261110，同一构建脚本与质量门槛）：YODAS-Granary pt000 清洗通过的句子 30,000 条 / 44.0 h（每个源视频最多 10 条，8,365 个视频），MLS pt train 2,000 条 / 7.0 h（31 人），Common Voice pt train 中不是葡语 TS 目标的说话人 7,000 条 / 9.2 h（491 人，每人最多 60 句）。葡语 TS 目标（ts_scene_pool pt-*-20261117、pt-1spk-v1-20261117）是 build_ts_scene_pool.pt_target_speakers 选出的 188 人，与这里的 CV 说话人不重叠；CV 声音约占 18%（西语 es-v2 为 21%），所以 CV 的声音并不总是目标（西语 v70 误报 102 -> 587 的原因）。CV pt 片段静音较长，质量门槛丢掉 24%（sparse，西语 8%），因此按 1.4 倍超抽。CV 27.0 pt dev/test、MLS pt dev/test 的说话人不在 train；与葡语测试集句子相同的片段已剔除（YODAS 有 2,732 句是 Beleza、Sim 这类短语）。共 39,000 条 / 60.2 h。生成脚本 scripts/ts_robust/build_interference_pool.py --languages pt --version pt-v1-20261117
- `ts_interference_pool@pt-v2-20261129`：葡萄牙语干扰人素材池第二版（按阿语 ar-v1-20261129 的做法，同一构建脚本与质量门槛）：YODAS-Granary pt000 清洗通过的句子 22,000 条 / 31.5 h（7,328 组），MLS pt train 2,000 条 / 7.0 h（33 组），Emilia2 pt 另一侧标签 8,000 条 / 6.8 h（1,528 组），Common Voice pt train 非目标说话人 6,000 条 / 7.8 h（416 组）。CV 声音约占 16%（pt-v1 为 18%），所以 CV 的声音并不总是目标（西语 v70 的错误）。葡语 v2 TS 目标（ts_scene_pool pt-*-v2-20261129、pt-1spk-v2-20261129）是 pt-voice-identities-20261129 对半分的目标侧：这里的 Emilia2 只取另一侧标签，CV 取目标侧以外的全部说话人（含句子太少、不进分组的说话人；不含与评测说话人相像而剔除的 74 个），并逐条声纹核对（ERes2NetV2）：与任一目标声音余弦 ≥0.7、与 CV 27.0 pt / MLS pt dev/test 说话人余弦 ≥0.8 的片段丢掉（YODAS（没有说话人标签）与 MLS 也逐条核对），每条记 target_cosine_max / eval_cosine_max。CV 27.0 pt dev/test、MLS pt dev/test 的说话人不在 train；与葡语测试句相同的片段已剔除。评测隔离（ts_eval_isolation.py，规则同 pt-train-v2：open-audio-llm PR #175，6 词及以上的评测参考句，目标或其中一句相同）命中 0 条。共 38,000 条 / 53.1 h。pt-v1-20261117 不变。生成脚本 scripts/ts_robust/build_interference_pool.py --languages pt --version pt-v2-20261129 --voice-check
- `ts_interference_pool@ru-v1-20261203`：俄语干扰人素材池（对应阿语 ar-v1-20261129，同一构建脚本与质量门槛）：Emilia2 另一侧标签 19,000 条 / 15.5 h（8,653 组），Common Voice ru train 非目标说话人 6,500 条 / 9.7 h（145 组），RuLibriSpeech（按书的章节分组） 9,000 条 / 11.8 h（348 组），FLEURS ru 1,500 条 / 4.1 h（1,500 组）。CV 声音约占 18%。俄语 TS 目标（ts_scene_pool ru-*-20261203、ru-1spk-v1-20261203）是 ts_scene_pool/source/ru-voice-identities-20261203 对半分的目标侧：这里的 Emilia2 与 CV 只取另一侧（不含目标侧标签和与评测说话人相像而剔除的标签），并逐条声纹核对（ERes2NetV2）：与任一目标声音余弦 ≥0.7、与俄语评测说话人余弦 ≥0.8 的片段丢掉（没有说话人标签的来源同样核对），每条记 target_cosine_max / eval_cosine_max。训练版本已剔除俄语评测集说话人与评测句。评测隔离（ts_eval_isolation.py）命中 0 条。共 36,000 条 / 41.1 h。生成脚本 scripts/ts_robust/build_interference_pool.py --languages ru --version ru-v1-20261203 --voice-check
- `ts_interference_pool@th-v1-20261203`：泰语干扰人素材池（对应阿语 ar-v1-20261129，同一构建脚本与质量门槛）：Emilia2 另一侧标签 8,000 条 / 6.1 h（3,165 组），Common Voice th train 非目标说话人 6,500 条 / 7.6 h（124 组），GigaSpeech 2 th（按视频分组） 12,000 条 / 11.4 h（11,055 组）。CV 声音约占 25%。泰语 TS 目标（ts_scene_pool th-*-20261203、th-1spk-v1-20261203）是 ts_scene_pool/source/th-voice-identities-20261203 对半分的目标侧：这里的 Emilia2 与 CV 只取另一侧（不含目标侧标签和与评测说话人相像而剔除的标签），并逐条声纹核对（ERes2NetV2）：与任一目标声音余弦 ≥0.7、与泰语评测说话人余弦 ≥0.8 的片段丢掉（没有说话人标签的来源同样核对），每条记 target_cosine_max / eval_cosine_max。训练版本已剔除泰语评测集说话人与评测句。评测隔离（ts_eval_isolation.py）命中 0 条。共 26,500 条 / 25.1 h。生成脚本 scripts/ts_robust/build_interference_pool.py --languages th --version th-v1-20261203 --voice-check
- `ts_interference_pool@v2-20261016`：在线混合 TS 数据的干扰人素材池 v2：单人语音片段 1–15 s，每说话人或每来源视频限量；片段按偏移取自源文件，不复制音频。已排除 AISHELL-2 与 LibriSpeech（AISHELLMix、LibriMix 的目标说话人来源）。质量列 loudness_dbfs、clip_ratio、voiced_ratio 写在 metadata（Emilia2 未测量）
- `ts_interference_pool@v3-20261018`：干扰人素材池 v3：与 v2-20261016 相同的记录与记录 ID，其中 Emilia2 short 片段（zh 149,999、en 100,000）改为读 emilia2@tts-unified-v0.1 Lance 表内同一条 m4a-128k standalone short（按上游 short ID 与文件名对应，同一 FFmpeg 完整解码存为 FLAC，抽查 40 条与 m4a 解码 SNR ≥ 66.7 dB），训练不再为干扰人启动 ffmpeg；其余来源沿用 v2 的音频索引。Lance 中缺失的 1 条 zh 片段已去掉。生成脚本 scripts/ts_robust/build_interference_pool_v3.py；读取 Lance 片段需要 open-audio-llm 的干扰人池支持指向 Lance 发布的记录（feat/lance-interference-clips）
- 含派生版本（与源数据可能重叠）

### ts_nonspeech_pool

非人声与背景人声的空输出训练片段

语言：ar、en、es、id、ja、ko、pt、ru、th、zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_nonspeech_pool@ar-babble-20261129](../../catalog/ts_nonspeech_pool.yaml#L289) | 19.4 | 已登记 | 没有 |
| [ts_nonspeech_pool@babble-20261024](../../catalog/ts_nonspeech_pool.yaml#L57) | 38.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_nonspeech_pool/` |
| [ts_nonspeech_pool@babble-20261024-final-v1-20261120](../../catalog/text_final_v1.yaml#L3877) | 38.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_nonspeech_pool/` |
| [ts_nonspeech_pool@env-20261101](../../catalog/ts_nonspeech_pool.yaml#L116) | 22.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_nonspeech_pool/` |
| [ts_nonspeech_pool@es-babble-20261110](../../catalog/ts_nonspeech_pool.yaml#L178) | 18.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_nonspeech_pool/` |
| [ts_nonspeech_pool@events-fsd50k-20261205](../../catalog/ts_nonspeech_pool.yaml#L407) | 3.7 | 已登记 | 没有 |
| [ts_nonspeech_pool@id-babble-20261203](../../catalog/ts_nonspeech_pool.yaml#L479) | 19.2 | 已登记 | 没有 |
| [ts_nonspeech_pool@ja-babble-20261203](../../catalog/ts_nonspeech_pool.yaml#L573) | 19.3 | 已登记 | 没有 |
| [ts_nonspeech_pool@ko-babble-20261203](../../catalog/ts_nonspeech_pool.yaml#L620) | 19.4 | 已登记 | 没有 |
| [ts_nonspeech_pool@pt-babble-20261117](../../catalog/ts_nonspeech_pool.yaml#L245) | 19.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_nonspeech_pool/` |
| [ts_nonspeech_pool@pt-babble-v2-20261129](../../catalog/ts_nonspeech_pool.yaml#L360) | 19.2 | 已登记 | 没有 |
| [ts_nonspeech_pool@ru-babble-20261203](../../catalog/ts_nonspeech_pool.yaml#L526) | 19.2 | 已登记 | 没有 |
| [ts_nonspeech_pool@s2-split-20261215](../../catalog/ts_nonspeech_pool.yaml#L714) | 69.2 | 已登记 | 没有 |
| [ts_nonspeech_pool@s2-split-20261216](../../catalog/ts_nonspeech_pool.yaml#L988) | 82.5 | 已登记 | 没有 |
| [ts_nonspeech_pool@th-babble-20261203](../../catalog/ts_nonspeech_pool.yaml#L667) | 19.5 | 已登记 | 没有 |
| [ts_nonspeech_pool@v1-20261016](../../catalog/ts_nonspeech_pool.yaml#L1) | 65.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_nonspeech_pool/` |
| [ts_nonspeech_pool@v1-20261016-final-v1-20261120](../../catalog/text_final_v1.yaml#L3792) | 65.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_nonspeech_pool/` |

- `ts_nonspeech_pool@ar-babble-20261129`：阿拉伯语普通 ASR 的背景人声空输出训练数据（对应葡语 pt-babble-20261117、西语 es-babble-20261110）：取 babble_noise_train@ar-v1-20261129 的房间背景人声（16–24 人同时说话，听不出某一个人说的内容）片段，时长 0.3–26 s（对数均匀），共 12,000 条 / 19.4 h，目标为空，语言 ar。电平在训练时按数据源配置随机。脚本 scripts/ts_robust/build_nonspeech_pool.py --source babble-ar
- `ts_nonspeech_pool@babble-20261024`：普通 ASR 的背景人声空输出训练数据：babble_noise_train@v2-20261024 的房间背景人声（16–24 人同时说话、各站在模拟房间的不同位置，听不出某一个人说的内容）的片段（0.3–26 s，对数均匀），中英文各 12,000 条，目标为空；片段语言即背景人声的语言。电平在训练时按数据源配置随机。来源：在 asr_babble_bench@v2-20261023 上，普通 ASR 训练里没有只有背景人声、目标为空的样本（v1-20261016 只有 MUSAN 噪声与音乐），模型在只有背景人声时会编出文字。脚本 scripts/ts_robust/build_nonspeech_pool.py --source babble
- `ts_nonspeech_pool@babble-20261024-final-v1-20261120`：ts_nonspeech_pool@babble-20261024（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_nonspeech_pool@babble-20261024；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_nonspeech_pool@env-20261101`：GRPO 非人声挖掘候选：配方空输出池之外的环境声与音乐片段（0.3–26 s，对数均匀，受源文件长度限制），目标为空，电平在训练时按数据源配置随机。来源 FSD50K dev 的 train 部分（去人声标签）9,000、DNS5 AudioSet 5,000、DNS5 Freesound 2,500、RealMAN train 纯噪声（CH0）3,000、真实会议室底噪 1,000；不用评测集用的 FSD50K eval、DEMAND、audioset_road_traffic。所有片段过 Silero VAD 和 SenseVoiceSmall，检出语音或写出 2 个及以上字词的隔离。只是候选：挖掘阶段用 10.28 采样后只留会编字的片段。脚本 scripts/grpo_candidates/nonspeech.py
- `ts_nonspeech_pool@es-babble-20261110`：西班牙语普通 ASR 的背景人声空输出训练数据（对应 babble-20261024 的 zh / en）：babble_noise_train@es-v1-20261110 的房间背景人声（16–24 人、听不出某一个人说的内容）片段 0.3–26 s（对数均匀），12,000 条，目标为空，语言 es。电平在训练时按数据源配置随机。脚本 scripts/ts_robust/build_nonspeech_pool.py --source babble-es
- `ts_nonspeech_pool@events-fsd50k-20261205`：人声事件的空输出训练片段（交付线第八轮，按 12-04 "没人说话"规范：笑声、掌声、咳嗽、人群喊叫等为空，听得清的字词要写出来）。来源 FSD50K dev 中 ground truth 划分为 train 的片段，至少带一个事件标签（笑、咯咯笑、轻笑、鼓掌、拍手、欢呼、人群、嘈杂人声、人群活动、咳嗽、喷嚏、呼吸、叹气、倒吸气、打嗝、哭泣、尖叫、喊、嚷、打响指、呼吸音），不带说话、唱歌、耳语标签；许可只取 CC0（1,150 条）和 CC-BY-3.0（1,440 条，署名见各记录 metadata.license 与 FSD50K 元数据），不用 CC-BY-NC 和 Sampling+；整段，超过 26 s 的取前 26 s。全部 2,758 段经 Qwen3-ASR-1.7B 和 FireRedASR2-AED 转写，168 段有字词的不收（quarantine.jsonl.gz，带 rule 字段）：A 133 段，两个引擎去空格后一致、较长一方 2 个词以上；B 16 段，Qwen 判为中英以外语种且写出 2 个词以上（FireRed 只能核对中英文）；C 19 段，登记方抽查名单中其余条目。两个引擎都只写出笑声字（哈 / 呵 / 嘿 / ha）的保留为空目标。留下 2,590 条 / 3.71 h，目标为空，语言字段 en。不用评测集用的 FSD50K eval 划分（asr_babble_bench、ts-asr-benchmark 各语种噪声集、police_scene_bench 都只用 eval）；目标为空，同句检查不适用。时长按毫秒取整，1,186 条比文件末尾多出不到 0.5 ms。与 env-20261101 的 FSD50K 部分标签互斥（那边去掉了这些人声事件标签）
- `ts_nonspeech_pool@id-babble-20261203`：印尼语普通 ASR 的背景人声空输出训练数据（对应阿语 ar-babble-20261129）：取 babble_noise_train@id-v1-20261203 的房间背景人声（16–24 人同时说话，听不出某一个人说的内容）片段，时长 0.3–26 s（对数均匀），共 12,000 条 / 19.19 h，目标为空，语言 id。电平在训练时按数据源配置随机。脚本 scripts/ts_robust/build_nonspeech_pool.py --source babble-id
- `ts_nonspeech_pool@ja-babble-20261203`：日语普通 ASR 的背景人声空输出训练数据（对应阿语 ar-babble-20261129）：取 babble_noise_train@ja-v1-20261203 的房间背景人声（16–24 人同时说话，听不出某一个人说的内容）片段，时长 0.3–26 s（对数均匀），共 12,000 条 / 19.29 h，目标为空，语言 ja。电平在训练时按数据源配置随机。脚本 scripts/ts_robust/build_nonspeech_pool.py --source babble-ja
- `ts_nonspeech_pool@ko-babble-20261203`：韩语普通 ASR 的背景人声空输出训练数据（对应阿语 ar-babble-20261129）：取 babble_noise_train@ko-v1-20261203 的房间背景人声（16–24 人同时说话，听不出某一个人说的内容）片段，时长 0.3–26 s（对数均匀），共 12,000 条 / 19.42 h，目标为空，语言 ko。电平在训练时按数据源配置随机。脚本 scripts/ts_robust/build_nonspeech_pool.py --source babble-ko
- `ts_nonspeech_pool@pt-babble-20261117`：葡萄牙语普通 ASR 的背景人声空输出训练数据（对应西语 es-babble-20261110、中英 babble-20261024）：取 babble_noise_train@pt-v1-20261117 的房间背景人声（16–24 人同时说话，听不出某一个人说的内容）片段，时长 0.3–26 s（对数均匀），共 12,000 条 / 19.2 h，目标为空，语言 pt。电平在训练时按数据源配置随机。脚本 scripts/ts_robust/build_nonspeech_pool.py --source babble-pt
- `ts_nonspeech_pool@pt-babble-v2-20261129`：葡萄牙语普通 ASR 的背景人声空输出训练数据第二版（同 pt-babble-20261117、阿语 ar-babble-20261129）：取 babble_noise_train@pt-v2-20261129 的房间背景人声（16–24 人同时说话，听不出某一个人说的内容；说话人含 Emilia2 pt，去掉声音像评测说话人的 CV pt ID）片段，时长 0.3–26 s（对数均匀），共 12,000 条 / 19.24 h，目标为空，语言 pt。电平在训练时按数据源配置随机。pt-babble-20261117 不变。脚本 scripts/ts_robust/build_nonspeech_pool.py --source babble-pt-v2
- `ts_nonspeech_pool@ru-babble-20261203`：俄语普通 ASR 的背景人声空输出训练数据（对应阿语 ar-babble-20261129）：取 babble_noise_train@ru-v1-20261203 的房间背景人声（16–24 人同时说话，听不出某一个人说的内容）片段，时长 0.3–26 s（对数均匀），共 12,000 条 / 19.21 h，目标为空，语言 ru。电平在训练时按数据源配置随机。脚本 scripts/ts_robust/build_nonspeech_pool.py --source babble-ru
- `ts_nonspeech_pool@s2-split-20261215`：AmphionLive 下一代 S2 的“转写 → 空”训练数据和 G2 按声源分层的留出集（Flow AF-795、AF-894，需求单第 2 项）。记录照抄已登记版本，目标为空，先去掉交付线清理名单里的全部记录：MUSAN 音乐去掉两个引擎都写出唱词的 2,191 段所在的 232 个文件（任务 32）和 Qwen3-ASR + whisper 判为整文件有成句人声的 182 个文件（第六轮），只留没被任何名单标过的文件，即纯器乐；MUSAN 噪声去掉两个引擎听出字的 13 段及其 2 个文件（任务 35）；英文背景人声去掉引擎听出词的 466 段（exclude-records-babble-heard-r7.txt）；中文背景人声暂不收：3,000 段渲染全部混有 KeSpeech 的说话声，KeSpeech 许可禁止演绎，待确认；人声事件照用（已过双引擎检查）。每个声源按来源组（MUSAN 文件、背景人声渲染、Freesound 上传者）留出：按种子哈希顺序取组，直到覆盖该声源 10% 的记录，这些组的记录全部不进训练，留出超过 500 条时每组等量截断。exclude-fsd50k-single-event-train.txt 是 fsd50k@single-event-train-20261215 里上传者属于事件留出组的 749 条，S2 事件题训练要排除。不含数字静音和底噪（训练时生成）。没有声明全局 provenance.holdout：留出只供 S2 选模，按组划分已保证与训练不重叠
- `ts_nonspeech_pool@s2-split-20261216`：AmphionLive S2 空转写训练和 G2 留出集（AF-894）。沿用上一版的清理名单、种子和按来源组留出的规则，新增中文背景人声。3,000 段渲染均含 KeSpeech。排除听出词的 2,854 个中文片段，按渲染分组，训练 8,229 条、留出 560 条。英文背景人声、MUSAN 噪声及纯器乐、FSD50K 事件划分不变。S2 事件题训练仍须用 exclude-fsd50k-single-event-train 排除留出上传者的 749 条记录
- `ts_nonspeech_pool@th-babble-20261203`：泰语普通 ASR 的背景人声空输出训练数据（对应阿语 ar-babble-20261129）：取 babble_noise_train@th-v1-20261203 的房间背景人声（16–24 人同时说话，听不出某一个人说的内容）片段，时长 0.3–26 s（对数均匀），共 12,000 条 / 19.47 h，目标为空，语言 th。电平在训练时按数据源配置随机。脚本 scripts/ts_robust/build_nonspeech_pool.py --source babble-th
- `ts_nonspeech_pool@v1-20261016`：普通 ASR 的非人声空输出训练数据：MUSAN 噪声与音乐的片段（0.3–26 s，对数均匀），目标为空。电平在训练时按数据源配置随机。不含 WHAM（咖啡馆底噪里可能有可懂的人声）
- `ts_nonspeech_pool@v1-20261016-final-v1-20261120`：ts_nonspeech_pool@v1-20261016（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_nonspeech_pool@v1-20261016；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）

### ts_real_train

真实会议切出的目标说话人训练窗口

语言：en、zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_real_train@en-v1-20261101](../../catalog/ts_real_train.yaml#L684) | 41.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_real_train/` |
| [ts_real_train@en-v1-20261101-utts](../../catalog/ts_real_train.yaml#L827) | 41.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_real_train/` |
| [ts_real_train@en-v1-20261101-utts-final-v1-20261120](../../catalog/text_final_v1.yaml#L5223) | 41.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_real_train/` |
| [ts_real_train@en-v1-20261101-utts-punc-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L5071) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_real_train/` |
| [ts_real_train@v1-20261017](../../catalog/ts_real_train.yaml#L1) | 123.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_real_train/` |
| [ts_real_train@v1-20261017-utts](../../catalog/ts_real_train.yaml#L342) | 123.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_real_train/` |
| [ts_real_train@v1-20261017-utts-enroll-qc-20261021](../../catalog/ts_real_enroll_qc.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_real_train/` |
| [ts_real_train@v1-20261017-utts-punc-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L1501) | — | 未登记 | 没有 |
| [ts_real_train@v2-20261018](../../catalog/ts_real_train.yaml#L114) | 116.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_real_train/` |
| [ts_real_train@v2-20261018-enroll-qc-20261021](../../catalog/ts_real_enroll_qc.yaml#L119) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_real_train/` |
| [ts_real_train@v2-20261018-utts](../../catalog/ts_real_train.yaml#L572) | 116.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_real_train/` |
| [ts_real_train@v2-20261018-utts-punc-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L1710) | — | 未登记 | 没有 |
| [ts_real_train@v3-20261020](../../catalog/ts_real_train.yaml#L228) | 105.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_real_train/` |
| [ts_real_train@v3-20261020-enroll-qc-20261021](../../catalog/ts_real_enroll_qc.yaml#L204) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_real_train/` |
| [ts_real_train@v3-20261020-utts](../../catalog/ts_real_train.yaml#L457) | 105.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_real_train/` |
| [ts_real_train@v3-20261020-utts-punc-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L1878) | — | 未登记 | 没有 |

- `ts_real_train@en-v1-20261101`：英文真实会议的目标说话人窗口（训练划分）：AMI train 单远场麦 Array1-01、NOTSOFAR-1 train 与 dev 每场一台单通道设备、DiPCo dev 远场设备通道 1（时间轴按近讲麦对齐）、ICSI 中与 test / dev 会议没有共同说话人的 11 场 Bed 会议（官方近讲耳麦混音，镜像音频写成 WAV 放在 source/en-v1-20261101/icsi/），按 ts_real_train v1 的方法切 8–22 秒、由完整语句组成的窗口，说话人数分 1 / 2 / 3+ 三档，用尽所有可用窗口；每个窗口一对样本，同一段音频：目标在场（注册取窗口外同一录音的另一句，3–6 秒）和目标缺席（同一录音里没在窗口说话的另一人，没有则取其他录音中同样不在窗口说话的人）。转写清洗沿用英文评测 ts_asr_real en-v2-20261031（scripts/ts_real/english.py），目标各句须都有完整转写；每条注册过英文评测的声纹核对（WeSpeaker ECAPA），不过的换一句或丢掉这一对。评测用的 AMI dev/test、NOTSOFAR-1 eval、DiPCo eval、ICSI test/dev 会议及其说话人都不在内（report.json 的 heldout）。不含 CHiME-6（train 标注没有房间信息）。记录带 metadata.window_utts 与 target_speaker。音频是原始长录音的片段，channel: 0。脚本 scripts/ts_robust/build_ts_real_train_en.py
- `ts_real_train@en-v1-20261101-utts`：ts_real_train@en-v1-20261101 的同一批记录，构建脚本自带的 metadata.window_utts / target_speaker 按与其他 -utts 版本相同的规则复核：正样本的目标语句与转写逐字一致（忽略空白和标点）才保留时间线，负样本只有注册人确实不在窗口里说话才保留；不满足的记录去掉 window_utts（保留 target_speaker），ID 列在 excluded-records-<split>.txt。供 open-audio-llm 帧级说话人活动标签（objective.ts_activity_weight）。其余字段不变，音频引用改指本版本，音频索引与原版逐行相同。生成脚本 audio-data-contract scripts/ts_robust/add_window_utts.py（keep），逐划分统计见 report.json
- `ts_real_train@en-v1-20261101-utts-final-v1-20261120`：ts_real_train@en-v1-20261101-utts（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_real_train@en-v1-20261101-utts；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_real_train@en-v1-20261101-utts-punc-20261102-final-v1-20261120`：ts_real_train@en-v1-20261101-utts-punc-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_real_train@en-v1-20261101-utts-punc-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_real_train@v1-20261017`：真实会议的目标说话人窗口（训练划分）：AliMeeting 远场、AISHELL-4、MagicData-RAMC 的 train 划分，按 ts_asr_real 的方法切 8–22 秒、由完整语句组成的窗口，说话人数分 1 / 2 / 3+ 三档；每个窗口一对样本，同一段音频：目标在场（注册取窗口外同一录音的另一句）和目标缺席（同一录音里没在窗口说话的另一人，没有则取其他录音）。音频是原始长录音的片段，记录里写 channel: 0，读第 0 声道，与评测一致（现有 turn-taking 训练集读 8 个声道的平均）。脚本 scripts/ts_robust/build_ts_real_train.py
- `ts_real_train@v1-20261017-utts`：ts_real_train@v1-20261017 的同一批记录，时间线取自 AliMeeting 远场、AISHELL-4、RAMC 的 icefall-20260908 train 人工标注。加 metadata.window_utts（窗口内每句的说话人与相对混合起点的起止，取自来源标注并截到窗口，截断的标 clipped）与同一命名空间的 metadata.target_speaker，供 open-audio-llm 帧级说话人活动标签（objective.ts_activity_weight）；其余字段不变，音频引用改指本版本，音频索引与原版逐行相同。正样本的目标语句与转写逐字一致（忽略空白和标点；窗口边缘截断的句子允许只转写一部分）才写时间线，负样本只有注册人确实不在窗口里说话才写；其余记录不写时间线（不出帧级标签）。负样本中注册人按标注其实在窗口内说话的记录 ID 列在 excluded-records-<split>.txt，训练配方用 exclude_records 排除。生成脚本 audio-data-contract scripts/ts_robust/add_window_utts.py，逐划分统计见 report.json
- `ts_real_train@v1-20261017-utts-enroll-qc-20261021`：ts_real_train@v1-20261017-utts-punc-20261102 的全部记录（aishell4, alimeeting, ramc），内容与父版本相同，新增 metadata.enrollment_check：目标缺席记录给出注册说话人在窗口内实际说话的秒数（enrolled_speaker_talk_seconds，大于 0 说明这条并不缺席，因为 AliMeeting / AISHELL-4 / RAMC 的说话人编号跨会议通用，从别的会议取的注册人可能也在本窗口里说话）；音频索引沿用父版本，不复制音频；本版本只带标注，训练配方仍引用父版本。脚本 scripts/label_registration/register_ts_real_enroll_qc.py，检查工具 scripts/label_registration/scan_enrolled_in_window.py、scripts/ts_robust/qc_ts_real_train_v3.py
- `ts_real_train@v1-20261017-utts-punc-20261102-final-v4-20261127`：ts_real_train@v1-20261017-utts-punc-20261102 的训练文本终版 v4：在 ts_real_train@v1-20261017-utts-punc-20261102-final-v1-20261120 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）3,475 条，value 3,633 处、digits 767 处、date 495 处、latin 365 处、time 320 处、percent 195 处、decimal 31 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_real_train@v2-20261018`：真实会议的目标说话人重叠窗口（训练划分）：AliMeeting 远场、AISHELL-4、MagicData-RAMC 的 train 划分，按 ts_asr_real overlap 版的方法以目标说话人为锚切 8–26 秒窗口（目标的语句完整，别人的语句截到窗口边界，记录 metadata.window_utts 给出窗口内每句的起止和说话人，截断的标 clipped），按目标语音被别人重叠的比例分 o0（≤5%）/ o20（5–20%）/ o50（20–50%）/ o100（>50%）四档（RAMC 标注没有重叠，只有 o0）；每个窗口一对样本，同一段音频：目标在场（注册取窗口外同一录音的另一句）和目标缺席（同一录音里没在窗口说话的另一人，没有则取其他录音）。去掉含 dev / test 说话人的录音（RAMC 14 段）。音频是原始长录音的片段，记录里写 channel: 0，读第 0 声道，与评测一致。脚本 scripts/ts_robust/build_ts_real_train.py --recipe v2
- `ts_real_train@v2-20261018-enroll-qc-20261021`：ts_real_train@v2-20261018-utts-punc-20261102 的全部记录（aishell4, alimeeting），内容与父版本相同，新增 metadata.enrollment_check：目标缺席记录给出注册说话人在窗口内实际说话的秒数（enrolled_speaker_talk_seconds，大于 0 说明这条并不缺席，因为 AliMeeting / AISHELL-4 / RAMC 的说话人编号跨会议通用，从别的会议取的注册人可能也在本窗口里说话）；音频索引沿用父版本，不复制音频；本版本只带标注，训练配方仍引用父版本。脚本 scripts/label_registration/register_ts_real_enroll_qc.py，检查工具 scripts/label_registration/scan_enrolled_in_window.py、scripts/ts_robust/qc_ts_real_train_v3.py
- `ts_real_train@v2-20261018-utts`：ts_real_train@v2-20261018 的同一批记录，v2 自带的 metadata.window_utts / target_speaker 按与其他 -utts 版本相同的规则复核：正样本的目标语句与转写逐字一致（忽略空白和标点；窗口边缘截断的句子允许只转写一部分）才保留时间线，负样本只有注册人确实不在窗口里说话才保留；不满足的记录去掉 window_utts（保留 target_speaker），不出帧级标签。正样本全部通过；45 条负样本（alimeeting 43、ramc 2，都是 other_recording）的注册人与窗口里的说话人是同一人（同一说话人出现在多场录音里），转写为空属于错标，ID 列在 excluded-records-<split>.txt，训练配方用 exclude_records 排除。其余字段不变，音频引用改指本版本，音频索引与原版逐行相同。生成脚本 audio-data-contract scripts/ts_robust/add_window_utts.py（keep），逐划分统计见 report.json
- `ts_real_train@v2-20261018-utts-punc-20261102-final-v4-20261127`：ts_real_train@v2-20261018-utts-punc-20261102 的训练文本终版 v4：在 ts_real_train@v2-20261018-utts-punc-20261102-final-v1-20261120 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）2,902 条，value 3,422 处、digits 414 处、time 348 处、date 253 处、percent 193 处、latin 183 处、decimal 9 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_real_train@v3-20261020`：真实录音的目标说话人训练窗口第三版，补 v1 / v2 没有的两类（只生成记录，引用原始录音片段，不复制、不混音）：emilia2_1spk——Emilia2 中文网络对话（emilia2_zh_dialogue_diarize 的 MOSS 伪标签，窗口文本已过 Qwen3-ASR 核对）里只有一个人说话的 8–22 秒整句窗口，每个窗口一对：目标在场（注册取此人窗外另一句）与目标缺席（注册取同一诊断窗口里的另一位说话人），对应评测 real-emilia2-1spk-neg；排除评测留出视频（ts_asr_real v2 的 excluded-recordings）与说话人合并错误窗口；每对用 ERes2NetV2 声纹核对，按对内分布取阈值（同人下限 0.746、异人上限 0.493）剔除 225 对。alimeeting_en_mn / alimeeting_en_mf——AliMeeting train 窗口（窗口切法同 v1，远场人工标注），注册一律取注册人的近场头戴麦，混合取窗口内某位说话人的头戴麦（en_mn，设备离说话人近）或远场第 0 声道（en_mf），在场 / 缺席成对，补评测 nearfar-*-en-mn-neg（近场注册 + 近场混合）的缺席。生成脚本 scripts/ts_robust/build_ts_real_train_v3.py、qc_ts_real_train_v3.py
- `ts_real_train@v3-20261020-enroll-qc-20261021`：ts_real_train@v3-20261020-utts-punc-20261102 的全部记录（alimeeting_en_mf, alimeeting_en_mn, emilia2_1spk），内容与父版本相同，新增 metadata.enrollment_check：目标缺席记录给出注册说话人在窗口内实际说话的秒数（enrolled_speaker_talk_seconds，大于 0 说明这条并不缺席，因为 AliMeeting / AISHELL-4 / RAMC 的说话人编号跨会议通用，从别的会议取的注册人可能也在本窗口里说话）；Emilia2 单人配对给出注册音频与窗口的 ERes2NetV2 余弦（cosine，expected 为应该相同还是不同的说话人）和整对的两个余弦，另附 pair_cosines.json（15000 对），构建时按 same_floor 0.746 / diff_ceiling 0.493 剔除了 225 对。音频索引沿用父版本，不复制音频；本版本只带标注，训练配方仍引用父版本。脚本 scripts/label_registration/register_ts_real_enroll_qc.py，检查工具 scripts/label_registration/scan_enrolled_in_window.py、scripts/ts_robust/qc_ts_real_train_v3.py
- `ts_real_train@v3-20261020-utts`：ts_real_train@v3-20261020 的同一批记录：alimeeting_en_mn / en_mf 的时间线取自 AliMeeting 远场 icefall-20260908 train 人工标注（近讲与远场文件对齐在 0.07 秒内），emilia2_1spk 取自记录所引用的 MOSS 日志窗口。加 metadata.window_utts（窗口内每句的说话人与相对混合起点的起止，取自来源标注并截到窗口，截断的标 clipped）与同一命名空间的 metadata.target_speaker，供 open-audio-llm 帧级说话人活动标签（objective.ts_activity_weight）；其余字段不变，音频引用改指本版本，音频索引与原版逐行相同。正样本的目标语句与转写逐字一致（忽略空白和标点；窗口边缘截断的句子允许只转写一部分）才写时间线，负样本只有注册人确实不在窗口里说话才写；其余记录不写时间线（不出帧级标签）。负样本中注册人按标注其实在窗口内说话的记录 ID 列在 excluded-records-<split>.txt，训练配方用 exclude_records 排除。生成脚本 audio-data-contract scripts/ts_robust/add_window_utts.py，逐划分统计见 report.json
- `ts_real_train@v3-20261020-utts-punc-20261102-final-v4-20261127`：ts_real_train@v3-20261020-utts-punc-20261102 的训练文本终版 v4：在 ts_real_train@v3-20261020-utts-punc-20261102-final-v1-20261120 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）4,754 条，value 5,674 处、digits 704 处、date 565 处、time 519 处、latin 382 处、percent 368 处、decimal 140 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`ts_real_train@en-v1-20261101-utts-punc-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_real_train/`）、`ts_real_train@v1-20261017-utts-punc-20261102-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_real_train/`）、`ts_real_train@v2-20261018-utts-punc-20261102-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_real_train/`）、`ts_real_train@v3-20261020-utts-punc-20261102-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_real_train/`）

### ts_scene_pool

目标说话人难例场景素材（相近声音、交接）

语言：ar、en、es、id、ja、ko、pt、ru、th、zh · 任务：语音识别、目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ts_scene_pool@alt-twins-20261024](../../catalog/ts_scene_pool.yaml#L1307) | 316.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@alt-twins-20261024-punchw-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L5020) | 316.4 | 已登记 | 没有 |
| [ts_scene_pool@alt-twins-20261024-punchw2-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L5506) | 148.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@ar-1spk-v1-20261129](../../catalog/ts_scene_pool_ar.yaml#L984) | 45.1 | 已登记 | 没有 |
| [ts_scene_pool@ar-1spk-v1-20261129-cohere-20261230v2](../../catalog/af941_ar_cohere_v2_20261230.yaml#L698) | 39.7 | 已登记 | 没有 |
| [ts_scene_pool@ar-alt-twins-20261129](../../catalog/ts_scene_pool_ar.yaml#L204) | 35.3 | 已登记 | 没有 |
| [ts_scene_pool@ar-alt-twins-20261129-cohere-20261230v2](../../catalog/af941_ar_cohere_v2_20261230.yaml#L786) | 30.0 | 已登记 | 没有 |
| [ts_scene_pool@ar-alt-twins-20261129-punchw-20261129](../../catalog/ts_scene_pool_ar.yaml#L279) | 35.3 | 已登记 | 没有 |
| [ts_scene_pool@ar-handover-20261129](../../catalog/ts_scene_pool_ar.yaml#L594) | 17.5 | 已登记 | 没有 |
| [ts_scene_pool@ar-handover-20261129-cohere-20261230v2](../../catalog/af941_ar_cohere_v2_20261230.yaml#L874) | 15.2 | 已登记 | 没有 |
| [ts_scene_pool@ar-handover-20261129-punchw-20261129](../../catalog/ts_scene_pool_ar.yaml#L669) | 17.5 | 已登记 | 没有 |
| [ts_scene_pool@ar-hard-20261129](../../catalog/ts_scene_pool_ar.yaml#L399) | 21.5 | 已登记 | 没有 |
| [ts_scene_pool@ar-hard-20261129-cohere-20261230v2](../../catalog/af941_ar_cohere_v2_20261230.yaml#L962) | 18.3 | 已登记 | 没有 |
| [ts_scene_pool@ar-hard-20261129-punchw-20261129](../../catalog/ts_scene_pool_ar.yaml#L474) | 21.5 | 已登记 | 没有 |
| [ts_scene_pool@ar-multisource-scale-v1-20261228](../../catalog/cv_solo_scale_20261228.yaml#L25) | — | 未登记 | 没有 |
| [ts_scene_pool@ar-near-20261129](../../catalog/ts_scene_pool_ar.yaml#L2) | 58.4 | 已登记 | 没有 |
| [ts_scene_pool@ar-near-20261129-cohere-20261230v2](../../catalog/af941_ar_cohere_v2_20261230.yaml#L1050) | 42.7 | 已登记 | 没有 |
| [ts_scene_pool@ar-near-20261129-punchw-20261129](../../catalog/ts_scene_pool_ar.yaml#L86) | 58.4 | 已登记 | 没有 |
| [ts_scene_pool@ar-real-turns-v1-20261228](../../catalog/ts_ar_real_turns_20261228.yaml#L1) | — | 未登记 | 没有 |
| [ts_scene_pool@ar-solo-20261129](../../catalog/ts_scene_pool_ar.yaml#L789) | 20.1 | 已登记 | 没有 |
| [ts_scene_pool@ar-solo-20261129-cohere-20261230v2](../../catalog/af941_ar_cohere_v2_20261230.yaml#L1138) | 17.1 | 已登记 | 没有 |
| [ts_scene_pool@ar-solo-20261129-punchw-20261129](../../catalog/ts_scene_pool_ar.yaml#L864) | 20.1 | 已登记 | 没有 |
| [ts_scene_pool@ar-solo-verified-v1-20261228](../../catalog/ts_data_1228.yaml#L1) | 1.0 | 已登记 | 没有 |
| [ts_scene_pool@csd-alt-twins-20261101](../../catalog/ts_scene_pool.yaml#L2113) | 10.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@csd-alt-twins-20261101-punchw-20261102](../../catalog/train_punc_v1_pools.yaml#L92) | 10.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@csd-alt-twins-20261101-punchw2-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L7233) | 10.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@csd-handover-20261101](../../catalog/ts_scene_pool.yaml#L2233) | 6.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@csd-handover-20261101-punchw-20261102](../../catalog/train_punc_v1_pools.yaml#L152) | 6.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@csd-handover-20261101-punchw2-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L7429) | 6.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@csd-hard-20261101](../../catalog/ts_scene_pool.yaml#L2173) | 6.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@csd-hard-20261101-punchw-20261102](../../catalog/train_punc_v1_pools.yaml#L212) | 6.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@csd-hard-20261101-punchw2-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L7331) | 6.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@csd-near-20261101](../../catalog/ts_scene_pool.yaml#L2053) | 16.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@csd-near-20261101-punchw-20261102](../../catalog/train_punc_v1_pools.yaml#L272) | 16.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@csd-near-20261101-punchw2-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L7135) | 16.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@csd-solo-20261101](../../catalog/ts_scene_pool.yaml#L2293) | 8.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@csd-solo-20261101-punchw-20261102](../../catalog/train_punc_v1_pools.yaml#L332) | 8.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@csd-solo-20261101-punchw2-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L7527) | 8.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@cv-solo-scale-v1-20261228](../../catalog/cv_solo_scale_20261228.yaml#L1) | — | 未登记 | 没有 |
| [ts_scene_pool@cvaccent-alt-twins-20261101](../../catalog/ts_scene_pool.yaml#L1813) | 60.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@cvaccent-alt-twins-20261101-punchw-20261102](../../catalog/train_punc_v1_pools.yaml#L392) | 60.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@cvaccent-alt-twins-20261101-punchw2-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L6699) | 60.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@cvaccent-handover-20261101](../../catalog/ts_scene_pool.yaml#L1933) | 30.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@cvaccent-handover-20261101-punchw-20261102](../../catalog/train_punc_v1_pools.yaml#L452) | 30.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@cvaccent-handover-20261101-punchw2-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L6917) | 30.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@cvaccent-hard-20261101](../../catalog/ts_scene_pool.yaml#L1873) | 37.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@cvaccent-hard-20261101-punchw-20261102](../../catalog/train_punc_v1_pools.yaml#L512) | 37.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@cvaccent-hard-20261101-punchw2-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L6808) | 37.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@cvaccent-near-20261101](../../catalog/ts_scene_pool.yaml#L1753) | 91.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@cvaccent-near-20261101-punchw-20261102](../../catalog/train_punc_v1_pools.yaml#L572) | 91.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@cvaccent-near-20261101-punchw2-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L6601) | 91.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@cvaccent-solo-20261101](../../catalog/ts_scene_pool.yaml#L1993) | 44.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@cvaccent-solo-20261101-punchw-20261102](../../catalog/train_punc_v1_pools.yaml#L632) | 44.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@cvaccent-solo-20261101-punchw2-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L7026) | 44.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@es-1spk-20261110](../../catalog/ts_scene_pool_es.yaml#L667) | 513.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@es-1spk-v2-20261110-final-v1-20261120](../../catalog/text_final_v1_es.yaml#L593) | 374.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@es-alt-twins-20261109](../../catalog/ts_scene_pool_es.yaml#L135) | 54.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@es-alt-twins-20261109-punchw-20261109-final-v1-20261120](../../catalog/text_final_v1_es.yaml#L689) | 54.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@es-handover-20261109](../../catalog/ts_scene_pool_es.yaml#L401) | 26.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@es-handover-20261109-punchw-20261109-final-v1-20261120](../../catalog/text_final_v1_es.yaml#L799) | 26.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@es-hard-20261109](../../catalog/ts_scene_pool_es.yaml#L268) | 35.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@es-hard-20261109-punchw-20261109-final-v1-20261120](../../catalog/text_final_v1_es.yaml#L909) | 35.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@es-near-20261109](../../catalog/ts_scene_pool_es.yaml#L2) | 87.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@es-near-20261109-punchw-20261109-final-v1-20261120](../../catalog/text_final_v1_es.yaml#L1019) | 87.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@es-solo-20261109](../../catalog/ts_scene_pool_es.yaml#L534) | 25.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@es-solo-20261109-punchw-20261109-final-v1-20261120](../../catalog/text_final_v1_es.yaml#L1118) | 25.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@es-v1-20261108](../../catalog/es_train_v1.yaml#L170) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@handover-20261021](../../catalog/ts_scene_pool.yaml#L554) | 62.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@handover-20261021-punchw-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L5305) | 62.9 | 已登记 | 没有 |
| [ts_scene_pool@handover-20261021-punchw2-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L5909) | 18.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@hard-20261016](../../catalog/ts_scene_pool.yaml#L86) | 81.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@hard-20261016-punchw-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L2464) | 81.7 | 已登记 | 没有 |
| [ts_scene_pool@hard-20261016-punchw2-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L386) | 37.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@hard-twins-20261026](../../catalog/ts_scene_pool.yaml#L1666) | 81.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@id-1spk-v1-20261203](../../catalog/ts_scene_pool_id.yaml#L592) | 44.0 | 已登记 | 没有 |
| [ts_scene_pool@id-alt-twins-20261203](../../catalog/ts_scene_pool_id.yaml#L120) | 40.9 | 已登记 | 没有 |
| [ts_scene_pool@id-alt-twins-20261203-punchw-20261203](../../catalog/ts_scene_pool_id.yaml#L178) | 40.9 | 已登记 | 没有 |
| [ts_scene_pool@id-handover-20261203](../../catalog/ts_scene_pool_id.yaml#L356) | 20.1 | 已登记 | 没有 |
| [ts_scene_pool@id-handover-20261203-punchw-20261203](../../catalog/ts_scene_pool_id.yaml#L414) | 20.1 | 已登记 | 没有 |
| [ts_scene_pool@id-hard-20261203](../../catalog/ts_scene_pool_id.yaml#L238) | 26.3 | 已登记 | 没有 |
| [ts_scene_pool@id-hard-20261203-punchw-20261203](../../catalog/ts_scene_pool_id.yaml#L296) | 26.3 | 已登记 | 没有 |
| [ts_scene_pool@id-near-20261203](../../catalog/ts_scene_pool_id.yaml#L2) | 65.9 | 已登记 | 没有 |
| [ts_scene_pool@id-near-20261203-punchw-20261203](../../catalog/ts_scene_pool_id.yaml#L60) | 65.9 | 已登记 | 没有 |
| [ts_scene_pool@id-solo-20261203](../../catalog/ts_scene_pool_id.yaml#L474) | 21.3 | 已登记 | 没有 |
| [ts_scene_pool@id-solo-20261203-punchw-20261203](../../catalog/ts_scene_pool_id.yaml#L532) | 21.3 | 已登记 | 没有 |
| [ts_scene_pool@ja-1spk-v1-20261203](../../catalog/ts_scene_pool_ja.yaml#L647) | 22.6 | 已登记 | 没有 |
| [ts_scene_pool@ja-alt-twins-20261203](../../catalog/ts_scene_pool_ja.yaml#L131) | 36.0 | 已登记 | 没有 |
| [ts_scene_pool@ja-alt-twins-20261203-punchw-20261203](../../catalog/ts_scene_pool_ja.yaml#L189) | 36.0 | 已登记 | 没有 |
| [ts_scene_pool@ja-handover-20261203](../../catalog/ts_scene_pool_ja.yaml#L389) | 17.2 | 已登记 | 没有 |
| [ts_scene_pool@ja-handover-20261203-punchw-20261203](../../catalog/ts_scene_pool_ja.yaml#L447) | 17.2 | 已登记 | 没有 |
| [ts_scene_pool@ja-hard-20261203](../../catalog/ts_scene_pool_ja.yaml#L260) | 22.1 | 已登记 | 没有 |
| [ts_scene_pool@ja-hard-20261203-punchw-20261203](../../catalog/ts_scene_pool_ja.yaml#L318) | 22.1 | 已登记 | 没有 |
| [ts_scene_pool@ja-near-20261203](../../catalog/ts_scene_pool_ja.yaml#L2) | 59.5 | 已登记 | 没有 |
| [ts_scene_pool@ja-near-20261203-punchw-20261203](../../catalog/ts_scene_pool_ja.yaml#L60) | 59.5 | 已登记 | 没有 |
| [ts_scene_pool@ja-solo-20261203](../../catalog/ts_scene_pool_ja.yaml#L518) | 19.7 | 已登记 | 没有 |
| [ts_scene_pool@ja-solo-20261203-punchw-20261203](../../catalog/ts_scene_pool_ja.yaml#L576) | 19.7 | 已登记 | 没有 |
| [ts_scene_pool@ko-1spk-v1-20261203](../../catalog/ts_scene_pool_ko.yaml#L592) | 37.0 | 已登记 | 没有 |
| [ts_scene_pool@ko-alt-twins-20261203](../../catalog/ts_scene_pool_ko.yaml#L120) | 34.6 | 已登记 | 没有 |
| [ts_scene_pool@ko-alt-twins-20261203-punchw-20261203](../../catalog/ts_scene_pool_ko.yaml#L178) | 34.6 | 已登记 | 没有 |
| [ts_scene_pool@ko-handover-20261203](../../catalog/ts_scene_pool_ko.yaml#L356) | 16.4 | 已登记 | 没有 |
| [ts_scene_pool@ko-handover-20261203-punchw-20261203](../../catalog/ts_scene_pool_ko.yaml#L414) | 16.4 | 已登记 | 没有 |
| [ts_scene_pool@ko-hard-20261203](../../catalog/ts_scene_pool_ko.yaml#L238) | 21.9 | 已登记 | 没有 |
| [ts_scene_pool@ko-hard-20261203-punchw-20261203](../../catalog/ts_scene_pool_ko.yaml#L296) | 21.9 | 已登记 | 没有 |
| [ts_scene_pool@ko-near-20261203](../../catalog/ts_scene_pool_ko.yaml#L2) | 59.3 | 已登记 | 没有 |
| [ts_scene_pool@ko-near-20261203-punchw-20261203](../../catalog/ts_scene_pool_ko.yaml#L60) | 59.3 | 已登记 | 没有 |
| [ts_scene_pool@ko-solo-20261203](../../catalog/ts_scene_pool_ko.yaml#L474) | 18.0 | 已登记 | 没有 |
| [ts_scene_pool@ko-solo-20261203-punchw-20261203](../../catalog/ts_scene_pool_ko.yaml#L532) | 18.0 | 已登记 | 没有 |
| [ts_scene_pool@magicdata-20261023](../../catalog/ts_scene_pool.yaml#L712) | 96.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@magicdata-alt-20261023](../../catalog/ts_scene_pool.yaml#L1039) | 71.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@magicdata-alt-twins-20261024](../../catalog/ts_scene_pool.yaml#L1481) | 71.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@magicdata-alt-twins-20261024-punchw-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L5539) | 71.5 | 已登记 | 没有 |
| [ts_scene_pool@magicdata-handover-20261023](../../catalog/ts_scene_pool.yaml#L1096) | 48.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@magicdata-handover-20261023-punchw-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L5742) | 48.6 | 已登记 | 没有 |
| [ts_scene_pool@magicdata-hard-20261023](../../catalog/ts_scene_pool.yaml#L1237) | 47.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@magicdata-hard-20261023-punchw-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L5641) | 47.8 | 已登记 | 没有 |
| [ts_scene_pool@magicdata-hard-twins-20261026](../../catalog/ts_scene_pool.yaml#L1609) | 47.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@magicdata-near-20261023](../../catalog/ts_scene_pool.yaml#L841) | 96.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@magicdata-near-20261023-punchw-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L5448) | 96.0 | 已登记 | 没有 |
| [ts_scene_pool@multi-20261017](../../catalog/ts_scene_pool.yaml#L184) | 193.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@multi-20261017-punchw-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L4888) | 193.4 | 已登记 | 没有 |
| [ts_scene_pool@multi-20261017-punchw2-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L4635) | 59.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@multi-20261018](../../catalog/ts_scene_pool.yaml#L283) | 386.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@pt-1spk-v1-20261117](../../catalog/ts_scene_pool_pt.yaml#L582) | 48.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@pt-1spk-v2-20261129](../../catalog/ts_scene_pool_pt.yaml#L1272) | 24.2 | 已登记 | 没有 |
| [ts_scene_pool@pt-alt-twins-20261117](../../catalog/ts_scene_pool_pt.yaml#L118) | 43.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@pt-alt-twins-20261117-punchw-20261117](../../catalog/ts_scene_pool_pt.yaml#L175) | 43.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@pt-alt-twins-v2-20261129](../../catalog/ts_scene_pool_pt.yaml#L756) | 36.8 | 已登记 | 没有 |
| [ts_scene_pool@pt-alt-twins-v2-20261129-punchw-20261129](../../catalog/ts_scene_pool_pt.yaml#L814) | 36.8 | 已登记 | 没有 |
| [ts_scene_pool@pt-handover-20261117](../../catalog/ts_scene_pool_pt.yaml#L350) | 21.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@pt-handover-20261117-punchw-20261117](../../catalog/ts_scene_pool_pt.yaml#L407) | 21.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@pt-handover-v2-20261129](../../catalog/ts_scene_pool_pt.yaml#L1014) | 17.9 | 已登记 | 没有 |
| [ts_scene_pool@pt-handover-v2-20261129-punchw-20261129](../../catalog/ts_scene_pool_pt.yaml#L1072) | 17.9 | 已登记 | 没有 |
| [ts_scene_pool@pt-hard-20261117](../../catalog/ts_scene_pool_pt.yaml#L234) | 27.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@pt-hard-20261117-punchw-20261117](../../catalog/ts_scene_pool_pt.yaml#L291) | 27.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@pt-hard-v2-20261129](../../catalog/ts_scene_pool_pt.yaml#L885) | 23.5 | 已登记 | 没有 |
| [ts_scene_pool@pt-hard-v2-20261129-punchw-20261129](../../catalog/ts_scene_pool_pt.yaml#L943) | 23.5 | 已登记 | 没有 |
| [ts_scene_pool@pt-near-20261117](../../catalog/ts_scene_pool_pt.yaml#L2) | 67.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@pt-near-20261117-punchw-20261117](../../catalog/ts_scene_pool_pt.yaml#L59) | 67.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@pt-near-v2-20261129](../../catalog/ts_scene_pool_pt.yaml#L627) | 61.9 | 已登记 | 没有 |
| [ts_scene_pool@pt-near-v2-20261129-punchw-20261129](../../catalog/ts_scene_pool_pt.yaml#L685) | 61.9 | 已登记 | 没有 |
| [ts_scene_pool@pt-solo-20261117](../../catalog/ts_scene_pool_pt.yaml#L466) | 24.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@pt-solo-20261117-punchw-20261117](../../catalog/ts_scene_pool_pt.yaml#L523) | 24.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@pt-solo-v2-20261129](../../catalog/ts_scene_pool_pt.yaml#L1143) | 20.0 | 已登记 | 没有 |
| [ts_scene_pool@pt-solo-v2-20261129-punchw-20261129](../../catalog/ts_scene_pool_pt.yaml#L1201) | 20.0 | 已登记 | 没有 |
| [ts_scene_pool@ramc-alt-twins-20261028](../../catalog/ts_scene_pool.yaml#L2412) | 37.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@ramc-handover-20261028](../../catalog/ts_scene_pool.yaml#L2528) | 24.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@ramc-hard-20261028](../../catalog/ts_scene_pool.yaml#L2470) | 24.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@ramc-near-20261028](../../catalog/ts_scene_pool.yaml#L2353) | 49.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@realoverlap-pair-v1-20261209](../../catalog/ts_scene_pool.yaml#L2724) | 198.9 | 已登记 | 没有 |
| [ts_scene_pool@ru-1spk-v1-20261203](../../catalog/ts_scene_pool_ru.yaml#L647) | 41.7 | 已登记 | 没有 |
| [ts_scene_pool@ru-alt-twins-20261203](../../catalog/ts_scene_pool_ru.yaml#L131) | 38.4 | 已登记 | 没有 |
| [ts_scene_pool@ru-alt-twins-20261203-punchw-20261203](../../catalog/ts_scene_pool_ru.yaml#L189) | 38.4 | 已登记 | 没有 |
| [ts_scene_pool@ru-handover-20261203](../../catalog/ts_scene_pool_ru.yaml#L389) | 18.2 | 已登记 | 没有 |
| [ts_scene_pool@ru-handover-20261203-punchw-20261203](../../catalog/ts_scene_pool_ru.yaml#L447) | 18.2 | 已登记 | 没有 |
| [ts_scene_pool@ru-hard-20261203](../../catalog/ts_scene_pool_ru.yaml#L260) | 23.2 | 已登记 | 没有 |
| [ts_scene_pool@ru-hard-20261203-punchw-20261203](../../catalog/ts_scene_pool_ru.yaml#L318) | 23.2 | 已登记 | 没有 |
| [ts_scene_pool@ru-near-20261203](../../catalog/ts_scene_pool_ru.yaml#L2) | 64.4 | 已登记 | 没有 |
| [ts_scene_pool@ru-near-20261203-punchw-20261203](../../catalog/ts_scene_pool_ru.yaml#L60) | 64.4 | 已登记 | 没有 |
| [ts_scene_pool@ru-solo-20261203](../../catalog/ts_scene_pool_ru.yaml#L518) | 20.1 | 已登记 | 没有 |
| [ts_scene_pool@ru-solo-20261203-punchw-20261203](../../catalog/ts_scene_pool_ru.yaml#L576) | 20.1 | 已登记 | 没有 |
| [ts_scene_pool@solo-20261019](../../catalog/ts_scene_pool.yaml#L369) | 97.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@solo-20261020](../../catalog/ts_scene_pool.yaml#L455) | 97.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@solo-20261020-punchw-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L5163) | 97.2 | 已登记 | 没有 |
| [ts_scene_pool@solo-20261020-punchw2-20261102-final-v1-20261120](../../catalog/text_final_v1.yaml#L5707) | 29.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@th-1spk-v1-20261203](../../catalog/ts_scene_pool_th.yaml#L737) | 33.1 | 已登记 | 没有 |
| [ts_scene_pool@th-alt-twins-20261203](../../catalog/ts_scene_pool_th.yaml#L149) | 35.6 | 已登记 | 没有 |
| [ts_scene_pool@th-alt-twins-20261203-punchw-20261203](../../catalog/ts_scene_pool_th.yaml#L216) | 35.6 | 已登记 | 没有 |
| [ts_scene_pool@th-handover-20261203](../../catalog/ts_scene_pool_th.yaml#L443) | 17.0 | 已登记 | 没有 |
| [ts_scene_pool@th-handover-20261203-punchw-20261203](../../catalog/ts_scene_pool_th.yaml#L510) | 17.0 | 已登记 | 没有 |
| [ts_scene_pool@th-hard-20261203](../../catalog/ts_scene_pool_th.yaml#L296) | 21.7 | 已登记 | 没有 |
| [ts_scene_pool@th-hard-20261203-punchw-20261203](../../catalog/ts_scene_pool_th.yaml#L363) | 21.7 | 已登记 | 没有 |
| [ts_scene_pool@th-near-20261203](../../catalog/ts_scene_pool_th.yaml#L2) | 60.1 | 已登记 | 没有 |
| [ts_scene_pool@th-near-20261203-punchw-20261203](../../catalog/ts_scene_pool_th.yaml#L69) | 60.1 | 已登记 | 没有 |
| [ts_scene_pool@th-solo-20261203](../../catalog/ts_scene_pool_th.yaml#L590) | 19.5 | 已登记 | 没有 |
| [ts_scene_pool@th-solo-20261203-punchw-20261203](../../catalog/ts_scene_pool_th.yaml#L657) | 19.5 | 已登记 | 没有 |
| [ts_scene_pool@v2-20261016](../../catalog/ts_scene_pool.yaml#L1) | 315.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@xsession-20261023](../../catalog/ts_scene_pool.yaml#L654) | 116.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@xsession-alt-20261023](../../catalog/ts_scene_pool.yaml#L911) | 83.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@xsession-alt-twins-20261024](../../catalog/ts_scene_pool.yaml#L1409) | 85.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@xsession-alt-twins-20261024-punchw-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L2164) | 85.1 | 已登记 | 没有 |
| [ts_scene_pool@xsession-handover-20261023](../../catalog/ts_scene_pool.yaml#L969) | 58.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@xsession-handover-20261023-punchw-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L2364) | 58.5 | 已登记 | 没有 |
| [ts_scene_pool@xsession-hard-20261023](../../catalog/ts_scene_pool.yaml#L1166) | 57.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@xsession-hard-20261023-punchw-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L2264) | 57.4 | 已登记 | 没有 |
| [ts_scene_pool@xsession-hard-twins-20261026](../../catalog/ts_scene_pool.yaml#L1552) | 57.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@xsession-near-20261023](../../catalog/ts_scene_pool.yaml#L770) | 116.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/` |
| [ts_scene_pool@xsession-near-20261023-punchw-20261102-final-v4-20261127](../../catalog/text_final_v4.yaml#L2064) | 116.0 | 已登记 | 没有 |
| [ts_scene_pool@zh-meeting-audit-v1-20261228](../../catalog/ts_meeting_audit_20261228.yaml#L1) | — | 未登记 | 没有 |

- `ts_scene_pool@alt-twins-20261024`：v2-20261016 的同配方带孪生版：alternate/burst/short 场景（AISHELL-2 / LibriSpeech 目标），30% 为孪生样本，即同一场景换成另一个人注册（一半是 speaker-neighbors-20261016 的相近声音），目标为空；注册音频不选与目标同一句的话。起因：轮流说话场景在训练里几乎只有在场（v2-20261016、xsession-alt-20261023、magicdata-alt-20261023 没有缺席样本，hard 池的缺席只有交替 / 插话、没有短句），模型学成“其中总有一个是目标”；换成同池另一个人注册后，044@5000 在 xsession-alt 场景仍转写 43%（短句 65%），10.21 版本在 v2 场景 17%，带孪生的多人重叠池 4–8%；ts-asr-benchmark@v12 上 KeSpeech 注册人缺席误输出 2.6% → 17.8%
- `ts_scene_pool@alt-twins-20261024-punchw-20261102-final-v4-20261127`：ts_scene_pool@alt-twins-20261024-punchw-20261102 的训练文本终版 v4：在 ts_scene_pool@alt-twins-20261024-punchw-20261102-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）21,041 条，value 9,808 处、digits 3,737 处、decimal 2,542 处、date 1,648 处、percent 728 处、latin 529 处、time 386 处；其中 4,004 条只改了热词（热词表里不在 target 中的词各自按规则 9 转换），按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@alt-twins-20261024-punchw2-20261102-final-v1-20261120`：ts_scene_pool@alt-twins-20261024-punchw2-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_scene_pool@alt-twins-20261024-punchw2-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@ar-1spk-v1-20261129`：阿拉伯语单人 TS-ASR 记录（对应葡语 pt-1spk-v1-20261117，供 online_mix 在线混音）：目标是 emilia2 或 common_voice_ar @ar-train-v1-20261128 train 一句（清洗通过、ar-v1 训练文本与热词），注册是同一人的另一句（≥1.5 s，固定种子；Emilia2 的“同一人”是同一说话人标签）。目标侧说话人与阿语场景池相同（见 ar-voice-identities-20261128 的对半分），目标来源按 Emilia2 0.7 / CV 0.3 定额：Emilia2 34,177 条、CV 14,690 条，每条写 labels.target_source；另一侧（含 CV 只作干扰人的说话人）不作目标，目标不会和干扰人是同一人。48,867 条、22,163 个目标标签、目标 45.1 h，9,234 条带热词。CV 24.0 / 17.0 ar dev / test 说话人不在 train。生成脚本 scripts/ts_robust/build_ts_1spk_es.py --language ar --identities。评测隔离（ts_eval_isolation.py，规则同阿语训练版本：open-audio-llm PR #175，目标或其中一句与阿语测试句相同）命中 3 条，名单为 train_exclude_records（训练时作 exclude_records，记录保留）
- `ts_scene_pool@ar-1spk-v1-20261129-cohere-20261230v2`：AF-941 V2 阿语 Cohere Transcribe 2.0 同步标签版（ts_scene_pool@ar-1spk-v1-20261129 派生，消除 AF-1150 普通与指定人标签冲突）：保留 42,187 条（正 42,187 / 负 0，约 39.723 h），已完整剔除 common_voice_ar@ar-holdout-v1-20261228 留出键与场景掩码（剔除 363 条，零留出重合），全正样本池，正样本文本与热词同步替换为通过 lp_p10 >= -0.3 / ctc_cover <= 4.0 / 双评测隔离的 Cohere 2.0 转写
- `ts_scene_pool@ar-alt-twins-20261129`：ar-alt-twins-20261129：alternate/burst/short 轮流与插话场景，约 30% 缺席孪生（一半近邻注册）。阿拉伯语版的葡语 / 西语同名场景池（pt-*-20261117、es-*-20261109，同一构建脚本、参数与条数）。目标与他人取 emilia2@ar-train-v1-20261128 与 common_voice_ar@ar-train-v1-20261128 train（清洗通过的 1–8 秒句子、训练文本 ar-v1），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ar-voice-identities-20261128（ar_voice_identities.py，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），45,222 个标签得到 6,521 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与 CV 24.0 ar dev/test 说话人余弦 ≥0.8 的标签剔除（3 个，都是 CV train 说话人）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标），含 CV 说话人的声音先单独对半分：CV 33 人作目标，36 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 22,183 个标签在目标侧、22,967 个在另一侧。他人一半取目标侧、一半取另一侧（同葡语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。剔除 CV 24.0 / 17.0 ar dev/test 说话人（阿语测试集所用）。40,000 条，目标在场 70.0%；目标来源 emilia2 29,536、common_voice_ar 10,464。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，规则同阿语训练版本：open-audio-llm PR #175，目标或其中一句与阿语测试句相同）没有命中
- `ts_scene_pool@ar-alt-twins-20261129-cohere-20261230v2`：AF-941 V2 阿语 Cohere Transcribe 2.0 同步标签版（ts_scene_pool@ar-alt-twins-20261129-punchw-20261129 派生，消除 AF-1150 普通与指定人标签冲突）：保留 33,892 条（正 23,722 / 负 10,170，约 29.963 h），已完整剔除 common_voice_ar@ar-holdout-v1-20261228 留出键与场景掩码（剔除 334 条，零留出重合），同步按原正负比例下采样缺席负样本（原正比 69.99% -> 新正比 69.99%，消除 V1 漏听偏移），正样本文本与热词同步替换为通过 lp_p10 >= -0.3 / ctc_cover <= 4.0 / 双评测隔离的 Cohere 2.0 转写
- `ts_scene_pool@ar-alt-twins-20261129-punchw-20261129`：ts_scene_pool@ar-alt-twins-20261129 的带标点 + 热词版本（同葡语 -punchw-20261117），供 TS + 热词训练：目标文本本身是 ar-v1 训练文本（已带阿拉伯标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ar @ar-train-v1-20261128 的 custom.hotwords：Qwen3.8-27B + amphiondata 热词提示词，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。40,000 条，带目标热词 5,776，带他人热词 27,323。评测隔离（ts_eval_isolation.py，规则同阿语训练版本：open-audio-llm PR #175，目标或其中一句与阿语测试句相同）没有命中
- `ts_scene_pool@ar-handover-20261129`：ar-handover-20261129：交接场景：目标与另一人各说一句、先后不重叠（一半另一人取目标近邻），约 30% 缺席孪生。阿拉伯语版的葡语 / 西语同名场景池（pt-*-20261117、es-*-20261109，同一构建脚本、参数与条数）。目标与他人取 emilia2@ar-train-v1-20261128 与 common_voice_ar@ar-train-v1-20261128 train（清洗通过的 1–8 秒句子、训练文本 ar-v1），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ar-voice-identities-20261128（ar_voice_identities.py，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），45,222 个标签得到 6,521 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与 CV 24.0 ar dev/test 说话人余弦 ≥0.8 的标签剔除（3 个，都是 CV train 说话人）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标），含 CV 说话人的声音先单独对半分：CV 33 人作目标，36 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 22,183 个标签在目标侧、22,967 个在另一侧。他人一半取目标侧、一半取另一侧（同葡语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。剔除 CV 24.0 / 17.0 ar dev/test 说话人（阿语测试集所用）。20,000 条，目标在场 70.0%；目标来源 emilia2 14,648、common_voice_ar 5,352。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，规则同阿语训练版本：open-audio-llm PR #175，目标或其中一句与阿语测试句相同）没有命中
- `ts_scene_pool@ar-handover-20261129-cohere-20261230v2`：AF-941 V2 阿语 Cohere Transcribe 2.0 同步标签版（ts_scene_pool@ar-handover-20261129-punchw-20261129 派生，消除 AF-1150 普通与指定人标签冲突）：保留 17,302 条（正 12,120 / 负 5,182，约 15.178 h），已完整剔除 common_voice_ar@ar-holdout-v1-20261228 留出键与场景掩码（剔除 55 条，零留出重合），同步按原正负比例下采样缺席负样本（原正比 70.05% -> 新正比 70.05%，消除 V1 漏听偏移），正样本文本与热词同步替换为通过 lp_p10 >= -0.3 / ctc_cover <= 4.0 / 双评测隔离的 Cohere 2.0 转写
- `ts_scene_pool@ar-handover-20261129-punchw-20261129`：ts_scene_pool@ar-handover-20261129 的带标点 + 热词版本（同葡语 -punchw-20261117），供 TS + 热词训练：目标文本本身是 ar-v1 训练文本（已带阿拉伯标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ar @ar-train-v1-20261128 的 custom.hotwords：Qwen3.8-27B + amphiondata 热词提示词，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。20,000 条，带目标热词 2,638，带他人热词 4,812。评测隔离（ts_eval_isolation.py，规则同阿语训练版本：open-audio-llm PR #175，目标或其中一句与阿语测试句相同）没有命中
- `ts_scene_pool@ar-hard-20261129`：ar-hard-20261129：相近声音场景：他人之一是目标 ERes2NetV2 最近邻前 10 名之一，约 55% 目标缺席（转写为空）。阿拉伯语版的葡语 / 西语同名场景池（pt-*-20261117、es-*-20261109，同一构建脚本、参数与条数）。目标与他人取 emilia2@ar-train-v1-20261128 与 common_voice_ar@ar-train-v1-20261128 train（清洗通过的 1–8 秒句子、训练文本 ar-v1），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ar-voice-identities-20261128（ar_voice_identities.py，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），45,222 个标签得到 6,521 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与 CV 24.0 ar dev/test 说话人余弦 ≥0.8 的标签剔除（3 个，都是 CV train 说话人）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标），含 CV 说话人的声音先单独对半分：CV 33 人作目标，36 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 22,183 个标签在目标侧、22,967 个在另一侧。他人一半取目标侧、一半取另一侧（同葡语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。剔除 CV 24.0 / 17.0 ar dev/test 说话人（阿语测试集所用）。25,000 条，目标在场 45.5%；目标来源 emilia2 17,645、common_voice_ar 7,355。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，规则同阿语训练版本：open-audio-llm PR #175，目标或其中一句与阿语测试句相同）没有命中
- `ts_scene_pool@ar-hard-20261129-cohere-20261230v2`：AF-941 V2 阿语 Cohere Transcribe 2.0 同步标签版（ts_scene_pool@ar-hard-20261129-punchw-20261129 派生，消除 AF-1150 普通与指定人标签冲突）：保留 21,201 条（正 9,639 / 负 11,562，约 18.257 h），已完整剔除 common_voice_ar@ar-holdout-v1-20261228 留出键与场景掩码（剔除 178 条，零留出重合），同步按原正负比例下采样缺席负样本（原正比 45.46% -> 新正比 45.46%，消除 V1 漏听偏移），正样本文本与热词同步替换为通过 lp_p10 >= -0.3 / ctc_cover <= 4.0 / 双评测隔离的 Cohere 2.0 转写
- `ts_scene_pool@ar-hard-20261129-punchw-20261129`：ts_scene_pool@ar-hard-20261129 的带标点 + 热词版本（同葡语 -punchw-20261117），供 TS + 热词训练：目标文本本身是 ar-v1 训练文本（已带阿拉伯标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ar @ar-train-v1-20261128 的 custom.hotwords：Qwen3.8-27B + amphiondata 热词提示词，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。25,000 条，带目标热词 2,312，带他人热词 17,733。评测隔离（ts_eval_isolation.py，规则同阿语训练版本：open-audio-llm PR #175，目标或其中一句与阿语测试句相同）没有命中
- `ts_scene_pool@ar-multisource-scale-v1-20261228`：阿语节目级分组、说话人复核与双人混音试制，仅登记进度
- `ts_scene_pool@ar-near-20261129`：ar-near-20261129：多句场景（目标说 2–5 句，1–4 个他人各一条轨道），约 30% 缺席孪生（同一场景换人注册，一半取目标近邻，转写为空）。阿拉伯语版的葡语 / 西语同名场景池（pt-*-20261117、es-*-20261109，同一构建脚本、参数与条数）。目标与他人取 emilia2@ar-train-v1-20261128 与 common_voice_ar@ar-train-v1-20261128 train（清洗通过的 1–8 秒句子、训练文本 ar-v1），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ar-voice-identities-20261128（ar_voice_identities.py，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），45,222 个标签得到 6,521 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与 CV 24.0 ar dev/test 说话人余弦 ≥0.8 的标签剔除（3 个，都是 CV train 说话人）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标），含 CV 说话人的声音先单独对半分：CV 33 人作目标，36 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 22,183 个标签在目标侧、22,967 个在另一侧。他人一半取目标侧、一半取另一侧（同葡语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。剔除 CV 24.0 / 17.0 ar dev/test 说话人（阿语测试集所用）。60,000 条，目标在场 69.8%；目标来源 emilia2 44,707、common_voice_ar 15,293。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，规则同阿语训练版本：open-audio-llm PR #175，目标或其中一句与阿语测试句相同）命中 3 条，名单为 train_exclude_records（训练时作 exclude_records，记录保留）
- `ts_scene_pool@ar-near-20261129-cohere-20261230v2`：AF-941 V2 阿语 Cohere Transcribe 2.0 同步标签版（ts_scene_pool@ar-near-20261129-punchw-20261129 派生，消除 AF-1150 普通与指定人标签冲突）：保留 44,280 条（正 30,914 / 负 13,366，约 42.722 h），已完整剔除 common_voice_ar@ar-holdout-v1-20261228 留出键与场景掩码（剔除 674 条，零留出重合），同步按原正负比例下采样缺席负样本（原正比 69.81% -> 新正比 69.81%，消除 V1 漏听偏移），正样本文本与热词同步替换为通过 lp_p10 >= -0.3 / ctc_cover <= 4.0 / 双评测隔离的 Cohere 2.0 转写
- `ts_scene_pool@ar-near-20261129-punchw-20261129`：ts_scene_pool@ar-near-20261129 的带标点 + 热词版本（同葡语 -punchw-20261117），供 TS + 热词训练：目标文本本身是 ar-v1 训练文本（已带阿拉伯标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ar @ar-train-v1-20261128 的 custom.hotwords：Qwen3.8-27B + amphiondata 热词提示词，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。60,000 条，带目标热词 18,102，带他人热词 44,773。评测隔离（ts_eval_isolation.py，规则同阿语训练版本：open-audio-llm PR #175，目标或其中一句与阿语测试句相同）命中 3 条，名单为 train_exclude_records（训练时作 exclude_records，记录保留）
- `ts_scene_pool@ar-real-turns-v1-20261228`：阿语连续节目内真实换人和缺席目标试制。未核准训练
- `ts_scene_pool@ar-solo-20261129`：ar-solo-20261129：短句单人场景：目标单独说一句 1–3.5 秒的话，没有其他说话人，约 30% 缺席孪生（一半近邻注册）。阿拉伯语版的葡语 / 西语同名场景池（pt-*-20261117、es-*-20261109，同一构建脚本、参数与条数）。目标与他人取 emilia2@ar-train-v1-20261128 与 common_voice_ar@ar-train-v1-20261128 train（清洗通过的 1–8 秒句子、训练文本 ar-v1），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ar-voice-identities-20261128（ar_voice_identities.py，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），45,222 个标签得到 6,521 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与 CV 24.0 ar dev/test 说话人余弦 ≥0.8 的标签剔除（3 个，都是 CV train 说话人）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标），含 CV 说话人的声音先单独对半分：CV 33 人作目标，36 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 22,183 个标签在目标侧、22,967 个在另一侧。他人一半取目标侧、一半取另一侧（同葡语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。剔除 CV 24.0 / 17.0 ar dev/test 说话人（阿语测试集所用）。30,000 条，目标在场 70.3%；目标来源 emilia2 22,248、common_voice_ar 7,752。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，规则同阿语训练版本：open-audio-llm PR #175，目标或其中一句与阿语测试句相同）没有命中
- `ts_scene_pool@ar-solo-20261129-cohere-20261230v2`：AF-941 V2 阿语 Cohere Transcribe 2.0 同步标签版（ts_scene_pool@ar-solo-20261129-punchw-20261129 派生，消除 AF-1150 普通与指定人标签冲突）：保留 25,460 条（正 17,889 / 负 7,571，约 17.136 h），已完整剔除 common_voice_ar@ar-holdout-v1-20261228 留出键与场景掩码（剔除 78 条，零留出重合），同步按原正负比例下采样缺席负样本（原正比 70.26% -> 新正比 70.26%，消除 V1 漏听偏移），正样本文本与热词同步替换为通过 lp_p10 >= -0.3 / ctc_cover <= 4.0 / 双评测隔离的 Cohere 2.0 转写
- `ts_scene_pool@ar-solo-20261129-punchw-20261129`：ts_scene_pool@ar-solo-20261129 的带标点 + 热词版本（同葡语 -punchw-20261117），供 TS + 热词训练：目标文本本身是 ar-v1 训练文本（已带阿拉伯标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ar @ar-train-v1-20261128 的 custom.hotwords：Qwen3.8-27B + amphiondata 热词提示词，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。30,000 条，带目标热词 3,599，带他人热词 1,529。评测隔离（ts_eval_isolation.py，规则同阿语训练版本：open-audio-llm PR #175，目标或其中一句与阿语测试句相同）没有命中
- `ts_scene_pool@ar-solo-verified-v1-20261228`：阿语单人换注册冷启动诊断集。整版禁止训练，排除整对后保留 1,001 对供内部诊断
- `ts_scene_pool@csd-alt-twins-20261101`：csd-alt-twins-20261101：alternate/burst/short 轮流与插话场景，约 30% 缺席孪生（一半近邻注册）。CS-Dialogue 英文 train 140 位说话人（中国人说英语）为目标，含 <NPS/>（旁人说话）或 **（听不清）的句子不用、其余标签去掉（与 ts-asr-benchmark-en 一致），他人一半 CS-Dialogue、Common Voice 口音说话人与 LibriSpeech 各四分之一；孪生注册人取另一位 CS-Dialogue 说话人或近邻，近邻表 speaker-neighbors-en-accents-20261101。CS-Dialogue dev/test 说话人剔除（test 是评测目标），按说话人 ID 核对无重叠。起因：10.28 版本在 ts-asr-benchmark-en 的 CS-Dialogue 目标上词错率 44.6%
- `ts_scene_pool@csd-alt-twins-20261101-punchw-20261102`：ts_scene_pool@csd-alt-twins-20261101 的 en，供 TS + 热词训练：每条目标句按片段 ID 换成带书面化标点的写法（中文 punc-written-v1，英文 en-v1 加标点并恢复大小写；去掉标点和空格、转小写后与原目标一致才替换，源语料本身带标点的保留原样），hotwords 为目标所说的热词，metadata.interferer_hotwords 为干扰者所说、目标没说的热词（标签：Qwen3.8-27B + amphiondata 热词提示词，已有的 hw_sft 标签复用）。其余字段、场景与音频同源版本（记录仍引用源版本音频）。en：8000 条，目标改写 0，带目标热词 310，带干扰者热词 4911
- `ts_scene_pool@csd-alt-twins-20261101-punchw2-20261102-final-v1-20261120`：ts_scene_pool@csd-alt-twins-20261101-punchw2-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_scene_pool@csd-alt-twins-20261101-punchw2-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@csd-handover-20261101`：csd-handover-20261101：交接场景：目标与另一人各说一句、先后不重叠（一半另一人取目标近邻），约 30% 缺席孪生。CS-Dialogue 英文 train 140 位说话人（中国人说英语）为目标，含 <NPS/>（旁人说话）或 **（听不清）的句子不用、其余标签去掉（与 ts-asr-benchmark-en 一致），他人一半 CS-Dialogue、Common Voice 口音说话人与 LibriSpeech 各四分之一；孪生注册人取另一位 CS-Dialogue 说话人或近邻，近邻表 speaker-neighbors-en-accents-20261101。CS-Dialogue dev/test 说话人剔除（test 是评测目标），按说话人 ID 核对无重叠。起因：10.28 版本在 ts-asr-benchmark-en 的 CS-Dialogue 目标上词错率 44.6%
- `ts_scene_pool@csd-handover-20261101-punchw-20261102`：ts_scene_pool@csd-handover-20261101 的 en，供 TS + 热词训练：每条目标句按片段 ID 换成带书面化标点的写法（中文 punc-written-v1，英文 en-v1 加标点并恢复大小写；去掉标点和空格、转小写后与原目标一致才替换，源语料本身带标点的保留原样），hotwords 为目标所说的热词，metadata.interferer_hotwords 为干扰者所说、目标没说的热词（标签：Qwen3.8-27B + amphiondata 热词提示词，已有的 hw_sft 标签复用）。其余字段、场景与音频同源版本（记录仍引用源版本音频）。en：5000 条，目标改写 0，带目标热词 165，带干扰者热词 1214
- `ts_scene_pool@csd-handover-20261101-punchw2-20261102-final-v1-20261120`：ts_scene_pool@csd-handover-20261101-punchw2-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_scene_pool@csd-handover-20261101-punchw2-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@csd-hard-20261101`：csd-hard-20261101：相近声音场景：他人之一是目标 ERes2NetV2 最近邻前 10 名之一，约 55% 目标缺席（转写为空）。CS-Dialogue 英文 train 140 位说话人（中国人说英语）为目标，含 <NPS/>（旁人说话）或 **（听不清）的句子不用、其余标签去掉（与 ts-asr-benchmark-en 一致），他人一半 CS-Dialogue、Common Voice 口音说话人与 LibriSpeech 各四分之一；孪生注册人取另一位 CS-Dialogue 说话人或近邻，近邻表 speaker-neighbors-en-accents-20261101。CS-Dialogue dev/test 说话人剔除（test 是评测目标），按说话人 ID 核对无重叠。起因：10.28 版本在 ts-asr-benchmark-en 的 CS-Dialogue 目标上词错率 44.6%
- `ts_scene_pool@csd-hard-20261101-punchw-20261102`：ts_scene_pool@csd-hard-20261101 的 en，供 TS + 热词训练：每条目标句按片段 ID 换成带书面化标点的写法（中文 punc-written-v1，英文 en-v1 加标点并恢复大小写；去掉标点和空格、转小写后与原目标一致才替换，源语料本身带标点的保留原样），hotwords 为目标所说的热词，metadata.interferer_hotwords 为干扰者所说、目标没说的热词（标签：Qwen3.8-27B + amphiondata 热词提示词，已有的 hw_sft 标签复用）。其余字段、场景与音频同源版本（记录仍引用源版本音频）。en：5000 条，目标改写 0，带目标热词 110，带干扰者热词 3537
- `ts_scene_pool@csd-hard-20261101-punchw2-20261102-final-v1-20261120`：ts_scene_pool@csd-hard-20261101-punchw2-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_scene_pool@csd-hard-20261101-punchw2-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@csd-near-20261101`：csd-near-20261101：多句场景（multi 同款 full 模式，目标说 2–5 句，1–4 个他人各自一条轨道），约 30% 缺席孪生（同一场景换人注册，一半取目标近邻，转写为空，同一对共用 labels.pair）。CS-Dialogue 英文 train 140 位说话人（中国人说英语）为目标，含 <NPS/>（旁人说话）或 **（听不清）的句子不用、其余标签去掉（与 ts-asr-benchmark-en 一致），他人一半 CS-Dialogue、Common Voice 口音说话人与 LibriSpeech 各四分之一；孪生注册人取另一位 CS-Dialogue 说话人或近邻，近邻表 speaker-neighbors-en-accents-20261101。CS-Dialogue dev/test 说话人剔除（test 是评测目标），按说话人 ID 核对无重叠。起因：10.28 版本在 ts-asr-benchmark-en 的 CS-Dialogue 目标上词错率 44.6%
- `ts_scene_pool@csd-near-20261101-punchw-20261102`：ts_scene_pool@csd-near-20261101 的 en，供 TS + 热词训练：每条目标句按片段 ID 换成带书面化标点的写法（中文 punc-written-v1，英文 en-v1 加标点并恢复大小写；去掉标点和空格、转小写后与原目标一致才替换，源语料本身带标点的保留原样），hotwords 为目标所说的热词，metadata.interferer_hotwords 为干扰者所说、目标没说的热词（标签：Qwen3.8-27B + amphiondata 热词提示词，已有的 hw_sft 标签复用）。其余字段、场景与音频同源版本（记录仍引用源版本音频）。en：12000 条，目标改写 0，带目标热词 1193，带干扰者热词 7735
- `ts_scene_pool@csd-near-20261101-punchw2-20261102-final-v1-20261120`：ts_scene_pool@csd-near-20261101-punchw2-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_scene_pool@csd-near-20261101-punchw2-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@csd-solo-20261101`：csd-solo-20261101：短句单人场景：目标单独说一句 1–3.5 秒的话，没有其他说话人，约 30% 缺席孪生（一半近邻注册）。CS-Dialogue 英文 train 140 位说话人（中国人说英语）为目标，含 <NPS/>（旁人说话）或 **（听不清）的句子不用、其余标签去掉（与 ts-asr-benchmark-en 一致），他人一半 CS-Dialogue、Common Voice 口音说话人与 LibriSpeech 各四分之一；孪生注册人取另一位 CS-Dialogue 说话人或近邻，近邻表 speaker-neighbors-en-accents-20261101。CS-Dialogue dev/test 说话人剔除（test 是评测目标），按说话人 ID 核对无重叠。起因：10.28 版本在 ts-asr-benchmark-en 的 CS-Dialogue 目标上词错率 44.6%
- `ts_scene_pool@csd-solo-20261101-punchw-20261102`：ts_scene_pool@csd-solo-20261101 的 en，供 TS + 热词训练：每条目标句按片段 ID 换成带书面化标点的写法（中文 punc-written-v1，英文 en-v1 加标点并恢复大小写；去掉标点和空格、转小写后与原目标一致才替换，源语料本身带标点的保留原样），hotwords 为目标所说的热词，metadata.interferer_hotwords 为干扰者所说、目标没说的热词（标签：Qwen3.8-27B + amphiondata 热词提示词，已有的 hw_sft 标签复用）。其余字段、场景与音频同源版本（记录仍引用源版本音频）。en：6000 条，目标改写 0，带目标热词 93，带干扰者热词 33
- `ts_scene_pool@csd-solo-20261101-punchw2-20261102-final-v1-20261120`：ts_scene_pool@csd-solo-20261101-punchw2-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_scene_pool@csd-solo-20261101-punchw2-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@cv-solo-scale-v1-20261228`：Common Voice 单人朗读。仅为在建占位，不用于训练
- `ts_scene_pool@cvaccent-alt-twins-20261101`：cvaccent-alt-twins-20261101：alternate/burst/short 轮流与插话场景，约 30% 缺席孪生（一半近邻注册）。Common Voice 英文 train 带口音标注的目标说话人（至少 6 句 1–8 秒，按口音组抽取：每组占比为说话人数平方根、单组不超过 15%；文本、清洗通过标记与口音取自 common_voice_en@icefall-20260908 的双引擎清洗清单，未通过的句子不用），他人一半同批口音说话人、一半 LibriSpeech train；随机孪生注册人按同样口音占比抽取，近邻孪生取近邻（美式口音注册人约一半缺席，其他口音 21–28%），labels.accent 记注册人口音组；近邻表 speaker-neighbors-en-accents-20261101（ERes2NetV2）。剔除三份语料 dev/test 说话人，不含 VCTK。起因：10.28 版本在 ts-asr-benchmark-en 上 VCTK 口音目标 13.8% 判为缺席（苏格兰、爱尔兰、加拿大约 20%，短目标 27%），LibriSpeech 目标 1.8%；训练英文目标 63% 是 LibriSpeech
- `ts_scene_pool@cvaccent-alt-twins-20261101-punchw-20261102`：ts_scene_pool@cvaccent-alt-twins-20261101 的 en，供 TS + 热词训练：每条目标句按片段 ID 换成带书面化标点的写法（中文 punc-written-v1，英文 en-v1 加标点并恢复大小写；去掉标点和空格、转小写后与原目标一致才替换，源语料本身带标点的保留原样），hotwords 为目标所说的热词，metadata.interferer_hotwords 为干扰者所说、目标没说的热词（标签：Qwen3.8-27B + amphiondata 热词提示词，已有的 hw_sft 标签复用）。其余字段、场景与音频同源版本（记录仍引用源版本音频）。en：40000 条，目标改写 0，带目标热词 12087，带干扰者热词 33224
- `ts_scene_pool@cvaccent-alt-twins-20261101-punchw2-20261102-final-v1-20261120`：ts_scene_pool@cvaccent-alt-twins-20261101-punchw2-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_scene_pool@cvaccent-alt-twins-20261101-punchw2-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@cvaccent-handover-20261101`：cvaccent-handover-20261101：交接场景：目标与另一人各说一句、先后不重叠（一半另一人取目标近邻），约 30% 缺席孪生。Common Voice 英文 train 带口音标注的目标说话人（至少 6 句 1–8 秒，按口音组抽取：每组占比为说话人数平方根、单组不超过 15%；文本、清洗通过标记与口音取自 common_voice_en@icefall-20260908 的双引擎清洗清单，未通过的句子不用），他人一半同批口音说话人、一半 LibriSpeech train；随机孪生注册人按同样口音占比抽取，近邻孪生取近邻（美式口音注册人约一半缺席，其他口音 21–28%），labels.accent 记注册人口音组；近邻表 speaker-neighbors-en-accents-20261101（ERes2NetV2）。剔除三份语料 dev/test 说话人，不含 VCTK。起因：10.28 版本在 ts-asr-benchmark-en 上 VCTK 口音目标 13.8% 判为缺席（苏格兰、爱尔兰、加拿大约 20%，短目标 27%），LibriSpeech 目标 1.8%；训练英文目标 63% 是 LibriSpeech
- `ts_scene_pool@cvaccent-handover-20261101-punchw-20261102`：ts_scene_pool@cvaccent-handover-20261101 的 en，供 TS + 热词训练：每条目标句按片段 ID 换成带书面化标点的写法（中文 punc-written-v1，英文 en-v1 加标点并恢复大小写；去掉标点和空格、转小写后与原目标一致才替换，源语料本身带标点的保留原样），hotwords 为目标所说的热词，metadata.interferer_hotwords 为干扰者所说、目标没说的热词（标签：Qwen3.8-27B + amphiondata 热词提示词，已有的 hw_sft 标签复用）。其余字段、场景与音频同源版本（记录仍引用源版本音频）。en：20000 条，目标改写 0，带目标热词 5855，带干扰者热词 9339
- `ts_scene_pool@cvaccent-handover-20261101-punchw2-20261102-final-v1-20261120`：ts_scene_pool@cvaccent-handover-20261101-punchw2-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_scene_pool@cvaccent-handover-20261101-punchw2-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@cvaccent-hard-20261101`：cvaccent-hard-20261101：相近声音场景：他人之一是目标 ERes2NetV2 最近邻前 10 名之一，约 55% 目标缺席（转写为空）。Common Voice 英文 train 带口音标注的目标说话人（至少 6 句 1–8 秒，按口音组抽取：每组占比为说话人数平方根、单组不超过 15%；文本、清洗通过标记与口音取自 common_voice_en@icefall-20260908 的双引擎清洗清单，未通过的句子不用），他人一半同批口音说话人、一半 LibriSpeech train；随机孪生注册人按同样口音占比抽取，近邻孪生取近邻（美式口音注册人约一半缺席，其他口音 21–28%），labels.accent 记注册人口音组；近邻表 speaker-neighbors-en-accents-20261101（ERes2NetV2）。剔除三份语料 dev/test 说话人，不含 VCTK。起因：10.28 版本在 ts-asr-benchmark-en 上 VCTK 口音目标 13.8% 判为缺席（苏格兰、爱尔兰、加拿大约 20%，短目标 27%），LibriSpeech 目标 1.8%；训练英文目标 63% 是 LibriSpeech
- `ts_scene_pool@cvaccent-hard-20261101-punchw-20261102`：ts_scene_pool@cvaccent-hard-20261101 的 en，供 TS + 热词训练：每条目标句按片段 ID 换成带书面化标点的写法（中文 punc-written-v1，英文 en-v1 加标点并恢复大小写；去掉标点和空格、转小写后与原目标一致才替换，源语料本身带标点的保留原样），hotwords 为目标所说的热词，metadata.interferer_hotwords 为干扰者所说、目标没说的热词（标签：Qwen3.8-27B + amphiondata 热词提示词，已有的 hw_sft 标签复用）。其余字段、场景与音频同源版本（记录仍引用源版本音频）。en：25000 条，目标改写 0，带目标热词 4898，带干扰者热词 21705
- `ts_scene_pool@cvaccent-hard-20261101-punchw2-20261102-final-v1-20261120`：ts_scene_pool@cvaccent-hard-20261101-punchw2-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_scene_pool@cvaccent-hard-20261101-punchw2-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@cvaccent-near-20261101`：cvaccent-near-20261101：多句场景（multi 同款 full 模式，目标说 2–5 句，1–4 个他人各自一条轨道），约 30% 缺席孪生（同一场景换人注册，一半取目标近邻，转写为空，同一对共用 labels.pair）。Common Voice 英文 train 带口音标注的目标说话人（至少 6 句 1–8 秒，按口音组抽取：每组占比为说话人数平方根、单组不超过 15%；文本、清洗通过标记与口音取自 common_voice_en@icefall-20260908 的双引擎清洗清单，未通过的句子不用），他人一半同批口音说话人、一半 LibriSpeech train；随机孪生注册人按同样口音占比抽取，近邻孪生取近邻（美式口音注册人约一半缺席，其他口音 21–28%），labels.accent 记注册人口音组；近邻表 speaker-neighbors-en-accents-20261101（ERes2NetV2）。剔除三份语料 dev/test 说话人，不含 VCTK。起因：10.28 版本在 ts-asr-benchmark-en 上 VCTK 口音目标 13.8% 判为缺席（苏格兰、爱尔兰、加拿大约 20%，短目标 27%），LibriSpeech 目标 1.8%；训练英文目标 63% 是 LibriSpeech
- `ts_scene_pool@cvaccent-near-20261101-punchw-20261102`：ts_scene_pool@cvaccent-near-20261101 的 en，供 TS + 热词训练：每条目标句按片段 ID 换成带书面化标点的写法（中文 punc-written-v1，英文 en-v1 加标点并恢复大小写；去掉标点和空格、转小写后与原目标一致才替换，源语料本身带标点的保留原样），hotwords 为目标所说的热词，metadata.interferer_hotwords 为干扰者所说、目标没说的热词（标签：Qwen3.8-27B + amphiondata 热词提示词，已有的 hw_sft 标签复用）。其余字段、场景与音频同源版本（记录仍引用源版本音频）。en：60000 条，目标改写 0，带目标热词 31058，带干扰者热词 53816
- `ts_scene_pool@cvaccent-near-20261101-punchw2-20261102-final-v1-20261120`：ts_scene_pool@cvaccent-near-20261101-punchw2-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_scene_pool@cvaccent-near-20261101-punchw2-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@cvaccent-solo-20261101`：cvaccent-solo-20261101：短句单人场景：目标单独说一句 1–3.5 秒的话，没有其他说话人，约 30% 缺席孪生（一半近邻注册）。Common Voice 英文 train 带口音标注的目标说话人（至少 6 句 1–8 秒，按口音组抽取：每组占比为说话人数平方根、单组不超过 15%；文本、清洗通过标记与口音取自 common_voice_en@icefall-20260908 的双引擎清洗清单，未通过的句子不用），他人一半同批口音说话人、一半 LibriSpeech train；随机孪生注册人按同样口音占比抽取，近邻孪生取近邻（美式口音注册人约一半缺席，其他口音 21–28%），labels.accent 记注册人口音组；近邻表 speaker-neighbors-en-accents-20261101（ERes2NetV2）。剔除三份语料 dev/test 说话人，不含 VCTK。起因：10.28 版本在 ts-asr-benchmark-en 上 VCTK 口音目标 13.8% 判为缺席（苏格兰、爱尔兰、加拿大约 20%，短目标 27%），LibriSpeech 目标 1.8%；训练英文目标 63% 是 LibriSpeech
- `ts_scene_pool@cvaccent-solo-20261101-punchw-20261102`：ts_scene_pool@cvaccent-solo-20261101 的 en，供 TS + 热词训练：每条目标句按片段 ID 换成带书面化标点的写法（中文 punc-written-v1，英文 en-v1 加标点并恢复大小写；去掉标点和空格、转小写后与原目标一致才替换，源语料本身带标点的保留原样），hotwords 为目标所说的热词，metadata.interferer_hotwords 为干扰者所说、目标没说的热词（标签：Qwen3.8-27B + amphiondata 热词提示词，已有的 hw_sft 标签复用）。其余字段、场景与音频同源版本（记录仍引用源版本音频）。en：30000 条，目标改写 0，带目标热词 5494，带干扰者热词 2446
- `ts_scene_pool@cvaccent-solo-20261101-punchw2-20261102-final-v1-20261120`：ts_scene_pool@cvaccent-solo-20261101-punchw2-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_scene_pool@cvaccent-solo-20261101-punchw2-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@es-1spk-20261110`：西班牙语单人 TS-ASR 记录（对应 aishellmix / librimix 的 train_1spk），供训练时在线混音（online_mix：干扰人、目标缺席、无人声窗口、进场与前后留白、注册劣化）：目标是 common_voice_es@es-train-v1-20261108 train 的一句（只含清洗通过的行，书面化文本与热词），注册是同一说话人的另一句（≥ 1.5 秒，固定种子抽取）；只有一句的 130 个说话人不用。356,576 条、4,848 个目标说话人、目标 513.8 h，165,633 条带热词。dev / test 说话人不在 train。生成脚本 scripts/ts_robust/build_ts_1spk_es.py
- `ts_scene_pool@es-1spk-v2-20261110-final-v1-20261120`：ts_scene_pool@es-1spk-v2-20261110 的西语训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1，西语 es-v1） 规整，替代原版本：单字母词旧写法 á/é/ó 改为 a/e/o（es-2）45 条。同一行里的场景文本、热词标注文本和热词列表一起改；其余字段、录音清单和音频照旧，引用原版本的产物
- `ts_scene_pool@es-alt-twins-20261109`：es-alt-twins-20261109：alternate/burst/short 轮流与插话场景，约 30% 缺席孪生（一半近邻注册）。Common Voice 西语 train 带口音标注的目标说话人（至少 6 句 1–8 秒，按 11 个口音组抽取：每组占比为说话人数平方根、单组不超过 15%），他人一半同批口音说话人、一半无口音标注的CV es 说话人（MLS es 没有 ≤8 s 的句子，不进场景）；文本、清洗通过标记取自 common_voice_es@es-train-v1-20261108（未通过的句子不用），labels.accent 记注册人口音组；近邻表 speaker-neighbors-es-accents-20261109（ERes2NetV2）；剔除 CV es dev/test 说话人。规模、模式同英文 cvaccent-*-20261101。 QC 见版本目录 qc.json（通过）
- `ts_scene_pool@es-alt-twins-20261109-punchw-20261109-final-v1-20261120`：ts_scene_pool@es-alt-twins-20261109-punchw-20261109 的西语训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1，西语 es-v1） 规整，替代原版本：单字母词旧写法 á/é/ó 改为 a/e/o（es-2）20 条。同一行里的场景文本、热词标注文本和热词列表一起改；其余字段、录音清单和音频照旧，引用原版本的产物
- `ts_scene_pool@es-handover-20261109`：es-handover-20261109：交接场景：目标与另一人各说一句、先后不重叠（一半另一人取目标近邻），约 30% 缺席孪生。Common Voice 西语 train 带口音标注的目标说话人（至少 6 句 1–8 秒，按 11 个口音组抽取：每组占比为说话人数平方根、单组不超过 15%），他人一半同批口音说话人、一半无口音标注的CV es 说话人（MLS es 没有 ≤8 s 的句子，不进场景）；文本、清洗通过标记取自 common_voice_es@es-train-v1-20261108（未通过的句子不用），labels.accent 记注册人口音组；近邻表 speaker-neighbors-es-accents-20261109（ERes2NetV2）；剔除 CV es dev/test 说话人。规模、模式同英文 cvaccent-*-20261101。 QC 见版本目录 qc.json（通过）
- `ts_scene_pool@es-handover-20261109-punchw-20261109-final-v1-20261120`：ts_scene_pool@es-handover-20261109-punchw-20261109 的西语训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1，西语 es-v1） 规整，替代原版本：单字母词旧写法 á/é/ó 改为 a/e/o（es-2）3 条。同一行里的场景文本、热词标注文本和热词列表一起改；其余字段、录音清单和音频照旧，引用原版本的产物
- `ts_scene_pool@es-hard-20261109`：es-hard-20261109：相近声音场景：他人之一是目标 ERes2NetV2 最近邻前 10 名之一，约 55% 目标缺席（转写为空）。Common Voice 西语 train 带口音标注的目标说话人（至少 6 句 1–8 秒，按 11 个口音组抽取：每组占比为说话人数平方根、单组不超过 15%），他人一半同批口音说话人、一半无口音标注的CV es 说话人（MLS es 没有 ≤8 s 的句子，不进场景）；文本、清洗通过标记取自 common_voice_es@es-train-v1-20261108（未通过的句子不用），labels.accent 记注册人口音组；近邻表 speaker-neighbors-es-accents-20261109（ERes2NetV2）；剔除 CV es dev/test 说话人。规模、模式同英文 cvaccent-*-20261101。 QC 见版本目录 qc.json（通过）
- `ts_scene_pool@es-hard-20261109-punchw-20261109-final-v1-20261120`：ts_scene_pool@es-hard-20261109-punchw-20261109 的西语训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1，西语 es-v1） 规整，替代原版本：单字母词旧写法 á/é/ó 改为 a/e/o（es-2）6 条。同一行里的场景文本、热词标注文本和热词列表一起改；其余字段、录音清单和音频照旧，引用原版本的产物
- `ts_scene_pool@es-near-20261109`：es-near-20261109：多句场景（目标说 2–5 句，1–4 个他人各一条轨道），约 30% 缺席孪生（同一场景换人注册，一半取目标近邻，转写为空）。Common Voice 西语 train 带口音标注的目标说话人（至少 6 句 1–8 秒，按 11 个口音组抽取：每组占比为说话人数平方根、单组不超过 15%），他人一半同批口音说话人、一半无口音标注的CV es 说话人（MLS es 没有 ≤8 s 的句子，不进场景）；文本、清洗通过标记取自 common_voice_es@es-train-v1-20261108（未通过的句子不用），labels.accent 记注册人口音组；近邻表 speaker-neighbors-es-accents-20261109（ERes2NetV2）；剔除 CV es dev/test 说话人。规模、模式同英文 cvaccent-*-20261101。 QC 见版本目录 qc.json（通过）
- `ts_scene_pool@es-near-20261109-punchw-20261109-final-v1-20261120`：ts_scene_pool@es-near-20261109-punchw-20261109 的西语训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1，西语 es-v1） 规整，替代原版本：单字母词旧写法 á/é/ó 改为 a/e/o（es-2）53 条。同一行里的场景文本、热词标注文本和热词列表一起改；其余字段、录音清单和音频照旧，引用原版本的产物
- `ts_scene_pool@es-solo-20261109`：es-solo-20261109：短句单人场景：目标单独说一句 1–3.5 秒的话，没有其他说话人，约 30% 缺席孪生（一半近邻注册）。Common Voice 西语 train 带口音标注的目标说话人（至少 6 句 1–8 秒，按 11 个口音组抽取：每组占比为说话人数平方根、单组不超过 15%），他人一半同批口音说话人、一半无口音标注的CV es 说话人（MLS es 没有 ≤8 s 的句子，不进场景）；文本、清洗通过标记取自 common_voice_es@es-train-v1-20261108（未通过的句子不用），labels.accent 记注册人口音组；近邻表 speaker-neighbors-es-accents-20261109（ERes2NetV2）；剔除 CV es dev/test 说话人。规模、模式同英文 cvaccent-*-20261101。 QC 见版本目录 qc.json（通过）
- `ts_scene_pool@es-solo-20261109-punchw-20261109-final-v1-20261120`：ts_scene_pool@es-solo-20261109-punchw-20261109 的西语训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1，西语 es-v1） 规整，替代原版本：单字母词旧写法 á/é/ó 改为 a/e/o（es-2）7 条。同一行里的场景文本、热词标注文本和热词列表一起改；其余字段、录音清单和音频照旧，引用原版本的产物
- `ts_scene_pool@es-v1-20261108`：西班牙语 TS 场景池的开工占位，已完成：按版本正式登记在 catalog/ts_scene_pool_es.yaml（es-near / es-alt-twins / es-hard / es-handover / es-solo-20261109 及各自的 -punchw-20261109）。目标与他人都取 Common Voice es（他人一半无口音标注的 CV es 说话人）；MLS es 没有 ≤8 s 的句子，不进场景
- `ts_scene_pool@handover-20261021`：交接场景：目标说一句、另一个说话人说一句，前后不重叠、先后随机（alternate，同一注册与转写口径），每句 1–6 秒，注册取同一说话人另一句 2.5–8 秒；另一个说话人一半取目标的近邻声音（speaker-neighbors-20261016，ERes2NetV2 前 10 名，labels.hard_cosine），一半随机。约 30% 是缺席孪生：同两句话，注册人换成另一个人（一半取目标近邻，labels.twin_enrollment），两句都成为干扰人、转写为空，同一对共用 labels.pair。用来补其他场景池缺的“目标 + 仅 1 个他人”轮流场景（alternate 至少 2 个他人，solo 没有他人）：ts-asr-benchmark@v9 的 handover-* 子集里模型约 15% 整条不出字
- `ts_scene_pool@handover-20261021-punchw-20261102-final-v4-20261127`：ts_scene_pool@handover-20261021-punchw-20261102 的训练文本终版 v4：在 ts_scene_pool@handover-20261021-punchw-20261102-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）5,160 条，value 2,797 处、digits 1,024 处、decimal 658 处、date 439 处、percent 228 处、latin 164 处、time 58 处；其中 256 条只改了热词（热词表里不在 target 中的词各自按规则 9 转换），按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@handover-20261021-punchw2-20261102-final-v1-20261120`：ts_scene_pool@handover-20261021-punchw2-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_scene_pool@handover-20261021-punchw2-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@hard-20261016`：相近声音多句场景：目标缺席且相近声音在场（absent，转写为空）或目标与相近声音同时说话（present）。相近说话人取 ERes2NetV2 说话人向量余弦最近邻前 10 名之一（按排名，不设阈值），邻居表在 source/speaker-neighbors-20261016
- `ts_scene_pool@hard-20261016-punchw-20261102-final-v4-20261127`：ts_scene_pool@hard-20261016-punchw-20261102 的训练文本终版 v4：在 ts_scene_pool@hard-20261016-punchw-20261102-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）4,260 条，value 1,677 处、digits 622 处、decimal 415 处、date 248 处、percent 117 处、latin 75 处、time 63 处；其中 1,405 条只改了热词（热词表里不在 target 中的词各自按规则 9 转换），按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@hard-20261016-punchw2-20261102-final-v1-20261120`：ts_scene_pool@hard-20261016-punchw2-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_scene_pool@hard-20261016-punchw2-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@hard-twins-20261026`：hard-20261016 的带孪生版：AISHELL-2 / LibriSpeech 目标的 alternate/burst/short 在场场景，他人之一是目标的相近声音（speaker-neighbors-20261016，ERes2NetV2 最近邻前 10 名之一），每个在场场景后跟一条孪生样本（同一场景换成另一个人注册，一半是目标的另一个相近声音，目标为空），缺席 50%；注册音频不选与目标同一句的话。起因：原 hard 池的缺席场景是单独的场景、没有短句，也不是某个在场场景的孪生，是最后一类没有孪生的场景；048 avg3 在带孪生的场景类别上都好于 10.21 版本，难缺席划分的误输出仍持平或偏高（abs 3.4 对 3.0、realreg 1.6 对 0.8、短片段 11.1 对 10.5）
- `ts_scene_pool@id-1spk-v1-20261203`：印尼语单人 TS-ASR 记录（对应阿语 ar-1spk-v1-20261129，供 online_mix 在线混音）：目标是 gigaspeech2_id 或 common_voice_id @id-train-v1-20261203 train 一句（清洗通过、训练文本与热词），注册是同一人的另一句（≥1.5 s，固定种子；GigaSpeech 2 id 的“同一人”是同一说话人标签）。目标侧说话人与印尼语场景池相同（见 ts_scene_pool/source/id-voice-identities-20261203 的对半分），目标只取 GigaSpeech 2 id（CV 只有 4 人，不作目标），定额 40,000 条平均分给目标侧标签（每个标签约 4.0 条），每条写 labels.target_source；另一侧不作目标，目标不会和干扰人是同一人。40,000 条、9,998 个目标标签、目标 44.0 h，15,463 条带热词。印尼语评测集说话人不在 train。生成脚本 scripts/ts_robust/build_ts_1spk_es.py --language id --identities。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与印尼语评测句相同）没有命中
- `ts_scene_pool@id-alt-twins-20261203`：id-alt-twins-20261203：alternate/burst/short 轮流与插话场景，约 30% 缺席孪生（一半近邻注册）。印尼语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人只取 gigaspeech2_id@id-train-v1-20261203 train（清洗通过的 1–8 秒句子），每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/id-voice-identities-20261203（ar_voice_identities.py --language id，ERes2NetV2）：GigaSpeech 2 id 没有说话人标签，一个视频算一个标签（<tar>-<video>），每个视频取 16 段、只留其主声音（段与段余弦 ≥0.6 的 leader 聚类中最大的一簇），所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），19,933 个标签得到 2,398 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与印尼语评测说话人余弦 ≥0.8 的标签剔除（0 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；common_voice_id train 只有 4 人，不作目标，全部只作干扰人；GigaSpeech 2 id 9,998 个标签在目标侧、9,935 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除印尼语评测集说话人与评测句。40,000 条，目标在场 69.9%；目标来源 gigaspeech2_id 40,000。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与印尼语评测句相同）没有命中
- `ts_scene_pool@id-alt-twins-20261203-punchw-20261203`：ts_scene_pool@id-alt-twins-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 id-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（gigaspeech2_id / common_voice_id @id-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。40,000 条，带目标热词 10,901，带他人热词 34,191。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与印尼语评测句相同）没有命中
- `ts_scene_pool@id-handover-20261203`：id-handover-20261203：交接场景：目标与另一人各说一句、先后不重叠（一半另一人取目标近邻），约 30% 缺席孪生。印尼语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人只取 gigaspeech2_id@id-train-v1-20261203 train（清洗通过的 1–8 秒句子），每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/id-voice-identities-20261203（ar_voice_identities.py --language id，ERes2NetV2）：GigaSpeech 2 id 没有说话人标签，一个视频算一个标签（<tar>-<video>），每个视频取 16 段、只留其主声音（段与段余弦 ≥0.6 的 leader 聚类中最大的一簇），所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），19,933 个标签得到 2,398 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与印尼语评测说话人余弦 ≥0.8 的标签剔除（0 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；common_voice_id train 只有 4 人，不作目标，全部只作干扰人；GigaSpeech 2 id 9,998 个标签在目标侧、9,935 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除印尼语评测集说话人与评测句。20,000 条，目标在场 70.1%；目标来源 gigaspeech2_id 20,000。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与印尼语评测句相同）没有命中
- `ts_scene_pool@id-handover-20261203-punchw-20261203`：ts_scene_pool@id-handover-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 id-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（gigaspeech2_id / common_voice_id @id-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。20,000 条，带目标热词 5,174，带他人热词 8,709。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与印尼语评测句相同）没有命中
- `ts_scene_pool@id-hard-20261203`：id-hard-20261203：相近声音场景：他人之一是目标 ERes2NetV2 最近邻前 10 名之一，约 55% 目标缺席（转写为空）。印尼语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人只取 gigaspeech2_id@id-train-v1-20261203 train（清洗通过的 1–8 秒句子），每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/id-voice-identities-20261203（ar_voice_identities.py --language id，ERes2NetV2）：GigaSpeech 2 id 没有说话人标签，一个视频算一个标签（<tar>-<video>），每个视频取 16 段、只留其主声音（段与段余弦 ≥0.6 的 leader 聚类中最大的一簇），所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），19,933 个标签得到 2,398 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与印尼语评测说话人余弦 ≥0.8 的标签剔除（0 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；common_voice_id train 只有 4 人，不作目标，全部只作干扰人；GigaSpeech 2 id 9,998 个标签在目标侧、9,935 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除印尼语评测集说话人与评测句。25,000 条，目标在场 45.0%；目标来源 gigaspeech2_id 25,000。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与印尼语评测句相同）没有命中
- `ts_scene_pool@id-hard-20261203-punchw-20261203`：ts_scene_pool@id-hard-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 id-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（gigaspeech2_id / common_voice_id @id-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。25,000 条，带目标热词 4,447，带他人热词 21,789。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与印尼语评测句相同）没有命中
- `ts_scene_pool@id-near-20261203`：id-near-20261203：多句场景（目标说 2–5 句，1–4 个他人各一条轨道），约 30% 缺席孪生（同一场景换人注册，一半取目标近邻，转写为空）。印尼语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人只取 gigaspeech2_id@id-train-v1-20261203 train（清洗通过的 1–8 秒句子），每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/id-voice-identities-20261203（ar_voice_identities.py --language id，ERes2NetV2）：GigaSpeech 2 id 没有说话人标签，一个视频算一个标签（<tar>-<video>），每个视频取 16 段、只留其主声音（段与段余弦 ≥0.6 的 leader 聚类中最大的一簇），所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），19,933 个标签得到 2,398 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与印尼语评测说话人余弦 ≥0.8 的标签剔除（0 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；common_voice_id train 只有 4 人，不作目标，全部只作干扰人；GigaSpeech 2 id 9,998 个标签在目标侧、9,935 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除印尼语评测集说话人与评测句。60,000 条，目标在场 70.0%；目标来源 gigaspeech2_id 60,000。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与印尼语评测句相同）没有命中
- `ts_scene_pool@id-near-20261203-punchw-20261203`：ts_scene_pool@id-near-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 id-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（gigaspeech2_id / common_voice_id @id-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。60,000 条，带目标热词 27,920，带他人热词 53,846。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与印尼语评测句相同）没有命中
- `ts_scene_pool@id-solo-20261203`：id-solo-20261203：短句单人场景：目标单独说一句 1–3.5 秒的话，没有其他说话人，约 30% 缺席孪生（一半近邻注册）。印尼语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人只取 gigaspeech2_id@id-train-v1-20261203 train（清洗通过的 1–8 秒句子），每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/id-voice-identities-20261203（ar_voice_identities.py --language id，ERes2NetV2）：GigaSpeech 2 id 没有说话人标签，一个视频算一个标签（<tar>-<video>），每个视频取 16 段、只留其主声音（段与段余弦 ≥0.6 的 leader 聚类中最大的一簇），所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），19,933 个标签得到 2,398 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与印尼语评测说话人余弦 ≥0.8 的标签剔除（0 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；common_voice_id train 只有 4 人，不作目标，全部只作干扰人；GigaSpeech 2 id 9,998 个标签在目标侧、9,935 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除印尼语评测集说话人与评测句。30,000 条，目标在场 70.0%；目标来源 gigaspeech2_id 30,000。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与印尼语评测句相同）没有命中
- `ts_scene_pool@id-solo-20261203-punchw-20261203`：ts_scene_pool@id-solo-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 id-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（gigaspeech2_id / common_voice_id @id-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。30,000 条，带目标热词 6,075，带他人热词 2,604。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与印尼语评测句相同）没有命中
- `ts_scene_pool@ja-1spk-v1-20261203`：日语单人 TS-ASR 记录（对应阿语 ar-1spk-v1-20261129，供 online_mix 在线混音）：目标是 emilia2 或 common_voice_ja @ja-train-v1-20261203 train 一句（清洗通过、训练文本与热词），注册是同一人的另一句（≥1.5 s，固定种子；Emilia2 的“同一人”是同一说话人标签）。目标侧说话人与日语场景池相同（见 ts_scene_pool/source/ja-voice-identities-20261203 的对半分），目标来源按 Emilia2 0.7 / CV 0.3 定额：Emilia2 15,542 条、CV 6,668 条，每条写 labels.target_source；另一侧不作目标，目标不会和干扰人是同一人。22,210 条、15,836 个目标标签、目标 22.6 h，5,795 条带热词。日语评测集说话人不在 train。生成脚本 scripts/ts_robust/build_ts_1spk_es.py --language ja --identities。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与日语评测句相同）没有命中
- `ts_scene_pool@ja-alt-twins-20261203`：ja-alt-twins-20261203：alternate/burst/short 轮流与插话场景，约 30% 缺席孪生（一半近邻注册）。日语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人取 emilia2@ja-train-v1-20261203 与 common_voice_ja@ja-train-v1-20261203 train（清洗通过的 1–8 秒句子），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ja-voice-identities-20261203（ar_voice_identities.py --language ja，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），40,823 个标签得到 10,785 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与日语评测说话人余弦 ≥0.8 的标签剔除（33 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；含 CV 说话人的声音先单独对半分：CV 294 人作目标，287 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 20,383 个标签在目标侧、19,826 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除日语评测集说话人与评测句。40,000 条，目标在场 70.1%；目标来源 emilia2 29,274、common_voice_ja 10,726。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与日语评测句相同）没有命中
- `ts_scene_pool@ja-alt-twins-20261203-punchw-20261203`：ts_scene_pool@ja-alt-twins-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 ja-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ja @ja-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。40,000 条，带目标热词 6,811，带他人热词 29,271。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与日语评测句相同）没有命中
- `ts_scene_pool@ja-handover-20261203`：ja-handover-20261203：交接场景：目标与另一人各说一句、先后不重叠（一半另一人取目标近邻），约 30% 缺席孪生。日语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人取 emilia2@ja-train-v1-20261203 与 common_voice_ja@ja-train-v1-20261203 train（清洗通过的 1–8 秒句子），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ja-voice-identities-20261203（ar_voice_identities.py --language ja，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），40,823 个标签得到 10,785 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与日语评测说话人余弦 ≥0.8 的标签剔除（33 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；含 CV 说话人的声音先单独对半分：CV 294 人作目标，287 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 20,383 个标签在目标侧、19,826 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除日语评测集说话人与评测句。20,000 条，目标在场 70.2%；目标来源 emilia2 14,584、common_voice_ja 5,416。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与日语评测句相同）没有命中
- `ts_scene_pool@ja-handover-20261203-punchw-20261203`：ts_scene_pool@ja-handover-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 ja-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ja @ja-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。20,000 条，带目标热词 3,157，带他人热词 5,539。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与日语评测句相同）没有命中
- `ts_scene_pool@ja-hard-20261203`：ja-hard-20261203：相近声音场景：他人之一是目标 ERes2NetV2 最近邻前 10 名之一，约 55% 目标缺席（转写为空）。日语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人取 emilia2@ja-train-v1-20261203 与 common_voice_ja@ja-train-v1-20261203 train（清洗通过的 1–8 秒句子），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ja-voice-identities-20261203（ar_voice_identities.py --language ja，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），40,823 个标签得到 10,785 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与日语评测说话人余弦 ≥0.8 的标签剔除（33 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；含 CV 说话人的声音先单独对半分：CV 294 人作目标，287 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 20,383 个标签在目标侧、19,826 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除日语评测集说话人与评测句。25,000 条，目标在场 45.5%；目标来源 emilia2 17,556、common_voice_ja 7,444。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与日语评测句相同）没有命中
- `ts_scene_pool@ja-hard-20261203-punchw-20261203`：ts_scene_pool@ja-hard-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 ja-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ja @ja-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。25,000 条，带目标热词 2,741，带他人热词 18,809。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与日语评测句相同）没有命中
- `ts_scene_pool@ja-near-20261203`：ja-near-20261203：多句场景（目标说 2–5 句，1–4 个他人各一条轨道），约 30% 缺席孪生（同一场景换人注册，一半取目标近邻，转写为空）。日语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人取 emilia2@ja-train-v1-20261203 与 common_voice_ja@ja-train-v1-20261203 train（清洗通过的 1–8 秒句子），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ja-voice-identities-20261203（ar_voice_identities.py --language ja，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），40,823 个标签得到 10,785 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与日语评测说话人余弦 ≥0.8 的标签剔除（33 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；含 CV 说话人的声音先单独对半分：CV 294 人作目标，287 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 20,383 个标签在目标侧、19,826 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除日语评测集说话人与评测句。60,000 条，目标在场 69.9%；目标来源 emilia2 44,165、common_voice_ja 15,835。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与日语评测句相同）没有命中
- `ts_scene_pool@ja-near-20261203-punchw-20261203`：ts_scene_pool@ja-near-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 ja-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ja @ja-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。60,000 条，带目标热词 20,361，带他人热词 47,501。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与日语评测句相同）没有命中
- `ts_scene_pool@ja-solo-20261203`：ja-solo-20261203：短句单人场景：目标单独说一句 1–3.5 秒的话，没有其他说话人，约 30% 缺席孪生（一半近邻注册）。日语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人取 emilia2@ja-train-v1-20261203 与 common_voice_ja@ja-train-v1-20261203 train（清洗通过的 1–8 秒句子），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ja-voice-identities-20261203（ar_voice_identities.py --language ja，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），40,823 个标签得到 10,785 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与日语评测说话人余弦 ≥0.8 的标签剔除（33 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；含 CV 说话人的声音先单独对半分：CV 294 人作目标，287 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 20,383 个标签在目标侧、19,826 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除日语评测集说话人与评测句。30,000 条，目标在场 69.9%；目标来源 emilia2 21,795、common_voice_ja 8,205。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与日语评测句相同）没有命中
- `ts_scene_pool@ja-solo-20261203-punchw-20261203`：ts_scene_pool@ja-solo-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 ja-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ja @ja-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。30,000 条，带目标热词 4,156，带他人热词 1,782。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与日语评测句相同）没有命中
- `ts_scene_pool@ko-1spk-v1-20261203`：韩语单人 TS-ASR 记录（对应阿语 ar-1spk-v1-20261129，供 online_mix 在线混音）：目标是 emilia2 或 common_voice_ko @ko-train-v1-20261203 train 一句（清洗通过、训练文本与热词），注册是同一人的另一句（≥1.5 s，固定种子；Emilia2 的“同一人”是同一说话人标签）。目标侧说话人与韩语场景池相同（见 ts_scene_pool/source/ko-voice-identities-20261203 的对半分），目标只取 Emilia2（CV 只有 4 人，不作目标），定额 40,000 条平均分给目标侧标签（每个标签约 4.3 条），每条写 labels.target_source；另一侧不作目标，目标不会和干扰人是同一人。39,947 条、9,258 个目标标签、目标 37.0 h，9,523 条带热词。韩语评测集说话人不在 train。生成脚本 scripts/ts_robust/build_ts_1spk_es.py --language ko --identities。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与韩语评测句相同）没有命中
- `ts_scene_pool@ko-alt-twins-20261203`：ko-alt-twins-20261203：alternate/burst/short 轮流与插话场景，约 30% 缺席孪生（一半近邻注册）。韩语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人只取 emilia2@ko-train-v1-20261203 train（清洗通过的 1–8 秒句子），每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ko-voice-identities-20261203（ar_voice_identities.py --language ko，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），18,511 个标签得到 6,601 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与韩语评测说话人余弦 ≥0.8 的标签剔除（0 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；common_voice_ko train 只有 4 人，不作目标，全部只作干扰人；Emilia2 9,268 个标签在目标侧、9,239 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除韩语评测集说话人与评测句。40,000 条，目标在场 70.1%；目标来源 emilia2 40,000。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与韩语评测句相同）没有命中
- `ts_scene_pool@ko-alt-twins-20261203-punchw-20261203`：ts_scene_pool@ko-alt-twins-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 ko-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ko @ko-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。40,000 条，带目标热词 7,028，带他人热词 29,220。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与韩语评测句相同）没有命中
- `ts_scene_pool@ko-handover-20261203`：ko-handover-20261203：交接场景：目标与另一人各说一句、先后不重叠（一半另一人取目标近邻），约 30% 缺席孪生。韩语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人只取 emilia2@ko-train-v1-20261203 train（清洗通过的 1–8 秒句子），每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ko-voice-identities-20261203（ar_voice_identities.py --language ko，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），18,511 个标签得到 6,601 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与韩语评测说话人余弦 ≥0.8 的标签剔除（0 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；common_voice_ko train 只有 4 人，不作目标，全部只作干扰人；Emilia2 9,268 个标签在目标侧、9,239 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除韩语评测集说话人与评测句。20,000 条，目标在场 69.9%；目标来源 emilia2 20,000。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与韩语评测句相同）没有命中
- `ts_scene_pool@ko-handover-20261203-punchw-20261203`：ts_scene_pool@ko-handover-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 ko-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ko @ko-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。20,000 条，带目标热词 3,206，带他人热词 5,488。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与韩语评测句相同）没有命中
- `ts_scene_pool@ko-hard-20261203`：ko-hard-20261203：相近声音场景：他人之一是目标 ERes2NetV2 最近邻前 10 名之一，约 55% 目标缺席（转写为空）。韩语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人只取 emilia2@ko-train-v1-20261203 train（清洗通过的 1–8 秒句子），每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ko-voice-identities-20261203（ar_voice_identities.py --language ko，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），18,511 个标签得到 6,601 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与韩语评测说话人余弦 ≥0.8 的标签剔除（0 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；common_voice_ko train 只有 4 人，不作目标，全部只作干扰人；Emilia2 9,268 个标签在目标侧、9,239 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除韩语评测集说话人与评测句。25,000 条，目标在场 45.0%；目标来源 emilia2 25,000。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与韩语评测句相同）没有命中
- `ts_scene_pool@ko-hard-20261203-punchw-20261203`：ts_scene_pool@ko-hard-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 ko-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ko @ko-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。25,000 条，带目标热词 2,762，带他人热词 18,709。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与韩语评测句相同）没有命中
- `ts_scene_pool@ko-near-20261203`：ko-near-20261203：多句场景（目标说 2–5 句，1–4 个他人各一条轨道），约 30% 缺席孪生（同一场景换人注册，一半取目标近邻，转写为空）。韩语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人只取 emilia2@ko-train-v1-20261203 train（清洗通过的 1–8 秒句子），每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ko-voice-identities-20261203（ar_voice_identities.py --language ko，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），18,511 个标签得到 6,601 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与韩语评测说话人余弦 ≥0.8 的标签剔除（0 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；common_voice_ko train 只有 4 人，不作目标，全部只作干扰人；Emilia2 9,268 个标签在目标侧、9,239 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除韩语评测集说话人与评测句。60,000 条，目标在场 70.0%；目标来源 emilia2 60,000。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与韩语评测句相同）没有命中
- `ts_scene_pool@ko-near-20261203-punchw-20261203`：ts_scene_pool@ko-near-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 ko-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ko @ko-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。60,000 条，带目标热词 21,232，带他人热词 47,535。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与韩语评测句相同）没有命中
- `ts_scene_pool@ko-solo-20261203`：ko-solo-20261203：短句单人场景：目标单独说一句 1–3.5 秒的话，没有其他说话人，约 30% 缺席孪生（一半近邻注册）。韩语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人只取 emilia2@ko-train-v1-20261203 train（清洗通过的 1–8 秒句子），每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ko-voice-identities-20261203（ar_voice_identities.py --language ko，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），18,511 个标签得到 6,601 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与韩语评测说话人余弦 ≥0.8 的标签剔除（0 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；common_voice_ko train 只有 4 人，不作目标，全部只作干扰人；Emilia2 9,268 个标签在目标侧、9,239 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除韩语评测集说话人与评测句。30,000 条，目标在场 70.3%；目标来源 emilia2 30,000。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与韩语评测句相同）没有命中
- `ts_scene_pool@ko-solo-20261203-punchw-20261203`：ts_scene_pool@ko-solo-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 ko-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ko @ko-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。30,000 条，带目标热词 3,935，带他人热词 1,658。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与韩语评测句相同）没有命中
- `ts_scene_pool@magicdata-20261023`：MagicData 多句场景（multi 同款 full 模式，目标说 2–5 句、1–4 个他人各有自己的轨道）：目标人取自 MagicData train（手机录制的朗读，1017 人，实际用到 1013 人），注册取同一人另一句 2.5–8 秒；他人一半 MagicData、一半 AISHELL-2。约 30% 是缺席孪生：同一场景，注册换成另一位 MagicData 说话人，目标的话成为干扰、转写为空，同一对共用 labels.pair。MagicData 测试集 73% 的句子在训练集里出现过，训练集中与测试集同文本的 49191 句已剔除。用来补训练里没有的 MagicData 目标人：ts-asr-benchmark@v12 上只留目标一人说话时，10.21 版本对 MagicData 目标的 TS 字错率 14.5%（同句普通识别 1.7%），AISHELL-1/2/3 目标与普通识别持平
- `ts_scene_pool@magicdata-alt-20261023`：v2-20261016 的 MagicData 版：alternate（轮流不重叠）、burst、short 三种场景，全部在场，目标人取自 MagicData train 1017 人，他人一半 MagicData、一半 AISHELL-2，剔除与测试集同文本的句子。041 在 ts-asr-benchmark@v12 上对 KeSpeech、MagicData 目标把前后紧挨着、不重叠的另一个人也转写进来（交接 15–28%、轮流 18%），而这两个语料库此前只有重叠的 full 场景池，AISHELL-2 目标另有 v2-20261016、hard-20261016、handover-20261021 三个轮流场景池
- `ts_scene_pool@magicdata-alt-twins-20261024`：magicdata-alt-20261023 的同配方带孪生版：MagicData 目标的 alternate/burst/short 场景，30% 为孪生样本（换成另一个 MagicData 人注册，一半是 speaker-neighbors-20261023 的相近声音，目标为空）。起因：轮流说话场景在训练里几乎只有在场（v2-20261016、xsession-alt-20261023、magicdata-alt-20261023 没有缺席样本，hard 池的缺席只有交替 / 插话、没有短句），模型学成“其中总有一个是目标”；换成同池另一个人注册后，044@5000 在 xsession-alt 场景仍转写 43%（短句 65%），10.21 版本在 v2 场景 17%，带孪生的多人重叠池 4–8%；ts-asr-benchmark@v12 上 KeSpeech 注册人缺席误输出 2.6% → 17.8%
- `ts_scene_pool@magicdata-alt-twins-20261024-punchw-20261102-final-v4-20261127`：ts_scene_pool@magicdata-alt-twins-20261024-punchw-20261102 的训练文本终版 v4：在 ts_scene_pool@magicdata-alt-twins-20261024-punchw-20261102-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）2,645 条，value 855 处、time 475 处、digits 48 处、date 45 处、percent 3 处、decimal 3 处；其中 1,363 条只改了热词（热词表里不在 target 中的词各自按规则 9 转换），按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@magicdata-handover-20261023`：handover-20261021 的 MagicData 版：目标与另一人各说一句、先后不重叠，剔除与测试集同文本的句子；一半插话人取目标的相近声音（speaker-neighbors-20261023，ERes2NetV2 最近邻前 10 名之一），约 30% 缺席孪生（同样两句、注册换人，一半取近邻）。041 在 ts-asr-benchmark@v12 上对 KeSpeech、MagicData 目标把前后紧挨着、不重叠的另一个人也转写进来（交接 15–28%、轮流 18%），而这两个语料库此前只有重叠的 full 场景池，AISHELL-2 目标另有 v2-20261016、hard-20261016、handover-20261021 三个轮流场景池
- `ts_scene_pool@magicdata-handover-20261023-punchw-20261102-final-v4-20261127`：ts_scene_pool@magicdata-handover-20261023-punchw-20261102 的训练文本终版 v4：在 ts_scene_pool@magicdata-handover-20261023-punchw-20261102-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）1,048 条，value 616 处、time 336 处、digits 33 处、date 24 处、latin 1 处、percent 1 处、decimal 1 处；其中 112 条只改了热词（热词表里不在 target 中的词各自按规则 9 转换），按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@magicdata-hard-20261023`：hard-20261016 的 MagicData 版：alternate/burst/short 场景，他人之一是目标的相近声音（speaker-neighbors-20261023，ERes2NetV2 最近邻前 10 名之一），55% 目标缺席（转写为空），剔除与测试集同文本的句子。042 加上 *-alt-20261023（全部在场）后，ts-asr-benchmark@v12 上注册 KeSpeech、MagicData 说话人的缺席样本误输出从 5.2% / 2.4%（041@10000）升到 13.0% / 7.6%（042@5000），多为转写了同语料库的他人；AISHELL-2 目标的轮流场景另有 hard-20261016（55% 缺席、近似声音在场）平衡，这两个语料库没有
- `ts_scene_pool@magicdata-hard-20261023-punchw-20261102-final-v4-20261127`：ts_scene_pool@magicdata-hard-20261023-punchw-20261102 的训练文本终版 v4：在 ts_scene_pool@magicdata-hard-20261023-punchw-20261102-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）1,447 条，value 371 处、time 194 处、digits 20 处、date 20 处、latin 1 处；其中 901 条只改了热词（热词表里不在 target 中的词各自按规则 9 转换），按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@magicdata-hard-twins-20261026`：magicdata-hard-20261023 的带孪生版：MagicData 目标的 alternate/burst/short 在场场景，他人之一是目标的相近声音（speaker-neighbors-20261023，ERes2NetV2 最近邻前 10 名之一），每个在场场景后跟一条孪生样本（同一场景换成另一个 MagicData 人注册，一半是目标的另一个相近声音，目标为空），缺席 50%；剔除与测试集同文本的句子。起因同 xsession-hard-twins-20261026：原 hard 池的缺席场景不是在场场景的孪生、没有短句，是最后一类没有孪生的场景
- `ts_scene_pool@magicdata-near-20261023`：magicdata-20261023 的相近声音版：同样的 MagicData 多句场景（目标人取自 MagicData train 1017 人，他人一半 MagicData、一半 AISHELL-2，剔除与测试集同文本的句子），约 30% 缺席孪生中一半的注册人取目标的相近声音（speaker-neighbors-20261023，ERes2NetV2 余弦最近邻前 10 名之一，候选限于 MagicData 与 AISHELL-2；labels.twin_enrollment=near），另一半随机。原版的孪生全是随机说话人（余弦中位数 0.12），040 在 ts-asr-benchmark@v12 上对 MagicData 目标碰上 MagicData 插话人时连带转写的比例从 1.2% 升到 16.9%
- `ts_scene_pool@magicdata-near-20261023-punchw-20261102-final-v4-20261127`：ts_scene_pool@magicdata-near-20261023-punchw-20261102 的训练文本终版 v4：在 ts_scene_pool@magicdata-near-20261023-punchw-20261102-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）7,508 条，value 3,667 处、time 2,081 处、digits 200 处、date 128 处、decimal 5 处、percent 3 处；其中 2,154 条只改了热词（热词表里不在 target 中的词各自按规则 9 转换），按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@multi-20261017`：多句目标场景（full）：目标说 2–5 句，与 1–4 个其他说话人各自按自己的间隔并行说话（间隔范围写在记录里）；约 26% 的记录是缺席孪生——同一批语句和时间线，注册人换成场景外的另一个人（一半是目标的近邻声音），目标为空，同一对共用 labels.pair。对应 ts_asr_benchmark 的基础场景（目标几句被别人打断或盖住）
- `ts_scene_pool@multi-20261017-punchw-20261102-final-v4-20261127`：ts_scene_pool@multi-20261017-punchw-20261102 的训练文本终版 v4：在 ts_scene_pool@multi-20261017-punchw-20261102-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）39,709 条，value 25,653 处、digits 9,892 处、decimal 5,777 处、date 4,253 处、percent 2,128 处、latin 1,524 处、time 621 处；其中 3,109 条只改了热词（热词表里不在 target 中的词各自按规则 9 转换），按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@multi-20261017-punchw2-20261102-final-v1-20261120`：ts_scene_pool@multi-20261017-punchw2-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_scene_pool@multi-20261017-punchw2-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@multi-20261018`：多句目标场景（full）放大版：与 multi-20261017 同一生成方式，规模翻倍（zh 24 万、en 8 万）；目标说 2–5 句，与 1–4 个其他说话人各自按自己的间隔并行说话；约 26% 的记录是缺席孪生——同一批语句和时间线，注册人换成场景外的另一个人（一半是目标的近邻声音），目标为空，同一对共用 labels.pair。用于降低训练里同一批场景的重复次数
- `ts_scene_pool@pt-1spk-v1-20261117`：葡萄牙语单人 TS-ASR 记录（对应西语 es-1spk-v2-20261110，供 online_mix 在线混音）：目标是 common_voice_pt@pt-train-v1-20261117 train 一句（清洗通过、书面文本与热词），注册是同一人的另一句（≥1.5 s，固定种子）。目标说话人与葡语场景池相同（pt_target_speakers 的 188 人，CV pt 口音标注太少，按说话人对半分）；其余 525 人只作干扰人（ts_interference_pool@pt-v1-20261117），目标不会和干扰人是同一人，CV 的声音也不永远是目标（西语 v70 的错误）。42,009 条、188 个目标说话人、目标 48.1 h，13,108 条带热词。CV 27.0 pt dev / test 说话人不在 train。生成脚本 scripts/ts_robust/build_ts_1spk_es.py --language pt
- `ts_scene_pool@pt-1spk-v2-20261129`：葡萄牙语单人 TS-ASR 记录第二版（对应阿语 ar-1spk-v1-20261129，供 online_mix 在线混音）：目标是 emilia2@pt-train-v2-20261129 或 common_voice_pt@pt-train-v1-20261117 train 一句（清洗通过、书面文本与热词），注册是同一人的另一句（≥1.5 s，固定种子；Emilia2 的“同一人”是同一说话人标签）。目标侧说话人与 pt-*-v2-20261129 场景池相同（见 pt-voice-identities-20261129 的对半分），目标来源保持 Emilia2 0.7 / CV 0.3：Emilia2 目标标签的保留句不够定额（每个标签 5–10 句，全部用上），CV 压到 Emilia2 条数的 3/7，均摊到 175 个 CV 目标人（每人最多 52 条）；Emilia2 17,142 条、CV 7,371 条，每条写 labels.target_source；另一侧（含 CV 只作干扰人的说话人）不作目标，目标不会和干扰人是同一人。24,513 条、2,012 个目标标签、目标 24.2 h，5,451 条带热词。CV 27.0 pt dev/test 说话人不在 train，CV 目标句不含葡语测试句。pt-1spk-v1-20261117 不变。生成脚本 scripts/ts_robust/build_ts_1spk_es.py --language pt --identities。评测隔离（ts_eval_isolation.py，规则同 pt-train-v2：open-audio-llm PR #175，6 词及以上的评测参考句，目标或其中一句相同）没有命中
- `ts_scene_pool@pt-alt-twins-20261117`：pt-alt-twins-20261117：alternate/burst/short 轮流与插话场景，约 30% 缺席孪生（一半近邻注册）。葡语版的西语同名场景池（es-*-20261109，同一构建脚本、参数与条数）。目标与他人都取 Common Voice pt train（common_voice_pt@pt-train-v1-20261117，清洗通过的句子、原文书面文本；MLS pt 几乎没有 ≤8 s 的句子，不进场景）。CV pt train 只有 713 人、113 人答了口音（够 6 句的 51 人），不能像西语那样按口音定目标，改为按说话人对半分（build_ts_scene_pool.pt_target_speakers）：够 6 句 1–8 秒的 377 人按句数排序两两配对，每对 sha256 较小者作目标，共 188 个目标说话人（42,013 句）；他人一半取目标批、一半取另一半说话人（189 人）；不够 6 句的说话人和另一半一样只作干扰人（ts_interference_pool@pt-v1-20261117）。目标均匀抽取，没有 labels.accent。近邻表 speaker-neighbors-pt-split-20261117（ERes2NetV2）；剔除 CV 27.0 pt dev/test 说话人（葡语测试集所用）。 QC 见版本目录 qc.json（通过）
- `ts_scene_pool@pt-alt-twins-20261117-punchw-20261117`：ts_scene_pool@pt-alt-twins-20261117 的带标点 + 热词版本（同西语 -punchw-20261109），供 TS + 热词训练：目标文本本身是 CV pt 的书面句子（带标点、大小写），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（common_voice_pt@pt-train-v1-20261117 的 custom.hotwords：Qwen3.8-27B + amphiondata 热词提示词，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。40000 条，带目标热词 9668，带他人热词 31324
- `ts_scene_pool@pt-alt-twins-v2-20261129`：pt-alt-twins-v2-20261129：alternate/burst/short 轮流与插话场景，约 30% 缺席孪生（一半近邻注册）。葡语 TS 第二版，按阿语方案（ar-*-20261129，同一构建脚本、参数，条数同 pt-*-20261117）。目标与他人取 emilia2@pt-train-v2-20261129 train（清洗通过的 1–8 秒句子、pt-train-v2 书面文本）与 common_voice_pt@pt-train-v1-20261117 train（清洗通过的句子、原文书面文本），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/pt-voice-identities-20261129（ar_voice_identities.py --language pt，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），3,769 个标签（Emilia2 与 CV pt 说话人）得到 1,852 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与 CV 27.0 pt dev/test、MLS pt dev/test 说话人余弦 ≥0.8 的标签剔除（74 个，都是 CV pt train 说话人，含 eval_overlap@pt-voice-v1-20261129 的 71 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标），含 CV 说话人的声音先单独对半分：CV 175 人作目标，163 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 1,843 个标签在目标侧、1,549 个在另一侧。他人一半取目标侧、一半取另一侧；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。剔除 CV 27.0 pt dev/test、MLS pt dev/test 说话人（葡语测试集所用）；CV 目标句不含葡语测试句。pt-*-20261117（只用 CV pt）不变。40,000 条，目标在场 69.7%；目标来源 emilia2 28,205、common_voice_pt 11,795。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，规则同 pt-train-v2：open-audio-llm PR #175，6 词及以上的评测参考句，目标或其中一句相同）没有命中
- `ts_scene_pool@pt-alt-twins-v2-20261129-punchw-20261129`：ts_scene_pool@pt-alt-twins-v2-20261129 的带标点 + 热词版本（同 pt-*-20261117-punchw-20261117），供 TS + 热词训练：目标文本本身是书面文本（带标点、大小写），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2@pt-train-v2-20261129 与 common_voice_pt@pt-train-v1-20261117 的 custom.hotwords：Qwen3.8-27B + amphiondata 热词提示词，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。40,000 条，带目标热词 6,747，带他人热词 27,511。评测隔离（ts_eval_isolation.py，规则同 pt-train-v2：open-audio-llm PR #175，6 词及以上的评测参考句，目标或其中一句相同）没有命中
- `ts_scene_pool@pt-handover-20261117`：pt-handover-20261117：交接场景：目标与另一人各说一句、先后不重叠（一半另一人取目标近邻），约 30% 缺席孪生。葡语版的西语同名场景池（es-*-20261109，同一构建脚本、参数与条数）。目标与他人都取 Common Voice pt train（common_voice_pt@pt-train-v1-20261117，清洗通过的句子、原文书面文本；MLS pt 几乎没有 ≤8 s 的句子，不进场景）。CV pt train 只有 713 人、113 人答了口音（够 6 句的 51 人），不能像西语那样按口音定目标，改为按说话人对半分（build_ts_scene_pool.pt_target_speakers）：够 6 句 1–8 秒的 377 人按句数排序两两配对，每对 sha256 较小者作目标，共 188 个目标说话人（42,013 句）；他人一半取目标批、一半取另一半说话人（189 人）；不够 6 句的说话人和另一半一样只作干扰人（ts_interference_pool@pt-v1-20261117）。目标均匀抽取，没有 labels.accent。近邻表 speaker-neighbors-pt-split-20261117（ERes2NetV2）；剔除 CV 27.0 pt dev/test 说话人（葡语测试集所用）。 QC 见版本目录 qc.json（通过）
- `ts_scene_pool@pt-handover-20261117-punchw-20261117`：ts_scene_pool@pt-handover-20261117 的带标点 + 热词版本（同西语 -punchw-20261109），供 TS + 热词训练：目标文本本身是 CV pt 的书面句子（带标点、大小写），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（common_voice_pt@pt-train-v1-20261117 的 custom.hotwords：Qwen3.8-27B + amphiondata 热词提示词，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。20000 条，带目标热词 4277，带他人热词 7160
- `ts_scene_pool@pt-handover-v2-20261129`：pt-handover-v2-20261129：交接场景：目标与另一人各说一句、先后不重叠（一半另一人取目标近邻），约 30% 缺席孪生。葡语 TS 第二版，按阿语方案（ar-*-20261129，同一构建脚本、参数，条数同 pt-*-20261117）。目标与他人取 emilia2@pt-train-v2-20261129 train（清洗通过的 1–8 秒句子、pt-train-v2 书面文本）与 common_voice_pt@pt-train-v1-20261117 train（清洗通过的句子、原文书面文本），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/pt-voice-identities-20261129（ar_voice_identities.py --language pt，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），3,769 个标签（Emilia2 与 CV pt 说话人）得到 1,852 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与 CV 27.0 pt dev/test、MLS pt dev/test 说话人余弦 ≥0.8 的标签剔除（74 个，都是 CV pt train 说话人，含 eval_overlap@pt-voice-v1-20261129 的 71 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标），含 CV 说话人的声音先单独对半分：CV 175 人作目标，163 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 1,843 个标签在目标侧、1,549 个在另一侧。他人一半取目标侧、一半取另一侧；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。剔除 CV 27.0 pt dev/test、MLS pt dev/test 说话人（葡语测试集所用）；CV 目标句不含葡语测试句。pt-*-20261117（只用 CV pt）不变。20,000 条，目标在场 69.8%；目标来源 emilia2 14,066、common_voice_pt 5,934。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，规则同 pt-train-v2：open-audio-llm PR #175，6 词及以上的评测参考句，目标或其中一句相同）没有命中
- `ts_scene_pool@pt-handover-v2-20261129-punchw-20261129`：ts_scene_pool@pt-handover-v2-20261129 的带标点 + 热词版本（同 pt-*-20261117-punchw-20261117），供 TS + 热词训练：目标文本本身是书面文本（带标点、大小写），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2@pt-train-v2-20261129 与 common_voice_pt@pt-train-v1-20261117 的 custom.hotwords：Qwen3.8-27B + amphiondata 热词提示词，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。20,000 条，带目标热词 3,081，带他人热词 4,996。评测隔离（ts_eval_isolation.py，规则同 pt-train-v2：open-audio-llm PR #175，6 词及以上的评测参考句，目标或其中一句相同）没有命中
- `ts_scene_pool@pt-hard-20261117`：pt-hard-20261117：相近声音场景：他人之一是目标 ERes2NetV2 最近邻前 10 名之一，约 55% 目标缺席（转写为空）。葡语版的西语同名场景池（es-*-20261109，同一构建脚本、参数与条数）。目标与他人都取 Common Voice pt train（common_voice_pt@pt-train-v1-20261117，清洗通过的句子、原文书面文本；MLS pt 几乎没有 ≤8 s 的句子，不进场景）。CV pt train 只有 713 人、113 人答了口音（够 6 句的 51 人），不能像西语那样按口音定目标，改为按说话人对半分（build_ts_scene_pool.pt_target_speakers）：够 6 句 1–8 秒的 377 人按句数排序两两配对，每对 sha256 较小者作目标，共 188 个目标说话人（42,013 句）；他人一半取目标批、一半取另一半说话人（189 人）；不够 6 句的说话人和另一半一样只作干扰人（ts_interference_pool@pt-v1-20261117）。目标均匀抽取，没有 labels.accent。近邻表 speaker-neighbors-pt-split-20261117（ERes2NetV2）；剔除 CV 27.0 pt dev/test 说话人（葡语测试集所用）。 QC 见版本目录 qc.json（通过）
- `ts_scene_pool@pt-hard-20261117-punchw-20261117`：ts_scene_pool@pt-hard-20261117 的带标点 + 热词版本（同西语 -punchw-20261109），供 TS + 热词训练：目标文本本身是 CV pt 的书面句子（带标点、大小写），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（common_voice_pt@pt-train-v1-20261117 的 custom.hotwords：Qwen3.8-27B + amphiondata 热词提示词，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。25000 条，带目标热词 3913，带他人热词 19919
- `ts_scene_pool@pt-hard-v2-20261129`：pt-hard-v2-20261129：相近声音场景：他人之一是目标 ERes2NetV2 最近邻前 10 名之一，约 55% 目标缺席（转写为空）。葡语 TS 第二版，按阿语方案（ar-*-20261129，同一构建脚本、参数，条数同 pt-*-20261117）。目标与他人取 emilia2@pt-train-v2-20261129 train（清洗通过的 1–8 秒句子、pt-train-v2 书面文本）与 common_voice_pt@pt-train-v1-20261117 train（清洗通过的句子、原文书面文本），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/pt-voice-identities-20261129（ar_voice_identities.py --language pt，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），3,769 个标签（Emilia2 与 CV pt 说话人）得到 1,852 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与 CV 27.0 pt dev/test、MLS pt dev/test 说话人余弦 ≥0.8 的标签剔除（74 个，都是 CV pt train 说话人，含 eval_overlap@pt-voice-v1-20261129 的 71 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标），含 CV 说话人的声音先单独对半分：CV 175 人作目标，163 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 1,843 个标签在目标侧、1,549 个在另一侧。他人一半取目标侧、一半取另一侧；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。剔除 CV 27.0 pt dev/test、MLS pt dev/test 说话人（葡语测试集所用）；CV 目标句不含葡语测试句。pt-*-20261117（只用 CV pt）不变。25,000 条，目标在场 44.8%；目标来源 emilia2 17,720、common_voice_pt 7,280。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，规则同 pt-train-v2：open-audio-llm PR #175，6 词及以上的评测参考句，目标或其中一句相同）没有命中
- `ts_scene_pool@pt-hard-v2-20261129-punchw-20261129`：ts_scene_pool@pt-hard-v2-20261129 的带标点 + 热词版本（同 pt-*-20261117-punchw-20261117），供 TS + 热词训练：目标文本本身是书面文本（带标点、大小写），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2@pt-train-v2-20261129 与 common_voice_pt@pt-train-v1-20261117 的 custom.hotwords：Qwen3.8-27B + amphiondata 热词提示词，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。25,000 条，带目标热词 2,660，带他人热词 17,781。评测隔离（ts_eval_isolation.py，规则同 pt-train-v2：open-audio-llm PR #175，6 词及以上的评测参考句，目标或其中一句相同）没有命中
- `ts_scene_pool@pt-near-20261117`：pt-near-20261117：多句场景（目标说 2–5 句，1–4 个他人各一条轨道），约 30% 缺席孪生（同一场景换人注册，一半取目标近邻，转写为空）。葡语版的西语同名场景池（es-*-20261109，同一构建脚本、参数与条数）。目标与他人都取 Common Voice pt train（common_voice_pt@pt-train-v1-20261117，清洗通过的句子、原文书面文本；MLS pt 几乎没有 ≤8 s 的句子，不进场景）。CV pt train 只有 713 人、113 人答了口音（够 6 句的 51 人），不能像西语那样按口音定目标，改为按说话人对半分（build_ts_scene_pool.pt_target_speakers）：够 6 句 1–8 秒的 377 人按句数排序两两配对，每对 sha256 较小者作目标，共 188 个目标说话人（42,013 句）；他人一半取目标批、一半取另一半说话人（189 人）；不够 6 句的说话人和另一半一样只作干扰人（ts_interference_pool@pt-v1-20261117）。目标均匀抽取，没有 labels.accent。近邻表 speaker-neighbors-pt-split-20261117（ERes2NetV2）；剔除 CV 27.0 pt dev/test 说话人（葡语测试集所用）。 QC 见版本目录 qc.json（通过）
- `ts_scene_pool@pt-near-20261117-punchw-20261117`：ts_scene_pool@pt-near-20261117 的带标点 + 热词版本（同西语 -punchw-20261109），供 TS + 热词训练：目标文本本身是 CV pt 的书面句子（带标点、大小写），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（common_voice_pt@pt-train-v1-20261117 的 custom.hotwords：Qwen3.8-27B + amphiondata 热词提示词，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。60000 条，带目标热词 23471，带他人热词 48559
- `ts_scene_pool@pt-near-v2-20261129`：pt-near-v2-20261129：多句场景（目标说 2–5 句，1–4 个他人各一条轨道），约 30% 缺席孪生（同一场景换人注册，一半取目标近邻，转写为空）。葡语 TS 第二版，按阿语方案（ar-*-20261129，同一构建脚本、参数，条数同 pt-*-20261117）。目标与他人取 emilia2@pt-train-v2-20261129 train（清洗通过的 1–8 秒句子、pt-train-v2 书面文本）与 common_voice_pt@pt-train-v1-20261117 train（清洗通过的句子、原文书面文本），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/pt-voice-identities-20261129（ar_voice_identities.py --language pt，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），3,769 个标签（Emilia2 与 CV pt 说话人）得到 1,852 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与 CV 27.0 pt dev/test、MLS pt dev/test 说话人余弦 ≥0.8 的标签剔除（74 个，都是 CV pt train 说话人，含 eval_overlap@pt-voice-v1-20261129 的 71 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标），含 CV 说话人的声音先单独对半分：CV 175 人作目标，163 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 1,843 个标签在目标侧、1,549 个在另一侧。他人一半取目标侧、一半取另一侧；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。剔除 CV 27.0 pt dev/test、MLS pt dev/test 说话人（葡语测试集所用）；CV 目标句不含葡语测试句。pt-*-20261117（只用 CV pt）不变。60,000 条，目标在场 70.0%；目标来源 emilia2 42,659、common_voice_pt 17,341。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，规则同 pt-train-v2：open-audio-llm PR #175，6 词及以上的评测参考句，目标或其中一句相同）没有命中
- `ts_scene_pool@pt-near-v2-20261129-punchw-20261129`：ts_scene_pool@pt-near-v2-20261129 的带标点 + 热词版本（同 pt-*-20261117-punchw-20261117），供 TS + 热词训练：目标文本本身是书面文本（带标点、大小写），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2@pt-train-v2-20261129 与 common_voice_pt@pt-train-v1-20261117 的 custom.hotwords：Qwen3.8-27B + amphiondata 热词提示词，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。60,000 条，带目标热词 19,561，带他人热词 44,082。评测隔离（ts_eval_isolation.py，规则同 pt-train-v2：open-audio-llm PR #175，6 词及以上的评测参考句，目标或其中一句相同）没有命中
- `ts_scene_pool@pt-solo-20261117`：pt-solo-20261117：短句单人场景：目标单独说一句 1–3.5 秒的话，没有其他说话人，约 30% 缺席孪生（一半近邻注册）。葡语版的西语同名场景池（es-*-20261109，同一构建脚本、参数与条数）。目标与他人都取 Common Voice pt train（common_voice_pt@pt-train-v1-20261117，清洗通过的句子、原文书面文本；MLS pt 几乎没有 ≤8 s 的句子，不进场景）。CV pt train 只有 713 人、113 人答了口音（够 6 句的 51 人），不能像西语那样按口音定目标，改为按说话人对半分（build_ts_scene_pool.pt_target_speakers）：够 6 句 1–8 秒的 377 人按句数排序两两配对，每对 sha256 较小者作目标，共 188 个目标说话人（42,013 句）；他人一半取目标批、一半取另一半说话人（189 人）；不够 6 句的说话人和另一半一样只作干扰人（ts_interference_pool@pt-v1-20261117）。目标均匀抽取，没有 labels.accent。近邻表 speaker-neighbors-pt-split-20261117（ERes2NetV2）；剔除 CV 27.0 pt dev/test 说话人（葡语测试集所用）。 QC 见版本目录 qc.json（通过）
- `ts_scene_pool@pt-solo-20261117-punchw-20261117`：ts_scene_pool@pt-solo-20261117 的带标点 + 热词版本（同西语 -punchw-20261109），供 TS + 热词训练：目标文本本身是 CV pt 的书面句子（带标点、大小写），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（common_voice_pt@pt-train-v1-20261117 的 custom.hotwords：Qwen3.8-27B + amphiondata 热词提示词，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。30000 条，带目标热词 7654，带他人热词 3279
- `ts_scene_pool@pt-solo-v2-20261129`：pt-solo-v2-20261129：短句单人场景：目标单独说一句 1–3.5 秒的话，没有其他说话人，约 30% 缺席孪生（一半近邻注册）。葡语 TS 第二版，按阿语方案（ar-*-20261129，同一构建脚本、参数，条数同 pt-*-20261117）。目标与他人取 emilia2@pt-train-v2-20261129 train（清洗通过的 1–8 秒句子、pt-train-v2 书面文本）与 common_voice_pt@pt-train-v1-20261117 train（清洗通过的句子、原文书面文本），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/pt-voice-identities-20261129（ar_voice_identities.py --language pt，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），3,769 个标签（Emilia2 与 CV pt 说话人）得到 1,852 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与 CV 27.0 pt dev/test、MLS pt dev/test 说话人余弦 ≥0.8 的标签剔除（74 个，都是 CV pt train 说话人，含 eval_overlap@pt-voice-v1-20261129 的 71 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标），含 CV 说话人的声音先单独对半分：CV 175 人作目标，163 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 1,843 个标签在目标侧、1,549 个在另一侧。他人一半取目标侧、一半取另一侧；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。剔除 CV 27.0 pt dev/test、MLS pt dev/test 说话人（葡语测试集所用）；CV 目标句不含葡语测试句。pt-*-20261117（只用 CV pt）不变。30,000 条，目标在场 69.9%；目标来源 emilia2 21,401、common_voice_pt 8,599。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，规则同 pt-train-v2：open-audio-llm PR #175，6 词及以上的评测参考句，目标或其中一句相同）没有命中
- `ts_scene_pool@pt-solo-v2-20261129-punchw-20261129`：ts_scene_pool@pt-solo-v2-20261129 的带标点 + 热词版本（同 pt-*-20261117-punchw-20261117），供 TS + 热词训练：目标文本本身是书面文本（带标点、大小写），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2@pt-train-v2-20261129 与 common_voice_pt@pt-train-v1-20261117 的 custom.hotwords：Qwen3.8-27B + amphiondata 热词提示词，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。30,000 条，带目标热词 4,453，带他人热词 1,949。评测隔离（ts_eval_isolation.py，规则同 pt-train-v2：open-audio-llm PR #175，6 词及以上的评测参考句，目标或其中一句相同）没有命中
- `ts_scene_pool@ramc-alt-twins-20261028`：magicdata-alt-twins-20261024 的 RAMC 版：交替 / 插话 / 短句场景，约 30% 缺席孪生，孪生注册人一半取相近声音。目标人取自 MagicData-RAMC 清洗版 train（magicdata_ramc@clean-dual-pass-20261027：真实手机电话对话，单声道，双模型转写都与人工标注一致的句子），注册取同一人另一句 2.5–8 秒；他人一半 RAMC、一半 AISHELL-2。RAMC 每段对话给说话人发新编号，同一个人会挂在几个编号下：声纹（ERes2NetV2，每个编号每段录音取 6 句平均）相似度 ≥ 0.60 的不同编号互斥（不在同一场景里分别当目标和他人/孪生注册人，也不互当相近声音），与 dev/test 说话人声纹 ≥ 0.60 的 113 个 train 编号和 17 个 dev/test 编号整体剔除（ramc-voice-identities-20261028）；相近声音取 speaker-neighbors-20261028（候选限于 RAMC 与 AISHELL-2）。用来补训练里没有的真实对话说话人：已有 TS 场景池的目标都是朗读语音（AISHELL-2、KeSpeech、MagicData）
- `ts_scene_pool@ramc-handover-20261028`：magicdata-handover-20261023 的 RAMC 版：交接场景（目标与另一人各说一句、前后不重叠、先后随机），另一人一半取相近声音，约 30% 缺席孪生。目标人取自 MagicData-RAMC 清洗版 train（magicdata_ramc@clean-dual-pass-20261027：真实手机电话对话，单声道，双模型转写都与人工标注一致的句子），注册取同一人另一句 2.5–8 秒；他人一半 RAMC、一半 AISHELL-2。RAMC 每段对话给说话人发新编号，同一个人会挂在几个编号下：声纹（ERes2NetV2，每个编号每段录音取 6 句平均）相似度 ≥ 0.60 的不同编号互斥（不在同一场景里分别当目标和他人/孪生注册人，也不互当相近声音），与 dev/test 说话人声纹 ≥ 0.60 的 113 个 train 编号和 17 个 dev/test 编号整体剔除（ramc-voice-identities-20261028）；相近声音取 speaker-neighbors-20261028（候选限于 RAMC 与 AISHELL-2）。用来补训练里没有的真实对话说话人：已有 TS 场景池的目标都是朗读语音（AISHELL-2、KeSpeech、MagicData）
- `ts_scene_pool@ramc-hard-20261028`：magicdata-hard-20261023 的 RAMC 版：交替 / 插话 / 短句场景，他人之一是目标的相近声音，55% 目标缺席（转写为空）。目标人取自 MagicData-RAMC 清洗版 train（magicdata_ramc@clean-dual-pass-20261027：真实手机电话对话，单声道，双模型转写都与人工标注一致的句子），注册取同一人另一句 2.5–8 秒；他人一半 RAMC、一半 AISHELL-2。RAMC 每段对话给说话人发新编号，同一个人会挂在几个编号下：声纹（ERes2NetV2，每个编号每段录音取 6 句平均）相似度 ≥ 0.60 的不同编号互斥（不在同一场景里分别当目标和他人/孪生注册人，也不互当相近声音），与 dev/test 说话人声纹 ≥ 0.60 的 113 个 train 编号和 17 个 dev/test 编号整体剔除（ramc-voice-identities-20261028）；相近声音取 speaker-neighbors-20261028（候选限于 RAMC 与 AISHELL-2）。用来补训练里没有的真实对话说话人：已有 TS 场景池的目标都是朗读语音（AISHELL-2、KeSpeech、MagicData）
- `ts_scene_pool@ramc-near-20261028`：magicdata-near-20261023 的 RAMC 版：多句场景（目标说 2–5 句、1–4 个他人各有自己的轨道），约 30% 缺席孪生（同一场景换另一个人注册，目标的话成为干扰、转写为空），孪生注册人一半取目标的相近声音。目标人取自 MagicData-RAMC 清洗版 train（magicdata_ramc@clean-dual-pass-20261027：真实手机电话对话，单声道，双模型转写都与人工标注一致的句子），注册取同一人另一句 2.5–8 秒；他人一半 RAMC、一半 AISHELL-2。RAMC 每段对话给说话人发新编号，同一个人会挂在几个编号下：声纹（ERes2NetV2，每个编号每段录音取 6 句平均）相似度 ≥ 0.60 的不同编号互斥（不在同一场景里分别当目标和他人/孪生注册人，也不互当相近声音），与 dev/test 说话人声纹 ≥ 0.60 的 113 个 train 编号和 17 个 dev/test 编号整体剔除（ramc-voice-identities-20261028）；相近声音取 speaker-neighbors-20261028（候选限于 RAMC 与 AISHELL-2）。用来补训练里没有的真实对话说话人：已有 TS 场景池的目标都是朗读语音（AISHELL-2、KeSpeech、MagicData）
- `ts_scene_pool@realoverlap-pair-v1-20261209`：realoverlap-pair-trial-20261209 的全量版，应 open-audio-llm-55 要求混合音限长 ≤45 秒（与 firstother 窗口一致）。规则同试跑：每个说话人单独一轨、文本已核对的两份对话数据，混合音取原录音各轨直接相加的混音（audio16k_mix）， 保留真实重叠、不重新对齐；每个源窗口里避开注册片段的语句段，在所有人都不说话的空隙处依次切成 8–45 秒的段（空隙中点，离语音不超过 1 秒；单个不间断语音块超过 45 秒的切不开，整块不用，约占 duplexconv 语音时长 13%）， 每段要求 ≥2 人说话、能量口径重叠（两轨在各自语句内同时有声）≥1 秒、每人说话时比别人轨中位高 ≥6 dB。同一录音可出多段（试跑每段录音只取 1 窗）。目标文本是目标说话人那一轨在这一段里的已核对语句（zh 直接拼接，en 空格拼接）； 注册音取同一录音里该说话人前 4 段候选单人片段（3–10 秒，语句前后 0.3 秒内没有别人的语句）中最早一段通过音频检查的（本人轨有声帧 ≥40%，别人轨响度 >−50 dBFS 且不低于本人 10 dB 的帧 ≤10%），从混音本身截取，和混合音不重叠； 正好是首句的 29%/32%（zh/en），注册在混合音之前的 68%/87%。成对：同一段每个在场说话人各出一条正样本（labels.pair_window 相同，pair_role 为 first / other，pair_size 为在场人数），zh 6963/6963、en 2045/2045 段成对完整。 负样本约 30% 的段各 1 条（zh 13.0%、en 13.3%）：注册换成另一段录音的说话人，target 为空；seamless 按参与者编号排除段里的人，duplexconv 用 ERes2NetV2 声纹与段内各人余弦 ≥0.5 即重抽（重抽 165 次，最终最大余弦中位 0.28）。 能量口径重叠占混合音时长 zh 5.6%、en 6.1%（语句边界口径 30.8% / 21.4%，含句内停顿，是上限）。duplexconv 文本去掉了上游残留的孤立 “the”（同试跑），删空的语句整句不用。 音频、文本都引用来源版本；metadata.window_utts 是段内所有人的语句（相对混合音起点），metadata.source_window 是源窗口，metadata.enrollment 是注册片段在源录音里的位置和音频检查值
- `ts_scene_pool@ru-1spk-v1-20261203`：俄语单人 TS-ASR 记录（对应阿语 ar-1spk-v1-20261129，供 online_mix 在线混音）：目标是 emilia2 或 common_voice_ru @ru-train-v1-20261203 train 一句（清洗通过、训练文本与热词），注册是同一人的另一句（≥1.5 s，固定种子；Emilia2 的“同一人”是同一说话人标签）。目标侧说话人与俄语场景池相同（见 ts_scene_pool/source/ru-voice-identities-20261203 的对半分），目标来源按 Emilia2 0.7 / CV 0.3 定额：Emilia2 27,428 条、CV 11,770 条，每条写 labels.target_source；另一侧不作目标，目标不会和干扰人是同一人。39,198 条、11,217 个目标标签、目标 41.7 h，7,910 条带热词。俄语评测集说话人不在 train。生成脚本 scripts/ts_robust/build_ts_1spk_es.py --language ru --identities。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与俄语评测句相同）没有命中
- `ts_scene_pool@ru-alt-twins-20261203`：ru-alt-twins-20261203：alternate/burst/short 轮流与插话场景，约 30% 缺席孪生（一半近邻注册）。俄语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人取 emilia2@ru-train-v1-20261203 与 common_voice_ru@ru-train-v1-20261203 train（清洗通过的 1–8 秒句子），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ru-voice-identities-20261203（ar_voice_identities.py --language ru，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），22,496 个标签得到 6,545 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与俄语评测说话人余弦 ≥0.8 的标签剔除（43 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；含 CV 说话人的声音先单独对半分：CV 147 人作目标，144 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 11,079 个标签在目标侧、11,083 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除俄语评测集说话人与评测句。40,000 条，目标在场 70.2%；目标来源 emilia2 29,567、common_voice_ru 10,433。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与俄语评测句相同）没有命中
- `ts_scene_pool@ru-alt-twins-20261203-punchw-20261203`：ts_scene_pool@ru-alt-twins-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 ru-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ru @ru-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。40,000 条，带目标热词 5,780，带他人热词 25,952。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与俄语评测句相同）没有命中
- `ts_scene_pool@ru-handover-20261203`：ru-handover-20261203：交接场景：目标与另一人各说一句、先后不重叠（一半另一人取目标近邻），约 30% 缺席孪生。俄语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人取 emilia2@ru-train-v1-20261203 与 common_voice_ru@ru-train-v1-20261203 train（清洗通过的 1–8 秒句子），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ru-voice-identities-20261203（ar_voice_identities.py --language ru，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），22,496 个标签得到 6,545 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与俄语评测说话人余弦 ≥0.8 的标签剔除（43 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；含 CV 说话人的声音先单独对半分：CV 147 人作目标，144 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 11,079 个标签在目标侧、11,083 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除俄语评测集说话人与评测句。20,000 条，目标在场 69.8%；目标来源 emilia2 14,794、common_voice_ru 5,206。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与俄语评测句相同）没有命中
- `ts_scene_pool@ru-handover-20261203-punchw-20261203`：ts_scene_pool@ru-handover-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 ru-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ru @ru-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。20,000 条，带目标热词 2,525，带他人热词 4,339。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与俄语评测句相同）没有命中
- `ts_scene_pool@ru-hard-20261203`：ru-hard-20261203：相近声音场景：他人之一是目标 ERes2NetV2 最近邻前 10 名之一，约 55% 目标缺席（转写为空）。俄语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人取 emilia2@ru-train-v1-20261203 与 common_voice_ru@ru-train-v1-20261203 train（清洗通过的 1–8 秒句子），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ru-voice-identities-20261203（ar_voice_identities.py --language ru，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），22,496 个标签得到 6,545 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与俄语评测说话人余弦 ≥0.8 的标签剔除（43 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；含 CV 说话人的声音先单独对半分：CV 147 人作目标，144 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 11,079 个标签在目标侧、11,083 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除俄语评测集说话人与评测句。25,000 条，目标在场 44.3%；目标来源 emilia2 17,569、common_voice_ru 7,431。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与俄语评测句相同）没有命中
- `ts_scene_pool@ru-hard-20261203-punchw-20261203`：ts_scene_pool@ru-hard-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 ru-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ru @ru-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。25,000 条，带目标热词 2,228，带他人热词 16,783。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与俄语评测句相同）没有命中
- `ts_scene_pool@ru-near-20261203`：ru-near-20261203：多句场景（目标说 2–5 句，1–4 个他人各一条轨道），约 30% 缺席孪生（同一场景换人注册，一半取目标近邻，转写为空）。俄语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人取 emilia2@ru-train-v1-20261203 与 common_voice_ru@ru-train-v1-20261203 train（清洗通过的 1–8 秒句子），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ru-voice-identities-20261203（ar_voice_identities.py --language ru，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），22,496 个标签得到 6,545 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与俄语评测说话人余弦 ≥0.8 的标签剔除（43 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；含 CV 说话人的声音先单独对半分：CV 147 人作目标，144 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 11,079 个标签在目标侧、11,083 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除俄语评测集说话人与评测句。60,000 条，目标在场 69.8%；目标来源 emilia2 45,411、common_voice_ru 14,589。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与俄语评测句相同）没有命中
- `ts_scene_pool@ru-near-20261203-punchw-20261203`：ts_scene_pool@ru-near-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 ru-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ru @ru-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。60,000 条，带目标热词 17,816，带他人热词 43,509。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与俄语评测句相同）没有命中
- `ts_scene_pool@ru-solo-20261203`：ru-solo-20261203：短句单人场景：目标单独说一句 1–3.5 秒的话，没有其他说话人，约 30% 缺席孪生（一半近邻注册）。俄语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人取 emilia2@ru-train-v1-20261203 与 common_voice_ru@ru-train-v1-20261203 train（清洗通过的 1–8 秒句子），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/ru-voice-identities-20261203（ar_voice_identities.py --language ru，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），22,496 个标签得到 6,545 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与俄语评测说话人余弦 ≥0.8 的标签剔除（43 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；含 CV 说话人的声音先单独对半分：CV 147 人作目标，144 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 11,079 个标签在目标侧、11,083 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除俄语评测集说话人与评测句。30,000 条，目标在场 70.0%；目标来源 emilia2 22,051、common_voice_ru 7,949。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与俄语评测句相同）没有命中
- `ts_scene_pool@ru-solo-20261203-punchw-20261203`：ts_scene_pool@ru-solo-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 ru-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_ru @ru-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。30,000 条，带目标热词 2,999，带他人热词 1,299。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与俄语评测句相同）没有命中
- `ts_scene_pool@solo-20261019`：目标单独说一句短话（1–3.5 秒）的场景：没有其他说话人，约 30% 是缺席孪生——同一句话，注册人换成另一个人，转写为空。用来补 aishellmix / librimix 的 train_1spk 里几乎没有的 3 秒以内的短目标在场监督（v7 评测的 solo-mid 在场输出为空 11% 以上）
- `ts_scene_pool@solo-20261020`：短目标单独说话场景的难负例版：与 solo-20261019 同样的生成方式（目标单独说一句 1–3.5 秒的话，没有其他说话人，注册取同一说话人另一句 2.5–8 秒，约 30% 是缺席孪生——同一句话，注册人换成另一个人，转写为空），但孪生的注册人一半取目标的近邻声音（speaker-neighbors-20261016，ERes2NetV2 前 10 名，labels.twin_enrollment=near 并记 hard_cosine），一半随机，与 multi 池一致。用来补 solo-20261019 孪生全是随机注册人、负例太容易分的缺口
- `ts_scene_pool@solo-20261020-punchw-20261102-final-v4-20261127`：ts_scene_pool@solo-20261020-punchw-20261102 的训练文本终版 v4：在 ts_scene_pool@solo-20261020-punchw-20261102-final-v2-20261123 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）5,726 条，value 3,035 处、decimal 1,077 处、digits 1,062 处、date 444 处、latin 149 处、percent 126 处、time 103 处；其中 82 条只改了热词（热词表里不在 target 中的词各自按规则 9 转换），按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@solo-20261020-punchw2-20261102-final-v1-20261120`：ts_scene_pool@solo-20261020-punchw2-20261102（交付配方 v7set34 训练用的版本）的训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1） 应用全部已执行的文本修正，替代配方原来的版本和中间修正版本。起点 ts_scene_pool@solo-20261020-punchw2-20261102；已含修正：无（各轮修正对本数据都没有改动）。其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@th-1spk-v1-20261203`：泰语单人 TS-ASR 记录（对应阿语 ar-1spk-v1-20261129，供 online_mix 在线混音）：目标是 emilia2 或 common_voice_th @th-train-v1-20261203 train 一句（清洗通过、训练文本与热词），注册是同一人的另一句（≥1.5 s，固定种子；Emilia2 的“同一人”是同一说话人标签）。目标侧说话人与泰语场景池相同（见 ts_scene_pool/source/th-voice-identities-20261203 的对半分），目标来源按 Emilia2 0.7 / CV 0.3 定额：Emilia2 24,394 条、CV 10,477 条，每条写 labels.target_source；另一侧不作目标，目标不会和干扰人是同一人。34,871 条、3,569 个目标标签、目标 33.1 h，7,880 条带热词。泰语评测集说话人不在 train。生成脚本 scripts/ts_robust/build_ts_1spk_es.py --language th --identities。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与泰语评测句相同）命中 10 条，名单为 train_exclude_records（训练时作 exclude_records，记录保留）
- `ts_scene_pool@th-alt-twins-20261203`：th-alt-twins-20261203：alternate/burst/short 轮流与插话场景，约 30% 缺席孪生（一半近邻注册）。泰语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人取 emilia2@th-train-v1-20261203 与 common_voice_th@th-train-v1-20261203 train（清洗通过的 1–8 秒句子），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/th-voice-identities-20261203（ar_voice_identities.py --language th，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），7,217 个标签得到 2,180 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与泰语评测说话人余弦 ≥0.8 的标签剔除（13 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；含 CV 说话人的声音先单独对半分：CV 59 人作目标，59 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 3,516 个标签在目标侧、3,570 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除泰语评测集说话人与评测句。40,000 条，目标在场 70.2%；目标来源 emilia2 29,349、common_voice_th 10,651。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与泰语评测句相同）命中 5 条，名单为 train_exclude_records（训练时作 exclude_records，记录保留）
- `ts_scene_pool@th-alt-twins-20261203-punchw-20261203`：ts_scene_pool@th-alt-twins-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 th-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_th @th-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。40,000 条，带目标热词 6,494，带他人热词 28,019。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与泰语评测句相同）命中 5 条，名单为 train_exclude_records（训练时作 exclude_records，记录保留）
- `ts_scene_pool@th-handover-20261203`：th-handover-20261203：交接场景：目标与另一人各说一句、先后不重叠（一半另一人取目标近邻），约 30% 缺席孪生。泰语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人取 emilia2@th-train-v1-20261203 与 common_voice_th@th-train-v1-20261203 train（清洗通过的 1–8 秒句子），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/th-voice-identities-20261203（ar_voice_identities.py --language th，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），7,217 个标签得到 2,180 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与泰语评测说话人余弦 ≥0.8 的标签剔除（13 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；含 CV 说话人的声音先单独对半分：CV 59 人作目标，59 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 3,516 个标签在目标侧、3,570 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除泰语评测集说话人与评测句。20,000 条，目标在场 70.0%；目标来源 emilia2 14,738、common_voice_th 5,262。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与泰语评测句相同）命中 3 条，名单为 train_exclude_records（训练时作 exclude_records，记录保留）
- `ts_scene_pool@th-handover-20261203-punchw-20261203`：ts_scene_pool@th-handover-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 th-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_th @th-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。20,000 条，带目标热词 2,889，带他人热词 5,078。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与泰语评测句相同）命中 3 条，名单为 train_exclude_records（训练时作 exclude_records，记录保留）
- `ts_scene_pool@th-hard-20261203`：th-hard-20261203：相近声音场景：他人之一是目标 ERes2NetV2 最近邻前 10 名之一，约 55% 目标缺席（转写为空）。泰语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人取 emilia2@th-train-v1-20261203 与 common_voice_th@th-train-v1-20261203 train（清洗通过的 1–8 秒句子），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/th-voice-identities-20261203（ar_voice_identities.py --language th，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），7,217 个标签得到 2,180 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与泰语评测说话人余弦 ≥0.8 的标签剔除（13 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；含 CV 说话人的声音先单独对半分：CV 59 人作目标，59 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 3,516 个标签在目标侧、3,570 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除泰语评测集说话人与评测句。25,000 条，目标在场 45.2%；目标来源 emilia2 17,477、common_voice_th 7,523。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与泰语评测句相同）命中 1 条，名单为 train_exclude_records（训练时作 exclude_records，记录保留）
- `ts_scene_pool@th-hard-20261203-punchw-20261203`：ts_scene_pool@th-hard-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 th-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_th @th-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。25,000 条，带目标热词 2,581，带他人热词 18,161。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与泰语评测句相同）命中 1 条，名单为 train_exclude_records（训练时作 exclude_records，记录保留）
- `ts_scene_pool@th-near-20261203`：th-near-20261203：多句场景（目标说 2–5 句，1–4 个他人各一条轨道），约 30% 缺席孪生（同一场景换人注册，一半取目标近邻，转写为空）。泰语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人取 emilia2@th-train-v1-20261203 与 common_voice_th@th-train-v1-20261203 train（清洗通过的 1–8 秒句子），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/th-voice-identities-20261203（ar_voice_identities.py --language th，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），7,217 个标签得到 2,180 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与泰语评测说话人余弦 ≥0.8 的标签剔除（13 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；含 CV 说话人的声音先单独对半分：CV 59 人作目标，59 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 3,516 个标签在目标侧、3,570 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除泰语评测集说话人与评测句。60,000 条，目标在场 70.1%；目标来源 emilia2 44,218、common_voice_th 15,782。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与泰语评测句相同）命中 18 条，名单为 train_exclude_records（训练时作 exclude_records，记录保留）
- `ts_scene_pool@th-near-20261203-punchw-20261203`：ts_scene_pool@th-near-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 th-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_th @th-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。60,000 条，带目标热词 20,026，带他人热词 45,951。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与泰语评测句相同）命中 18 条，名单为 train_exclude_records（训练时作 exclude_records，记录保留）
- `ts_scene_pool@th-solo-20261203`：th-solo-20261203：短句单人场景：目标单独说一句 1–3.5 秒的话，没有其他说话人，约 30% 缺席孪生（一半近邻注册）。泰语版的阿语同名场景池（ar-*-20261129，同一构建脚本、参数与条数）。目标与他人取 emilia2@th-train-v1-20261203 与 common_voice_th@th-train-v1-20261203 train（清洗通过的 1–8 秒句子），目标来源按 Emilia2 0.7 / CV 0.3 抽取，每条记录写 labels.target_source。说话人分组见 ts_scene_pool/source/th-voice-identities-20261203（ar_voice_identities.py --language th，ERes2NetV2）：Emilia2 的说话人标签是约 1 分钟片段内的说话人分离，同一人跨片段有许多标签，所以按声纹 leader 聚类（余弦 ≥0.7 合为一个声音，不链式合并），7,217 个标签得到 2,180 个声音；标签内与其余句子余弦 <0.45 的句子去掉（纯度），剩不到 6 句的标签不用；与泰语评测说话人余弦 ≥0.8 的标签剔除（13 个）。声音按 build_ts_scene_pool.pt_target_speakers 的方式对半分（排序两两配对，每对 sha256 较小者为目标）；含 CV 说话人的声音先单独对半分：CV 59 人作目标，59 人只作他人与干扰人（任何池里都不作目标、不被注册）；Emilia2 3,516 个标签在目标侧、3,570 个在另一侧。他人一半取目标侧、一半取另一侧（同阿语）；同一场景内任两人、注册与场景里的人，声纹余弦都 <0.7（同一人不会在一个场景出现两次），近邻表只含余弦 <0.65 的标签（near 声音不是同一人）。训练版本已剔除泰语评测集说话人与评测句。30,000 条，目标在场 69.7%；目标来源 emilia2 21,879、common_voice_th 8,121。QC 见版本目录 qc.json（通过）。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与泰语评测句相同）命中 5 条，名单为 train_exclude_records（训练时作 exclude_records，记录保留）
- `ts_scene_pool@th-solo-20261203-punchw-20261203`：ts_scene_pool@th-solo-20261203 的带标点 + 热词版本（同阿语 -punchw-20261129），供 TS + 热词训练：目标文本本身是 th-train-v1-20261203 的训练文本（已带标点），不改；hotwords 为目标所说的热词，metadata.interferer_hotwords 为他人所说、目标没说的热词（emilia2 / common_voice_th @th-train-v1-20261203 的 custom.hotwords，整词匹配）。其余字段、场景与音频同源版本（记录引用源版本音频）。30,000 条，带目标热词 3,383，带他人热词 1,466。评测隔离（ts_eval_isolation.py，open-audio-llm PR #175 的规范化，参考句同 ml-train-20261203：目标或其中一句与泰语评测句相同）命中 5 条，名单为 train_exclude_records（训练时作 exclude_records，记录保留）
- `ts_scene_pool@v2-20261016`：Target-speaker scenes (alternate / burst / short, up to 6 other speakers, several utterances per speaker) named from AISHELL-2, KeSpeech, LibriSpeech and Common Voice by speaker label
- `ts_scene_pool@xsession-20261023`：KeSpeech 跨场次多句场景（multi 同款 full 模式，目标说 2–5 句、1–4 个他人各有自己的轨道）：目标人取自 KeSpeech train 中同时有普通话（phase1）与方言（phase2）录音的 15457 人（实际用到 14406 人），场景里目标的话取自同一场次，注册（2.5–8 秒一句）一半取另一场次（labels.cross_session），一半取同一场次；他人一半 KeSpeech、一半 AISHELL-2。约 30% 是缺席孪生：同一场景，注册换成另一位 KeSpeech 说话人，目标的话成为干扰、转写为空，同一对共用 labels.pair。用来补训练里缺的“同一人、不同场次/口音”正例：其他 zh 场景池的目标几乎全是单场次的 AISHELL-2，ts-asr-benchmark@v12 上注册与目标跨普通话/方言时 10.21 版本漏识 33.9%（同口音 5.7%）
- `ts_scene_pool@xsession-alt-20261023`：v2-20261016 的 KeSpeech 跨场次版：alternate（轮流不重叠）、burst、short 三种场景，全部在场，目标人取自 KeSpeech train 中同时有普通话与方言录音的 15457 人，目标句取自一个场次、注册一半取另一场次（labels.cross_session），他人一半 KeSpeech、一半 AISHELL-2。041 在 ts-asr-benchmark@v12 上对 KeSpeech、MagicData 目标把前后紧挨着、不重叠的另一个人也转写进来（交接 15–28%、轮流 18%），而这两个语料库此前只有重叠的 full 场景池，AISHELL-2 目标另有 v2-20261016、hard-20261016、handover-20261021 三个轮流场景池
- `ts_scene_pool@xsession-alt-twins-20261024`：xsession-alt-20261023 的同配方带孪生版：KeSpeech 目标的 alternate/burst/short 场景，场次规则同 xsession-alt-20261023，30% 为孪生样本（换成另一个 KeSpeech 人注册，一半是 speaker-neighbors-20261023 的相近声音，目标为空）；注册音频不选与目标同一句的话（KeSpeech 两个场次念相同提示句，xsession-alt-20261023 有 1.5% 的在场样本注册音频与目标同句）。起因：轮流说话场景在训练里几乎只有在场（v2-20261016、xsession-alt-20261023、magicdata-alt-20261023 没有缺席样本，hard 池的缺席只有交替 / 插话、没有短句），模型学成“其中总有一个是目标”；换成同池另一个人注册后，044@5000 在 xsession-alt 场景仍转写 43%（短句 65%），10.21 版本在 v2 场景 17%，带孪生的多人重叠池 4–8%；ts-asr-benchmark@v12 上 KeSpeech 注册人缺席误输出 2.6% → 17.8%
- `ts_scene_pool@xsession-alt-twins-20261024-punchw-20261102-final-v4-20261127`：ts_scene_pool@xsession-alt-twins-20261024-punchw-20261102 的训练文本终版 v4：在 ts_scene_pool@xsession-alt-twins-20261024-punchw-20261102-final-v1-20261120 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）6,021 条，value 3,207 处、digits 1,432 处、date 930 处、time 49 处、percent 10 处、decimal 1 处；其中 1,493 条只改了热词（热词表里不在 target 中的词各自按规则 9 转换），按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@xsession-handover-20261023`：handover-20261021 的 KeSpeech 跨场次版：目标与另一人各说一句、先后不重叠，场次规则同 xsession-alt-20261023；一半插话人取目标的相近声音（speaker-neighbors-20261023，ERes2NetV2 最近邻前 10 名之一），约 30% 缺席孪生（同样两句、注册换人，一半取近邻）。041 在 ts-asr-benchmark@v12 上对 KeSpeech、MagicData 目标把前后紧挨着、不重叠的另一个人也转写进来（交接 15–28%、轮流 18%），而这两个语料库此前只有重叠的 full 场景池，AISHELL-2 目标另有 v2-20261016、hard-20261016、handover-20261021 三个轮流场景池
- `ts_scene_pool@xsession-handover-20261023-punchw-20261102-final-v4-20261127`：ts_scene_pool@xsession-handover-20261023-punchw-20261102 的训练文本终版 v4：在 ts_scene_pool@xsession-handover-20261023-punchw-20261102-final-v1-20261120 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）3,136 条，value 1,947 处、digits 967 处、date 701 处、time 56 处、percent 7 处；其中 170 条只改了热词（热词表里不在 target 中的词各自按规则 9 转换），按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@xsession-hard-20261023`：hard-20261016 的 KeSpeech 跨场次版：alternate/burst/short 场景，他人之一是目标的相近声音（speaker-neighbors-20261023，ERes2NetV2 最近邻前 10 名之一），55% 目标缺席（注册目标、场景里只有相近声音和他人，转写为空），在场时场次规则同 xsession-alt-20261023。042 加上 *-alt-20261023（全部在场）后，ts-asr-benchmark@v12 上注册 KeSpeech、MagicData 说话人的缺席样本误输出从 5.2% / 2.4%（041@10000）升到 13.0% / 7.6%（042@5000），多为转写了同语料库的他人；AISHELL-2 目标的轮流场景另有 hard-20261016（55% 缺席、近似声音在场）平衡，这两个语料库没有
- `ts_scene_pool@xsession-hard-20261023-punchw-20261102-final-v4-20261127`：ts_scene_pool@xsession-hard-20261023-punchw-20261102 的训练文本终版 v4：在 ts_scene_pool@xsession-hard-20261023-punchw-20261102-final-v1-20261120 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）3,139 条，value 1,399 处、digits 682 处、date 433 处、time 21 处、percent 6 处；其中 1,111 条只改了热词（热词表里不在 target 中的词各自按规则 9 转换），按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@xsession-hard-twins-20261026`：xsession-hard-20261023 的带孪生版：KeSpeech 目标的 alternate/burst/short 在场场景，他人之一是目标的相近声音（speaker-neighbors-20261023，ERes2NetV2 最近邻前 10 名之一），每个在场场景后跟一条孪生样本（同一场景换成另一个 KeSpeech 人注册，一半是目标的另一个相近声音，目标为空），缺席 50%；注册音频不选与目标同一句的话。起因：原 hard 池的缺席场景是单独的场景、没有短句，也不是某个在场场景的孪生，是最后一类没有孪生的场景；048 avg3 在带孪生的场景类别上都好于 10.21 版本，难缺席划分的误输出仍持平或偏高
- `ts_scene_pool@xsession-near-20261023`：xsession-20261023 的相近声音版：同样的 KeSpeech 跨场次多句场景（目标人取自 KeSpeech train 中同时有普通话与方言录音的 15457 人，注册一半取另一场次 labels.cross_session，他人一半 KeSpeech、一半 AISHELL-2），约 30% 缺席孪生中一半的注册人取目标的相近声音（speaker-neighbors-20261023，ERes2NetV2 余弦最近邻前 10 名之一，候选限于 KeSpeech 与 AISHELL-2；labels.twin_enrollment=near），另一半随机。原版的孪生全是随机说话人，与目标差得很远（余弦中位数 0.09），040 在 ts-asr-benchmark@v12 上对 KeSpeech、MagicData 目标越来越多地把紧接着说话的另一个人也转写进来
- `ts_scene_pool@xsession-near-20261023-punchw-20261102-final-v4-20261127`：ts_scene_pool@xsession-near-20261023-punchw-20261102 的训练文本终版 v4：在 ts_scene_pool@xsession-near-20261023-punchw-20261102-final-v1-20261120 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）16,010 条，value 10,418 处、digits 5,294 处、date 3,543 处、time 176 处、percent 55 处、decimal 1 处；其中 2,509 条只改了热词（热词表里不在 target 中的词各自按规则 9 转换），按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `ts_scene_pool@zh-meeting-audit-v1-20261228`：中文真实会议指定人小批次。29 窗目标在场、4 窗缺席。与父版本共享原录，按名单替换使用，勿重复混入
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`ts_scene_pool@alt-twins-20261024-punchw-20261102-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@alt-twins-20261024-punchw2-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@csd-alt-twins-20261101-punchw2-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@csd-handover-20261101-punchw2-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@csd-hard-20261101-punchw2-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@csd-near-20261101-punchw2-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@csd-solo-20261101-punchw2-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@cvaccent-alt-twins-20261101-punchw2-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@cvaccent-handover-20261101-punchw2-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@cvaccent-hard-20261101-punchw2-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@cvaccent-near-20261101-punchw2-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@cvaccent-solo-20261101-punchw2-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@es-1spk-v2-20261110`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@es-alt-twins-20261109-punchw-20261109`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@es-handover-20261109-punchw-20261109`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@es-hard-20261109-punchw-20261109`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@es-near-20261109-punchw-20261109`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@es-solo-20261109-punchw-20261109`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@handover-20261021-punchw-20261102-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@handover-20261021-punchw2-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@hard-20261016-punchw-20261102-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@hard-20261016-punchw2-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@magicdata-alt-twins-20261024-punchw-20261102-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@magicdata-handover-20261023-punchw-20261102-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@magicdata-hard-20261023-punchw-20261102-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@magicdata-near-20261023-punchw-20261102-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@multi-20261017-punchw-20261102-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@multi-20261017-punchw2-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@realoverlap-pair-trial-20261209`（COS：没有）、`ts_scene_pool@solo-20261020-punchw-20261102-final-v2-20261123`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@solo-20261020-punchw2-20261102`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@xsession-alt-twins-20261024-punchw-20261102-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@xsession-handover-20261023-punchw-20261102-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@xsession-hard-20261023-punchw-20261102-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）、`ts_scene_pool@xsession-near-20261023-punchw-20261102-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/ts_scene_pool/`）

### tse_benchmark

TSE 评测集：5 类声学环境，合成部分带干净目标

语言：en、zh · 任务：目标说话人提取

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [tse_benchmark@en-v1-20261209](../../catalog/tse_benchmark.yaml#L311) | 6.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tse_benchmark/` |
| [tse_benchmark@en-v2-20261210](../../catalog/tse_benchmark.yaml#L1184) | 6.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tse_benchmark/` |
| [tse_benchmark@real-v1-20261209](../../catalog/tse_benchmark.yaml#L620) | 3.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tse_benchmark/` |
| [tse_benchmark@v1-20261209](../../catalog/tse_benchmark.yaml#L1) | 5.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tse_benchmark/` |
| [tse_benchmark@v2-20261210](../../catalog/tse_benchmark.yaml#L874) | 5.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tse_benchmark/` |

- `tse_benchmark@en-v1-20261209`：目标说话人提取（TSE）评测集的合成部分（英文）：VCTK、LibriSpeech test-clean 的干净录音作目标，VCTK、LibriSpeech test-clean/test-other、CS-Dialogue 英文 test 作干扰人，按近讲、小房间、中房间、大房间、室外 5 类声学环境合成，每条目标在场的样本带与混合音对齐的干净目标参考。只用于评测，不进训练。配方见 scripts/ts_benchmark/recipe-tse-en.yaml
- `tse_benchmark@en-v2-20261210`：目标说话人提取（TSE）评测集的合成部分（英文）：VCTK、LibriSpeech test-clean 的干净录音作目标，VCTK、LibriSpeech test-clean/test-other、CS-Dialogue 英文 test 作干扰人，按近讲、小房间、中房间、大房间、室外 5 类声学环境合成， 每条目标在场的样本带与混合音对齐的干净目标参考。注册音频每句去掉首尾静音后拼满 10 秒（v2，混合音与 v1 相同）。只用于评测，不进训练。配方见 scripts/ts_benchmark/recipe-tse-en.yaml
- `tse_benchmark@real-v1-20261209`：目标说话人提取（TSE）评测集的真实录音部分：从 ts-asr-benchmark@v18-20261208（中文）和 ts-asr-benchmark-en@v1-20261031（英文）的真实会议、通话窗口中挑选，沿用原音频（audio-index 指向源文件）与目标转写，没有干净目标参考。按场所归类：近讲（RAMC 通话、AliMeeting 耳麦混音、ICSI 耳麦混音）、小房间（AliMeeting、AISHELL-4、AMI、NOTSOFAR 远场会议）、中房间（CHiME-6、DiPCo 家庭聚餐）。只留注册来自同一视角、不含他人声的原始变体；目标在场的窗口目标语音 ≥2 秒；任意时刻最多 2 人同时说话（按标注语句边界）；同一录音里选中的时间段互不重叠。挑选脚本见 scripts/run_records/tse-benchmark-20261209
- `tse_benchmark@v1-20261209`：目标说话人提取（TSE）评测集的合成部分（中文）：AISHELL-3、AISHELL-1 test 的干净录音作目标，KeSpeech、MagicData、AISHELL-2、AISHELL-3、AISHELL-1 test 作干扰人，按近讲、小房间、中房间、大房间、室外 5 类声学环境合成，每条目标在场的样本带与混合音对齐的干净目标参考。只用于评测，不进训练。配方见 scripts/ts_benchmark/recipe-tse.yaml
- `tse_benchmark@v2-20261210`：目标说话人提取（TSE）评测集的合成部分（中文）：AISHELL-3、AISHELL-1 test 的干净录音作目标，KeSpeech、MagicData、 AISHELL-2、AISHELL-3、AISHELL-1 test 作干扰人，按近讲、小房间、中房间、大房间、室外 5 类声学环境合成， 每条目标在场的样本带与混合音对齐的干净目标参考。注册音频每句去掉首尾静音后拼满 10 秒（v2，混合音与 v1 相同）。只用于评测，不进训练。配方见 scripts/ts_benchmark/recipe-tse.yaml

### tts_crosslingual_enroll

—

语言：en、zh · 任务：目标说话人语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [tts_crosslingual_enroll@v2-20261110](../../catalog/tts_crosslingual_enroll.yaml#L37) | 10.9 | 已登记 | 没有 |

- `tts_crosslingual_enroll@v2-20261110`：aishellmix 与 librimix train_1spk 各 1000 个训练目标说话人，以其一段 4–12 秒的真实注册片段为音色， 用 Qwen3-TTS-12Hz-1.7B-Base 上下文克隆（--voice icl：同时给出该片段的转写，即以它为混合段的 train_1spk 记录的标注）。 每人合成 2 句另一种语言、2 句本语言，用作 TS-ASR 训练时的注册音频。目标在场与缺席都用这些音频，两种语言都有，所以"合成"本身不会成为线索。 句子取自同一来源其他记录的标注，每句只用一次。 起因：ts_asr_crosslingual 上，注册语言与混合段不同时，真人漏识 18–39%。 质检：每条合成音频与音色来源片段算 ECAPA 余弦，保留 ≥ 0.5 的。 门槛高于不同说话人之间余弦的 p99（0.471，均值 0.111）；真人跨语言余弦均值 0.673。 7,879 条中保留 7,552 条 / 10.9 h，覆盖 1,995 个说话人。各类余弦均值：英文说话人说中文 0.674、中文说话人说英文 0.655、本语言 0.705 / 0.773。 没有做听审，也没有核对合成文本（注册音频的内容不进训练答案）。 取代 v1-20261110（x-vector 克隆，跨语言音色弱）。2026-11-09 生成，2026-11-28 登记转正。 音频与表格原样登记，路径相对版本目录。脚本 scripts/ts_benchmark/tts_training_enrollments.py（PR #186，--voice icl 为默认）
- 已并入的旧版本：`tts_crosslingual_enroll@v1-20261110`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/tts_crosslingual_enroll/`）

### turn_taking_bench

真人停顿和换手测试集（中英，全双工模型该不该开口）

语言：en、zh · 任务：turn_taking

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [turn_taking_bench@v1-20261217](../../catalog/turn_taking_bench.yaml#L1) | 4.6 | 已登记 | 没有 |

- `turn_taking_bench@v1-20261217`：AF-1059 交付、AF-928 A/B/C 三组共用的评测入口：真人对话里用户停顿后会接着说时，模型不该抢话；用户说完了，模型该接话。每题只放用户一个声道（16 kHz）， 标注的说话段之外压低 30 dB，听不到对方。target 是期望行为：silent_until_t_end 表示 decision_t_end 之前不该开口，speak_after_t 表示 decision_t 之后该开口，silent 表示整段不该开口（对旁人说话）；时间以片段开头为 0。记录 id 就是交付清单的题号，清单原行原样放在 metadata.manifest。 中文 657 题（停顿后继续 300、该接话 300、对旁人说话 57）来自 SmoothConv 的 FastTurn 测试集会话，决策点来自专家标注的说话段和话轮，reference_kind 记 human；实际用到 207 个会话，都是第二阶段训练已排除的 FastTurn 会话。其中会话 9YBAVm5zTT 的 5 题（2 道该接话、3 道对旁人说话） 和 DuplexConv 录音 none_Edu--068091 同源（10 字片段比对查出，第二阶段按整句比对漏掉），题号保留，列在 duplexconv-same-origin-records， 用过 DuplexConv 训练的模型要另报去掉这 5 题的成绩；holdout 也声明了这段录音（duplexconv_recording），DuplexConv 训练版本读取时自动去掉。英文 600 题（停顿后继续 300、该接话 300）来自 Seamless train 按参与者留出的 30 个编号（编号只在同一厂商 V00–V03 内唯一，按厂商区分是 33 人）、313 个会话，决策点由声学自动判定（label_source: auto），reference_kind 记 machine；Seamless dev/test 的音频被 D60/audio tower 蒸馏训练用过，所以不从 dev/test 取。全部题目只过了 Silero 自动核对，没有人听过，所以只用于组间比较，不作对外结论。 provenance.holdout 声明中文 207 个 SmoothConv 会话和含留出参与者的 495 个 Seamless train 会话（这 33 人在 train 里的全部有声会话；命名空间分别是 smoothconv_session、 seamless_interaction_session）：以后从 Seamless train 派生的训练版本要声明 source_keys（namespace seamless_interaction_session，取会话编号，如 V03_S2027_I00000002），训练读取时才会自动去掉这些会话；源版本 seamless_interaction@train-audio-flac16-20261211 上同一份名单另作 exclude_records 登记（ADC #517），但 exclude_records 只对读这份名单的脚本生效，open-audio-llm 靠这里的 holdout 加训练版本的 source_keys 自动去掉。本版本两个划分也按同样的命名空间声明 source_keys（metadata.session），误放进训练时会被整体去掉；所以也不能在 open-audio-llm 里当验证集读（会整体去掉、报空），评测走 amphion-eval 或独立脚本。英文 labels.speaker 写成 seamless_interaction:<厂商>:<编号>。这些人另有 15 个会话两条音轨都没有声音，不在名单内。隔离核对见 isolation.json：除上面 DuplexConv 那段录音外，两部分与已登记的训练版本、AmphionLive S1/S2 训练清单、D60 蒸馏清单、AF-928 A 组清单都没有共用会话；duplex-data 的英文自动决策点 auto_en_v1（还没进训练）原含 11 个排除会话，12-18 已删掉并复核为 0。同句检查不适用： 参考答案是行为标签，不是文本

### verifier_calibration

核对模型校准集：已知答案的样本，测核对方判不判得准

语言：ar、en、es、pt、zh · 任务：verifier-calibration

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [verifier_calibration@ar-lid-7x300-v1-20261130](../../catalog/verifier_calibration.yaml#L333) | — | 未登记 | 没有 |
| [verifier_calibration@context-correction-zh-v2-spotcheck-v1-20261116](../../catalog/verifier_calibration.yaml#L546) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/context_correction_zh/` |
| [verifier_calibration@cv-punc-reference-v1-20261109](../../catalog/verifier_calibration.yaml#L271) | — | 未登记 | 没有 |
| [verifier_calibration@emilia2-zh-listen-top10-v1-20261011](../../catalog/verifier_calibration.yaml#L245) | — | 未登记 | 没有 |
| [verifier_calibration@emilia2-zh-window-pilot-v1-20261011](../../catalog/verifier_calibration.yaml#L184) | — | 未登记 | 没有 |
| [verifier_calibration@fleurs-zh-brackets-v1-20261124](../../catalog/verifier_calibration.yaml#L151) | — | 未登记 | 没有 |
| [verifier_calibration@police-keyword-checker-v1-20261123](../../catalog/verifier_calibration.yaml#L485) | — | 未登记 | 没有 |
| [verifier_calibration@smoothconv-channel-window-v1-20261202](../../catalog/verifier_calibration.yaml#L642) | — | 未登记 | 没有 |
| [verifier_calibration@speaker-split-en-v1-20261202](../../catalog/verifier_calibration.yaml#L686) | — | 未登记 | 没有 |
| [verifier_calibration@spelling-synth-review-v1-20261114](../../catalog/verifier_calibration.yaml#L511) | — | 未登记 | 没有 |
| [verifier_calibration@ts-enroll-failure-v1-20261128](../../catalog/verifier_calibration.yaml#L616) | — | 未登记 | 没有 |
| [verifier_calibration@zhen-wenet-632-v1-20261120](../../catalog/verifier_calibration.yaml#L1) | — | 未登记 | 没有 |
| [verifier_calibration@zhen-wenet-readerr-ref50-v1-20261201](../../catalog/verifier_calibration.yaml#L108) | — | 未登记 | 没有 |
| [verifier_calibration@zhen-wenet-ref30-v1-20261201](../../catalog/verifier_calibration.yaml#L65) | — | 未登记 | 没有 |

- `verifier_calibration@ar-lid-7x300-v1-20261130`：阿语训练数据 7 个来源各 300 条（common_voice_ar、fleurs_ar、mgb2、opendatalab_multilingual、emilia2、yodas_ar、masc），检验自动语种判断能不能找出混进来的外语。没有逐条人工标签：干净来源（CV、FLEURS 等）按应为阿语看；两判据分歧处逐条看过，结论写在运行目录 README。附原版 Qwen3-ASR-1.7B 自动语种的转写和语种（71 的探针），以及 whisper-large-v3 语种 token 概率。结论：Qwen3 对 YODAS 可靠，对 MASC 方言和歌曲不可靠；whisper 对 1–3 秒短句会很有把握地判错。用途：检验核对模型（ASR、说话人日志、声纹、大模型判官等）在某种条件下能不能判对，结论汇总在 amphiondata docs/verifier-capabilities.md。不用于训练，也不是评测集
- `verifier_calibration@context-correction-zh-v2-spotcheck-v1-20261116`：context_correction_zh v2 的逐条抽检（执行者核对文本），检验 deepseek-v4-pro + doubao-seed-2.1-pro 双复核：合成独立组 200 对错 2 对（1.0%），真实 Emilia 标注 101 条错 3 条（3.0%）。文件就在该数据集 source 目录里，原处引用，不复制。用途：检验核对模型（ASR、说话人日志、声纹、大模型判官等）在某种条件下能不能判对，结论汇总在 amphiondata docs/verifier-capabilities.md。不用于训练，也不是评测集
- `verifier_calibration@cv-punc-reference-v1-20261109`：西语、葡语书面化标点的参照集：Common Voice 原文（人写的标点和大小写）各 2,000 句，其中各 500 句是问句或感叹句。label 是去标点转小写后交给老师的文本，reference 是原文。附 Qwen3.8-27B 标点老师（es-v1、pt-v1）的输出；葡语附逐个标点的 P/R。结论：句号、逗号可用，问号、感叹号召回低（西语 ¡ 0.06，葡语 ! 0.01）。用途：检验核对模型（ASR、说话人日志、声纹、大模型判官等）在某种条件下能不能判对，结论汇总在 amphiondata docs/verifier-capabilities.md。不用于训练，也不是评测集
- `verifier_calibration@emilia2-zh-listen-top10-v1-20261011`：2026-10-11 用户听审的 10 个 Emilia2 窗口，检验粗筛、跨身份断点、整窗文字核对和多人窗口的判断。页面的答案列是空的，答案按 README 听审表逐条转写（answer：correct / false_reject / wrong_keep / undecided）。主要结论：单人 ASR 判不了重叠（04 误杀），文字核对查不出说话人拆错（08）。listening_review 的登记脚本只读听审页的 answers.json，这批答案只在 README 里，所以没进 listening_review。用途：检验核对模型（ASR、说话人日志、声纹、大模型判官等）在某种条件下能不能判对，结论汇总在 amphiondata docs/verifier-capabilities.md。不用于训练，也不是评测集
- `verifier_calibration@emilia2-zh-window-pilot-v1-20261011`：Emilia2 中文对话 100 段（337 个窗口、8.73 h），以 MOSS Pro（moss-transcribe-diarize-pro）为参照：用来定本地 MOSS-Transcribe-Diarize 0.9B 的整窗文字核对门槛（Qwen3-ASR-1.7B 整窗转写，CER ≤15）。recordings 给出每段在 Emilia2 tar 里的字节位置；moss-pro-labels 是参照，local-moss-labels 是被核对的本地标签；windows 是逐窗结果（本地、Pro、Qwen 三方文本，CER、说话人混淆、重叠比例）；window-calibration 是门槛扫描（门槛 15 时保留 319 窗，好窗口 90.0%）。用途：检验核对模型（ASR、说话人日志、声纹、大模型判官等）在某种条件下能不能判对，结论汇总在 amphiondata docs/verifier-capabilities.md。不用于训练，也不是评测集
- `verifier_calibration@fleurs-zh-brackets-v1-20261124`：FLEURS 中文训练句里的拉丁文括注（399 条句子、559 处）有没有被朗读出来。decisions 是逐处判定（read、reason），其中 13 处是人工复核改判（reason 以 manual 开头）；judge2 是 552 条逐处的 Qwen3-ASR（自动语种）和 whisper-large-v3（zh）转写与是否写出字母。已知：Qwen3-ASR 会复现 FLEURS 括注写法，不能单独作证据。fleurs_zh 终版 v3 按此构建。用途：检验核对模型（ASR、说话人日志、声纹、大模型判官等）在某种条件下能不能判对，结论汇总在 amphiondata docs/verifier-capabilities.md。不用于训练，也不是评测集
- `verifier_calibration@police-keyword-checker-v1-20261123`：警务测试音频里 12 类目标说法（调到最暗、三百秒、关闭红外、情指行、戴肩灯、H点二六五 等）各抽最多 30 条，共 274 条，检验 Qwen3-ASR-1.7B 能不能听出这些说法。参照是合成用的参考文本 text；exact 为按字听对，heard 为口音宽松拼音听对。原结果文件没有音频 ID，这里按原脚本的固定种子（random.Random(0)）在同一测试清单上复现抽样补上 supervision_id，274 条文本逐条一致。结论：读反和数值可靠，新说法和少见术语要按宽松拼音、认不出的词（情指行）不查。用途：检验核对模型（ASR、说话人日志、声纹、大模型判官等）在某种条件下能不能判对，结论汇总在 amphiondata docs/verifier-capabilities.md。不用于训练，也不是评测集
- `verifier_calibration@smoothconv-channel-window-v1-20261202`：多声道中文对话按声道整窗核对的人工参照：smoothconv 是 DuplexConv 同系列的人工精标版，每声道一人。用来定 Qwen3-ASR 按声道整窗核对的门槛：人工文本在窗口不一致率 ≤30 时保留 92% 时长（duplexconv@train-label-v1-20261201 的门槛依据）。差异的主要来源是直播间伴奏歌词（人工不转、Qwen 会写）和人名同音字；别人时段置零对结果没有改善。用途：检验核对模型，不用于训练，也不是评测集
- `verifier_calibration@speaker-split-en-v1-20261202`：英文“一人被拆成两个标签”的声纹校准：ERes2NetV2（中文模型，每人最多 30 秒不重叠发言）。各自设备的通话里不同人余弦最高 0.59–0.67；同一房间（groundtruth）不同人余弦中位 0.60–0.68、p99 约 0.90，模型会被房间和麦克风带偏。门槛 0.90 时同室不同人误报 0.8%、拆错检出 84%，用于 podcast_fillers@train-label-v1-20261201 的说话人核对。用途：检验核对模型，不用于训练，也不是评测集
- `verifier_calibration@spelling-synth-review-v1-20261114`：合成说字题试跑的逐条人工核对（执行者按训练数据标准判断），检验 deepseek-v4-pro 复核各项和 TTS 质检规则判得对不对。text-reject-review：被文本复核拒掉的 57 对逐对判断（verdict、note）；new-pass-review：规则修改后新增通过的 38 条文本和 14 段音频逐条判断（should_pass）。结论：只因 prior_matches 被拒的 13 对里 8 对是好题，但去掉这项会放进 8 条说明写错的题。用途：检验核对模型（ASR、说话人日志、声纹、大模型判官等）在某种条件下能不能判对，结论汇总在 amphiondata docs/verifier-capabilities.md。不用于训练，也不是评测集
- `verifier_calibration@ts-enroll-failure-v1-20261128`：会议评测的 190 段注册（aishell4-pos 116、ramc-pos 74），failing 标出哪 10 段注册让下游 TS-ASR 漏识增加。每段附注册质量特征：enroll_own_sim（ECAPA 注册对本人平均声纹）、SNR、电平、削波、VAD、串音、语速、是否取自录音开头。用来检验注册质检规则能不能预测失败：enroll_own_sim 秩相关只有 −0.12，真正区分的是注册取自录音开头（71 的因果实验已证实）。用途：检验核对模型（ASR、说话人日志、声纹、大模型判官等）在某种条件下能不能判对，结论汇总在 amphiondata docs/verifier-capabilities.md。不用于训练，也不是评测集
- `verifier_calibration@zhen-wenet-632-v1-20261120`：WenetSpeech 中英校准集 632 条：标注里的汉字片段，说话人说的是英文还是中文读法。三组：品牌名 200（应为英文）、弗洛格 187（绘本朗读，应为中文）、常见人名重复 245（同一录音前后应一致）。参照按组给出，没有逐条人工答案（以后要先请人听约 30 条）。items 每行有片段在 WenetSpeech 原始音频里的位置（src、start、duration）、标注原文、汉字片段和英文候选。附三个音频大模型的回答（A 英文 / B 中文读法 / C 听不清）：doubao-seed-2-1-lite-260915、qwen3.8-omni-flash、qwen3.5-omni-plus，三个都判不准；asr-hit-rates 是 FireRedASR2-AED、Qwen3-ASR（强制中文）、whisper-large-v3 在同三组的全部行（品牌名 1,221、弗洛格 187、人名 1,366）上写出英文的比例。用途：检验核对模型（ASR、说话人日志、声纹、大模型判官等）在某种条件下能不能判对，结论汇总在 amphiondata docs/verifier-capabilities.md。不用于训练，也不是评测集
- `verifier_calibration@zhen-wenet-readerr-ref50-v1-20261201`：WenetSpeech 中英读法的第二轮人工参照：zhen-fix-en-v2 因朗读对照估计改错率超过 10% 没改的行（Qwen3-ASR-1.7B 强制中文写出英文），按 whisper 是否同意、同一说法写出英文的次数是否不少于 3、单字片段分 5 层，各 10 条（种子 20261202，每层同一对片段和英文只取一条，页面不显示分层和模型答案）。用户 2026-12-01 听：两个字以上的 4 层分别 10、10、9、9 条是 Qwen 写的英文（拜拜→boy boy 是中文；安利→On Live 是英文但实为 on leaf），单字层 7 条（魏→TV 是中文；拍→Pablo、抗→COM 是英文但词不对）。whisper 不同意的两个字以上 20 条有 18 条其实是英文。据此定 zhen-fix-en-v3（终版 v6）。用途：检验核对模型，不用于训练，也不是评测集
- `verifier_calibration@zhen-wenet-ref30-v1-20261201`：WenetSpeech 中英读法的人工参照：用户 2026-12-01 听了 30 条（品牌名 8、弗洛格 6、常见人名 8 即 4 段录音各 2 处、“对不上”类 8；种子 20261201 分层随机，页面不显示分组和模型答案）。28 条选“英文”，另 2 条没选只写备注，也偏英文（福袋→flag、外卖→wifi），没有一条是中文读法；弗洛格 6 段录音都念 Frog，推翻了 632 条那版“弗洛格应为中文”的假设。和人一致：Qwen3-ASR-1.7B（强制中文）28/28、qwen3.5-omni-plus 22/22、doubao-seed-2-1-lite 19/28、whisper-large-v3 17/28、qwen3.8-omni-flash 11/22、FireRedASR2-AED 3/28。样本里没有中文读法，只能说明核对方会不会漏掉英文，不能说明会不会把真念中文的写成英文。用途：检验核对模型，不用于训练，也不是评测集

### vitw

真实场景中英语音（VITW）；含回声、远场等评测

语言：en、zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [vitw@2m-20261013-final-v4-20261127](../../catalog/text_final_v4.yaml#L558) | 1,085.4 | 已登记 | 没有 |
| [vitw@icefall-20260908](../../catalog/icefall_runtime.yaml#L2580) | 1,085.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw/` |
| [vitw@legacy-20260804](../../catalog/icefall_base.yaml#L2192) | 1,085.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw/` |
| [vitw_far_field@icefall-20260908](../../catalog/icefall_runtime.yaml#L3093) | 77.3 | 已登记：远场子集 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_far_field/` |
| [vitw_far_field@punc-teacher-v1-20261029](../../catalog/punc_teacher_v1.yaml#L60) | 4.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_far_field/` |
| [vitw_far_field@punc-written-v1-20261029](../../catalog/zh_punc_written_v1.yaml#L532) | 77.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_far_field/` |
| [vitw_real_distortion@eval-20260804](../../catalog/open_audio_eval.yaml#L2838) | 0.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_real_distortion/` |
| [vitw_real_dropout@eval-20260804](../../catalog/open_audio_eval.yaml#L2871) | 0.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_real_dropout/` |
| [vitw_real_echo@eval-20260804](../../catalog/open_audio_eval.yaml#L2904) | 0.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_real_echo/` |
| [vitw_real_far_field@eval-20260804](../../catalog/open_audio_eval.yaml#L2937) | 0.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_real_far_field/` |
| [vitw_real_mixed@eval-20260804](../../catalog/open_audio_eval.yaml#L2970) | 1.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_real_mixed/` |
| [vitw_real_noise@eval-20260804](../../catalog/open_audio_eval.yaml#L3003) | 0.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_real_noise/` |
| [vitw_real_obstructed@eval-20260804](../../catalog/open_audio_eval.yaml#L3036) | 0.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_real_obstructed/` |
| [vitw_real_recording@eval-20260804](../../catalog/open_audio_eval.yaml#L3069) | 0.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_real_recording/` |
| [vitw_syn_distortion@eval-20260804](../../catalog/open_audio_eval.yaml#L3102) | 0.8 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_syn_distortion/` |
| [vitw_syn_dropout@eval-20260804](../../catalog/open_audio_eval.yaml#L3135) | 0.8 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_syn_dropout/` |
| [vitw_syn_echo@eval-20260804](../../catalog/open_audio_eval.yaml#L3168) | 0.8 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_syn_echo/` |
| [vitw_syn_far_field@eval-20260804](../../catalog/open_audio_eval.yaml#L3201) | 0.8 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_syn_far_field/` |
| [vitw_syn_mixed@eval-20260804](../../catalog/open_audio_eval.yaml#L3234) | 2.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_syn_mixed/` |
| [vitw_syn_noise@eval-20260804](../../catalog/open_audio_eval.yaml#L3267) | 0.8 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_syn_noise/` |
| [vitw_syn_obstructed@eval-20260804](../../catalog/open_audio_eval.yaml#L3300) | 0.8 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_syn_obstructed/` |
| [vitw_syn_recording@eval-20260804](../../catalog/open_audio_eval.yaml#L3333) | 0.8 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw_syn_recording/` |

- `vitw@2m-20261013-final-v4-20261127`：vitw@2m-20261013 的训练文本终版 v4：在 vitw@2m-20261013-final-v1-20261120 上补做数字写成阿拉伯数字（规则 9，zh-num-v1）24,153 条，value 14,894 处、date 7,827 处、digits 4,195 处、percent 2,644 处、decimal 1,126 处、time 665 处、latin 45 处，按 audio-data-contract docs/reference/training-text.md（v4）。同一行里的场景文本跟着 target 改，热词表的词各自转换（原样出现在 target 里的不动）；其余字段、录音清单和音频照旧，引用起点版本的产物
- `vitw_far_field@icefall-20260908`：标注片段时长，重叠语音或多麦克风可能重复计时
- `vitw_far_field@punc-teacher-v1-20261029`：vitw_far_field@icefall-20260908 的 train 监督片段里的 Qwen3.8-27B 老师给 2500 句加的书面化标点（2296 句去掉标点后与输入一致，ok=true）：custom.punctuation_teacher 记输出 text、ok 和模型看到的无标点输入 input；custom.punctuation_hint.qwen 是提示用的 Qwen3-ASR 转写；其中 59 句是留出的评测句，另带学生 v1 的输出 custom.punctuation_student。这批句子用来微调 Qwen3-4B 学生，抽样见 amphiondata scripts/punctuation/build_teacher_set.py。只含这些句子，text 与父版本相同，不是标点后的文本；录音沿用父版本，不复制音频。中间产物，供复现和比较学生，不直接用于训练。脚本 scripts/punctuation/register_punc_intermediates.py
- `vitw_far_field@punc-written-v1-20261029`：vitw_far_field@icefall-20260908 训练集原标注加书面化标点（GB/T 15834，逗号从紧）：微调后的 Qwen3-4B（Qwen3.8-27B 的 9.6 万条输出蒸馏）以 Qwen3-ASR-1.7B 听音频得到的带标点转写作语气提示，只往原标注里插标点。模型改动了原文的条目，把模型输出的标点按字对齐搬回原标注；每条以 。？！ 结尾；原标注的字、空格（首尾除外）和大小写不变。没有汉字的条目（英文句子、拼读字母）和标注为空的条目原样保留。文件与源 supervisions 条数、顺序相同，只换 text。试点 200 条人工参照上：WenetSpeech markF1 92.4、其他来源 88.9（老师 93.2 / 88.2，原 FireRedPunc 79.8）。约一半条目是英文句子，原样保留（含原有英文标点）；中文条目原有的标点按新规范重加
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`vitw@2m-20261013-final-v1-20261120`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/vitw/`）

### wavefake

WaveFake 1.2.0 声码器伪造语音

语言：en、ja · 任务：deepfake_detection

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [wavefake@zenodo-5642694](../../catalog/wavefake.yaml#L1) | 181.1 | 已登记 | 没有 |

- `wavefake@zenodo-5642694`：WaveFake 1.2.0（Frank & Schönherr, NeurIPS 2021 Datasets）：用多种声码器把 LJSpeech（英文）和 JSUT（日文）的录音重合成或由 TTS 生成的伪造语音。这里收训练配方用到的 9 个目录：ljspeech_ 前缀 7 个（MelGAN、MelGAN-large、Multi-band MelGAN、Full-band MelGAN、HiFi-GAN、Parallel WaveGAN、WaveGlow，各 13,100 条，22.05 kHz）和 jsut_ 前缀 2 个（Multi-band MelGAN、Parallel WaveGAN，各 5,000 条，24 kHz），共 101,700 条、181.10 小时，全部 target 为 spoof，labels.generator 为目录名。真人侧是 ljspeech@1.1（同样的 LJ 录音编号，来源键共用 ljspeech 命名空间）；JSUT 真人录音没有收。WaveFake 里的 common_voices_prompts_from_conformer_fastspeech2_pwg_ljspeech（TTS）目录没有收。 经 COS 暂存目录 incoming/majunjie/20261210-deepfake/ 入库（AF-642，马浚杰从官方源下载上传，每个文件上传后读回比对 SHA256；开发机拉取后逐个文件对照上传清单 partial-batch-*.json 的 SHA256 和字节数核对）

### waxal-asr

19 种非洲语言语音（WAXAL）

语言：ach、aka、am、dag、dga、ee、ff、kpo、lg、ln、mas、mg、nyn、om、sid、sn、sog、ti、wal · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [waxal-asr@hf-e91442a8989b](../../catalog/multilingual_multispeaker.yaml#L296) | — | 未登记 | 快照 20260914 |

### worldspeech

台湾立法院与英语国家议会语音（WorldSpeech）

语言：en、zh · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [worldspeech@hf-b76b85395039](../../catalog/worldspeech.yaml#L1) | 6,741.7 | 已登记 | 没有 |
| [worldspeech@train-label-v1-20261202](../../catalog/worldspeech.yaml#L238) | 5,260.4 | 已登记 | 没有 |

- `worldspeech@hf-b76b85395039`：ETH Zurich 2026 年发布（NeurIPS 2026），全集 65,072 小时、88 种语言，来自各国议会、公共广播等机构的正式讲话；文本取自 人工转写的会议记录，用 ASR 对齐切段，每段带 CER（对 ASR 结果）、WADA-SNR、DNSMOS，发布时已滤到 CER ≤ 0.30。本地只下了 与本项目相关的 9 个配置，共 6,741.7 小时：zh_tw 台湾立法院 IVOD 1,443.9 h；英语 8 个议会 5,297.7 h，即美国众议院 3,712.1 h、澳大利亚 568.4 h、新西兰 435.7 h、赞比亚 291.3 h、肯尼亚 169.9 h、塞拉利昂 102.3 h、牙买加 9.6 h、 巴基斯坦旁遮普省 8.4 h。24 kHz Ogg Opus，en_us 和 en_pk 为单声道，其余英语为双声道，zh_tw 两者约各半。没有说话人标签。 CER 中位数：美澳新牙约 0.06–0.07，塞拉利昂、赞比亚、肯尼亚 0.14–0.18，巴基斯坦 0.21，zh_tw 0.22，后几者文本与语音 出入较大。已知问题：zh_tw 有完全重复的行（音频和文本都相同），train 31,791 行（135.1 h）、test 1,674 行（7.1 h）， language 字段混用 zh 和 Mandarin Chinese (Taiwan) 两种写法；zh_tw 367 行、英语 7 行音频被截断（标称 20 s，实际只有 1–8 KB，无法解码），统计时长时不计；en_au、en_nz 的 segment_id 不唯一（不同音频共用编号）。各配置 test 的源录音 几乎都也出现在 train 中（zh_tw 9,406 个中有 9,196 个），是按片段而不是按会话划分，不能当独立评测集。yue_hk 与已登记的 legco_speech 同源，没有下载；es、pt 由另一条工作线处理，其余语种不在范围内。CC BY-NC 4.0，不能商用，各来源条款更严时 以来源为准
- `worldspeech@train-label-v1-20261202`：WorldSpeech train 的 zh_tw 和 7 个英语议会逐段重新定文本（en_pk 不用：Qwen 与数据集自带 ASR 之间也对不上，多数不是英语）。官方文本是会议记录（编辑稿，不是逐字稿）。每段用 Qwen3-ASR-1.7B（英文 en、中文 zh）转写，两边统一写法后比（英文用 whisper 规整器后的 WER；中文繁转简、阿拉伯数字、去单字语气词、无调拼音后的 CER）：官方与 Qwen ≤10% 用官方文本（metadata.text_source official）；否则 Qwen 与数据集自带 ASR 转写 ≤10% 改用 Qwen 文本（qwen3-asr，metadata.official_text 留官方原文）；都不过的丢。门槛在每配置 1,000–2,000 段的试跑上定：官方 vs Qwen 中位 7–23%，Qwen vs 自带 ASR 中位 0–6%。抽看各 20 条：改用 Qwen 的都更贴近实际说的话（专名偶尔听错）；丢弃多是官方文本只覆盖音频的一部分或 Qwen 听错，zh_tw 的丢弃 12-02 另用 FireRedASR2-AED 整段照实转写核对：数据集自带 ASR 只转写官方文本覆盖的部分，并且也删口头词，所以官方文本只覆盖音频一部分、或 Qwen 照实写出“这个、就是”等口头词时，Qwen 无从确认。Qwen 与 FireRed ≤10% 的改用 Qwen 文本，单列为划分 train_zh_tw_rescue（metadata.firered_vs_qwen、firered_text）。试跑 2,000 段上 FireRed 与 Qwen ≤10% 的比例：官方文本段 95%，改用 Qwen 段 98%，丢弃段 81%。抽看救回的 20 条（差 5–10%）：约一半一字不差，其余有 1–5 字同音字或称谓错，和改用 Qwen 段相当。仍丢的 64.5 h 抽看 20 条，约 6 条其实可用。另丢解码失败、Qwen 循环输出和 zh_tw 完全重复的音频（87.5 h）。保留 / train 总时长（h）：en_us 2,779.2 / 3,525.5（其中官方文本 2,171.1），en_au 491.6 / 540.0，en_nz 376.2 / 413.7，en_zm 228.8 / 276.8，en_ke 129.5 / 162.4，en_sl 72.6 / 97.2，en_jm 8.0 / 9.1，zh_tw 898.0 / 1,370.2（其中官方文本 224.7），另救回 276.6（train_zh_tw_rescue 66,863 段，其中 FireRed 与 Qwen ≤5% 的 181.5 h）。按段长各档保留比例相近；丢弃集中在数据集 CER 高的段（en_us CER <0.1 保留 88%，0.2–0.3 保留 44%）。文本：英文按规则 2 标点集合确定性规整，词不改（去掉会议记录里的 HH:MM:SS 时间戳、国会记录的 `` '' 引号和分数里的反斜杠、Qwen 的星号斜体；含非拉丁字母的段丢）；中文繁转简，规则 7（空格）、5（字母连写，A.P.P. 写作 APP）、9（阿拉伯数字，Qwen 写的“四十percent”记作 40%），句末补句号。音频是版本目录 audio/<cfg>/ 下每段原始 Ogg Opus（24 kHz，单声道或双声道，见音频索引 channels）。test 与 train 共用源录音，不用 test。CC BY-NC 4.0，用户 2026-12-01 确认可用于训练
- 含派生版本（与源数据可能重叠）

### wutheringwaves

《鸣潮》多语配音，TTS 用

语言：en、ja、ko、zh · 任务：语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [wutheringwaves@tts-unified-v0.1](../../catalog/tts_unified.yaml#L1557) | 134.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/wutheringwaves/`、`amphion-tts-data-1373259071:WutheringWaves-2.2/`（原始数据） |

- `wutheringwaves@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等

### yodas_granary_es_pt

YouTube 西语/葡语人工字幕语音（YODAS）

语言：es、pt · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [yodas_granary_es_pt@es000-clean-v1-20261111](../../catalog/yodas_granary_es_clean.yaml#L2) | 2,442.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/yodas_granary_es_pt/` |
| [yodas_granary_es_pt@hf-969944574ea3](../../catalog/yodas_granary_es_pt.yaml#L1) | 3,658.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/yodas_granary_es_pt/` |
| [yodas_granary_es_pt@pt-train-v3-20261204](../../catalog/pt_train_v3.yaml#L555) | 1,201.4 | 已登记 | 没有 |
| [yodas_granary_es_pt@pt-train-v3-20261204-hwconf-v1-20261207](../../catalog/pt_train_v3.yaml#L1247) | 525.0 | 已登记 | 没有 |
| [yodas_granary_es_pt@pt000-clean-v1-20261114](../../catalog/yodas_granary_pt_clean.yaml#L2) | 1,202.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/yodas_granary_es_pt/` |

- `yodas_granary_es_pt@es000-clean-v1-20261111`：YODAS-Granary 西语人工字幕分区 es000 的清洗版本：Parquet 里嵌的 16 kHz WAV 解成 FLAC 放在本版本目录（约 157 GB）， 731,196 句 / 2,452.45 h 经 Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v7）保留 726,015 句 / 2,442.89 h （asr_only 75.91 h、ast 2,366.98 h；≥30 s 的长段 938.37 h）。丢弃 0.39% 时长，不集中在某类时长或某些视频； 试跑、被拒样本和误杀率见 run_dir README。es000 的视频 99% 也在 yodas_es@legacy 里，不要两者叠加
- `yodas_granary_es_pt@hf-969944574ea3`：YODAS-Granary 里西语、葡语的人工字幕分区（es000、pt000），音频已切成句子；asr_only 与 ast 两个划分都带原文转写，ast 另有英文翻译。自动字幕分区（es100–108、pt100–103，约 4 TB）未下载。地区未区分。es000 的视频 99%（23,976/24,208 个）也在 yodas_es 里，是同一批 YouTube 音频、切分和转写不同，西语部分不要与 yodas_es 一起累计；葡语此前没有登记 YODAS
- `yodas_granary_es_pt@pt-train-v3-20261204`：YODAS-Granary 葡语字幕。在 yodas_granary_es_pt@pt-train-v2-20261129 上删去 2,149 条、0.45 h，改写 14 条，保留 540,442 条 / 1201.44 h。删去：清洗时因太短直接放行、没有引擎与标注完全一致的行；只剩事件标注的行；删完标注后不到 2 个词、又没有引擎读对的行；删完标注后与葡语评测句（≥3 词）相同的行。改写：删去括号里的事件标注（(Risos)、(Aplausos)、(Música) 等），以及句末单独成句、引擎都没听到的标注词（如演讲结尾的 "Aplausos."）。改过的行在 custom.text_revision 里保留原文和删掉的内容。起因：open-audio-llm-23 12-04 反馈葡语第一轮训练后，模型在没有人声的片段上输出 aham、não、Riso.、(Risos) (Aplausos) 等，和这两类训练行的文本一致。录音清单沿用上一版。被删、被改的每一行见 revision_log；抽检与误杀估计见运行目录 README
- `yodas_granary_es_pt@pt-train-v3-20261204-hwconf-v1-20261207`：yodas_granary_es_pt@pt-train-v3-20261204 里有热词的行（153,437 条）的热词训练版本，做法同 es-train-hwconf-v1：每行一条 asr_hotwords 记录，记录 ID、文本、热词与父版本相同，metadata.confusable_hotwords 为干扰词（训练时按 hotword_confusable_prob 放进列表），metadata.confusable_kinds 标明来源。每个热词最多 3 个，两种来源交替取： sound 为读音相近的真实葡语热词（hotword_bench 的葡语读音键与编辑距离，词库是各训练集的热词标注、至少出现两次，42,667 个）；neighbor 为检索器文本近邻表里的词，先删掉评测正确词 41,778 个、其他文字乱码 633 个、只差标点空格大小写和重音（重音）的 4,778 个、互相包含的 246,732 个、简单词形变化（复数词尾）的 1,194 个、读音键相同的拼写变体 11,692 个、缩写 505 个；再由 LLM 判断（judge_confusables.py：qwen-plus 判每个词的前 8 个候选，可用的不足 3 个时补判下一批 8 个，qwen3.7-plus 复核 qwen-plus 留下的），任一轮判为同指、同义或译名的 61,543 个、同一个词换形式的 77,696 个、不是真实词的 268,066 个删掉，没送 LLM 判过的 787,318 个不用，留下 386,924 个（各数字是全部来源合计的候选次数）；sound 候选做同样的检查。逐行再删与本行热词只是写法不同的、出现在本行文本里的。评测正确词（hotword_bench@pt-v1-20261117）不进候选，重叠 0。143,335 条（93.4%）有干扰词，平均每条 3.982 个。录音不复制，audio_index 指向父版本的源文件。open-audio-llm-b2 第十轮热词抗干扰实验（Flow AF-474）要求。质检与 20 条样例见 qc.yaml
- `yodas_granary_es_pt@pt000-clean-v1-20261114`：YODAS-Granary 葡语人工字幕分区 pt000 的清洗版本：Parquet 里嵌的 16 kHz WAV 解成 FLAC 放在本版本目录（约 79 GB）， 547,603 句 / 1,205.96 h 经 Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v7）保留 544,192 句 / 1,202.34 h （asr_only 18.29 h、ast 1,184.05 h；≥30 s 的长段 241.50 h）。丢弃 0.30% 时长， 主要是字幕只写了音频一部分或与音频不符；不集中在某类时长或某些视频（11,951 个视频里 8 个整段丢弃，丢弃最多的 20 个视频占全部丢弃 8.9%）
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`yodas_granary_es_pt@pt-train-v2-20261129`（COS：没有）

### yodas_zh_codeswitch

YouTube 中英混说视频片段（YODAS 子集）

语言：en、zh · 任务：语音识别、语码转换语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [yodas_zh_codeswitch@clean-zhen-v1-20261117](../../catalog/zhen_cs_clean.yaml#L424) | 24.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/yodas_zh_codeswitch/` |
| [yodas_zh_codeswitch@hf-6def75d98d50](../../catalog/yodas_zh_codeswitch.yaml#L1) | 29.1 | 已登记 | 没有 |

- `yodas_zh_codeswitch@clean-zhen-v1-20261117`：yodas_zh_codeswitch@hf-6def75d98d50 train 的中英混说清洗版本。音频解到本版本目录 audio/（16 kHz 单声道 PCM16，float 或多声道源转换），lhotse 清单在 manifests/；转写统一为 zhen-norm-v1（opencc 逐字繁转简，不做词汇替换；汉字之间、中英交界不留空格；英文单词之间一个空格；英文大小写保持源文本），原文存 custom.original_text。再用 Qwen3-ASR-1.7B 与 MOSS-Transcribe-Diarize 双引擎一致性清洗（与 TALCS、CS-Dialogue 的 clean-dual-qwen-moss-v1-20261009 同一组合和门槛），之后执行 zhen-post-v1 规则。逐条写入 custom.clean，不删除记录，读取时按 custom.clean.pass 过滤：46,583 句中 pass 41,211（24.5548 h）、reject 5,372。YODAS 中英混说视频字幕片段。被拒的主要是英文/韩语音频配中文翻译字幕（no_valid_engine、insufficient_engines）、粤语音频配普通话字幕和字幕缩写（bad_annotation）；post 规则另丢弃 366 句两个引擎都听成粤语的保留句。试跑抽检和规则依据见 run_dir 的 README
- `yodas_zh_codeswitch@hf-6def75d98d50`：从 espnet/yodas 的 zh000 子集里挑出有中英混说的 176 个 YouTube 视频，46,583 段、29.1 小时，16 kHz 单声道。内容以数码、 硬件、枪械等测评讲解为主，常见英文词有 GPU、CPU、Android、iPhone、pixel。19% 的中文句子含英文词；混说按视频筛选，不保证每段 都有英文。文本是视频字幕（简体为主，少量繁体），不是逐字转写。只下载了 default 配置（原始文本），没有下载上传者清洗过文本的 clean 配置（音频相同）；default 只有 train，不分评测集。CC BY 3.0（随 YODAS 的视频许可）
- 含派生版本（与源数据可能重叠）

### zenless_voice

《绝区零》多语配音，TTS 用

语言：en、ja、ko、zh · 任务：语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [zenless_voice@tts-unified-v0.1](../../catalog/tts_unified.yaml#L1649) | 554.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/zenless_voice/`、`amphion-tts-data-1373259071:zenless-voice/`（原始数据） |

- `zenless_voice@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等

## 其他语言数据

### aqqd_v3

AQQD V3 阿语朗读录音，含十种诵读风格

语言：ar · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [aqqd_v3@ar-train-v1-20261217](../../catalog/af433_r10_relabel.yaml#L143) | 87.4 | 已登记 | 没有 |
| [aqqd_v3@hf-0ce4d6cfddc7](../../catalog/aqqd_v3.yaml#L1) | 99.3 | 已登记 | 没有 |

- `aqqd_v3@ar-train-v1-20261217`：AQQD V3 补逐字稿：文件名里的节范围不准，部分是一节里的片段，所以按 ASR 在本章经文里定位实际读的那一段（连续词），文字取这一段的 Hafs 经文；片段不是整节时，文字是这几个词加句号（custom.whole_verses 为 false）。Hafs 标准经文（Tanzil 1.1 simple，去章首 basmala，ar-v1 规整）作文字，不用 ASR 的字；whisper-large-v3 先转写，不过的再用 Qwen3-ASR-1.7B，取两个引擎里较好的一个和预期经文比（含开头 isti'adha / basmala 四种前缀变体），去空格字错率 ≤0.15、两端各缺字 ≤10% 才收，对不上的丢掉、不改写。断字母开头的经文（如 الم）ASR 判不了，整节丢掉。门槛在 961 条样本上校准过（run_dir README「校准」一节）。 风格 S5 里混有 Quran Audio 的原录音：逐条和名称范围内 Quran Audio 的同节录音比波形，归一化互相关 ≥0.5 的 1,195 条去掉（同录音 0.87–0.999，不同录音 ≤0.36）。各风格通过率 91–97%。保留 27,382 条 / 87.39 h，去掉评测重合记录后 24,281 条 / 76.95 h
- `aqqd_v3@hf-0ce4d6cfddc7`：14 个分卷组成一个 ZIP。以 AQQD_V3_audio_manifest.csv 的 relative_path 定位录音，保留 pcm_sha256、reciter、style 和章、节范围。 310 个朗读者编码未经独立身份核实。按朗读者划分时，同一编码的所有风格放在一起，R000 和 R1000 各自不可拆分。 只有描述性标注，缺逐字转写。补标后须复核评测同句及跨库同源，再生成训练记录
- 含派生版本（与源数据可能重叠）

### audioset_road_traffic

AudioSet 道路交通噪声

语言：und · 任务：noise

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [audioset_road_traffic@legacy-20260804](../../catalog/audioset_road_traffic.yaml#L1) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/audioset_road_traffic/` |

### banspeech_bn

孟加拉语语音识别数据（BanSpeech）

语言：bn · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [banspeech_bn@legacy](../../catalog/legacy_multilingual.yaml#L282) | 6.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/banspeech_bn/` |

- 有无标点版本

### casablanca

Casablanca 八种阿拉伯语方言

语言：ar · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [casablanca@hf-8951b1b88e28](../../catalog/multilingual_asr_sources.yaml#L1757) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/casablanca/` |

- `casablanca@hf-8951b1b88e28`：UBC-NLP Casablanca 的 test 划分（阿尔及利亚、埃及、约旦、毛里塔尼亚、摩洛哥、巴勒斯坦、阿联酋、也门），音频以 wav 字节存在 parquet 内；validation 未下载。仅限非商业用途

### cbtts_bn

孟加拉语语音识别数据（CBTTS）

语言：bn · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [cbtts_bn@legacy](../../catalog/legacy_multilingual.yaml#L316) | 20.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cbtts_bn/` |

- 有含标点版本

### cetuc

巴西葡语朗读，101 人各约 1,000 句（CETUC）

语言：pt · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [cetuc@hf-6dbc8081d35f](../../catalog/cetuc.yaml#L1) | 144.7 | 已登记 | 没有 |
| [cetuc@pt-train-v2-20261129](../../catalog/pt_train_v2.yaml#L692) | 144.2 | 已登记 | 没有 |
| [cetuc@pt-train-v2-20261129-hwconf-v1-20261207](../../catalog/pt_train_v3.yaml#L1631) | 44.9 | 已登记 | 没有 |

- `cetuc@hf-6dbc8081d35f`：CETUC 巴西葡语朗读语料（FalaBrasil 整理后 2025-07 上传 Hugging Face），101 位说话人、共 100,998 句、144.7 小时， 16 kHz 单声道 WAV，每句一个同名 txt 转写（小写、无标点、数字写成词）。按说话人划分 train 81 人、dev 10 人、test 10 人， 说话人不重叠，但所有人朗读的是同一份约 1,000 句的文本表（抽查 train、dev、test 共 11 位说话人，每人的句子集合都是同样的 997 句），dev/test 的文本 都在 train 里出现过，只能用来看说话人泛化，不能当作文本未见过的测试集。每位说话人一个 tar.gz，包里带 macOS 生成的 ._ 元数据文件，读取时要跳过
- `cetuc@pt-train-v2-20261129`：CETUC 训练版本（101 人各读同一张约 1,000 句的文本表，巴西葡语朗读；原 train / dev / test 都作训练用，scripts/build_manifests_pt.py）。原转写全小写、没有标点，每个不同的句子过一次 pt-v1 标点老师，词不变才采用（997 句里 993 句采用）。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-11-29），只用清洗通过的行。去掉文本与葡语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；评测句至少 3 个含字母或数字的词，否则会误伤“não”“sim”这类单词句）：pt-eval-v1-20261117 的 CV 27.0 dev/test、MLS dev/test、FLEURS test，CV 17.0 test，mTEDx pt test，CORAA / MUPE / NURC-SP 的 test（scripts/pt_eval_text.py）；含拉丁、希腊以外文字（希伯来、西里尔、孟加拉、阿拉伯等，多为引擎串语种）的行去掉。保留 100,672 句 / 144.18 h（源 100,998 句 / 144.66 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），只保留在文本里以整词出现的（30,767 句有）。葡语第二轮（用户 2026-11-29 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README 和 finalize.json。评测隔离检查（open-audio-llm PR #175 规则，scripts/pt_eval_overlap.py）没有命中，无 exclude 名单
- `cetuc@pt-train-v2-20261129-hwconf-v1-20261207`：cetuc@pt-train-v2-20261129 里有热词的行（30,767 条）的热词训练版本，做法同 es-train-hwconf-v1：每行一条 asr_hotwords 记录，记录 ID、文本、热词与父版本相同，metadata.confusable_hotwords 为干扰词（训练时按 hotword_confusable_prob 放进列表），metadata.confusable_kinds 标明来源。每个热词最多 3 个，两种来源交替取： sound 为读音相近的真实葡语热词（hotword_bench 的葡语读音键与编辑距离，词库是各训练集的热词标注、至少出现两次，42,667 个）；neighbor 为检索器文本近邻表里的词，先删掉评测正确词 41,778 个、其他文字乱码 633 个、只差标点空格大小写和重音（重音）的 4,778 个、互相包含的 246,732 个、简单词形变化（复数词尾）的 1,194 个、读音键相同的拼写变体 11,692 个、缩写 505 个；再由 LLM 判断（judge_confusables.py：qwen-plus 判每个词的前 8 个候选，可用的不足 3 个时补判下一批 8 个，qwen3.7-plus 复核 qwen-plus 留下的），任一轮判为同指、同义或译名的 61,543 个、同一个词换形式的 77,696 个、不是真实词的 268,066 个删掉，没送 LLM 判过的 787,318 个不用，留下 386,924 个（各数字是全部来源合计的候选次数）；sound 候选做同样的检查。逐行再删与本行热词只是写法不同的、出现在本行文本里的。评测正确词（hotword_bench@pt-v1-20261117）不进候选，重叠 0。26,024 条（84.6%）有干扰词，平均每条 2.872 个。录音不复制，audio_index 指向父版本的源文件。open-audio-llm-b2 第十轮热词抗干扰实验（Flow AF-474）要求。质检与 20 条样例见 qc.yaml
- 含派生版本（与源数据可能重叠）

### ciempiess

墨西哥西班牙语广播语音（CIEMPIESS LIGHT）

语言：es · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [ciempiess_balance@clean-v1-20261114](../../catalog/es_pt_spont_clean.yaml#L2) | 18.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ciempiess_balance/` |
| [ciempiess_balance@hf-e48eac011954](../../catalog/ciempiess_balance.yaml#L1) | 18.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ciempiess_balance/` |
| [ciempiess_complementary@hf-3401a78c38d7](../../catalog/ciempiess_complementary.yaml#L1) | 0.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ciempiess_complementary/` |
| [ciempiess_fem@clean-v1-20261114](../../catalog/es_pt_spont_clean.yaml#L68) | 13.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ciempiess_fem/` |
| [ciempiess_fem@hf-e49f428d174b](../../catalog/ciempiess_fem.yaml#L1) | 13.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/ciempiess_fem/` |
| [ciempiess_light@hf-3d6afb2b3b8d](../../catalog/ciempiess_light.yaml#L1) | 18.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/ciempiess_light/` |
| [ciempiess_test@hf-c134fff8e335](../../catalog/ciempiess_test.yaml#L1) | 8.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/ciempiess_test/` |

- `ciempiess_balance@clean-v1-20261114`：墨西哥西语广播访谈 CIEMPIESS Balance。8,555 句 / 18.34 h 经 Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v8：西/葡数字拼写、por que/porque 统一后比较）保留 8,524 句 / 18.29 h，丢弃 31 句 / 0.05 h（0.3% 时长）。首轮 Qwen 未固定语言，被拒句子用固定语言的 Qwen 复核后按同一规则重判。试跑、抽检和误杀估计见 run_dir README
- `ciempiess_balance@hf-e48eac011954`：墨西哥中部口音广播对话，男女时长均衡，官方完整版本
- `ciempiess_complementary@hf-3401a78c38d7`：墨西哥中部口音的孤立词朗读，按音素均衡挑词，用来补足少见音素
- `ciempiess_fem@clean-v1-20261114`：墨西哥西语女声广播 CIEMPIESS Fem。6,505 句 / 13.92 h 经 Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v8：西/葡数字拼写、por que/porque 统一后比较）保留 6,483 句 / 13.87 h，丢弃 22 句 / 0.05 h（0.3% 时长）。首轮 Qwen 未固定语言，被拒句子用固定语言的 Qwen 复核后按同一规则重判。试跑、抽检和误杀估计见 run_dir README
- `ciempiess_fem@hf-e49f428d174b`：女声广播语音，大部分为墨西哥口音（12.0 h），另有多米尼加、委内瑞拉、阿根廷、萨尔瓦多少量；按 country 字段可区分
- `ciempiess_light@hf-3d6afb2b3b8d`：墨西哥西语 CIEMPIESS LIGHT 官方完整版本
- `ciempiess_test@hf-c134fff8e335`：墨西哥西语独立测试集，只用于评测，不进训练
- 含派生版本（与源数据可能重叠）

### cml_tts_fr

法语有声书朗读（CML-TTS）

语言：fr · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [cml_tts_fr@legacy](../../catalog/legacy_multilingual.yaml#L1338) | 316.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/cml_tts_fr/` |

- 有含标点版本

### common_voice_ar

CV 24.0 阿拉伯语 dev/test

语言：ar · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [common_voice_ar@ar-eval-v1-20261127](../../catalog/ar_eval_v1.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_ar/` |
| [common_voice_ar@ar-holdout-v1-20261228](../../catalog/ts_data_1228.yaml#L109) | — | 未登记 | 没有 |
| [common_voice_ar@ar-teacher-cohere-20261230v2](../../catalog/af941_ar_cohere_v2_20261230.yaml#L1) | 34.7 | 已登记 | 没有 |
| [common_voice_ar@ar-train-v1-20261128](../../catalog/ar_train_v1.yaml#L2) | 37.3 | 已登记 | 没有 |
| [common_voice_ar@ar-train-v1-20261128-hwconf-v1-20261207](../../catalog/ar_train_v1.yaml#L1481) | 6.4 | 已登记 | 没有 |
| [common_voice_ar@asr-qc-pilot-v1-20261226](../../catalog/asr_qc_pilot_20261226.yaml#L1) | — | 未登记 | 没有 |
| [common_voice_ar@hf-8262c16bf297](../../catalog/multilingual_asr_sources.yaml#L344) | 60.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_ar/` |
| [common_voice_ar@legacy](../../catalog/legacy_multilingual.yaml#L1) | 58.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_ar/` |

- `common_voice_ar@ar-eval-v1-20261127`：阿拉伯语评测使用 common_voice_ar@legacy 同名划分。dev 和 test 按说话人标签与迁移版 train 隔离，仍有同句。训练须排除评测说话人和同句。仅限评测
- `common_voice_ar@ar-holdout-v1-20261228`：阿语留出键及配套名单。普通 ASR 仅按 include-priority 从迁移版 train 选取 2,689 条，排除名单单独使用无法还原此子集
- `common_voice_ar@ar-teacher-cohere-20261230v2`：AF-941 V2 阿语 Cohere Transcribe 2.0 全量清洗版（common_voice_ar@ar-train-v1-20261128 派生）：保留 29,855 条 / 34.676 h（含热词行 5,061 条），已同步剔除 common_voice_ar@ar-holdout-v1-20261228 全部留出键（零重合），规则为非空、hit_eos、lp_p10 >= -0.3、ctc_cover <= 4.0、ar-v1 规整、剔除 ar-4/ar-5 及双评测集同句隔离。配套热词白名单 train_hotwords_include_records 已随版本登记
- `common_voice_ar@ar-train-v1-20261128`：阿语普通识别。合并迁移版 train 和 CV17 other，排除已知开发测试说话人和规整同句。 原清单按时长、双引擎核对和文字规则从 32,793 条中保留 32,353 条，共 37.27 小时。 其中 5,615 条附模型标注的热词。原稿和规整稿分别保存。 这些是追加隔离前的统计量。训练时须合并新旧排除，历史顺序和缓存需据此重建。 首批 2,710 条普通识别选集另从迁移版 train 读取
- `common_voice_ar@ar-train-v1-20261128-hwconf-v1-20261207`：common_voice_ar@ar-train-v1-20261128 里有热词的行（5,615 条）的热词训练版本，做法同 es-train-hwconf-v1：每行一条 asr_hotwords 记录，记录 ID、文本、热词与父版本相同，metadata.confusable_hotwords 为干扰词（训练时按 hotword_confusable_prob 放进列表），metadata.confusable_kinds 标明来源。每个热词最多 3 个，两种来源交替取： sound 为读音相近的真实阿语热词（hotword_bench 的阿语读音键与编辑距离，词库是各训练集的热词标注、至少出现两次，35,979 个）；neighbor 为检索器文本近邻表里的词，先删掉评测正确词 16,502 个、其他文字乱码 56,192 个、只差标点空格大小写和重音（元音符号、hamza 写法）的 10,591 个、互相包含的 264,777 个、简单词形变化（冠词与前缀、复数与阴性词尾）的 14,262 个、读音键相同的拼写变体 10,161 个、缩写 31 个；再由 LLM 判断（judge_confusables.py：qwen-plus 判每个词的前 8 个候选，可用的不足 3 个时补判下一批 8 个，qwen3.7-plus 复核 qwen-plus 留下的），任一轮判为同指、同义或译名的 82,841 个、同一个词换形式的 165,614 个、不是真实词的 285,623 个删掉，没送 LLM 判过的 532,469 个不用，留下 198,953 个（各数字是全部来源合计的候选次数）；sound 候选做同样的检查。逐行再删与本行热词只是写法不同的、出现在本行文本里的。评测正确词（hotword_bench@ar-v1-20261127、ts_asr_hotwords@ar-v1-20261127）不进候选，重叠 0。5,168 条（92.0%）有干扰词，平均每条 2.887 个。录音不复制，audio_index 指向父版本的源文件。open-audio-llm-b2 第十轮热词抗干扰实验（Flow AF-474）要求。质检与 20 条样例见 qc.yaml
- `common_voice_ar@hf-8262c16bf297`：Common Voice 17.0 ar 的非官方 HF 镜像（官方 Mozilla 仓库需要授权），与 common_voice_pt@hf-8262c16bf297 同一修订。2026-11-10 只下载了 test；2026-11-28 补下 other（录了音、投票未满的录音）的音频，以及 other / dev / train / validated 表，给阿拉伯语训练补充说话人（common_voice_ar@ar-train-v1-20261128）。dev、train、validated 只有表、没有音频（train 音频用 Common Voice 24.0，即 common_voice_ar@legacy）。other 音频解包在 versions/ar-train-v1-20261128/audio/，不在本快照目录内
- 有含标点版本
- 含派生版本（与源数据可能重叠）

### common_voice_bn

众包朗读孟加拉语（Common Voice）

语言：bn · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [common_voice_bn@legacy](../../catalog/legacy_multilingual.yaml#L350) | 67.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_bn/` |

- 有含标点版本

### common_voice_de

众包朗读德语（Common Voice）

语言：de · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [common_voice_de@hf-8262c16bf297](../../catalog/multilingual_asr_sources.yaml#L804) | 27.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_de/` |
| [common_voice_de@legacy](../../catalog/legacy_multilingual.yaml#L595) | 1,034.8 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_de/` |

- `common_voice_de@hf-8262c16bf297`：Common Voice 17.0 de 的非官方 HF 镜像（官方 Mozilla 仓库需要授权），只下载了 test，与 common_voice_pt@hf-8262c16bf297 同一修订
- 有含标点版本

### common_voice_es

众包朗读西班牙语（Common Voice）

语言：es · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [common_voice_es@americas-v1-20261103](../../catalog/common_voice_es_americas.yaml#L1) | 261.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_es/` |
| [common_voice_es@cv27-train-hwconf-v1-20261111](../../catalog/cv27_es_hotwords.yaml#L68) | 674.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_es/` |
| [common_voice_es@cv27-train-v1-20261111-final-v1-20261120](../../catalog/text_final_v1_es.yaml#L91) | 1,355.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_es/` |
| [common_voice_es@es-train-hwconf-v1-20261111-final-v1-20261120](../../catalog/text_final_v1_es.yaml#L155) | 247.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_es/` |
| [common_voice_es@es-train-v1-20261108-final-v1-20261120](../../catalog/text_final_v1_es.yaml#L294) | 514.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_es/` |
| [common_voice_es@hf-8262c16bf297](../../catalog/multilingual_asr_sources.yaml#L532) | 26.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_es/` |
| [common_voice_es@legacy](../../catalog/legacy_multilingual.yaml#L997) | 568.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_es/` |
| [common_voice_es@mdc-27.0](../../catalog/common_voice_27.yaml#L2) | 1,355.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_es/` |

- `common_voice_es@americas-v1-20261103`：从现有 Common Voice 西语（CV 24.0）里按说话人自填口音选出美洲六个预设口音的录音，不复制音频，音频仍读原版本。没填口音的录音（约占六成）无法判断地区，没有收入
- `common_voice_es@cv27-train-hwconf-v1-20261111`：common_voice_es@cv27-train-v1-20261111 里有热词的行（469,488 条，全部 clean 通过）的热词训练版本：每行一条 asr_hotwords 记录，文本、热词与父版本相同，metadata.confusable_hotwords 为读音相近的真实西语热词，训练时按 hotword_confusable_prob 作为干扰词放进列表（同 police_terms_single_train@hotwords-confusable-v1-20261102）。近音词检索复用评测集 hotword_bench@es-v1-20261111 的西语读音键（拉美读法：seseo、yeísmo、b/v、h 不发音等）与编辑距离，每个热词最多 3 个，读音最近的优先；词库只用 CV es / MLS es 训练集（es-train-v1）与 CV 27.0 增量的热词标注（120,633 个），去掉了评测集三个 split 的全部正确词。剔除两类候选：与本条热词只是同一个词不同写法的（读音键忽略空格、ñ/ny/gn 与 n、y 与 i 不区分后相同，如 Sara/Sarah、Cataluña/Catalunya、España/espana、Monte Verde/Monteverde，当负例会教模型拒绝与录音一致的写法），以及出现在本条文本里的。310,629 条（66.2%）有近音词，平均每条 3.201 个；近音词与评测正确词重叠 0。录音不复制，audio_index 指向 mdc-27.0 源文件。检索结果见 mined/confusables.jsonl.gz，质检与 20 条样例见 qc.yaml
- `common_voice_es@cv27-train-v1-20261111-final-v1-20261120`：common_voice_es@cv27-train-v1-20261111 的西语训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1，西语 es-v1） 规整，替代原版本：恢复 Common Voice 27.0 原句的标点并按 es-v1 书面写法规整（es-1）980,450 条；单字母词旧写法 á/é/ó 改为 a/e/o（es-2）482 条。同一行里的场景文本、热词标注文本和热词列表一起改；其余字段、录音清单和音频照旧，引用原版本的产物
- `common_voice_es@es-train-hwconf-v1-20261111-final-v1-20261120`：common_voice_es@es-train-hwconf-v1-20261111 的西语训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1，西语 es-v1） 规整，替代原版本：单字母词旧写法 á/é/ó 改为 a/e/o（es-2）9 条。同一行里的场景文本、热词标注文本和热词列表一起改；其余字段、录音清单和音频照旧，引用原版本的产物
- `common_voice_es@es-train-v1-20261108-final-v1-20261120`：common_voice_es@es-train-v1-20261108 的西语训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1，西语 es-v1） 规整，替代原版本：单字母词旧写法 á/é/ó 改为 a/e/o（es-2）52 条。同一行里的场景文本、热词标注文本和热词列表一起改；其余字段、录音清单和音频照旧，引用原版本的产物
- `common_voice_es@hf-8262c16bf297`：Common Voice 17.0 es 的非官方 HF 镜像（官方 Mozilla 仓库需要授权），只下载了 test，与 common_voice_pt@hf-8262c16bf297 同一修订
- `common_voice_es@mdc-27.0`：Common Voice Scripted Speech 27.0 西语（Mozilla Data Collective cmu5kitx700pemi073feoiqqu）相对 common_voice_es@legacy（CV 24.0）的增量： validated 新增 + other（未投票够的录音），去掉 24.0 已有录音和 27.0、24.0 dev/test 的说话人和句子后 1,046,251 句 / 1,408.59 h， 经 Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v7）保留 980,450 句 / 1,355.54 h（validated 27.37 h、other 1,328.17 h）。 与 common_voice_es@legacy / es-train-v1-20261108 没有重复录音，可叠加使用。被拒集中在少数批量上传空录音的说话人和 <2 s 录音； 试跑、被拒样本和误杀率见 run_dir README
- 有含标点版本
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`common_voice_es@cv27-train-v1-20261111`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_es/`）、`common_voice_es@es-train-hwconf-v1-20261111`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_es/`）、`common_voice_es@es-train-v1-20261108`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_es/`）

### common_voice_fr

众包朗读法语（Common Voice）

语言：fr · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [common_voice_fr@hf-8262c16bf297](../../catalog/multilingual_asr_sources.yaml#L668) | 26.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_fr/` |
| [common_voice_fr@legacy](../../catalog/legacy_multilingual.yaml#L1408) | 924.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_fr/` |

- `common_voice_fr@hf-8262c16bf297`：Common Voice 17.0 fr 的非官方 HF 镜像（官方 Mozilla 仓库需要授权），只下载了 test，与 common_voice_pt@hf-8262c16bf297 同一修订
- 有含标点版本

### common_voice_hi

Common Voice 17 印地语朗读

语言：hi · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [common_voice_hi@hf-8262c16bf297](../../catalog/multilingual_asr_sources.yaml#L1237) | 7.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_hi/` |

- `common_voice_hi@hf-8262c16bf297`：Common Voice 17.0 hi 的非官方 HF 镜像（官方 Mozilla 仓库需要授权），只下载了 dev/test，与 common_voice_pt@hf-8262c16bf297 同一修订

### common_voice_id

Common Voice 17 印尼语朗读

语言：id · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [common_voice_id@hf-8262c16bf297](../../catalog/multilingual_asr_sources.yaml#L1562) | 8.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_id/` |
| [common_voice_id@hf-8262c16bf297-train](../../catalog/multilingual_asr_sources.yaml#L2515) | 7.7 | 已登记 | 没有 |
| [common_voice_id@id-eval-v1-20261203](../../catalog/ml_eval_v1.yaml#L569) | — | 未登记 | 没有 |
| [common_voice_id@id-train-v1-20261203](../../catalog/id_train_v1.yaml#L110) | 7.7 | 已登记 | 没有 |

- `common_voice_id@hf-8262c16bf297`：Common Voice 17.0 id 的非官方 HF 镜像（官方 Mozilla 仓库需要授权），只下载了 dev/test，与 common_voice_pt@hf-8262c16bf297 同一修订
- `common_voice_id@hf-8262c16bf297-train`：Common Voice 17.0 id 的非官方 HF 镜像（官方 Mozilla 仓库需要授权）的 train 部分：train 音频和转写、validated.tsv 与 clip_durations.tsv。dev/test 已在 common_voice_id@hf-8262c16bf297 登记，这里是同一修订的 train，供印尼语训练和 TS 目标说话人使用（训练前要去掉 dev/test 的说话人和句子）
- `common_voice_id@id-eval-v1-20261203`：印尼语评测用的 Common Voice 17.0 官方 dev / test 划分的 Lhotse 清单（common_voice_id@hf-8262c16bf297，音频为 mp3 原件，文本为原句，未清洗、未改写；dev 31 人、test 335 人）。dev 与 test 一起供 TS-ASR、跨语言注册与背景人声评测集取说话人，test 供普通 ASR 与热词评测集取目标句。说话人与同一版本的 train 零重叠，dev 与 test 说话人不重叠（validated.tsv 里另有这些说话人的 11,482 条不在 dev/test 的录音，训练若用 validated 须按说话人去掉）；与训练候选文本相同的句子数记在版本目录 overlap.json，印尼语训练版本须去掉这些说话人（ml-benchmarks-20261203/eval-speakers/id.txt）和句子。只用于评测，不进训练
- `common_voice_id@id-train-v1-20261203`：Common Voice 17.0 印尼语 train 训练版本（common_voice_id@hf-8262c16bf297-train 的 train.tsv，mp3 原件从 train 音频包里原样取出，不重新编码；scripts/build_hf_ml.py）。文本是 CV 的朗读提示句。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点、大小写照原样），整理成书面形式但不改词：去掉零宽字符，标点前不留空格，首字母大写，句末没有 . ? ! … 时补句号（finalize_ml.written）。去掉与印尼语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 3 个词，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的；朗读提示句里没有引擎认得的保留并标 custom.short_unverified = true（0 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉。保留 4,967 句 / 7.69 h（源 4,970 句 / 7.69 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按整词在文本里出现才保留（2,482 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/id/common_voice_id.json
- 含派生版本（与源数据可能重叠）

### common_voice_ja

CV 24.0 日语 dev/test

语言：ja · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [common_voice_ja@hf-8262c16bf297](../../catalog/multilingual_asr_sources.yaml#L940) | 8.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_ja/` |
| [common_voice_ja@ja-eval-v1-20261203](../../catalog/ml_eval_v1.yaml#L358) | — | 未登记 | 没有 |
| [common_voice_ja@ja-train-v1-20261203](../../catalog/ja_train_v1.yaml#L360) | 20.8 | 已登记 | 没有 |
| [common_voice_ja@legacy](../../catalog/legacy_multilingual.yaml#L1697) | 48.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_ja/` |

- `common_voice_ja@hf-8262c16bf297`：Common Voice 17.0 ja 的非官方 HF 镜像（官方 Mozilla 仓库需要授权），只下载了 test，与 common_voice_pt@hf-8262c16bf297 同一修订
- `common_voice_ja@ja-eval-v1-20261203`：日语评测用的 Common Voice 24.0 官方 dev / test 划分的 Lhotse 清单（common_voice_ja@legacy，音频为 mp3 原件，文本为原句，未清洗、未改写；dev 1,137 人、test 2,316 人）。dev 与 test 一起供 TS-ASR、跨语言注册与背景人声评测集取说话人，test 供普通 ASR 与热词评测集取目标句。说话人与同一版本的 train 零重叠，dev 与 test 说话人不重叠；与训练候选文本相同的句子数记在版本目录 overlap.json，日语训练版本须去掉这些说话人（ml-benchmarks-20261203/eval-speakers/ja.txt）和句子。只用于评测，不进训练
- `common_voice_ja@ja-train-v1-20261203`：Common Voice 24.0 日语 train 训练版本（common_voice_ja@legacy，音频为 mp3 原件，不复制；scripts/build_manifests_ml.py）。文本是 CV 的朗读提示句。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点照原样），整理成书面形式但不改词：去掉零宽字符，句末没有 。？！…（及半角 ? ! .）时补「。」（句末的逗号类先去掉）（finalize_ml.written）。去掉与日语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 6 个字，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的；朗读提示句里没有引擎认得的保留并标 custom.short_unverified = true（4 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉。保留 16,179 句 / 20.79 h（源 16,423 句 / 21.07 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按 NFKC 后去空格的子串在文本里出现才保留（4,872 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/ja/common_voice_ja.json
- 有含标点版本
- 含派生版本（与源数据可能重叠）

### common_voice_ko

CV 24.0 韩语 dev/test

语言：ko · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [common_voice_ko@hf-8262c16bf297](../../catalog/multilingual_asr_sources.yaml#L1076) | 0.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_ko/` |
| [common_voice_ko@ko-eval-v1-20261203](../../catalog/ml_eval_v1.yaml#L1160) | — | 未登记 | 没有 |
| [common_voice_ko@ko-train-v1-20261203](../../catalog/ko_train_v1.yaml#L372) | 1.1 | 已登记 | 没有 |
| [common_voice_ko@legacy](../../catalog/legacy_multilingual.yaml#L1923) | 2.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_ko/` |

- `common_voice_ko@hf-8262c16bf297`：Common Voice 17.0 ko 的非官方 HF 镜像（官方 Mozilla 仓库需要授权），只下载了 test，与 common_voice_pt@hf-8262c16bf297 同一修订
- `common_voice_ko@ko-eval-v1-20261203`：韩语评测用的 Common Voice 24.0 官方 dev / test 划分的 Lhotse 清单（common_voice_ko@legacy，音频为 mp3 原件，文本为原句，未清洗、未改写；dev 9 人、test 94 人）。dev 与 test 一起供 TS-ASR、跨语言注册与背景人声评测集取说话人，test 供普通 ASR 与热词评测集取目标句。说话人与同一版本的 train 零重叠，dev 与 test 说话人不重叠；与训练候选文本相同的句子数记在版本目录 overlap.json，韩语训练版本须去掉这些说话人（ml-benchmarks-20261203/eval-speakers/ko.txt）和句子。只用于评测，不进训练
- `common_voice_ko@ko-train-v1-20261203`：Common Voice 24.0 韩语 train 训练版本（common_voice_ko@legacy，音频为 mp3 原件，不复制；scripts/build_manifests_ml.py）。文本是 CV 的朗读提示句。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点照原样），整理成书面形式但不改词：去掉零宽字符，标点前不留空格，句末没有 . ? ! … 时补句号（finalize_ml.written）。去掉与韩语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 3 个词，scripts/ml_eval_text.py）、评测说话人（CV dev/test，以及 Zeroth-Korean 全部说话人）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的；朗读提示句里没有引擎认得的保留并标 custom.short_unverified = true（0 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉。保留 656 句 / 1.13 h（源 657 句 / 1.13 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按 NFKC 后去空格的子串在文本里出现才保留（194 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/ko/common_voice_ko.json
- 有含标点版本
- 含派生版本（与源数据可能重叠）

### common_voice_pt

Common Voice 17 葡语朗读

语言：pt · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [common_voice_pt@hf-8262c16bf297](../../catalog/common_voice_pt.yaml#L35) | 184.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_pt/` |
| [common_voice_pt@mdc-27.0](../../catalog/common_voice_27.yaml#L83) | 93.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_pt/` |
| [common_voice_pt@pt-eval-v1-20261117](../../catalog/pt_eval_v1.yaml#L2) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_pt/` |
| [common_voice_pt@pt-train-v3-20261204](../../catalog/pt_train_v3.yaml#L660) | 93.8 | 已登记 | 没有 |
| [common_voice_pt@pt-train-v3-20261204-hwconf-v1-20261207](../../catalog/pt_train_v3.yaml#L1383) | 26.2 | 已登记 | 没有 |

- `common_voice_pt@hf-8262c16bf297`：Common Voice 17.0 葡语的非官方 HF 镜像（官方 Mozilla 仓库需要授权）。口音字段大多为空，填写的几乎都是巴西口音。镜像另含 validated / other / invalidated（172.6 / 29.0 / 9.4 h），未登记为划分
- `common_voice_pt@mdc-27.0`：Common Voice Scripted Speech 27.0 葡语（Mozilla Data Collective cmu5wui2w00e8nq07idithpm6）训练版本：validated + other（未投票够的录音）， 去掉 27.0 与 CV 17.0 dev/test 的说话人和句子后 82,417 句 / 94.34 h，经 Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v7）保留 81,960 句 / 93.82 h（validated 78.10 h、other 15.72 h）。包含 CV 17.0 镜像的全部 train 内容，可替代它用于训练。 试跑、被拒样本和误杀率见 run_dir README
- `common_voice_pt@pt-eval-v1-20261117`：葡语评测用的 Common Voice 27.0 官方 dev / test 划分的 Lhotse 清单（音频为 mdc-27.0 解包的 mp3 原件，文本为原句，未清洗、未改写）。dev 供 TS-ASR、跨语言注册与背景人声评测集取说话人，test 供普通 ASR、热词与背景人声评测集取目标句。与训练版本 common_voice_pt / mls_pt @pt-train-v1-20261117 说话人、句子（小写去标点后完全相同）均零重叠，dev 与 test 说话人不重叠；核验见版本目录 overlap.json。只用于评测，不进训练
- `common_voice_pt@pt-train-v3-20261204`：Common Voice 朗读提示句。文本和行数与 common_voice_pt@pt-train-v1-20261117 相同，只给 2,459 条清洗时因太短直接放行、没有引擎读对的行标上 custom.short_unverified = true（朗读提示句，读不对的多是地名，如 Bertolínia、Xambioá；训练配方可按标记排除）。括号是朗读原文，不动。起因：open-audio-llm-23 12-04 反馈葡语第一轮训练后，模型在没有人声的片段上输出 aham、não、Riso.、(Risos) (Aplausos) 等，和这两类训练行的文本一致。录音清单沿用上一版。被删、被改的每一行见 revision_log；抽检与误杀估计见运行目录 README
- `common_voice_pt@pt-train-v3-20261204-hwconf-v1-20261207`：common_voice_pt@pt-train-v3-20261204 里有热词的行（24,395 条）的热词训练版本，做法同 es-train-hwconf-v1：每行一条 asr_hotwords 记录，记录 ID、文本、热词与父版本相同，metadata.confusable_hotwords 为干扰词（训练时按 hotword_confusable_prob 放进列表），metadata.confusable_kinds 标明来源。每个热词最多 3 个，两种来源交替取： sound 为读音相近的真实葡语热词（hotword_bench 的葡语读音键与编辑距离，词库是各训练集的热词标注、至少出现两次，42,667 个）；neighbor 为检索器文本近邻表里的词，先删掉评测正确词 41,778 个、其他文字乱码 633 个、只差标点空格大小写和重音（重音）的 4,778 个、互相包含的 246,732 个、简单词形变化（复数词尾）的 1,194 个、读音键相同的拼写变体 11,692 个、缩写 505 个；再由 LLM 判断（judge_confusables.py：qwen-plus 判每个词的前 8 个候选，可用的不足 3 个时补判下一批 8 个，qwen3.7-plus 复核 qwen-plus 留下的），任一轮判为同指、同义或译名的 61,543 个、同一个词换形式的 77,696 个、不是真实词的 268,066 个删掉，没送 LLM 判过的 787,318 个不用，留下 386,924 个（各数字是全部来源合计的候选次数）；sound 候选做同样的检查。逐行再删与本行热词只是写法不同的、出现在本行文本里的。评测正确词（hotword_bench@pt-v1-20261117）不进候选，重叠 0。23,952 条（98.2%）有干扰词，平均每条 4.119 个。录音不复制，audio_index 指向父版本的源文件。open-audio-llm-b2 第十轮热词抗干扰实验（Flow AF-474）要求。质检与 20 条样例见 qc.yaml
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`common_voice_pt@pt-train-v1-20261117`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_pt/`）

### common_voice_ru

众包朗读俄语（Common Voice）

语言：ru · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [common_voice_ru@hf-8262c16bf297](../../catalog/multilingual_asr_sources.yaml#L1401) | 15.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_ru/` |
| [common_voice_ru@legacy](../../catalog/legacy_multilingual.yaml#L2201) | 69.9 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/common_voice_ru/` |
| [common_voice_ru@ru-eval-v1-20261203](../../catalog/ml_eval_v1.yaml#L121) | — | 未登记 | 没有 |
| [common_voice_ru@ru-train-v1-20261203](../../catalog/ru_train_v1.yaml#L117) | 38.0 | 已登记 | 没有 |

- `common_voice_ru@hf-8262c16bf297`：Common Voice 17.0 ru 的非官方 HF 镜像（官方 Mozilla 仓库需要授权），只下载了 test，与 common_voice_pt@hf-8262c16bf297 同一修订
- `common_voice_ru@ru-eval-v1-20261203`：俄语评测用的 Common Voice 24.0 官方 dev / test 划分的 Lhotse 清单（common_voice_ru@legacy，音频为 mp3 原件，文本为原句，未清洗、未改写；dev 499 人、test 2,075 人）。dev 与 test 一起供 TS-ASR、跨语言注册与背景人声评测集取说话人，test 供普通 ASR 与热词评测集取目标句。说话人与同一版本的 train 零重叠，dev 与 test 说话人不重叠；与训练候选文本相同的句子数记在版本目录 overlap.json，俄语训练版本须去掉这些说话人（ml-benchmarks-20261203/eval-speakers/ru.txt）和句子。只用于评测，不进训练
- `common_voice_ru@ru-train-v1-20261203`：Common Voice 24.0 俄语 train 训练版本（common_voice_ru@legacy，音频为 mp3 原件，不复制；scripts/build_manifests_ml.py）。文本是 CV 的朗读提示句。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点、大小写照原样），整理成书面形式但不改词：去掉零宽字符，标点前不留空格，首字母大写，句末没有 . ? ! … 时补句号（finalize_ml.written）。去掉与俄语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 3 个词，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的；朗读提示句里没有引擎认得的保留并标 custom.short_unverified = true（22 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉。保留 26,545 句 / 38.04 h（源 26,580 句 / 38.07 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按整词在文本里出现才保留（6,460 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/ru/common_voice_ru.json
- 有含标点版本
- 含派生版本（与源数据可能重叠）

### common_voice_th

Common Voice 17 泰语朗读

语言：th · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [common_voice_th@hf-8262c16bf297](../../catalog/multilingual_asr_sources.yaml#L2307) | 66.9 | 已登记 | 没有 |
| [common_voice_th@th-eval-v1-20261203](../../catalog/ml_eval_v1.yaml#L825) | — | 未登记 | 没有 |
| [common_voice_th@th-train-v1-20261203](../../catalog/th_train_v1.yaml#L247) | 37.2 | 已登记 | 没有 |

- `common_voice_th@hf-8262c16bf297`：Common Voice 17.0 th 的非官方 HF 镜像（官方 Mozilla 仓库需要授权），下载了 train/dev/test 的音频和转写、validated.tsv 与 clip_durations.tsv，未下载 other/invalidated 音频；与 common_voice_id@hf-8262c16bf297 同一修订。dev/test 用于评测，train 可作训练（训练前要去掉 dev/test 的说话人和句子）
- `common_voice_th@th-eval-v1-20261203`：泰语评测用的 Common Voice 17.0 官方 dev / test 划分的 Lhotse 清单（common_voice_th@hf-8262c16bf297，音频为 mp3 原件，文本为原句，未清洗、未改写；dev 1,754 人、test 4,416 人）。dev 与 test 一起供 TS-ASR、跨语言注册与背景人声评测集取说话人，test 供普通 ASR 与热词评测集取目标句。说话人与同一版本的 train 零重叠，dev 与 test 说话人不重叠（validated.tsv 里另有这些说话人的 25,067 条不在 dev/test 的录音，训练若用 validated 须按说话人去掉）；与训练候选文本相同的句子数记在版本目录 overlap.json，泰语训练版本须去掉这些说话人（ml-benchmarks-20261203/eval-speakers/th.txt）和句子。只用于评测，不进训练
- `common_voice_th@th-train-v1-20261203`：Common Voice 17.0 泰语 train 训练版本（common_voice_th@hf-8262c16bf297 的 train.tsv，mp3 原件从 train 音频包里原样取出，不重新编码；scripts/build_hf_ml.py）。文本是 CV 的朗读提示句。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文，只去掉零宽字符、合并空格；元音 ำ 统一写成单个字符 U+0E33（原文常拆成 U+0E4D + U+0E32，中间可夹声调符号，prepare_text_ml.th_canon）；泰文句末不用标点，所以不补句号（finalize_ml.written）。去掉与泰语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 6 个字，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的；朗读提示句里没有引擎认得的保留并标 custom.short_unverified = true（3 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉。保留 32,447 句 / 37.22 h（源 32,602 句 / 37.35 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按 NFKC 后去空格的子串在文本里出现才保留（7,397 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）命中 4 条，列入 train_exclude_records。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/th/common_voice_th.json
- 含派生版本（与源数据可能重叠）

### coraa

巴西葡语多来源语音（CORAA v1.1）

语言：pt · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [coraa@clean-v1-20261114](../../catalog/es_pt_spont_clean.yaml#L512) | 268.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/coraa/` |
| [coraa@hf-719c91226a79](../../catalog/coraa.yaml#L1) | 290.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/coraa/` |
| [coraa@pt-train-v3-20261204](../../catalog/pt_train_v3.yaml#L124) | 261.1 | 已登记 | 没有 |
| [coraa@pt-train-v3-20261204-hwconf-v1-20261207](../../catalog/pt_train_v3.yaml#L760) | 29.1 | 已登记 | 没有 |

- `coraa@clean-v1-20261114`：CORAA v1.1 巴西葡语 train（ALIP、C-ORAL-BRASIL I、NURC-Recife、SP2010、TEDx）。源音频为 32 位浮点 WAV，已转 16 位 PCM。与 mTEDx pt 测试集重叠的演讲 h5mWwJJ2drU（2 句）已去掉；TEDx 子集有 60 个演讲也在 mtedx@clean-v1-20261114 的 pt 部分，不要重复累计。382,258 句 / 273.38 h 经 Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v8：西/葡数字拼写、por que/porque 统一后比较）保留 371,998 句 / 268.52 h，丢弃 10,260 句 / 4.86 h（1.8% 时长）。首轮 Qwen 未固定语言，被拒句子用固定语言的 Qwen 复核后按同一规则重判。试跑、抽检和误杀估计见 run_dir README
- `coraa@hf-719c91226a79`：CORAA v1.1：NURC-Recife、ALIP、SP2010、C-ORAL-BRASIL、TEDx 葡语五个来源的人工校对语音，绝大多数为巴西葡语，少量葡萄牙葡语（metadata 的 variety=pt_pt）。train 是 5 个分卷 rar，需整体解压。CC BY-NC-ND，仅限非商用
- `coraa@pt-train-v3-20261204`：CORAA v1.1（ALIP / C-ORAL / NURC-Recife / SP2010 / TEDx）人工转写。在 coraa@pt-train-v2-20261129 上删去 13,258 条、6.45 h，改写 97 条，保留 356,423 条 / 261.07 h。删去：清洗时因太短直接放行、没有引擎与标注完全一致的行；只剩事件标注的行；v2 已登记的与 mTEDx 重复的 TEDx 演讲 1,827 条；删完标注后不到 2 个词、又没有引擎读对的行；删完标注后与葡语评测句（≥3 词）相同的行。改写：删去括号里的事件标注（(Risos)、(Aplausos)、(Música) 等），以及句末单独成句、引擎都没听到的标注词（如演讲结尾的 "Aplausos."）。改过的行在 custom.text_revision 里保留原文和删掉的内容。起因：open-audio-llm-23 12-04 反馈葡语第一轮训练后，模型在没有人声的片段上输出 aham、não、Riso.、(Risos) (Aplausos) 等，和这两类训练行的文本一致。录音清单沿用上一版。被删、被改的每一行见 revision_log；抽检与误杀估计见运行目录 README
- `coraa@pt-train-v3-20261204-hwconf-v1-20261207`：coraa@pt-train-v3-20261204 里有热词的行（28,238 条）的热词训练版本，做法同 es-train-hwconf-v1：每行一条 asr_hotwords 记录，记录 ID、文本、热词与父版本相同，metadata.confusable_hotwords 为干扰词（训练时按 hotword_confusable_prob 放进列表），metadata.confusable_kinds 标明来源。每个热词最多 3 个，两种来源交替取： sound 为读音相近的真实葡语热词（hotword_bench 的葡语读音键与编辑距离，词库是各训练集的热词标注、至少出现两次，42,667 个）；neighbor 为检索器文本近邻表里的词，先删掉评测正确词 41,778 个、其他文字乱码 633 个、只差标点空格大小写和重音（重音）的 4,778 个、互相包含的 246,732 个、简单词形变化（复数词尾）的 1,194 个、读音键相同的拼写变体 11,692 个、缩写 505 个；再由 LLM 判断（judge_confusables.py：qwen-plus 判每个词的前 8 个候选，可用的不足 3 个时补判下一批 8 个，qwen3.7-plus 复核 qwen-plus 留下的），任一轮判为同指、同义或译名的 61,543 个、同一个词换形式的 77,696 个、不是真实词的 268,066 个删掉，没送 LLM 判过的 787,318 个不用，留下 386,924 个（各数字是全部来源合计的候选次数）；sound 候选做同样的检查。逐行再删与本行热词只是写法不同的、出现在本行文本里的。评测正确词（hotword_bench@pt-v1-20261117）不进候选，重叠 0。26,974 条（95.5%）有干扰词，平均每条 2.836 个。录音不复制，audio_index 指向父版本的源文件。open-audio-llm-b2 第十轮热词抗干扰实验（Flow AF-474）要求。质检与 20 条样例见 qc.yaml
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`coraa@pt-train-v2-20261129`（COS：没有）

### coraa_mupe

巴西葡语生活访谈（CORAA MUPE）

语言：pt · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [coraa_mupe@clean-v1-20261114](../../catalog/es_pt_spont_clean.yaml#L442) | 317.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/coraa_mupe/` |
| [coraa_mupe@hf-437966f103b3](../../catalog/coraa_mupe.yaml#L1) | 365.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/coraa_mupe/` |
| [coraa_mupe@pt-train-v3-20261204](../../catalog/pt_train_v3.yaml#L231) | 316.7 | 已登记 | 没有 |
| [coraa_mupe@pt-train-v3-20261204-hwconf-v1-20261207](../../catalog/pt_train_v3.yaml#L883) | 67.6 | 已登记 | 没有 |

- `coraa_mupe@clean-v1-20261114`：CORAA-MUPE 博物馆口述史访谈 train。文本用 original_text 并删掉转写标记（括号里的停顿、笑声等，带 < > 的截断词）；34 句源文本残缺丢弃。276,861 句 / 319.98 h 经 Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v8：西/葡数字拼写、por que/porque 统一后比较）保留 273,080 句 / 317.73 h，丢弃 3,781 句 / 2.25 h（0.7% 时长）。首轮 Qwen 未固定语言，被拒句子用固定语言的 Qwen 复核后按同一规则重判。试跑、抽检和误杀估计见 run_dir README
- `coraa_mupe@hf-437966f103b3`：巴西葡语人生经历访谈（Museu da Pessoa），官方 train/validation/test 三个划分完整下载
- `coraa_mupe@pt-train-v3-20261204`：CORAA-MUPE 访谈人工转写。在 coraa_mupe@pt-train-v2-20261129 上删去 2,222 条、0.52 h，改写 2 条，保留 269,238 条 / 316.7 h。删去：清洗时因太短直接放行、没有引擎与标注完全一致的行；只剩事件标注的行；删完标注后不到 2 个词、又没有引擎读对的行；删完标注后与葡语评测句（≥3 词）相同的行。改写：删去括号里的事件标注（(Risos)、(Aplausos)、(Música) 等），以及句末单独成句、引擎都没听到的标注词（如演讲结尾的 "Aplausos."）。改过的行在 custom.text_revision 里保留原文和删掉的内容。起因：open-audio-llm-23 12-04 反馈葡语第一轮训练后，模型在没有人声的片段上输出 aham、não、Riso.、(Risos) (Aplausos) 等，和这两类训练行的文本一致。录音清单沿用上一版。被删、被改的每一行见 revision_log；抽检与误杀估计见运行目录 README
- `coraa_mupe@pt-train-v3-20261204-hwconf-v1-20261207`：coraa_mupe@pt-train-v3-20261204 里有热词的行（38,938 条）的热词训练版本，做法同 es-train-hwconf-v1：每行一条 asr_hotwords 记录，记录 ID、文本、热词与父版本相同，metadata.confusable_hotwords 为干扰词（训练时按 hotword_confusable_prob 放进列表），metadata.confusable_kinds 标明来源。每个热词最多 3 个，两种来源交替取： sound 为读音相近的真实葡语热词（hotword_bench 的葡语读音键与编辑距离，词库是各训练集的热词标注、至少出现两次，42,667 个）；neighbor 为检索器文本近邻表里的词，先删掉评测正确词 41,778 个、其他文字乱码 633 个、只差标点空格大小写和重音（重音）的 4,778 个、互相包含的 246,732 个、简单词形变化（复数词尾）的 1,194 个、读音键相同的拼写变体 11,692 个、缩写 505 个；再由 LLM 判断（judge_confusables.py：qwen-plus 判每个词的前 8 个候选，可用的不足 3 个时补判下一批 8 个，qwen3.7-plus 复核 qwen-plus 留下的），任一轮判为同指、同义或译名的 61,543 个、同一个词换形式的 77,696 个、不是真实词的 268,066 个删掉，没送 LLM 判过的 787,318 个不用，留下 386,924 个（各数字是全部来源合计的候选次数）；sound 候选做同样的检查。逐行再删与本行热词只是写法不同的、出现在本行文本里的。评测正确词（hotword_bench@pt-v1-20261117）不进候选，重叠 0。37,048 条（95.2%）有干扰词，平均每条 3.325 个。录音不复制，audio_index 指向父版本的源文件。open-audio-llm-b2 第十轮热词抗干扰实验（Flow AF-474）要求。质检与 20 条样例见 qc.yaml
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`coraa_mupe@pt-train-v2-20261129`（COS：没有）

### coraa_nurc_sp

圣保罗口音葡语自发语音（NURC-SP）

语言：pt · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [coraa_nurc_sp@clean-v1-20261114](../../catalog/es_pt_spont_clean.yaml#L373) | 219.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/coraa_nurc_sp/` |
| [coraa_nurc_sp@hf-c02be121ec19](../../catalog/coraa_nurc_sp.yaml#L1) | 239.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/coraa_nurc_sp/` |
| [coraa_nurc_sp@pt-train-v3-20261204](../../catalog/pt_train_v3.yaml#L337) | 218.7 | 已登记 | 没有 |
| [coraa_nurc_sp@pt-train-v3-20261204-hwconf-v1-20261207](../../catalog/pt_train_v3.yaml#L1004) | 42.0 | 已登记 | 没有 |

- `coraa_nurc_sp@clean-v1-20261114`：CORAA NURC-SP 圣保罗老录音（filtered train）。丢弃以老录音上两引擎都识别不出（ambiguous）为主。166,971 句 / 224.47 h 经 Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v8：西/葡数字拼写、por que/porque 统一后比较）保留 161,652 句 / 219.78 h，丢弃 5,319 句 / 4.69 h（2.1% 时长）。首轮 Qwen 未固定语言，被拒句子用固定语言的 Qwen 复核后按同一规则重判。试跑、抽检和误杀估计见 run_dir README
- `coraa_nurc_sp@hf-c02be121ec19`：CORAA NURC-SP：圣保罗城市口音的巴西葡语自发语音（对话、访谈、讲座），人工校对转写。只下了 filtered 这套 Parquet（已去掉空转写）和全部 CSV 元数据；original 这套 Parquet（同样的句子外加空转写行）和旧版 WAV tar.gz（与 Parquet 同一批音频）内容重复，到 HF 的链路只有约 2 MB/s，没有下载。speaker_id、num_speakers 由 WhisperX 自动生成，不一定准。test 就是 tarsila_asr 里的 NURC-SP 部分（10.23 h），不要一起累计；与 nurc_sp_corpus_minimo 的 21 段录音按录音编号核对没有重合。CC BY-NC-ND，仅限非商用
- `coraa_nurc_sp@pt-train-v3-20261204`：NURC-SP 人工转写（标注词不带括号：tosse、pausa、riso 等直接写在句中）。在 coraa_nurc_sp@pt-train-v2-20261129 上删去 2,758 条、0.83 h，改写 2,553 条，保留 158,299 条 / 218.73 h。删去：清洗时因太短直接放行、没有引擎与标注完全一致的行；只剩事件标注的行；删完标注后不到 2 个词、又没有引擎读对的行；删完标注后与葡语评测句（≥3 词）相同的行。改写：删去括号里的事件标注（(Risos)、(Aplausos)、(Música) 等），以及句中引擎都没听到的不带括号标注词（tosse、pausa、riso、risada、gargalhada、suspiro 等，按引擎听到的次数删多出来的）。改过的行在 custom.text_revision 里保留原文和删掉的内容。起因：open-audio-llm-23 12-04 反馈葡语第一轮训练后，模型在没有人声的片段上输出 aham、não、Riso.、(Risos) (Aplausos) 等，和这两类训练行的文本一致。录音清单沿用上一版。被删、被改的每一行见 revision_log；抽检与误杀估计见运行目录 README
- `coraa_nurc_sp@pt-train-v3-20261204-hwconf-v1-20261207`：coraa_nurc_sp@pt-train-v3-20261204 里有热词的行（21,756 条）的热词训练版本，做法同 es-train-hwconf-v1：每行一条 asr_hotwords 记录，记录 ID、文本、热词与父版本相同，metadata.confusable_hotwords 为干扰词（训练时按 hotword_confusable_prob 放进列表），metadata.confusable_kinds 标明来源。每个热词最多 3 个，两种来源交替取： sound 为读音相近的真实葡语热词（hotword_bench 的葡语读音键与编辑距离，词库是各训练集的热词标注、至少出现两次，42,667 个）；neighbor 为检索器文本近邻表里的词，先删掉评测正确词 41,778 个、其他文字乱码 633 个、只差标点空格大小写和重音（重音）的 4,778 个、互相包含的 246,732 个、简单词形变化（复数词尾）的 1,194 个、读音键相同的拼写变体 11,692 个、缩写 505 个；再由 LLM 判断（judge_confusables.py：qwen-plus 判每个词的前 8 个候选，可用的不足 3 个时补判下一批 8 个，qwen3.7-plus 复核 qwen-plus 留下的），任一轮判为同指、同义或译名的 61,543 个、同一个词换形式的 77,696 个、不是真实词的 268,066 个删掉，没送 LLM 判过的 787,318 个不用，留下 386,924 个（各数字是全部来源合计的候选次数）；sound 候选做同样的检查。逐行再删与本行热词只是写法不同的、出现在本行文本里的。评测正确词（hotword_bench@pt-v1-20261117）不进候选，重叠 0。20,819 条（95.7%）有干扰词，平均每条 3.193 个。录音不复制，audio_index 指向父版本的源文件。open-audio-llm-b2 第十轮热词抗干扰实验（Flow AF-474）要求。质检与 20 条样例见 qc.yaml
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`coraa_nurc_sp@pt-train-v2-20261129`（COS：没有）

### demand

16 麦阵列录制的多环境噪声（DEMAND）

语言：und · 任务：noise

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [demand@hf-voice-biomarkers-20261023](../../catalog/demand.yaml#L1) | 46.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/demand/` |
| [demand@zenodo-1227121-16k-20261023](../../catalog/demand.yaml#L62) | 22.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/demand/` |
| [demand@zenodo-1227121-48k-20261023](../../catalog/demand.yaml#L296) | 24.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/demand/` |

- `demand@hf-voice-biomarkers-20261023`：DEMAND 多通道环境噪声：16 麦阵列在 18 种真实环境录的 5 分钟噪声（厨房、客厅、洗衣房、田野、公园、河边、走廊、会议室、办公室、食堂、餐馆、车站、广场、街道、咖啡馆、公交、轿车、地铁），每个通道一个单声道 WAV。这份 parquet 有 16 kHz（17 个环境，没有咖啡馆 SCAFE）和 48 kHz（18 个环境）两种采样率，共 560 个单通道文件、46.7 小时。可当加噪素材用，16 个通道彼此高度相关，混入时按录音取一个通道即可。这份镜像丢了环境名，要按环境挑噪声用 `demand@zenodo-1227121-16k-20261023`
- `demand@zenodo-1227121-16k-20261023`：DEMAND 环境噪声 16 kHz 原版，带环境名：16 麦阵列在 17 种真实环境各录 5 分钟（D 家庭：厨房、客厅、洗衣房；N 户外：运动场、公园、小河边；O 办公：走廊、会议室、办公室；P 公共场所：食堂、餐馆、地铁站；S 街道：广场、路口；T 交通：公交、轿车、地铁），每个通道一个单声道 WAV，共 272 个文件、22.7 小时。咖啡馆 SCAFE 官方只有 48 kHz，见 48 kHz 原版。按环境挑噪声用这一版；16 个通道彼此高度相关，混入时按环境取一个通道即可
- `demand@zenodo-1227121-48k-20261023`：DEMAND 环境噪声 48 kHz 原版，带环境名：16 麦阵列在 18 种真实环境各录 5 分钟（D 家庭：厨房、客厅、洗衣房；N 户外：运动场、公园、小河边；O 办公：走廊、会议室、办公室；P 公共场所：食堂、餐馆、地铁站；S 街道：广场、咖啡馆露台、路口；T 交通：公交、轿车、地铁），每个通道一个单声道 WAV，共 288 个文件、24 小时。比 16 kHz 原版多一个咖啡馆 SCAFE；要 16 kHz 时用 `demand@zenodo-1227121-16k-20261023` 或自行降采样。16 个通道彼此高度相关，混入时按环境取一个通道即可

### dns5_noise_rir

DNS Challenge 5 官方噪声与冲激响应包

语言：und · 任务：rir、speech_enhancement

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [dns5_noise_rir@official-noise-rir-20260924](../../catalog/dns5_noise_rir.yaml#L1) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/dns5_noise_rir/` |

- `dns5_noise_rir@official-noise-rir-20260924`：官方脚本列出的全部 7 个 AudioSet 噪声包、2 个 Freesound 噪声包及 1 个脉冲响应包；不包含干净语音

### dns5_noise_train

训练用 DNS5 噪声与模拟房间响应

语言：und · 任务：noise、rir

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [dns5_noise_train@v1-20261016](../../catalog/dns5_noise_train.yaml#L1) | 252.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/dns5_noise_train/` |

- `dns5_noise_train@v1-20261016`：训练用 DNS5 噪声与模拟房间响应：AudioSet 与 Freesound 噪声（16 kHz 单声道 FLAC，≤30 s，RMS 归一到 −30 dBFS），stationary 为电平稳定、适合做噪声底的片段；rir 为 impulse_responses_000 的模拟房间响应。已跳过 ts_asr_benchmark v3 用到的片段与哈希最小的 300 个响应，训练与评测互不重叠。提取脚本 scripts/ts_robust/prepare_training_noise.py

### emilia_ja

Emilia 日语野外语音

语言：ja · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [emilia_ja@legacy](../../catalog/legacy_multilingual.yaml#L1779) | 1,715.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia_ja/` |

- 有含标点版本

### emilia_ko

Emilia 韩语野外语音

语言：ko · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [emilia_ko@legacy](../../catalog/legacy_multilingual.yaml#L2005) | 217.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/emilia_ko/` |

- 有含标点版本

### fleurs_ar

FLEURS 阿拉伯语 test

语言：ar · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [fleurs_ar@ar-eval-v1-20261127](../../catalog/ar_eval_v1.yaml#L200) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_ar/` |
| [fleurs_ar@ar-teacher-cohere-20261230v2](../../catalog/af941_ar_cohere_v2_20261230.yaml#L107) | 5.9 | 已登记 | 没有 |
| [fleurs_ar@ar-train-v1-20261128](../../catalog/ar_train_v1.yaml#L114) | 6.0 | 已登记 | 没有 |
| [fleurs_ar@ar-train-v1-20261128-hwconf-v1-20261207](../../catalog/ar_train_v1.yaml#L1607) | 2.8 | 已登记 | 没有 |
| [fleurs_ar@hf-70bb2e84b976](../../catalog/multilingual_asr_sources.yaml#L273) | 1.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_ar/` |
| [fleurs_ar@legacy](../../catalog/legacy_multilingual.yaml#L83) | 8.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_ar/` |

- `fleurs_ar@ar-eval-v1-20261127`：FLEURS ar_eg 官方 test 划分的 Lhotse 清单，音频与文本取自 multilingual_asr_bench@v1-20261110:fleurs-ar（16 kHz wav，同一来源）。朗读维基句子，没有说话人编号。句子与 FLEURS train / validation 零重叠；核验见版本目录 overlap.json。只用于评测，不进训练
- `fleurs_ar@ar-teacher-cohere-20261230v2`：AF-941 V2 阿语 Cohere Transcribe 2.0 全量清洗版（fleurs_ar@ar-train-v1-20261128 派生）：保留 2,075 条 / 5.949 h（含热词行 760 条），规则为非空、hit_eos、lp_p10 >= -0.3（较 V1 -0.1 放宽以保留方言与带噪语料）、ctc_cover <= 4.0、ar-v1 规整、剔除 ar-4/ar-5 及双评测集同句隔离。配套热词白名单 train_hotwords_include_records 已随版本登记
- `fleurs_ar@ar-train-v1-20261128`：FLEURS ar_eg train（埃及口音标准语朗读）训练版本。去掉阿拉伯语评测集（ar-eval-v1-20261127）的 Common Voice 24.0 / 17.0 dev+test 说话人（1,081 人），以及去元音符号、统一 alef / ya / ta marbuta、去标点后与评测句相同的句子（37,204 句：CV 24.0 dev/test、MGB-2 dev/test、FLEURS test、Casablanca、CV 17.0 test）；时长 0.3–30 秒。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9：阿拉伯语按 AmphionEval 原生打分口径统一写法后再比较），先抽样试跑、看过被拒样本。训练文本 ar-v1：去元音符号与延长符、东阿拉伯数字改西式、阿拉伯标点（، ؛ ؟）且句末有标点，与 AmphionEval 原生打分口径一致；含波斯 / 乌尔都字母的行（ar-4）和含阿拉伯、拉丁以外文字的行（ar-5）去掉。保留 2,088 句 / 5.98 h（源 2,102 句 / 6.04 h）。只含清洗通过的行；custom.hotwords 是 Qwen3.8-27B 标的热词（918 句有），custom.source_text 是规整前的原文。规则、试跑与质检见 run_dir README 和 finalize.json
- `fleurs_ar@ar-train-v1-20261128-hwconf-v1-20261207`：fleurs_ar@ar-train-v1-20261128 里有热词的行（918 条）的热词训练版本，做法同 es-train-hwconf-v1：每行一条 asr_hotwords 记录，记录 ID、文本、热词与父版本相同，metadata.confusable_hotwords 为干扰词（训练时按 hotword_confusable_prob 放进列表），metadata.confusable_kinds 标明来源。每个热词最多 3 个，两种来源交替取： sound 为读音相近的真实阿语热词（hotword_bench 的阿语读音键与编辑距离，词库是各训练集的热词标注、至少出现两次，35,979 个）；neighbor 为检索器文本近邻表里的词，先删掉评测正确词 16,502 个、其他文字乱码 56,192 个、只差标点空格大小写和重音（元音符号、hamza 写法）的 10,591 个、互相包含的 264,777 个、简单词形变化（冠词与前缀、复数与阴性词尾）的 14,262 个、读音键相同的拼写变体 10,161 个、缩写 31 个；再由 LLM 判断（judge_confusables.py：qwen-plus 判每个词的前 8 个候选，可用的不足 3 个时补判下一批 8 个，qwen3.7-plus 复核 qwen-plus 留下的），任一轮判为同指、同义或译名的 82,841 个、同一个词换形式的 165,614 个、不是真实词的 285,623 个删掉，没送 LLM 判过的 532,469 个不用，留下 198,953 个（各数字是全部来源合计的候选次数）；sound 候选做同样的检查。逐行再删与本行热词只是写法不同的、出现在本行文本里的。评测正确词（hotword_bench@ar-v1-20261127、ts_asr_hotwords@ar-v1-20261127）不进候选，重叠 0。672 条（73.2%）有干扰词，平均每条 2.975 个。录音不复制，audio_index 指向父版本的源文件。open-audio-llm-b2 第十轮热词抗干扰实验（Flow AF-474）要求。质检与 20 条样例见 qc.yaml
- `fleurs_ar@hf-70bb2e84b976`：Google FLEURS 的 ar_eg 子集（音频归档和 TSV 转写），只下载了 test，与 fleurs_pt 同一修订
- 有含标点版本
- 含派生版本（与源数据可能重叠）

### fleurs_bn

多语朗读孟加拉语部分（FLEURS）

语言：bn · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [fleurs_bn@legacy](../../catalog/legacy_multilingual.yaml#L420) | 15.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_bn/` |

- 有含标点版本

### fleurs_de

多语朗读德语部分（FLEURS）

语言：de · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [fleurs_de@hf-70bb2e84b976](../../catalog/multilingual_asr_sources.yaml#L741) | 3.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_de/` |
| [fleurs_de@legacy](../../catalog/legacy_multilingual.yaml#L665) | 13.4 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_de/` |

- `fleurs_de@hf-70bb2e84b976`：Google FLEURS 的 de_de 子集（音频归档和 TSV 转写），只下载了 test，与 fleurs_pt 同一修订
- 有含标点版本

### fleurs_es

多语朗读西班牙语部分（FLEURS）

语言：es · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [fleurs_es@hf-70bb2e84b976](../../catalog/multilingual_asr_sources.yaml#L469) | 3.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_es/` |
| [fleurs_es@legacy](../../catalog/legacy_multilingual.yaml#L1079) | 13.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_es/` |

- `fleurs_es@hf-70bb2e84b976`：Google FLEURS 的 es_419 子集（音频归档和 TSV 转写），只下载了 test，与 fleurs_pt 同一修订
- 有含标点版本

### fleurs_fr

多语朗读法语部分（FLEURS）

语言：fr · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [fleurs_fr@hf-70bb2e84b976](../../catalog/multilingual_asr_sources.yaml#L605) | 2.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_fr/` |
| [fleurs_fr@legacy](../../catalog/legacy_multilingual.yaml#L1478) | 13.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_fr/` |

- `fleurs_fr@hf-70bb2e84b976`：Google FLEURS 的 fr_fr 子集（音频归档和 TSV 转写），只下载了 test，与 fleurs_pt 同一修订
- 有含标点版本

### fleurs_hi

FLEURS 印地语朗读

语言：hi · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [fleurs_hi@hf-70bb2e84b976](../../catalog/multilingual_asr_sources.yaml#L1149) | 2.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_hi/` |

- `fleurs_hi@hf-70bb2e84b976`：Google FLEURS 的 hi_in 子集（音频归档和 TSV 转写），只下载了 dev/test，与 fleurs_pt 同一修订

### fleurs_id

FLEURS 印尼语朗读

语言：id · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [fleurs_id@hf-70bb2e84b976](../../catalog/multilingual_asr_sources.yaml#L1474) | 3.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_id/` |
| [fleurs_id@hf-70bb2e84b976-train](../../catalog/multilingual_asr_sources.yaml#L2452) | 9.1 | 已登记 | 没有 |
| [fleurs_id@id-eval-v1-20261203](../../catalog/ml_eval_v1.yaml#L663) | — | 未登记 | 没有 |
| [fleurs_id@id-train-v1-20261203](../../catalog/id_train_v1.yaml#L213) | 8.9 | 已登记 | 没有 |

- `fleurs_id@hf-70bb2e84b976`：Google FLEURS 的 id_id 子集（音频归档和 TSV 转写），只下载了 dev/test，与 fleurs_pt 同一修订
- `fleurs_id@hf-70bb2e84b976-train`：Google FLEURS 的 id_id 训练集（音频归档和 TSV 转写）。dev/test 已在 fleurs_id@hf-70bb2e84b976 登记，这里是同一修订的 train，供印尼语训练和 TS 目标说话人使用（训练前要去掉 dev/test 的句子）
- `fleurs_id@id-eval-v1-20261203`：FLEURS id 官方 test 划分的 Lhotse 清单（multilingual_asr_bench@v2-20261110，16 kHz wav，raw transcription 原文）。朗读维基句子，没有说话人编号，同一句话有多个说话人。与 FLEURS train 相同的句子数记在版本目录 overlap.json。只用于评测，不进训练
- `fleurs_id@id-train-v1-20261203`：FLEURS id_id train 训练版本（fleurs_id@hf-70bb2e84b976-train 的 train.tsv，朗读维基句，wav 原件从 train 音频包里原样取出；scripts/build_hf_ml.py）。文本是原始转写。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点、大小写照原样），整理成书面形式但不改词：去掉零宽字符，标点前不留空格，首字母大写，句末没有 . ? ! … 时补句号（finalize_ml.written）。去掉与印尼语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 3 个词，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的；朗读提示句里没有引擎认得的保留并标 custom.short_unverified = true（0 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉。保留 2,543 句 / 8.87 h（源 2,571 句 / 9.02 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按整词在文本里出现才保留（1,316 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/id/fleurs_id.json
- 含派生版本（与源数据可能重叠）

### fleurs_ja

FLEURS 日语 test

语言：ja · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [fleurs_ja@hf-70bb2e84b976](../../catalog/multilingual_asr_sources.yaml#L877) | 2.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_ja/` |
| [fleurs_ja@ja-eval-v1-20261203](../../catalog/ml_eval_v1.yaml#L452) | — | 未登记 | 没有 |
| [fleurs_ja@ja-train-v1-20261203](../../catalog/ja_train_v1.yaml#L470) | 7.4 | 已登记 | 没有 |
| [fleurs_ja@legacy](../../catalog/legacy_multilingual.yaml#L1813) | 10.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_ja/` |

- `fleurs_ja@hf-70bb2e84b976`：Google FLEURS 的 ja_jp 子集（音频归档和 TSV 转写），只下载了 test，与 fleurs_pt 同一修订
- `fleurs_ja@ja-eval-v1-20261203`：FLEURS ja 官方 test 划分的 Lhotse 清单（multilingual_asr_bench@v2-20261110，16 kHz wav，raw transcription 原文）。朗读维基句子，没有说话人编号，同一句话有多个说话人。与 FLEURS train 相同的句子数记在版本目录 overlap.json。只用于评测，不进训练
- `fleurs_ja@ja-train-v1-20261203`：FLEURS ja_jp train 训练版本（fleurs_ja@legacy，朗读维基句，音频不复制；scripts/build_manifests_ml.py）。文本是原始转写。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点照原样），整理成书面形式但不改词：去掉零宽字符，句末没有 。？！…（及半角 ? ! .）时补「。」（句末的逗号类先去掉）（finalize_ml.written）。去掉与日语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 6 个字，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的；朗读提示句里没有引擎认得的保留并标 custom.short_unverified = true（0 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉。保留 2,292 句 / 7.42 h（源 2,292 句 / 7.42 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按 NFKC 后去空格的子串在文本里出现才保留（1,182 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/ja/fleurs_ja.json
- 有含标点版本
- 含派生版本（与源数据可能重叠）

### fleurs_ko

FLEURS 韩语 test

语言：ko · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [fleurs_ko@hf-70bb2e84b976](../../catalog/multilingual_asr_sources.yaml#L1013) | 1.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_ko/` |
| [fleurs_ko@ko-eval-v1-20261203](../../catalog/ml_eval_v1.yaml#L1254) | — | 未登记 | 没有 |
| [fleurs_ko@ko-train-v1-20261203](../../catalog/ko_train_v1.yaml#L477) | 7.9 | 已登记 | 没有 |
| [fleurs_ko@legacy](../../catalog/legacy_multilingual.yaml#L2039) | 10.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_ko/` |

- `fleurs_ko@hf-70bb2e84b976`：Google FLEURS 的 ko_kr 子集（音频归档和 TSV 转写），只下载了 test，与 fleurs_pt 同一修订
- `fleurs_ko@ko-eval-v1-20261203`：FLEURS ko 官方 test 划分的 Lhotse 清单（multilingual_asr_bench@v2-20261110，16 kHz wav，raw transcription 原文）。朗读维基句子，没有说话人编号，同一句话有多个说话人。与 FLEURS train 相同的句子数记在版本目录 overlap.json。只用于评测，不进训练
- `fleurs_ko@ko-train-v1-20261203`：FLEURS ko_kr train 训练版本（fleurs_ko@legacy，朗读维基句，音频不复制；scripts/build_manifests_ml.py）。文本是原始转写。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点照原样），整理成书面形式但不改词：去掉零宽字符，标点前不留空格，句末没有 . ? ! … 时补句号（finalize_ml.written）。去掉与韩语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 3 个词，scripts/ml_eval_text.py）、评测说话人（CV dev/test，以及 Zeroth-Korean 全部说话人）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的；朗读提示句里没有引擎认得的保留并标 custom.short_unverified = true（0 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉。保留 2,301 句 / 7.94 h（源 2,306 句 / 7.96 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按 NFKC 后去空格的子串在文本里出现才保留（1,180 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/ko/fleurs_ko.json
- 有含标点版本
- 含派生版本（与源数据可能重叠）

### fleurs_pt

FLEURS 巴西葡语朗读

语言：pt · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [fleurs_pt@hf-70bb2e84b976](../../catalog/fleurs_pt.yaml#L1) | 14.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_pt/` |
| [fleurs_pt@pt-eval-v1-20261117](../../catalog/pt_eval_v1.yaml#L184) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_pt/` |
| [fleurs_pt@pt-train-v2-20261129](../../catalog/pt_train_v2.yaml#L602) | 10.2 | 已登记 | 没有 |
| [fleurs_pt@pt-train-v2-20261129-hwconf-v1-20261207](../../catalog/pt_train_v3.yaml#L1734) | 5.3 | 已登记 | 没有 |

- `fleurs_pt@hf-70bb2e84b976`：Google FLEURS 的 pt_br 子集（音频归档和 TSV 转写），其余语种未下载
- `fleurs_pt@pt-eval-v1-20261117`：FLEURS pt_br 官方 test 划分的 Lhotse 清单，音频与文本取自 multilingual_asr_bench@v1-20261110:fleurs-pt（16 kHz wav，同一来源）。FLEURS 没有说话人编号。句子与葡语训练版本零重叠；核验见版本目录 overlap.json。只用于评测，不进训练
- `fleurs_pt@pt-train-v2-20261129`：FLEURS pt_br train 训练版本（朗读维基句，音频由 train.tar.gz 解出后转成 16 位 FLAC：原文件是 32 位浮点 WAV，清洗的 http 后端读错，第一次清洗两个引擎在 2,786 / 2,793 句上都只听出同一句话；scripts/build_manifests_pt.py）。文本是原始转写（标点和大小写照原样），按 prepare_text.tidy 整理。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-11-29），只用清洗通过的行。去掉文本与葡语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；评测句至少 3 个含字母或数字的词，否则会误伤“não”“sim”这类单词句）：pt-eval-v1-20261117 的 CV 27.0 dev/test、MLS dev/test、FLEURS test，CV 17.0 test，mTEDx pt test，CORAA / MUPE / NURC-SP 的 test（scripts/pt_eval_text.py）；含拉丁、希腊以外文字（希伯来、西里尔、孟加拉、阿拉伯等，多为引擎串语种）的行去掉。保留 2,793 句 / 10.18 h（源 2,793 句 / 10.18 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），只保留在文本里以整词出现的（1,388 句有）。葡语第二轮（用户 2026-11-29 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README 和 finalize.json。评测隔离检查（open-audio-llm PR #175 规则，scripts/pt_eval_overlap.py）没有命中，无 exclude 名单
- `fleurs_pt@pt-train-v2-20261129-hwconf-v1-20261207`：fleurs_pt@pt-train-v2-20261129 里有热词的行（1,388 条）的热词训练版本，做法同 es-train-hwconf-v1：每行一条 asr_hotwords 记录，记录 ID、文本、热词与父版本相同，metadata.confusable_hotwords 为干扰词（训练时按 hotword_confusable_prob 放进列表），metadata.confusable_kinds 标明来源。每个热词最多 3 个，两种来源交替取： sound 为读音相近的真实葡语热词（hotword_bench 的葡语读音键与编辑距离，词库是各训练集的热词标注、至少出现两次，42,667 个）；neighbor 为检索器文本近邻表里的词，先删掉评测正确词 41,778 个、其他文字乱码 633 个、只差标点空格大小写和重音（重音）的 4,778 个、互相包含的 246,732 个、简单词形变化（复数词尾）的 1,194 个、读音键相同的拼写变体 11,692 个、缩写 505 个；再由 LLM 判断（judge_confusables.py：qwen-plus 判每个词的前 8 个候选，可用的不足 3 个时补判下一批 8 个，qwen3.7-plus 复核 qwen-plus 留下的），任一轮判为同指、同义或译名的 61,543 个、同一个词换形式的 77,696 个、不是真实词的 268,066 个删掉，没送 LLM 判过的 787,318 个不用，留下 386,924 个（各数字是全部来源合计的候选次数）；sound 候选做同样的检查。逐行再删与本行热词只是写法不同的、出现在本行文本里的。评测正确词（hotword_bench@pt-v1-20261117）不进候选，重叠 0。1,013 条（73.0%）有干扰词，平均每条 3.967 个。录音不复制，audio_index 指向父版本的源文件。open-audio-llm-b2 第十轮热词抗干扰实验（Flow AF-474）要求。质检与 20 条样例见 qc.yaml
- 含派生版本（与源数据可能重叠）

### fleurs_ru

多语朗读俄语部分（FLEURS）

语言：ru · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [fleurs_ru@hf-70bb2e84b976](../../catalog/multilingual_asr_sources.yaml#L1338) | 2.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_ru/` |
| [fleurs_ru@legacy](../../catalog/legacy_multilingual.yaml#L2283) | 11.6 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/fleurs_ru/` |
| [fleurs_ru@ru-eval-v1-20261203](../../catalog/ml_eval_v1.yaml#L215) | — | 未登记 | 没有 |
| [fleurs_ru@ru-train-v1-20261203](../../catalog/ru_train_v1.yaml#L224) | 8.1 | 已登记 | 没有 |

- `fleurs_ru@hf-70bb2e84b976`：Google FLEURS 的 ru_ru 子集（音频归档和 TSV 转写），只下载了 test，与 fleurs_pt 同一修订
- `fleurs_ru@ru-eval-v1-20261203`：FLEURS ru 官方 test 划分的 Lhotse 清单（multilingual_asr_bench@v2-20261110，16 kHz wav，raw transcription 原文）。朗读维基句子，没有说话人编号，同一句话有多个说话人。与 FLEURS train 相同的句子数记在版本目录 overlap.json。只用于评测，不进训练
- `fleurs_ru@ru-train-v1-20261203`：FLEURS ru_ru train 训练版本（fleurs_ru@legacy，朗读维基句，音频不复制；scripts/build_manifests_ml.py）。文本是原始转写。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点、大小写照原样），整理成书面形式但不改词：去掉零宽字符，标点前不留空格，首字母大写，句末没有 . ? ! … 时补句号（finalize_ml.written）。去掉与俄语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 3 个词，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的；朗读提示句里没有引擎认得的保留并标 custom.short_unverified = true（0 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉。保留 2,561 句 / 8.06 h（源 2,561 句 / 8.06 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按整词在文本里出现才保留（1,148 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/ru/fleurs_ru.json
- 有含标点版本
- 含派生版本（与源数据可能重叠）

### fleurs_th

FLEURS 泰语朗读

语言：th · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [fleurs_th@hf-70bb2e84b976](../../catalog/multilingual_asr_sources.yaml#L2184) | 13.3 | 已登记 | 没有 |
| [fleurs_th@th-eval-v1-20261203](../../catalog/ml_eval_v1.yaml#L919) | — | 未登记 | 没有 |
| [fleurs_th@th-train-v1-20261203](../../catalog/th_train_v1.yaml#L369) | 8.4 | 已登记 | 没有 |

- `fleurs_th@hf-70bb2e84b976`：Google FLEURS 的 th_th 子集（音频归档和 TSV 转写），train/dev/test 全部下载，与 fleurs_id 同一修订。dev/test 用于评测，train 可作训练
- `fleurs_th@th-eval-v1-20261203`：FLEURS th 官方 test 划分的 Lhotse 清单（fleurs_th@hf-70bb2e84b976，16 kHz wav，raw transcription 原文）。朗读维基句子，没有说话人编号，同一句话有多个说话人。与 FLEURS train 相同的句子数记在版本目录 overlap.json。只用于评测，不进训练
- `fleurs_th@th-train-v1-20261203`：FLEURS th_th train 训练版本（fleurs_th@hf-70bb2e84b976 的 train.tsv，朗读维基句，wav 原件从 train 音频包里原样取出；scripts/build_hf_ml.py）。文本是原始转写。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文，只去掉零宽字符、合并空格；元音 ำ 统一写成单个字符 U+0E33（原文常拆成 U+0E4D + U+0E32，中间可夹声调符号，prepare_text_ml.th_canon）；泰文句末不用标点，所以不补句号（finalize_ml.written）。去掉与泰语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 6 个字，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的；朗读提示句里没有引擎认得的保留并标 custom.short_unverified = true（0 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉。保留 2,596 句 / 8.44 h（源 2,597 句 / 8.44 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按 NFKC 后去空格的子串在文本里出现才保留（1,417 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/th/fleurs_th.json
- 含派生版本（与源数据可能重叠）

### fsd50k

200 类声音事件（FSD50K）：单一主事件训练子集

语言：und · 任务：noise、sound_event

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [fsd50k@single-event-train-20261215](../../catalog/open_noise.yaml#L190) | 27.8 | 已登记 | 没有 |
| [fsd50k@zenodo-4060432-20261013](../../catalog/open_noise.yaml#L1) | 108.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/noise_open/`、`amphion-audio-backup-1373259071:audio-data-contract/datasets/noise_open/fsd50k/` |

- `fsd50k@single-event-train-20261215`：给 AmphionLive 下一代 S2 声音事件选择题（五选一）用的训练素材（Flow AF-795、AF-894）。取 FSD50K dev 中官方划分为 train 的片段（官方 val 4,170 条即 probe-e1 的 val/test，全部不进），许可只取 CC0 和 CC BY；去掉祖先类后只剩一个被核实的事件、且至少两名标注员评为主导（PP）；原始标签在 AudioSet 本体里是一条链，最深标签是答案；去掉答案为 Speech_synthesizer 的 48 条。合格 24,103 条，每个答案类最多 120 条，类内按上传者轮流取、同一上传者先取 ts_nonspeech_pool@events-fsd50k-20261205 里的片段（选中 1,218 条），得 14,500 条、193 类。Freesound 编号（即文件名）逐条核对无重复。target 和 labels.event 是答案标签，labels.fsd50k_labels 原样保留多标签，metadata 带 PP/PNP 评分、许可、署名；5,972 条的上传者也有片段在官方 val（metadata.uploader_in_dev_val）。4 个文件长于 30 s，记录只取前 30 s。labels_zh.tsv 是 200 类中文译名表（带词表内祖先类）。目标是类别标签，同句检查不适用。构题时答案的祖先类、子孙类都不能当干扰项，见 docs/datasets/fsd50k-single-event.md
- `fsd50k@zenodo-4060432-20261013`：FSD50K：200 类 AudioSet 本体声音事件，44.1 kHz 单声道 16 bit，共 51197 条（dev 40966、eval 10231）；可按 ground_truth 的 Crowd、Chatter 等标签筛选背景人声。来源声明（2026-12-15 补）：音频是 Freesound 用户上传的录音，Speech_synthesizer 类（dev 59 条、eval 61 条）是合成语音，所以构造另列 tts；文本只有 200 类事件标签（ground_truth，经 Freesound Annotator 人工核实，PP/PNP 评分见 FSD50K.metadata），没有语音转写；Speech 等类的片段没有说话人编号；本方没有听审。dev 用于训练，eval 留作评测
- 含派生版本（与源数据可能重叠）

### galgame

日语视觉小说配音，TTS 用

语言：ja · 任务：语音合成

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [galgame@tts-unified-v0.1](../../catalog/tts_unified.yaml#L704) | 10,173.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/DATA-TTS-UNIFIED/datasets/galgame/`、`amphion-tts-data-1373259071:Galgame-VisualNovel-Reupload/`（原始数据） |

- `galgame@tts-unified-v0.1`：音频编码字节存放在 Lance 表内；原始划分在 metadata_json.original_split，统一输出全部为 train。ASR 用 tts_lance.iter_asr_samples（tts-asr-rules/v1）读取，会排除原始 dev/test 等

### gigaspeech2_id

GigaSpeech 2 印尼语 test

语言：id · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [gigaspeech2_id@hf-8dc0d0e502b7](../../catalog/multilingual_asr_sources.yaml#L1673) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/gigaspeech2_id/` |
| [gigaspeech2_id@id-eval-v1-20261203](../../catalog/ml_eval_v1.yaml#L720) | — | 未登记 | 没有 |
| [gigaspeech2_id@id-train-v1-20261203](../../catalog/id_train_v1.yaml#L2) | 1,214.5 | 已登记 | 没有 |
| [gigaspeech2_id@local-20260805](../../catalog/local_lhotse_derived.yaml#L1) | 1,980.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/gigaspeech2_id/` |
| [gigaspeech2_id_hotwords@hotwords-v1-20260805](../../catalog/local_lhotse_derived.yaml#L41) | 214.9 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/gigaspeech2_id_hotwords/` |

- `gigaspeech2_id@hf-8dc0d0e502b7`：GigaSpeech 2 印尼语 dev/test（YouTube 音频，人工标注，大写无标点）。HF 仓库需同意条款，用团队已获授权的令牌下载；train 见 gigaspeech2_id@local-20260805
- `gigaspeech2_id@id-eval-v1-20261203`：GigaSpeech 2 印尼语 test 的 Lhotse 清单（multilingual_asr_bench@v2-20261110:gigaspeech2-id，音频原样）：YouTube 真实视频（访谈、vlog 等），人工标注，大写无标点，数字写成词。与训练用的 gigaspeech2_id train 是不同视频。只用于评测，不进训练
- `gigaspeech2_id@id-train-v1-20261203`：GigaSpeech 2 印尼语 train 训练版本（gigaspeech2_id@local-20260805，音频不复制；scripts/build_manifests_ml.py）。原标注小写、没有标点、数字写成词，不是书面文本：只留 Qwen3-ASR-1.7B 输出与标注按清洗规整后完全一致的行（per_engine_cer 0），文本用 Qwen 的书面输出（有标点和大小写），原标注存 custom.label_text（未保留 578,686 行，以后需要时可按 Qwen CER 放宽补回）。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点、大小写照原样），整理成书面形式但不改词：去掉零宽字符，标点前不留空格，首字母大写，句末没有 . ? ! … 时补句号（finalize_ml.written）。去掉与印尼语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 3 个词，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的（去掉 0 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉；不带括号直接写出的笑声（ㅋㅋ、Ха-ха、hahaha 等）整行去掉（39 句）。保留 1,224,663 句 / 1214.54 h（源 1,807,850 句 / 1977.93 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按整词在文本里出现才保留（347,779 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/id/gigaspeech2_id.json
- 含派生版本（与源数据可能重叠）

### gigaspeech2_th

GigaSpeech 2 泰语 dev/test

语言：th · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [gigaspeech2_th@hf-8dc0d0e502b7](../../catalog/multilingual_asr_sources.yaml#L2594) | — | 未登记 | 没有 |
| [gigaspeech2_th@th-eval-v1-20261203](../../catalog/ml_eval_v1.yaml#L979) | — | 未登记 | 没有 |
| [gigaspeech2_th@th-train-v1-20261203](../../catalog/th_train_v1.yaml#L116) | 3,411.6 | 已登记 | 没有 |

- `gigaspeech2_th@hf-8dc0d0e502b7`：GigaSpeech 2 泰语全量：train 193 个音频包（YouTube 音频，按段切好），附两份自动生成的转写 train_refined.tsv（精修后，9,904,271 段）和 train_raw.tsv（精修前，11,783,643 段）；dev/test 音频包和 TSV 为人工标注、无标点。HF 仓库需同意条款，用团队已获授权的令牌下载；与 gigaspeech2_id@hf-8dc0d0e502b7 同一修订。dev/test 用于评测，train 供泰语训练（训练前要去掉 dev/test 的句子）
- `gigaspeech2_th@th-eval-v1-20261203`：GigaSpeech 2 泰语官方 dev / test 的 Lhotse 清单（gigaspeech2_th@hf-8dc0d0e502b7 的 dev.tar.gz / test.tar.gz 与 tsv，wav 原样取出）：YouTube 真实视频，人工标注，不分词、无标点（ำ 写成 ํ + า，评测按 NFKC 规整后相同）。与 GigaSpeech 2 th train 是不同视频。只用于评测，不进训练
- `gigaspeech2_th@th-train-v1-20261203`：GigaSpeech 2 泰语 train 训练版本（gigaspeech2_th@hf-8dc0d0e502b7）：全部 193 个训练包的精修转写段（train_refined，9,899,171 段 / 10,392 h；只在 train_raw 里的段不用），转为 16 kHz FLAC（scripts/build_gs2_th.py）。12-03 先按约 5,000 h 封顶（按固定种子打散的前 94 包），12-04 用户决定用全量。原标注小写、没有标点、数字写成词，不是书面文本：只留 Qwen3-ASR-1.7B 输出与标注按清洗规整后完全一致的行（per_engine_cer 0），文本用 Qwen 的书面输出（有标点和大小写），泰语另认一种一致：NFKC、小写、泰文数字转阿拉伯数字、去掉标点空格后两边相同（prepare_text_ml.th_same）。GigaSpeech 2 原标注把 ำ 拆成两个字符，清洗的规整不合并，含 ำ 的句子几乎都被判不一致；12-06 加这条后多保留约 89.5 万行。原标注存 custom.label_text（未保留 6,305,965 行，以后需要时可按 Qwen CER 放宽补回）。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文，只去掉零宽字符、合并空格；元音 ำ 统一写成单个字符 U+0E33（原文常拆成 U+0E4D + U+0E32，中间可夹声调符号，prepare_text_ml.th_canon）；泰文句末不用标点，所以不补句号（finalize_ml.written）。去掉与泰语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 6 个字，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的（去掉 0 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉。保留 3,559,986 句 / 3411.58 h（源 9,899,171 句 / 10392.15 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按 NFKC 后去空格的子串在文本里出现才保留（622,292 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）命中 2 条，列入 train_exclude_records。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/th/gigaspeech2_th.json
- 含派生版本（与源数据可能重叠）

### golos

Golos 俄语 crowd/farfield test

语言：ru · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [golos@ru-eval-v1-20261203](../../catalog/ml_eval_v1.yaml#L276) | — | 未登记 | 没有 |
| [golos@sberdevices-20250324](../../catalog/multilingual_asr_sources.yaml#L2119) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/golos/` |

- `golos@ru-eval-v1-20261203`：Golos 官方 test 的 Lhotse 清单（multilingual_asr_bench@v2-20261110:golos-crowd / golos-farfield，音频原样）：crowd 为众包用户在手机上念语音助手指令，farfield 为在房间里对智能音箱念指令的远场录音；转写小写、无标点，没有说话人编号。只用于评测，不进训练
- `golos@sberdevices-20250324`：SberDevices Golos 的 test.tar（WAV，16 kHz 单声道），含 crowd 和 farfield 两个测试集。CDN 的 HTTPS 证书已过期，用 HTTP 下载，按 salute-developers/golos 仓库 golos/md5sum.txt 公布的 md5 校验
- 含派生版本（与源数据可能重叠）

### google_latam

拉美六国西语朗读（Google 众包）

语言：es · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [google_latam@clean-v1-20261114](../../catalog/es_read_clean.yaml#L196) | 38.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/google_latam/` |
| [google_latam@openslr-20260911](../../catalog/google_latam.yaml#L1) | 38.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/google_latam/` |

- `google_latam@clean-v1-20261114`：Google 众包拉美六国朗读的清洗版本：24,617 句 / 37.97 h 经 Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v7）保留 24,612 句 / 37.95 h，丢弃 5 句 / 0.01 h（0.0% 时长）。几乎全部保留
- `google_latam@openslr-20260911`：Google 众包录制的拉美西语朗读（阿根廷、智利、哥伦比亚、秘鲁、波多黎各、委内瑞拉），按国家各一个划分，48 kHz 录音棚质量。SLR61 包里另有一小份天气播报（weather_messages），其中 es-es 是西班牙口音，只作源文件保留，不要算进美洲口音
- 含派生版本（与源数据可能重叠）

### heroico

墨西哥军校西语朗读与问答（Heroico）

语言：es · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [heroico@clean-v1-20261114](../../catalog/es_read_clean.yaml#L272) | 7.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/heroico/` |
| [heroico@openslr-39](../../catalog/heroico.yaml#L1) | 14.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/heroico/` |

- `heroico@clean-v1-20261114`：Heroico 朗读部分（heroico_recordings 与 usma_native；自由问答 heroico_answers、非母语 usma_nonnative、喉麦录音不在本版本）的清洗版本：7,187 句 / 7.54 h 经 Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v7）保留 6,923 句 / 7.34 h，丢弃 264 句 / 0.20 h（2.6% 时长）。丢弃主体是录音内容与提示句对不上（说话人在回答问题而非朗读）；"adónde" 与 "a dónde" 写法差异造成少量误杀
- `heroico@openslr-39`：West Point Heroico Spanish Speech（LDC2006S37，OpenSLR 39 转发）。主体是 2001 年在墨西哥军校录的朗读和自由问答，墨西哥口音；另有西点军校的小部分录音，含母语者和美国非母语学员，usma_nonnative 不是母语口音，训练美洲口音时应排除。部分西点录音同时录了喉麦（文件名以 t 开头），已从统计中剔除。22.05 kHz 16-bit；部分西点文件头写的是 20050 Hz，按文件头计时长。转写文本是 Latin-1 编码；heroico_answers 有 1 条音频没有转写
- 含派生版本（与源数据可能重叠）

### kathbath

Kathbath 印地语手机朗读评测划分

语言：hi · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [kathbath@ai4bharat-20250409](../../catalog/multilingual_asr_sources.yaml#L2042) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/kathbath/` |

- `kathbath@ai4bharat-20250409`：AI4Bharat Kathbath clean 版的 test-known、test-unknown 音频包（m4a，含 12 种印度语言）和 n2w 转写包，只登记印地语两个划分。上游没有发布文件哈希：三个文件按服务器给出的大小下载，再按 16 MiB 分片算出 S3 分片 ETag，与对象存储的 ETag 一致；sha256 为本地计算。转写与音频逐条对齐

### koreaspeech

韩语语音识别数据（KoreaSpeech）

语言：ko · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [koreaspeech@legacy](../../catalog/legacy_multilingual.yaml#L2109) | 3,828.3 | 已登记 | 快照 20260914 |

- 有含标点版本

### librivox_spanish

LibriVox 西语有声书

语言：es · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [librivox_spanish@clean-v1-20261114](../../catalog/es_read_clean.yaml#L66) | 72.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/librivox_spanish/` |
| [librivox_spanish@hf-ef936a31638d](../../catalog/librivox_spanish.yaml#L1) | 73.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/librivox_spanish/` |

- `librivox_spanish@clean-v1-20261114`：LibriVox 有声书的清洗版本：36,338 句 / 73.03 h 经 Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v7）保留 36,126 句 / 72.60 h，丢弃 212 句 / 0.43 h（0.6% 时长）。丢弃多为参考文本拼错或漏词
- `librivox_spanish@hf-ef936a31638d`：LibriVox 西语有声书人工切分转写（LDC2020S01 的 HF 版本），讲者口音未标注
- 含派生版本（与源数据可能重叠）

### maghrebi_ar

马格里布三国阿语候选录音，构建中，未开放训练。

语言：ar · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [maghrebi_ar@ar-cohere-batch1-20261230](../../catalog/af941_maghrebi_ar_batch1_20261230.yaml#L1) | — | 未登记 | 没有 |
| [maghrebi_ar@ar-cohere-batch2-20261230](../../catalog/af941_maghrebi_ar_batch2_20261230.yaml#L1) | — | 未登记 | 没有 |

- `maghrebi_ar@ar-cohere-batch1-20261230`：AF-941 马格里布阿语 Batch-1 预清洗候选集，待 Cohere 重标与验收，尚不可用于训练
- `maghrebi_ar@ar-cohere-batch2-20261230`：AF-941 第二批预清洗录音。AF-1313 冻结候选，AF-1322 核验共享副本并预检八片重标计划。待 Cohere 重标、方言复听和新文本隔离

### magicdata_ja_conversation

日语双人手机自然对话分轨（MagicData 样本）

语言：ja · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magicdata_ja_conversation@hf-fb1c2d9cc879](../../catalog/magicdata_ja_ko_conversation.yaml#L1) | 5.2 | 已登记 | 没有 |

- `magicdata_ja_conversation@hf-fb1c2d9cc879`：MagicData 日语双工对话数据的开源样本（MagicHub 上名为 Japanese Duplex Conversation Training Dataset）：10 段两人用 iPhone 在室内自由对话， 每段约 26–35 分钟，每人一条独立音轨（16 kHz 单声道 WAV），话题有媒体、性格、体育、人际关系、娱乐、教育、艺术等。 逐句人工转写带起止时间，共 7,508 句，标出 [+] 重叠、[LAUGHTER]、[SONANT]、[ENS] 噪声、[PII] 等。10 位说话人 20–40 岁，女 6 男 4， 来自东京、大阪、丰中、广岛、长崎等地。HF 卡片 YAML 写 apache-2.0，但正文限定仅供学术研究、不得商用，README.txt 还写明未经许可不得再分发， 以更严的条款为准

### magichub_ar_egyptian_conversation

埃及阿语双人对话分轨（MagicHub）

语言：ar · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_ar_egyptian_conversation@magichub-20210813](../../catalog/magichub_conversation.yaml#L1180) | 2.6 | 已登记 | 没有 |

- `magichub_ar_egyptian_conversation@magichub-20210813`：MagicHub 开源的 ASR-EgArbCSC 埃及阿拉伯语对话语料：2 对说话人（男女各 2）围绕话题对话 8 段，室内手机录制，每人一条独立音轨（16 kHz 单声道 WAV）。逐句人工转写带起止时间、 说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等，SPKINFO.txt 记录说话人信息。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_ar_yemeni_conversation

也门阿语双人对话分轨（MagicHub）

语言：ar · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_ar_yemeni_conversation@magichub-20210323](../../catalog/magichub_conversation.yaml#L1120) | 5.4 | 已登记 | 没有 |

- `magichub_ar_yemeni_conversation@magichub-20210323`：MagicHub 开源的 ASR-YeArCSC 也门阿拉伯语对话语料：5 对说话人（男女各 5）围绕话题对话 15 段，室内手机录制，每人一条独立音轨（16 kHz 单声道 WAV）。逐句人工转写带起止时间、 说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等，SPKINFO.txt 记录说话人信息。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_es_conversation

西班牙本土西语双人对话（MagicHub）

语言：es · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_es_conversation@magichub-20210319](../../catalog/magichub_conversation.yaml#L1062) | 5.9 | 已登记 | 没有 |

- `magichub_es_conversation@magichub-20210319`：MagicHub 开源的 ASR-SpCSC 西班牙本土西语对话语料：4 对说话人（男女各 4）围绕话题对话 17 段，两人在同一个单声道文件里，室内手机录制（16 kHz 单声道 WAV） 。逐句人工转写带起止时间、说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等，SPKINFO.txt 记录说话人信息。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_es_duplex_conversation

西语双工自然对话分轨（MagicHub）

语言：es · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_es_duplex_conversation@magichub-20261014](../../catalog/magichub_conversation.yaml#L1300) | 5.4 | 已登记 | 没有 |

- `magichub_es_duplex_conversation@magichub-20261014`：Magic Data 2026-10 在 MagicHub 开源的 MAGICDATA-DUPLEX-SPANISH 双工对话训练样本（包名 Spanish_Spontaneous_Speech_Corpus.zip） ：20 位说话人（女 12 男 8）自由对话 14 段，手机室内录制，每人一条独立音轨（16 kHz 单声道 WAV），保留打断、重叠、附和与迟疑，面向全双工对话模型。逐句人工转写带起止时间、 说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等，SPKINFO.txt 记录说话人信息。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_es_latam_read

拉美西语日常句子朗读（MagicHub）

语言：es · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_es_latam_read@magichub-20210319](../../catalog/magichub_read.yaml#L715) | 4.1 | 已登记 | 没有 |

- `magichub_es_latam_read@magichub-20210319`：MagicHub 开源的 ASR-SASpDuSC 拉美西语日常句子朗读语料：10 人（男女各 5）用手机读日常句子，共 5,159 句，室内录制。每句一个 WAV，UTTRANSINFO/UTTERANCEINFO.txt 给出人工转写， SPKINFO.txt 记录说话人性别、年龄、籍贯和设备。属照稿朗读。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编），README 另写明未经许可不得再分发

### magichub_id_conversation

印尼语双人对话分轨（MagicHub）

语言：id · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_id_conversation@magichub-20210514](../../catalog/magichub_conversation.yaml#L1240) | 2.5 | 已登记 | 没有 |

- `magichub_id_conversation@magichub-20210514`：MagicHub 开源的 ASR-IndoCSC 印尼语对话语料：2 对说话人（男女各 2）围绕话题对话 7 段，室内手机录制，每人一条独立音轨（16 kHz 单声道 WAV）。逐句人工转写带起止时间、 说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等，SPKINFO.txt 记录说话人信息。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_id_read

印尼语日常句子朗读（MagicHub）

语言：id · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_id_read@magichub-20210319](../../catalog/magichub_read.yaml#L931) | 3.6 | 已登记 | 没有 |

- `magichub_id_read@magichub-20210319`：MagicHub 开源的 ASR-SIndoDuSC 印尼语日常句子朗读语料：10 人（男女各 5）用手机读日常句子，共 3,296 句，室内录制。每句一个 WAV，UTTRANSINFO/UTTERANCEINFO.txt 给出人工转写， SPKINFO.txt 记录说话人性别、年龄、籍贯和设备。属照稿朗读。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编），README 另写明未经许可不得再分发

### magichub_ja_read

日语日常句子朗读（MagicHub）

语言：ja · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_ja_read@magichub-20210319](../../catalog/magichub_read.yaml#L769) | 18.8 | 已登记 | 没有 |

- `magichub_ja_read@magichub-20210319`：MagicHub 开源的 ASR-SJapDuSC 日语日常句子朗读语料：37 人（女 19 男 18）用手机读日常句子，共 17,372 句，室内录制。每句一个 WAV，UTTRANSINFO/UTTERANCEINFO.txt 给出人工转写， SPKINFO.txt 记录说话人性别、年龄、籍贯和设备。属照稿朗读。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编），README 另写明未经许可不得再分发

### magichub_ko_conversation

韩语双人手机话题对话（MagicHub ASR-KCSC）

语言：ko · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_ko_conversation@hf-364fb908b14b](../../catalog/magicdata_ja_ko_conversation.yaml#L61) | 5.4 | 已登记 | 没有 |

- `magichub_ko_conversation@hf-364fb908b14b`：MagicData 在 MagicHub 开源的 ASR-KCSC 韩语对话语料：7 对说话人围绕指定话题在室内用手机（Galaxy S4、Note4、iPhone 等）对话，共 22 段、5.37 小时， 每段一个单声道文件（16 kHz WAV），逐句人工转写带起止时间和说话人，共 4,642 句。14 位说话人 22–39 岁，男 10 女 4，13 人来自首尔、1 人来自大邱， SPKINFO.txt 记录性别、年龄、地区和设备。卡片限定仅供学术研究、不得商用

### magichub_ko_duplex_conversation

韩语双工自然对话分轨（MagicHub）

语言：ko · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_ko_duplex_conversation@magichub-20261014](../../catalog/magichub_conversation.yaml#L1361) | 5.4 | 已登记 | 没有 |

- `magichub_ko_duplex_conversation@magichub-20261014`：Magic Data 2026-10 在 MagicHub 开源的 MAGICDATA-DUPLEX-KOREAN 双工对话训练样本（包名 Korean_Spontaneous_Speech_Corpus.zip） ：22 位说话人（女 14 男 8）自由对话 12 段，手机室内录制，每人一条独立音轨（16 kHz 单声道 WAV），保留打断、重叠、附和与迟疑，面向全双工对话模型。逐句人工转写带起止时间、 说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等，SPKINFO.txt 记录说话人信息。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_ko_read

韩语日常句子朗读（MagicHub）

语言：ko · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_ko_read@magichub-20210319](../../catalog/magichub_read.yaml#L823) | 3.9 | 已登记 | 没有 |

- `magichub_ko_read@magichub-20210319`：MagicHub 开源的 ASR-SKDuSC 韩语日常句子朗读语料：10 人（男女各 5）用手机读日常句子，共 5,240 句，室内录制。每句一个 WAV，UTTRANSINFO/UTTERANCEINFO.txt 给出人工转写， SPKINFO.txt 记录说话人性别、年龄、籍贯和设备。属照稿朗读。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编），README 另写明未经许可不得再分发

### magichub_pt_br_conversation

巴西葡语双人对话分轨（MagicHub）

语言：pt · 任务：语音识别、带说话人标注的语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_pt_br_conversation@magichub-20210319](../../catalog/magichub_conversation.yaml#L1002) | 5.5 | 已登记 | 没有 |

- `magichub_pt_br_conversation@magichub-20210319`：MagicHub 开源的 ASR-BPCSC 巴西葡语对话语料：5 对说话人（女 6 男 4）围绕话题对话 15 段，室内手机录制，每人一条独立音轨（16 kHz 单声道 WAV）。逐句人工转写带起止时间、 说话人和性别，标注 [*] 听不清、+ 重叠、[LAUGHTER]、[SONANT]、[MUSIC]、[ENS] 等，SPKINFO.txt 记录说话人信息。许可 CC BY-NC-ND 4.0（Magic Data 开源许可， 非商用、不得改编），README 另写明未经许可不得再分发

### magichub_ru_read

俄语日常句子朗读（MagicHub）

语言：ru · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_ru_read@magichub-20210709](../../catalog/magichub_read.yaml#L985) | 7.0 | 已登记 | 没有 |

- `magichub_ru_read@magichub-20210709`：MagicHub 开源的 ASR-SRusDuSC 俄语日常句子朗读语料：10 人（男女各 5）用手机读日常句子和指令，共 3,842 句，室内录制。每句一个 WAV，UTTRANSINFO/UTTERANCEINFO.txt 给出人工转写， SPKINFO.txt 记录说话人性别、年龄、籍贯和设备。属照稿朗读。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编），README 另写明未经许可不得再分发

### magichub_th_read

泰语日常句子朗读（MagicHub）

语言：th · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [magichub_th_read@magichub-20210319](../../catalog/magichub_read.yaml#L877) | 4.9 | 已登记 | 没有 |

- `magichub_th_read@magichub-20210319`：MagicHub 开源的 ASR-STiDuSC 泰语日常句子朗读语料：10 人（男女各 5）用手机读日常句子，共 5,431 句，室内录制。每句一个 WAV，UTTRANSINFO/UTTERANCEINFO.txt 给出人工转写， SPKINFO.txt 记录说话人性别、年龄、籍贯和设备。属照稿朗读。许可 CC BY-NC-ND 4.0（Magic Data 开源许可，非商用、不得改编），README 另写明未经许可不得再分发

### masc

1,000 小时多方言阿拉伯语网络视频语音（MASC）

语言：ar · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [masc@ar-asr-agreement-v1-20261228](../../catalog/af151_ar_agreement.yaml#L1) | 56.7 | 已登记 | 没有 |
| [masc@ar-asr-clean-v1-20261227](../../catalog/af151_ar_captions.yaml#L1) | 6.7 | 已登记 | 没有 |
| [masc@ar-asr-linked-caption-v1-20261228](../../catalog/af151_ar_linked_caption.yaml#L1) | 25.7 | 已登记 | 没有 |
| [masc@ar-teacher-cohere-20261230v2](../../catalog/af941_ar_cohere_v2_20261230.yaml#L402) | 390.0 | 已登记 | 没有 |
| [masc@ar-train-lid-20261130](../../catalog/ar_train_v1.yaml#L1342) | 788.8 | 已登记 | 没有 |
| [masc@ar-train-lid-20261130-hwconf-v1-20261207](../../catalog/ar_train_v1.yaml#L1985) | 123.4 | 已登记 | 没有 |
| [masc@ar-train-v1-20261128](../../catalog/ar_train_v1.yaml#L574) | 795.5 | 已登记 | 没有 |
| [masc@ar-train-verbatim-20261214](../../catalog/ar_train_v1.yaml#L2412) | 450.6 | 已登记 | 没有 |
| [masc@hf-cb7f1f0618bd](../../catalog/masc.yaml#L1) | 907.4 | 已登记 | 没有 |

- `masc@ar-asr-agreement-v1-20261228`、`masc@ar-asr-clean-v1-20261227`、`masc@ar-asr-linked-caption-v1-20261228`：普通阿语转写。沿用父版原文、原音和切点，去掉人号与热词。按相同切片替代父版，避免重复采样
- `masc@ar-teacher-cohere-20261230v2`：AF-941 V2 阿语 Cohere Transcribe 2.0 全量清洗版（masc@ar-train-verbatim-20261214 派生）：保留 386,402 条 / 390.008 h（含热词行 52,150 条），规则为非空、hit_eos、lp_p10 >= -0.3（较 V1 -0.1 放宽以保留方言与带噪语料）、ctc_cover <= 4.0、ar-v1 规整、剔除 ar-4/ar-5 及双评测集同句隔离。配套热词白名单 train_hotwords_include_records 已随版本登记
- `masc@ar-train-lid-20261130`：masc@ar-train-v1-20261128 只留阿拉伯语语音的版本（2026-11-30）。ar-train-v1 的清洗让 Qwen3-ASR 与 whisper 都按 language=ar 强制解码，英文等外语语音被直接“翻”成阿语，与翻译字幕对得上而通过；open-audio-llm-71 在阶段 2 定位（英文普通识别 8.07→28.15，英文口语三分之一被判成阿语并整句翻译）时发现。这里用不强制语种的两个判据重判全部 799,866 条：原版 Qwen3-ASR-1.7B 自动语种（与 71 的探针同一请求）和 whisper-large-v3 的语种概率；规则先在 71 的 300 条抽样上校准，每种拒绝原因抽样看过（run_dir README.md）。MASC 的转写是人写的阿语，歌曲和方言会让单个判据判错（Qwen3 会把阿语歌曲译成英文或写成拉丁字母），所以只有两个判据判为同一种外语（whisper ≥0.6）且时长 ≥2 秒，或没有语音时才去掉；两个判据说的外语不同、或更短的片段，看过多是阿语歌曲、方言和语气词。去掉 7,964 条 / 6.68 h：foreign speech (Qwen3 and whisper same language >= 0.6, >= 2 s) 4,674 条 / 4.73 h、no speech (Qwen3 empty, whisper p(ar) < 0.5) 3,290 条 / 1.94 h；保留 791,902 句 / 788.81 h。复查：按 71 的探针（同模型、同请求、种子 20261130）在新版本抽 300 条，279 条 Qwen3 标签为 Arabic（93.0%），输出为阿语文本 285/300；其余 15 条逐条看过都是阿语歌曲或方言（Qwen3 译成英文或写成拉丁字母，如 Paznina makshun 对 حزننا مكشوف；whisper 多判阿语 ≥0.85），没有英文语音。其余行与原版本逐字相同（文本、热词、custom 字段不变）；评测隔离 exclude 名单只保留仍在的行。 原版本说明：MASC train（YouTube 多方言阿拉伯语，c 干净 / n 嘈杂两类）训练版本，音频由 masc@hf-cb7f1f0618bd 的 parquet 解出为 16 kHz FLAC。去掉阿拉伯语评测集（ar-eval-v1-20261127）的 Common Voice 24.0 / 17.0 dev+test 说话人（1,081 人），以及去元音符号、统一 alef / ya / ta marbuta、去标点后与评测句相同的句子（37,204 句：CV 24.0 dev/test、MGB-2 dev/test、FLEURS test、Casablanca、CV 17.0 test）；时长 0.3–30 秒。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9：阿拉伯语按 AmphionEval 原生打分口径统一写法后再比较），先抽样试跑、看过被拒样本。MASC 原标注把 hamza 写成光 alef、词尾 ة 写成 ه：先按两个引擎的写法还原拼写再按同一规则重判（还原 1,048,716 个词，重判后多保留 22,515 句），没有引擎依据的词尾 ه 按全语料词表改为 ة（74,544 处）。训练文本 ar-v1：去元音符号与延长符、东阿拉伯数字改西式、阿拉伯标点（، ؛ ؟）且句末有标点，与 AmphionEval 原生打分口径一致；含波斯 / 乌尔都字母的行（ar-4）和含阿拉伯、拉丁以外文字的行（ar-5）去掉。保留 799,866 句 / 795.49 h（源 866,174 句 / 860.57 h）。只含清洗通过的行；custom.hotwords 是 Qwen3.8-27B 标的热词（117,296 句有），custom.source_text 是规整前的原文。规则、试跑与质检见 run_dir README 和 finalize.json
- `masc@ar-train-lid-20261130-hwconf-v1-20261207`：masc@ar-train-lid-20261130 里有热词的行（115,987 条）的热词训练版本，做法同 es-train-hwconf-v1：每行一条 asr_hotwords 记录，记录 ID、文本、热词与父版本相同，metadata.confusable_hotwords 为干扰词（训练时按 hotword_confusable_prob 放进列表），metadata.confusable_kinds 标明来源。每个热词最多 3 个，两种来源交替取： sound 为读音相近的真实阿语热词（hotword_bench 的阿语读音键与编辑距离，词库是各训练集的热词标注、至少出现两次，35,979 个）；neighbor 为检索器文本近邻表里的词，先删掉评测正确词 16,502 个、其他文字乱码 56,192 个、只差标点空格大小写和重音（元音符号、hamza 写法）的 10,591 个、互相包含的 264,777 个、简单词形变化（冠词与前缀、复数与阴性词尾）的 14,262 个、读音键相同的拼写变体 10,161 个、缩写 31 个；再由 LLM 判断（judge_confusables.py：qwen-plus 判每个词的前 8 个候选，可用的不足 3 个时补判下一批 8 个，qwen3.7-plus 复核 qwen-plus 留下的），任一轮判为同指、同义或译名的 82,841 个、同一个词换形式的 165,614 个、不是真实词的 285,623 个删掉，没送 LLM 判过的 532,469 个不用，留下 198,953 个（各数字是全部来源合计的候选次数）；sound 候选做同样的检查。逐行再删与本行热词只是写法不同的、出现在本行文本里的。评测正确词（hotword_bench@ar-v1-20261127、ts_asr_hotwords@ar-v1-20261127）不进候选，重叠 0。96,513 条（83.2%）有干扰词，平均每条 2.748 个。录音不复制，audio_index 指向父版本的源文件。open-audio-llm-b2 第十轮热词抗干扰实验（Flow AF-474）要求。质检与 20 条样例见 qc.yaml
- `masc@ar-train-v1-20261128`：MASC train（YouTube 多方言阿拉伯语，c 干净 / n 嘈杂两类）训练版本，音频由 masc@hf-cb7f1f0618bd 的 parquet 解出为 16 kHz FLAC。去掉阿拉伯语评测集（ar-eval-v1-20261127）的 Common Voice 24.0 / 17.0 dev+test 说话人（1,081 人），以及去元音符号、统一 alef / ya / ta marbuta、去标点后与评测句相同的句子（37,204 句：CV 24.0 dev/test、MGB-2 dev/test、FLEURS test、Casablanca、CV 17.0 test）；时长 0.3–30 秒。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9：阿拉伯语按 AmphionEval 原生打分口径统一写法后再比较），先抽样试跑、看过被拒样本。MASC 原标注把 hamza 写成光 alef、词尾 ة 写成 ه：先按两个引擎的写法还原拼写再按同一规则重判（还原 1,048,716 个词，重判后多保留 22,515 句），没有引擎依据的词尾 ه 按全语料词表改为 ة（74,544 处）。训练文本 ar-v1：去元音符号与延长符、东阿拉伯数字改西式、阿拉伯标点（، ؛ ؟）且句末有标点，与 AmphionEval 原生打分口径一致；含波斯 / 乌尔都字母的行（ar-4）和含阿拉伯、拉丁以外文字的行（ar-5）去掉。保留 799,866 句 / 795.49 h（源 866,174 句 / 860.57 h）。只含清洗通过的行；custom.hotwords 是 Qwen3.8-27B 标的热词（117,296 句有），custom.source_text 是规整前的原文。规则、试跑与质检见 run_dir README 和 finalize.json
- `masc@ar-train-verbatim-20261214`：masc@ar-train-lid-20261130 只留逐字转写标签的版本（2026-12-14，交付线任务 43 第三轮）。听审里 MASC 13 条两引擎只确认 2 条，GPT-6.3 确认整句错配（答案是片头字幕，音频是诵读）和漏句首实词（答案少了 وفاة）。规则同 yodas_ar@ar-train-verbatim-20261214：用清洗时两个引擎（language=ar，原始音频）的输出，标签与 Qwen3-ASR-1.7B、whisper-large-v3 都在 0.3 以内（412,049 条 / 414.28 h）或与其中一个在 0.1 以内（36,827 条 / 36.30 h）保留，其余丢（338,795 条 / 332.12 h）；保留的行里两个引擎都在标签首词前或末词后多听出词的（字幕切在话中间）再丢 4,231 条 / 6.11 h。保留 448,876 条 / 450.58 h（旧版本的 57%）。抽读被丢的：两边都差得远的多是标签把方言改写或意译成标准语、整句错配；0.3–0.5 之间有标签改写，也有引擎听错和字幕切点多一个词。整句错配集中在少数视频：两边都 >0.8 的 39,813 条有一半出自 554 个视频（共 11,911 个）；160 个视频这类占一半以上（这些视频里通过的行保留）。文本与旧版本逐字相同（custom.verbatim 记判定与两个错误率）。 旧版本说明：masc@ar-train-v1-20261128 只留阿拉伯语语音的版本（2026-11-30）。ar-train-v1 的清洗让 Qwen3-ASR 与 whisper 都按 language=ar 强制解码，英文等外语语音被直接“翻”成阿语，与翻译字幕对得上而通过；open-audio-llm-71 在阶段 2 定位（英文普通识别 8.07→28.15，英文口语三分之一被判成阿语并整句翻译）时发现。这里用不强制语种的两个判据重判全部 799,866 条：原版 Qwen3-ASR-1.7B 自动语种（与 71 的探针同一请求）和 whisper-large-v3 的语种概率；规则先在 71 的 300 条抽样上校准，每种拒绝原因抽样看过（run_dir README.md）。MASC 的转写是人写的阿语，歌曲和方言会让单个判据判错（Qwen3 会把阿语歌曲译成英文或写成拉丁字母），所以只有两个判据判为同一种外语（whisper ≥0.6）且时长 ≥2 秒，或没有语音时才去掉；两个判据说的外语不同、或更短的片段，看过多是阿语歌曲、方言和语气词。去掉 7,964 条 / 6.68 h：foreign speech (Qwen3 and whisper same language >= 0.6, >= 2 s) 4,674 条 / 4.73 h、no speech (Qwen3 empty, whisper p(ar) < 0.5) 3,290 条 / 1.94 h；保留 791,902 句 / 788.81 h。复查：按 71 的探针（同模型、同请求、种子 20261130）在新版本抽 300 条，279 条 Qwen3 标签为 Arabic（93.0%），输出为阿语文本 285/300；其余 15 条逐条看过都是阿语歌曲或方言（Qwen3 译成英文或写成拉丁字母，如 Paznina makshun 对 حزننا مكشوف；whisper 多判阿语 ≥0.85），没有英文语音。其余行与原版本逐字相同（文本、热词、custom 字段不变）；评测隔离 exclude 名单只保留仍在的行。 原版本说明：MASC train（YouTube 多方言阿拉伯语，c 干净 / n 嘈杂两类）训练版本，音频由 masc@hf-cb7f1f0618bd 的 parquet 解出为 16 kHz FLAC。去掉阿拉伯语评测集（ar-eval-v1-20261127）的 Common Voice 24.0 / 17.0 dev+test 说话人（1,081 人），以及去元音符号、统一 alef / ya / ta marbuta、去标点后与评测句相同的句子（37,204 句：CV 24.0 dev/test、MGB-2 dev/test、FLEURS test、Casablanca、CV 17.0 test）；时长 0.3–30 秒。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9：阿拉伯语按 AmphionEval 原生打分口径统一写法后再比较），先抽样试跑、看过被拒样本。MASC 原标注把 hamza 写成光 alef、词尾 ة 写成 ه：先按两个引擎的写法还原拼写再按同一规则重判（还原 1,048,716 个词，重判后多保留 22,515 句），没有引擎依据的词尾 ه 按全语料词表改为 ة（74,544 处）。训练文本 ar-v1：去元音符号与延长符、东阿拉伯数字改西式、阿拉伯标点（، ؛ ؟）且句末有标点，与 AmphionEval 原生打分口径一致；含波斯 / 乌尔都字母的行（ar-4）和含阿拉伯、拉丁以外文字的行（ar-5）去掉。保留 799,866 句 / 795.49 h（源 866,174 句 / 860.57 h）。只含清洗通过的行；custom.hotwords 是 Qwen3.8-27B 标的热词（117,296 句有），custom.source_text 是规整前的原文。规则、试跑与质检见 run_dir README 和 finalize.json
- `masc@hf-cb7f1f0618bd`：MASC（Massive Arabic Speech Corpus，原发布在 IEEE DataPort，开放获取）的 Hugging Face 转存：16 kHz 阿拉伯语，取自 700 多个 YouTube 频道，覆盖多个地区、方言和节目类型。分 train 875,873 段 / 867.2 h、validation 19,521 段 / 20.8 h、test 18,006 段 / 19.4 h，每段带 video_id 和 type（c 为 clean，n 为 noisy），音频是嵌在 parquet 里的 32 位浮点 WAV，没有说话人标注。转写是规整过的写法：去了元音符号，hamza 写成 ا（اول、ارادنا），词尾 ta marbuta 写成 ه（دوله）；AmphionEval 打分口径版本 5 区分 ة 与 ه，训练版本（masc@ar-train-v1-20261128）按引擎输出恢复写法。2026-11-28 为阿拉伯语训练数据下载全部 421 个文件，按上游 LFS sha256 逐个校验。CC BY 4.0（可商用，须署名）
- 含派生版本（与源数据可能重叠）

### meeting_room_noise

真实会议室底噪（AliMeeting、AISHELL-4）

语言：und · 任务：noise

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [meeting_room_noise@v2-20261014](../../catalog/meeting_room_noise.yaml#L1) | 2.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/meeting_room_noise/` |

- `meeting_room_noise@v2-20261014`：真实会议室底噪：从 AliMeeting 与 AISHELL-4 训练集远场阵列录音里截取无人说话的片段，每场会议取 1 个麦克风拼成 1 条，共 209 条、2.48 小时。先按标注空隙（前后扩 0.5 秒、剔除比该场底噪高 10 dB 的突发声）取候选，再每 4 秒用 Qwen3-ASR 转写，有文字就丢弃，因为部分会议有未标注的说话人。噪声已带录制房间的混响

### mgb2

MGB-2 半岛电视台广播 dev/test

语言：ar · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [mgb2@ar-eval-v1-20261127](../../catalog/ar_eval_v1.yaml#L103) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/mgb2/` |
| [mgb2@ar-teacher-cohere-20261230v2](../../catalog/af941_ar_cohere_v2_20261230.yaml#L203) | 879.2 | 已登记 | 没有 |
| [mgb2@ar-train-v1-20261128](../../catalog/ar_train_v1.yaml#L208) | 914.1 | 已登记 | 没有 |
| [mgb2@ar-train-v1-20261128-hwconf-v1-20261207](../../catalog/ar_train_v1.yaml#L1714) | 583.6 | 已登记 | 没有 |
| [mgb2@legacy](../../catalog/legacy_multilingual.yaml#L153) | 1,215.5 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mgb2/` |

- `mgb2@ar-eval-v1-20261127`：MGB-2 官方 dev / test 划分的 Lhotse 清单（mgb2@legacy 的同名划分，半岛电视台节目长录音按分段切出，以标准阿拉伯语为主，夹杂方言）。没有说话人编号。与 MGB-2 train 只有少量寒暄短句文本相同，数目记在版本目录 overlap.json，训练版本须去掉。只用于评测，不进训练
- `mgb2@ar-teacher-cohere-20261230v2`：AF-941 V2 阿语 Cohere Transcribe 2.0 全量清洗版（mgb2@ar-train-v1-20261128 派生）：保留 337,287 条 / 879.155 h（含热词行 167,362 条），规则为非空、hit_eos、lp_p10 >= -0.3（较 V1 -0.1 放宽以保留方言与带噪语料）、ctc_cover <= 4.0、ar-v1 规整、剔除 ar-4/ar-5 及双评测集同句隔离。配套热词白名单 train_hotwords_include_records 已随版本登记
- `mgb2@ar-train-v1-20261128`：MGB-2 train（半岛电视台节目，轻监督对齐的分段）训练版本；≥30 秒的分段不进。去掉阿拉伯语评测集（ar-eval-v1-20261127）的 Common Voice 24.0 / 17.0 dev+test 说话人（1,081 人），以及去元音符号、统一 alef / ya / ta marbuta、去标点后与评测句相同的句子（37,204 句：CV 24.0 dev/test、MGB-2 dev/test、FLEURS test、Casablanca、CV 17.0 test）；时长 0.3–30 秒。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9：阿拉伯语按 AmphionEval 原生打分口径统一写法后再比较），先抽样试跑、看过被拒样本。训练文本 ar-v1：去元音符号与延长符、东阿拉伯数字改西式、阿拉伯标点（، ؛ ؟）且句末有标点，与 AmphionEval 原生打分口径一致；含波斯 / 乌尔都字母的行（ar-4）和含阿拉伯、拉丁以外文字的行（ar-5）去掉。保留 352,186 句 / 914.13 h（源 358,845 句 / 924.35 h）。许可是 QCRI-ALT 研究许可，商用须另与 QCRI 签协议。只含清洗通过的行；custom.hotwords 是 Qwen3.8-27B 标的热词（195,343 句有），custom.source_text 是规整前的原文。规则、试跑与质检见 run_dir README 和 finalize.json
- `mgb2@ar-train-v1-20261128-hwconf-v1-20261207`：mgb2@ar-train-v1-20261128 里有热词的行（195,343 条）的热词训练版本，做法同 es-train-hwconf-v1：每行一条 asr_hotwords 记录，记录 ID、文本、热词与父版本相同，metadata.confusable_hotwords 为干扰词（训练时按 hotword_confusable_prob 放进列表），metadata.confusable_kinds 标明来源。每个热词最多 3 个，两种来源交替取： sound 为读音相近的真实阿语热词（hotword_bench 的阿语读音键与编辑距离，词库是各训练集的热词标注、至少出现两次，35,979 个）；neighbor 为检索器文本近邻表里的词，先删掉评测正确词 16,502 个、其他文字乱码 56,192 个、只差标点空格大小写和重音（元音符号、hamza 写法）的 10,591 个、互相包含的 264,777 个、简单词形变化（冠词与前缀、复数与阴性词尾）的 14,262 个、读音键相同的拼写变体 10,161 个、缩写 31 个；再由 LLM 判断（judge_confusables.py：qwen-plus 判每个词的前 8 个候选，可用的不足 3 个时补判下一批 8 个，qwen3.7-plus 复核 qwen-plus 留下的），任一轮判为同指、同义或译名的 82,841 个、同一个词换形式的 165,614 个、不是真实词的 285,623 个删掉，没送 LLM 判过的 532,469 个不用，留下 198,953 个（各数字是全部来源合计的候选次数）；sound 候选做同样的检查。逐行再删与本行热词只是写法不同的、出现在本行文本里的。评测正确词（hotword_bench@ar-v1-20261127、ts_asr_hotwords@ar-v1-20261127）不进候选，重叠 0。174,870 条（89.5%）有干扰词，平均每条 3.905 个。录音不复制，audio_index 指向父版本的源文件。open-audio-llm-b2 第十轮热词抗干扰实验（Flow AF-474）要求。质检与 20 条样例见 qc.yaml
- 有无标点版本
- 含派生版本（与源数据可能重叠）

### mit_ir_survey

MIT 日常环境实测冲激响应（270 条）

语言：und · 任务：rir

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [mit_ir_survey@flac16k-20261026](../../catalog/mit_ir_survey.yaml#L54) | 0.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/mit_ir_survey/` |
| [mit_ir_survey@modelscope-benjamin-paine-20261025](../../catalog/mit_ir_survey.yaml#L1) | 0.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/mit_ir_survey/` |

- `mit_ir_survey@flac16k-20261026`：MIT 真实环境冲激响应的 16 kHz 训练版：270 条 RIR 从 32 kHz 按 2:1 多相滤波降采样到 16 kHz，存成 24 位单声道 FLAC，带 lhotse 录音清单，可直接放进训练的 rir_sources。文件按调查编号命名（mit-ir-NNN），场所类别、说明与原文件名在 places 元数据文件里
- `mit_ir_survey@modelscope-benjamin-paine-20261025`：MIT 真实环境冲激响应（RIR）：志愿者两周日常生活里到过的地方（办公室、教室、餐厅、商场、地铁站、浴室、车里、户外等 68 类）实测的 RIR，声源和麦克风相距 1.5 米。共 270 条，32 kHz 单声道。可给干净语音加真实混响，补充模拟 RIR 和 `real_rir_slr28`

### mls_de

德语有声书朗读（MLS）

语言：de · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [mls_de@legacy](../../catalog/legacy_multilingual.yaml#L735) | 1,995.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mls_de/` |

- 有无标点版本

### mls_es

西班牙语有声书朗读（MLS）

语言：es · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [mls_es@es-train-hwconf-v1-20261111-final-v1-20261120](../../catalog/text_final_v1_es.yaml#L364) | 467.8 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/mls_es/` |
| [mls_es@es-train-v1-20261108-final-v1-20261120](../../catalog/text_final_v1_es.yaml#L511) | 866.1 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/mls_es/` |
| [mls_es@legacy](../../catalog/legacy_multilingual.yaml#L1161) | 937.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mls_es/` |

- `mls_es@es-train-hwconf-v1-20261111-final-v1-20261120`：mls_es@es-train-hwconf-v1-20261111 的西语训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1，西语 es-v1） 规整，替代原版本：单字母词旧写法 á/é/ó 改为 a/e/o（es-2）26,410 条。同一行里的场景文本、热词标注文本和热词列表一起改；其余字段、录音清单和音频照旧，引用原版本的产物
- `mls_es@es-train-v1-20261108-final-v1-20261120`：mls_es@es-train-v1-20261108 的西语训练文本终版，按 audio-data-contract docs/reference/training-text.md（v1，西语 es-v1） 规整，替代原版本：单字母词旧写法 á/é/ó 改为 a/e/o（es-2）99,505 条。同一行里的场景文本、热词标注文本和热词列表一起改；其余字段、录音清单和音频照旧，引用原版本的产物
- 有无标点版本
- 含派生版本（与源数据可能重叠）
- 已并入的旧版本：`mls_es@es-train-hwconf-v1-20261111`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/mls_es/`）、`mls_es@es-train-v1-20261108`（COS：`amphion-audio-backup-1373259071:audio-data-contract/datasets/mls_es/`）

### mls_fr

法语有声书朗读（MLS）

语言：fr · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [mls_fr@legacy](../../catalog/legacy_multilingual.yaml#L1548) | 1,096.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mls_fr/` |

- 有无标点版本

### mls_pt

MLS 葡语有声书朗读

语言：pt · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [mls_pt@openslr-94](../../catalog/mls_pt.yaml#L1) | 168.3 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/mls_pt/` |
| [mls_pt@pt-eval-v1-20261117](../../catalog/pt_eval_v1.yaml#L93) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/mls_pt/` |
| [mls_pt@pt-train-v1-20261117](../../catalog/pt_train_v1.yaml#L88) | 154.9 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/mls_pt/` |
| [mls_pt@pt-train-v1-20261117-hwconf-v1-20261207](../../catalog/pt_train_v3.yaml#L1514) | 76.8 | 已登记 | 没有 |

- `mls_pt@openslr-94`：Multilingual LibriSpeech 葡语完整 FLAC 归档（含 train/dev/test），LibriVox 有声书；未按巴西/葡萄牙口音区分。OpenSLR 镜像没有这个文件，从官方地址直连下载
- `mls_pt@pt-eval-v1-20261117`：MLS 葡语官方 dev / test 划分的 Lhotse 清单（与 mls_pt@pt-train-v1-20261117 一同从 openslr-94 解包建立，原标注全小写无标点，未清洗）。dev / test 各 10 人，与训练 42 人不重叠，句子与训练零重叠；核验见版本目录 overlap.json。只用于评测，不进训练
- `mls_pt@pt-train-v1-20261117`：MLS 葡语 train（LibriVox 有声书，42 人）的训练版本，同 mls_es@es-train-v1-20261108：解包 openslr-94 建 Lhotse 清单（dev/test 20 人与 train 无重合），双引擎清洗（consensus-v7），另丢弃两个引擎彼此一致却都与原标注不符的行（label_mismatch_consensus）和含 Google Books 页脚的行（label_footer），保留 36,140 句 / 154.86 h（源 37,533 句 / 160.96 h）。原标注全小写无标点（旧正字法），文本换成 Qwen3.8-27B 按 pt-v1 规范加的书面化标点和大小写（只插标点、改大小写、补重音；改了词的退回原标注加句号，约 5.9%）；custom.hotwords 是热词（17,485 句有）。只含清洗通过的行。规则、抽样核对和误杀率见 run_dir README
- `mls_pt@pt-train-v1-20261117-hwconf-v1-20261207`：mls_pt@pt-train-v1-20261117 里有热词的行（17,485 条）的热词训练版本，做法同 es-train-hwconf-v1：每行一条 asr_hotwords 记录，记录 ID、文本、热词与父版本相同，metadata.confusable_hotwords 为干扰词（训练时按 hotword_confusable_prob 放进列表），metadata.confusable_kinds 标明来源。每个热词最多 3 个，两种来源交替取： sound 为读音相近的真实葡语热词（hotword_bench 的葡语读音键与编辑距离，词库是各训练集的热词标注、至少出现两次，42,667 个）；neighbor 为检索器文本近邻表里的词，先删掉评测正确词 41,778 个、其他文字乱码 633 个、只差标点空格大小写和重音（重音）的 4,778 个、互相包含的 246,732 个、简单词形变化（复数词尾）的 1,194 个、读音键相同的拼写变体 11,692 个、缩写 505 个；再由 LLM 判断（judge_confusables.py：qwen-plus 判每个词的前 8 个候选，可用的不足 3 个时补判下一批 8 个，qwen3.7-plus 复核 qwen-plus 留下的），任一轮判为同指、同义或译名的 61,543 个、同一个词换形式的 77,696 个、不是真实词的 268,066 个删掉，没送 LLM 判过的 787,318 个不用，留下 386,924 个（各数字是全部来源合计的候选次数）；sound 候选做同样的检查。逐行再删与本行热词只是写法不同的、出现在本行文本里的。评测正确词（hotword_bench@pt-v1-20261117）不进候选，重叠 0。13,494 条（77.2%）有干扰词，平均每条 3.396 个。录音不复制，audio_index 指向父版本的源文件。open-audio-llm-b2 第十轮热词抗干扰实验（Flow AF-474）要求。质检与 20 条样例见 qc.yaml
- 含派生版本（与源数据可能重叠）

### musan

噪声与音乐素材（MUSAN）

语言：und · 任务：noise

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [musan@legacy-20260804](../../catalog/musan.yaml#L1) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/musan/` |

### nurc_sp

圣保罗葡语访谈精选（NURC-SP 最小集）

语言：pt · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [nurc_sp_corpus_minimo@hf-551dea2d5a42](../../catalog/nurc_sp_corpus_minimo.yaml#L1) | 13.0 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/nurc_sp_corpus_minimo/` |

- `nurc_sp_corpus_minimo@hf-551dea2d5a42`：NURC-SP 1970–90 年代圣保罗口语录音中精选的 21 段，人工转写切段。train 与 validation 来自同一批录音和说话人，不是独立测试集；与 coraa_nurc_sp 同出 NURC-SP，但按录音编号核对没有共同录音

### open_large_bn

孟加拉语大规模语音识别数据

语言：bn · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [open_large_bn@legacy](../../catalog/legacy_multilingual.yaml#L490) | 5,045.8 | 已登记 | 快照 20260914 |

- 有含标点版本

### quran_audio_ayah

阿语逐节朗读，51 个朗读者标签，含两个文本字段

语言：ar · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [quran_audio_ayah@ar-train-v1-20261217](../../catalog/af433_r10_relabel.yaml#L2) | 897.4 | 已登记 | 没有 |
| [quran_audio_ayah@hf-cddeaecdcb9a](../../catalog/quran_audio_ayah.yaml#L1) | 1,570.3 | 已登记 | 没有 |

- `quran_audio_ayah@ar-train-v1-20261217`：Quran Audio 逐节朗读补标：自带的 text 是旧写法（无 hamza 等），换成 Hafs 标准经文并逐条核对音频。Hafs 标准经文（Tanzil 1.1 simple，去章首 basmala，ar-v1 规整）作文字，不用 ASR 的字；whisper-large-v3 先转写，不过的再用 Qwen3-ASR-1.7B，取两个引擎里较好的一个和预期经文比（含开头 isti'adha / basmala 四种前缀变体），去空格字错率 ≤0.15、两端各缺字 ≤10% 才收，对不上的丢掉、不改写。断字母开头的经文（如 الم）ASR 判不了，整节丢掉。门槛在 961 条样本上校准过（run_dir README「校准」一节）。 去掉的朗读者：两位 Warsh（warsh_ibrahim_aldosary、warsh_yassin_al_jazaery），12.8% 的经文里两人一致读出 Hafs 文字没有的词形（Warsh 读法，run_dir scripts/qiraat_diff.py）；Shu'ba 读法的 الحذيفي-شعبة-آيات，5,228 节里 569 节就是他 Hafs 目录的录音，其余与之相关 0.2–0.5（像改剪过），读法又有 5.1% 的节与 Hafs 文字不同；Abdullaah 不是阿语朗读（校准时查出）。同一录音挂在两个名字下的去掉一份：Abdul_Basit_Mujawwad 3,372 节里 1,102 节就是 AbdulSamad 的录音（逐节波形互相关 ≥0.5，两峰之间空着；run_dir scripts/dedup_extra.py）；字节完全相同的文件（18 组，多是同一录音复用在文字相同的经节上，2 组跨朗读者名字、2 组经文不同）每组只留第一条通过核对的，去掉 61 条。其余朗读者目录两两抽 8 节比过，没有别的同录音。被拒样本按原因各抽 20 条看文字：字错率不过的里约 4 条是录音多读或重复，约 14 条是 ASR 在慢速吟诵（mujawwad）或短节上认不出的误杀，两端缺字的多是 ASR 漏掉开头的 ف/و 等连写字母或句尾停顿读法；这些听不了对错，不收。1–3 词的短节丢 5.6%，更长的丢 0.6–1.7%，合计不过的只占 1.0% 时长。超过 30 秒的整节不收：源版本里约 44,790 条 / 574 h（PyAV 审计时长估算，不含 Abdullaah），长节和慢速吟诵的覆盖因此少得多。保留 245,133 条 / 897.39 h，去掉评测重合记录后 217,494 条 / 796.47 h
- `quran_audio_ayah@hf-cddeaecdcb9a`：读取 data/train-*.parquet。将原样 reciter 和无前导零的十进制 chapter、verse 用冒号连接为 id，应用 exclude_records。 两份名单合并排除 32,065 条，余 285,971 条，约 1,447.0057 小时。建议用 PyAV 解码内嵌 MP3。自带文本是原写法， 训练文字和同源核对以 AF-151 补标版本为准
- 含派生版本（与源数据可能重叠）

### quran_muaalem_duration

阿语朗读长音片段（仅 Madd 训练分片）

语言：ar · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [quran_muaalem_duration@ar-train-v1-20261217](../../catalog/af433_r10_relabel.yaml#L316) | 3.8 | 已登记 | 没有 |
| [quran_muaalem_duration@hf-1b8718ea7469](../../catalog/quran_muaalem_duration.yaml#L1) | 15.9 | 已登记 | 没有 |

- `quran_muaalem_duration@ar-train-v1-20261217`：Madd 长音片段补标：只留整节片段（full_ayah、multi_ayah_original），去掉源版本排除名单里的条目；单词级和两词窗口的小切片不单独补标。Hafs 标准经文（Tanzil 1.1 simple，去章首 basmala，ar-v1 规整）作文字，不用 ASR 的字；whisper-large-v3 先转写，不过的再用 Qwen3-ASR-1.7B，取两个引擎里较好的一个和预期经文比（含开头 isti'adha / basmala 四种前缀变体），去空格字错率 ≤0.15、两端各缺字 ≤10% 才收，对不上的丢掉、不改写。断字母开头的经文（如 الم）ASR 判不了，整节丢掉。门槛在 961 条样本上校准过（run_dir README「校准」一节）。 朗读者 3 就是 Quran Audio 的 mahmoud_ali_al_banna（同节 8 节里 6 节波形互相关 0.94–0.995），整人去掉；其余 5 位对 48 位 Quran Audio 朗读者各比 8 节，最高 0.16，不重复（run_dir full/quran_muaalem_duration/vs_qa.json）。保留 1,882 条 / 3.79 h，去掉评测重合记录后 1,753 条 / 3.44 h
- `quran_muaalem_duration@hf-1b8718ea7469`：只读 madd/train-*.parquet。按 clip_id 应用两份 exclude_records 后余 9,794 条约 7.5529 小时，仍有交叠。uthmani_text 对应原段，短片须重新打标。 ghunnah 全部为跨片段拼接，且含发布方标作测试用途的朗读者 29。该目录完全排除，禁止递归加载父目录
- 含派生版本（与源数据可能重叠）

### quranic_surah_exp

阿拉伯语整章朗读样本

语言：ar · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [quranic_surah_exp@ar-train-v1-20261217](../../catalog/af433_r10_relabel.yaml#L273) | — | 未登记 | 没有 |
| [quranic_surah_exp@hf-9600c334c984](../../catalog/quranic_surah_exp.yaml#L1) | 3.6 | 已登记 | 没有 |

- `quranic_surah_exp@ar-train-v1-20261217`：Saad Al-Ghamdi 第 50–114 章整章朗读，按发布方逐节时间轴切成逐节记录，配 Hafs 标准经文并核对；与 Quran Audio 的 Ghamadi 查重。Hafs 标准经文（Tanzil 1.1 simple，去章首 basmala，ar-v1 规整）作文字；ASR 转写后在预期经文附近找最匹配的一段，对不上的丢掉、不改写；按章:节做评测同句隔离（619 节，全部朗读者）；按朗读者、章、节和波形查跨库同源
- `quranic_surah_exp@hf-9600c334c984`：Saad Al-Ghamdi 单人朗读。原仓库两个 Parquet 分片覆盖第 50 至 114 章，正节号共 1,606 节，另有 65 条编号 0 和 3 条 istiadha 时间记录。带音素和章节、词级时间信息，未提供人工逐字转写。全量解码时长与音频头一致。训练派生前须补标并按章、节核对同源。发布方未写明许可

### real_rir_slr28

真实房间冲激响应（OpenSLR 28）

语言：und · 任务：音频增强、rir

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [real_rir_slr28@legacy-20260804](../../catalog/real_rir_slr28.yaml#L1) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/real_rir_slr28/` |
| [real_rir_slr28@prepared-20260908](../../catalog/icefall_runtime.yaml#L4492) | 0.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/real_rir_slr28/` |

- `real_rir_slr28@prepared-20260908`：Real room impulse responses only; not speech/transcription training examples

### rulibrispeech_ru

俄语有声书朗读（Russian LibriSpeech）

语言：ru · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [rulibrispeech_ru@legacy](../../catalog/legacy_multilingual.yaml#L2353) | 98.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/rulibrispeech_ru/` |
| [rulibrispeech_ru@ru-train-v1-20261203](../../catalog/ru_train_v1.yaml#L325) | 39.4 | 已登记 | 没有 |

- `rulibrispeech_ru@ru-train-v1-20261203`：RuLibriSpeech train 训练版本（俄语有声书朗读，rulibrispeech_ru@legacy，音频不复制；scripts/build_manifests_ml.py）。原标注小写、没有标点，不是书面文本：只留 Qwen3-ASR-1.7B 输出与标注按清洗规整后完全一致的行（per_engine_cer 0），文本用 Qwen 的书面输出（有标点和大小写），原标注存 custom.label_text（未保留 27,522 行，以后需要时可按 Qwen CER 放宽补回）。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点、大小写照原样），整理成书面形式但不改词：去掉零宽字符，标点前不留空格，首字母大写，句末没有 . ? ! … 时补句号（finalize_ml.written）。去掉与俄语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 3 个词，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的（去掉 0 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉。保留 26,918 句 / 39.44 h（源 54,470 句 / 92.78 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按整词在文本里出现才保留（4,294 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/ru/rulibrispeech_ru.json
- 有含标点版本
- 含派生版本（与源数据可能重叠）

### seoul_corpus

首尔方言韩语自发口语访谈（Seoul Corpus）

语言：ko · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [seoul_corpus@openslr-113](../../catalog/seoul_corpus.yaml#L1) | 42.8 | 已登记 | 没有 |

- `seoul_corpus@openslr-113`：韩国国家研究基金资助的韩语自发口语语料（Korean Corpus of Spontaneous Speech，俗称 Seoul Corpus，Yun 等 2015）：40 位首尔本地人 各接受约 1 小时的访谈式自由谈话，按 10 多岁、20 多岁、30 多岁、40 多岁分四组，每组男女各 5 人；文件名记录说话人编号、性别、年龄和访谈者性别。 每人切成 6 个约 10 分钟的文件，共 240 个、42.75 小时（22.05 kHz 单声道 FLAC），每个文件配一个人工标注的 Praat TextGrid，有音素、词（读音和正字法两套）和整句（读音和正字法）几层。 三个 tgz 里各套一个 zip（sound-flac.zip、label-TextGrid.zip、readme.zip），readme 里有语料手册 PDF 和 Praat 检索脚本。 录音是一对一访谈形式。OpenSLR 未公布哈希，sha256 为本地计算。CC BY-NC 2.0

### sim_rir_slr26

模拟房间冲激响应（OpenSLR 26）

语言：und · 任务：rir

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [sim_rir_slr26@legacy-20260804](../../catalog/sim_rir_slr26.yaml#L1) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/sim_rir_slr26/` |

### sim_rir_slr28

模拟房间冲激响应（OpenSLR 28）

语言：und · 任务：rir

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [sim_rir_slr28@legacy-20260804](../../catalog/sim_rir_slr28.yaml#L1) | — | 未登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/sim_rir_slr28/` |

### slr37_bn

孟加拉语高质量 TTS 朗读（OpenSLR 37）

语言：bn · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [slr37_bn@legacy](../../catalog/legacy_multilingual.yaml#L527) | 5.0 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/slr37_bn/` |

- 有无标点版本

### tadabur_ar

阿拉伯语古兰经逐节朗读，含词级自动对齐和 671 个朗读者

语言：ar · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [tadabur_ar@asr-calibration-v1-20261221](../../catalog/af151_r10_calibration.yaml#L1) | — | 未登记 | 没有 |
| [tadabur_ar@hf-3beb78d1a5d3](../../catalog/tadabur_ar.yaml#L1) | 1,445.9 | 已登记 | 没有 |

- `tadabur_ar@asr-calibration-v1-20261221`：仅登记校准进度，运行目录以 state.json 的 metadata.run_dir 为准。暂无可交训材料
- `tadabur_ar@hf-3beb78d1a5d3`：只读取 data/train-*.parquet，排除 preview.parquet。原样取 audio.path 为 id，按 id 应用排除名单。同一朗读者同一节可有多条录音。 共 384,450 条、1,445.8637 小时、671 个朗读者编号。含 text_ar_simple、text_ar_uthmani、ayah_duration_s 和词级时间对齐。 文本是发布方提供的古兰经参考文字和自动对齐结果，不是人工逐条听写。surah_dict.json 的章号从 0 起（الفاتحة 为 0），标准章号为 surah_id+1， 文件名中的 S 号同样从 0 起；数据中没有第 1 章。排除 40,801 条、132.3131 小时，余 343,649 条、1,313.5506 小时
- 含派生版本（与源数据可能重叠）

### tarsila_asr

巴西葡语 ASR 合并测试集（TARSILA）

语言：pt · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [tarsila_asr@hf-2785788cf674](../../catalog/tarsila_asr.yaml#L1) | 72.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tarsila_asr/` |

- `tarsila_asr@hf-2785788cf674`：把多个巴西葡语语料的测试集合在一起的评测集，只用于评测。各来源（MUPE、CV17、MLS、CORAA v1.1、mTEDx、NURC-SP）的测试集与本次登记的 coraa_mupe、common_voice_pt、mls_pt、coraa、mtedx 等的 test 重复，不要和它们一起累计。上游未声明许可

### tedx_spanish

TEDx 西语演讲（仅限非商用）

语言：es · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [tedx_spanish@clean-v1-20261114](../../catalog/es_pt_spont_clean.yaml#L133) | 24.4 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tedx_spanish/` |
| [tedx_spanish@hf-469308f10c91](../../catalog/tedx_spanish.yaml#L1) | 24.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tedx_spanish/` |

- `tedx_spanish@clean-v1-20261114`：TEDx Spanish 演讲。11,243 句 / 24.50 h 经 Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v8：西/葡数字拼写、por que/porque 统一后比较）保留 11,212 句 / 24.43 h，丢弃 31 句 / 0.06 h（0.2% 时长）。首轮 Qwen 未固定语言，被拒句子用固定语言的 Qwen 复核后按同一规则重判。试跑、抽检和误杀估计见 run_dir README
- `tedx_spanish@hf-469308f10c91`：TEDx 西语演讲（OpenSLR 67 的 HF 版本），讲者口音未标注。许可为 CC BY-NC-ND，仅限非商用
- 含派生版本（与源数据可能重叠）

### tele_con_ciencia

墨西哥西语科普电视节目

语言：es · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [tele_con_ciencia@clean-v1-20261114](../../catalog/es_pt_spont_clean.yaml#L197) | 27.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tele_con_ciencia/` |
| [tele_con_ciencia@hf-d870d927f530](../../catalog/tele_con_ciencia.yaml#L1) | 28.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/tele_con_ciencia/` |

- `tele_con_ciencia@clean-v1-20261114`：墨西哥科普电视 Tele con Ciencia（源里 1 句空音频剔除）。丢弃以标注截断、与音频错位和错别字为主。12,072 句 / 28.28 h 经 Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v8：西/葡数字拼写、por que/porque 统一后比较）保留 11,845 句 / 27.74 h，丢弃 227 句 / 0.54 h（1.9% 时长）。首轮 Qwen 未固定语言，被拒句子用固定语言的 Qwen 复核后按同一规则重判。试跑、抽检和误杀估计见 run_dir README
- `tele_con_ciencia@hf-d870d927f530`：墨西哥科普电视节目 TELEconCIENCIA 的语音，墨西哥口音
- 含派生版本（与源数据可能重叠）

### thai_isan_dialect

泰国东北伊桑方言问答式自发语音

语言：th · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [thai_isan_dialect@hf-dfc7e495b306](../../catalog/thai_isan_dialect.yaml#L1) | 29.1 | 已登记 | 没有 |

- `thai_isan_dialect@hf-dfc7e495b306`：SCB 10X（Typhoon 团队）发布的泰国东北部伊桑方言语音：说话人听到一个问题后用伊桑话自由作答，不是照稿朗读，共 10,487 段、29.09 小时， train 9,987 段、test 500 段，48 kHz 单声道。问题分通用（3,295 段）和金融（7,192 段）两类，共 968 个问题。按文件名里的说话人编号约 149 人， 16–63 岁，来自孔敬（约一半）、黎逸、乌汶、乌隆、猜也蓬、玛哈沙拉堪等府，性别标注女多男少、约四分之一未标。 每段有三种转写：伊桑拼写、标准泰语拼写，以及标出方言词和对应标准泰语的原始格式（如 [เฮา]<เรา>），可用于方言识别和方言转标准泰语。 parquet 里的音频列存的是解码后的浮点数组而不是 WAV 字节，读取时要按数组处理

### treble10_rir

10 个带家具房间的模拟房间冲激响应（Treble10）

语言：und · 任务：rir

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [treble10_rir@hf-5755ba8b59f6](../../catalog/treble10_rir.yaml#L1) | 1.5 | 已登记 | 没有 |

- `treble10_rir@hf-5755ba8b59f6`：Treble Technologies 2025-10 发布，用 Treble SDK 对 10 个带家具的真实户型房间（浴室、卧室、带/不带走廊的客厅、会议室各 2 个， 14–46 m³）做混合仿真：5 kHz 以下用波动方程数值解（DG-FEM），以上用几何声学，覆盖 32 kHz 采样的全频带。每个房间 5 个声源、 共 137 个接收点，rir_mono 和 rir_6ch（6 麦圆柱形设备）各 3,085 条，每条带房间、声源/接收点坐标、直达距离、分频带 EDT/T30/C50 和吸声系数，平均 T30 0.17–0.94 秒。Parquet 内嵌 32 kHz 浮点 WAV，用于远场模拟前要重采样到 16 kHz。只下载了单声道和 6 声道部分， 没有下载 8 阶 Ambisonics 子集（rir_hoa8，56 GB）。另有 geometry/ 下的房间和设备示意图。CC BY-NC-SA 4.0，仅限非商用

### voices_noise

VOiCES 真实房间噪声与背景人声

语言：und · 任务：noise

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [voices_noise@hf-prummn-20261023](../../catalog/voices.yaml#L69) | 128.3 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/voices/` |

- `voices_noise@hf-prummn-20261023`：VOiCES 真实房间噪声：4 个房间里只放干扰声、没有目标说话人时的录音，切成 15 秒一段，16 kHz 单声道。分四组：babble（多人说话背景，全部麦克风，58.7 小时）、none（不放干扰的房间底噪，远处麦克风，3.7 小时）、distractors_close（babble、音乐、电视、无干扰四种，近处麦克风，36.7 小时）、distractors_far（同四种，远处麦克风，29.3 小时）。都带真实房间混响，加噪时不要再叠混响。babble 和电视片段里含人声，做“无人说话”负样本前要先筛

### voxconverse

YouTube 视频说话人日志评测（VoxConverse）

语言：und · 任务：说话人分段与归属

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [voxconverse@diarization-benchmark-v1-20261021](../../catalog/diarization_benchmark.yaml#L343) | 43.5 | 已登记 | 没有 |

- `voxconverse@diarization-benchmark-v1-20261021`：Frozen local evaluation slice; audio and RTTM bytes copied unchanged. Not a claim of official release equivalence or training disjointness.

### voxforge_spanish

VoxForge 西语朗读（多为西班牙）

语言：es · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [voxforge_spanish@clean-v1-20261114](../../catalog/es_read_clean.yaml#L131) | 49.5 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/voxforge_spanish/` |
| [voxforge_spanish@hf-1ce6b6f9701d](../../catalog/voxforge_spanish.yaml#L1) | 49.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/voxforge_spanish/` |

- `voxforge_spanish@clean-v1-20261114`：VoxForge 朗读的清洗版本：21,692 句 / 49.71 h 经 Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v7）保留 21,603 句 / 49.52 h，丢弃 89 句 / 0.19 h（0.4% 时长）。insufficient_engines 73 句多为整段满幅失真的录音（RMS 1.0），Qwen3-ASR 输出为空、whisper 输出 "Gracias por ver el video."，集中在少数说话人
- `voxforge_spanish@hf-1ce6b6f9701d`：VoxForge 西语朗读。约 37.0 h 为西班牙口音，阿根廷、拉美、墨西哥、智利共约 11.6 h；可按 country 字段筛选美洲部分。许可为 GPL-3.0
- 含派生版本（与源数据可能重叠）

### voxpopuli_de

VoxPopuli 德语欧洲议会发言

语言：de · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [voxpopuli_de@hf-42f01879c780](../../catalog/multilingual_asr_sources.yaml#L1987) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/voxpopuli_de/` |

- `voxpopuli_de@hf-42f01879c780`：VoxPopuli 人工转写 ASR 数据的 de test（HF parquet 转换版，音频以 wav 字节存在 parquet 内）；train/validation 未下载

### voxpopuli_fr

VoxPopuli 法语欧洲议会发言

语言：fr · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [voxpopuli_fr@hf-42f01879c780](../../catalog/multilingual_asr_sources.yaml#L1932) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/voxpopuli_fr/` |

- `voxpopuli_fr@hf-42f01879c780`：VoxPopuli 人工转写 ASR 数据的 fr test（HF parquet 转换版，音频以 wav 字节存在 parquet 内）；train/validation 未下载

### warsh_recitations

阿语 Warsh 读法朗读片段，59 位朗读者

语言：ar · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [warsh_recitations@hf-6b71aedbad1e](../../catalog/warsh_recitations.yaml#L1) | 1,511.0 | 已登记 | 没有 |

- `warsh_recitations@hf-6b71aedbad1e`：读取 clips/train.jsonl.gz，每行一个片段，id 形如 `abdallah_alobaid/001/3930`；按 file 打开 audio/ 下的整章 FLAC（16 kHz 单声道）， 取 start 至 end 秒，不另切文件。应用 exclude_records 后余 532,763 条、1,375.1444 小时。片段的词位置是语音模型对 Warsh 标准文本的匹配结果， phonemes 由文本生成，不是听写；训练文字须交 AF-151 补标。节号按 Warsh 本的 Madani 计数（共 6,214 节），和 Hafs 的 Kufan 计数（6,236 节）不同， 和其他古兰经来源按章节对照时要先换算。只下了 train 划分的 59 位朗读者，test、held_out 的朗读者和 validation 片段都没下。 发布方自己不给音频许可，LICENSE.md 引两个来源站的条款：midad.com 限个人非商用并注明来源（37 位朗读者只来自它），mp3quran.net 允许任何人使用（另 22 位来自其一或两者）

### wham

WHAM! 噪声训练划分

语言：und · 任务：noise

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [wham@tr-20261014](../../catalog/amphionasr_v4.yaml#L3693) | — | 未登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wham/` |

- `wham@tr-20261014`：WHAM training noise. Paths point at noise_open/wham_noise/extracted/wham_noise/tr.

### wham_noise

湾区餐厅、咖啡馆等真实环境噪声（WHAM!）

语言：und · 任务：noise

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [wham_noise@official-20261013](../../catalog/open_noise.yaml#L293) | 81.7 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/noise_open/`、`amphion-audio-backup-1373259071:audio-data-contract/datasets/noise_open/wham_noise/` |

- `wham_noise@official-20261013`：WHAM! 噪声：旧金山湾区餐厅、咖啡馆、酒吧和公园的真实环境噪声，双声道 16 kHz float32，共 28000 条（tr 20000、cv 5000、tt 3000）；已切掉听得清的人声，保留含糊的背景人声

### wikipedia_spanish

西语维基百科条目朗读

语言：es · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [wikipedia_spanish@clean-v1-20261114](../../catalog/es_read_clean.yaml#L2) | 24.2 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wikipedia_spanish/` |
| [wikipedia_spanish@hf-0afbf012ed67](../../catalog/wikipedia_spanish.yaml#L1) | 25.6 | 已登记 | `amphion-audio-backup-1373259071:audio-data-contract/datasets/wikipedia_spanish/` |

- `wikipedia_spanish@clean-v1-20261114`：维基百科条目朗读的清洗版本：11,569 句 / 25.63 h 经 Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v7）保留 10,936 句 / 24.23 h，丢弃 633 句 / 1.40 h（5.5% 时长）。丢弃集中在把网址、数字、字母读法逐字写出的句子（"hache te te pe dos puntos…"，引擎写成 http://、7,08%）和参考文本拼错的句子；前者作为训练文本会教模型输出读法，丢掉不吃亏
- `wikipedia_spanish@hf-0afbf012ed67`：西语维基百科有声条目（Wikipedia Grabada）朗读，LDC2021S07 的 HF 版本，讲者口音未标注
- 含派生版本（与源数据可能重叠）

### yodas_ar

YouTube 多语语音阿拉伯语部分（YODAS）

语言：ar · 任务：语音识别、热词增强语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [yodas_ar@ar-asr-agreement-v1-20261228](../../catalog/af151_ar_agreement.yaml#L113) | 0.7 | 已登记 | 没有 |
| [yodas_ar@ar-asr-clean-v1-20261227](../../catalog/af151_ar_captions.yaml#L93) | 1.3 | 已登记 | 没有 |
| [yodas_ar@ar-asr-linked-caption-v1-20261228](../../catalog/af151_ar_linked_caption.yaml#L113) | 0.3 | 已登记 | 没有 |
| [yodas_ar@ar-teacher-cohere-20261230v2](../../catalog/af941_ar_cohere_v2_20261230.yaml#L304) | 27.0 | 已登记 | 没有 |
| [yodas_ar@ar-train-lid-20261130](../../catalog/ar_train_v1.yaml#L1201) | 91.6 | 已登记 | 没有 |
| [yodas_ar@ar-train-lid-20261130-hwconf-v1-20261207](../../catalog/ar_train_v1.yaml#L2109) | 20.6 | 已登记 | 没有 |
| [yodas_ar@ar-train-v1-20261128](../../catalog/ar_train_v1.yaml#L331) | 203.4 | 已登记 | 没有 |
| [yodas_ar@ar-train-v1.1-20261128](../../catalog/ar_train_v1.yaml#L444) | 203.0 | 已登记 | 没有 |
| [yodas_ar@ar-train-verbatim-20261214](../../catalog/ar_train_v1.yaml#L2231) | 34.6 | 已登记 | 没有 |
| [yodas_ar@legacy](../../catalog/legacy_multilingual.yaml#L242) | 289.7 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/yodas_ar/` |

- `yodas_ar@ar-asr-agreement-v1-20261228`、`yodas_ar@ar-asr-clean-v1-20261227`、`yodas_ar@ar-asr-linked-caption-v1-20261228`：普通阿语转写。沿用父版原文、原音和切点，去掉人号与热词。按相同切片替代父版，避免重复采样
- `yodas_ar@ar-teacher-cohere-20261230v2`：AF-941 V2 阿语 Cohere Transcribe 2.0 全量清洗版（yodas_ar@ar-train-verbatim-20261214 派生）：保留 21,646 条 / 26.995 h（含热词行 3,511 条），规则为非空、hit_eos、lp_p10 >= -0.3（较 V1 -0.1 放宽以保留方言与带噪语料）、ctc_cover <= 4.0、ar-v1 规整、剔除 ar-4/ar-5 及双评测集同句隔离。配套热词白名单 train_hotwords_include_records 已随版本登记
- `yodas_ar@ar-train-lid-20261130`：yodas_ar@ar-train-v1.1-20261128 只留阿拉伯语语音的版本（2026-11-30）。ar-train-v1 的清洗让 Qwen3-ASR 与 whisper 都按 language=ar 强制解码，英文等外语语音被直接“翻”成阿语，与翻译字幕对得上而通过；open-audio-llm-71 在阶段 2 定位（英文普通识别 8.07→28.15，英文口语三分之一被判成阿语并整句翻译）时发现。这里用不强制语种的两个判据重判全部 195,696 条：原版 Qwen3-ASR-1.7B 自动语种（与 71 的探针同一请求）和 whisper-large-v3 的语种概率；规则先在 71 的 300 条抽样上校准，每种拒绝原因抽样看过（run_dir README.md）。YODAS 的字幕常是翻译，所以 Qwen3 判为阿语才保留（输出是阿拉伯文、标签不是 Persian/Urdu、whisper 也判阿语 ≥0.5 的也保留，只是标签打错）；whisper 单独否决会误杀阿语短句，没有用。去掉 122,418 条 / 111.42 h：foreign speech (Qwen3 not Arabic) 116,984 条 / 107.51 h、no speech (Qwen3 empty) 5,434 条 / 3.90 h；保留 73,278 句 / 91.57 h。复查：按 71 的探针（同模型、同请求、种子 20261130）在新版本抽 300 条，297 条 Qwen3 标签为 Arabic（99.0%），输出为阿语文本 300/300；其余 3 条标签为 English 但输出是阿拉伯文（如 وعليكم السلام ورحمة الله وبركاته）。其余行与原版本逐字相同（文本、热词、custom 字段不变）；评测隔离 exclude 名单只保留仍在的行。 原版本说明：yodas_ar@ar-train-v1-20261128 的修正版：去掉 wav 文件被截短的 377 条（0.467 h），其余行与 ar-train-v1-20261128 逐字相同。ar-train-v1-20261128 有 377 条（共 196,073 条）的 wav 文件比录音清单声明的短（中位数短 1.014 秒，最多 9.759 秒），转写却是整句：Lhotse 读取时报 AudioLoadingError，标注也不对。2026-11-28 构建阿拉伯语 TS 干扰人池时发现；其余 v1 版本逐条核对，文件长度与清单一致。 原版本说明：YODAS 阿拉伯语（YouTube 字幕）训练版本。去掉阿拉伯语评测集（ar-eval-v1-20261127）的 Common Voice 24.0 / 17.0 dev+test 说话人（1,081 人），以及去元音符号、统一 alef / ya / ta marbuta、去标点后与评测句相同的句子（37,204 句：CV 24.0 dev/test、MGB-2 dev/test、FLEURS test、Casablanca、CV 17.0 test）；时长 0.3–30 秒。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9：阿拉伯语按 AmphionEval 原生打分口径统一写法后再比较），先抽样试跑、看过被拒样本；约四分之一被拒，主要是翻译字幕、音乐和片头。训练文本 ar-v1：去元音符号与延长符、东阿拉伯数字改西式、阿拉伯标点（، ؛ ؟）且句末有标点，与 AmphionEval 原生打分口径一致；含波斯 / 乌尔都字母的行（ar-4）和含阿拉伯、拉丁以外文字的行（ar-5）去掉。保留 196,073 句 / 203.45 h（源 269,419 句 / 284.07 h）。只含清洗通过的行；custom.hotwords 是 Qwen3.8-27B 标的热词（36,612 句有），custom.source_text 是规整前的原文。规则、试跑与质检见 run_dir README 和 finalize.json
- `yodas_ar@ar-train-lid-20261130-hwconf-v1-20261207`：yodas_ar@ar-train-lid-20261130 里有热词的行（14,421 条）的热词训练版本，做法同 es-train-hwconf-v1：每行一条 asr_hotwords 记录，记录 ID、文本、热词与父版本相同，metadata.confusable_hotwords 为干扰词（训练时按 hotword_confusable_prob 放进列表），metadata.confusable_kinds 标明来源。每个热词最多 3 个，两种来源交替取： sound 为读音相近的真实阿语热词（hotword_bench 的阿语读音键与编辑距离，词库是各训练集的热词标注、至少出现两次，35,979 个）；neighbor 为检索器文本近邻表里的词，先删掉评测正确词 16,502 个、其他文字乱码 56,192 个、只差标点空格大小写和重音（元音符号、hamza 写法）的 10,591 个、互相包含的 264,777 个、简单词形变化（冠词与前缀、复数与阴性词尾）的 14,262 个、读音键相同的拼写变体 10,161 个、缩写 31 个；再由 LLM 判断（judge_confusables.py：qwen-plus 判每个词的前 8 个候选，可用的不足 3 个时补判下一批 8 个，qwen3.7-plus 复核 qwen-plus 留下的），任一轮判为同指、同义或译名的 82,841 个、同一个词换形式的 165,614 个、不是真实词的 285,623 个删掉，没送 LLM 判过的 532,469 个不用，留下 198,953 个（各数字是全部来源合计的候选次数）；sound 候选做同样的检查。逐行再删与本行热词只是写法不同的、出现在本行文本里的。评测正确词（hotword_bench@ar-v1-20261127、ts_asr_hotwords@ar-v1-20261127）不进候选，重叠 0。11,243 条（78.0%）有干扰词，平均每条 2.79 个。录音不复制，audio_index 指向父版本的源文件。open-audio-llm-b2 第十轮热词抗干扰实验（Flow AF-474）要求。质检与 20 条样例见 qc.yaml
- `yodas_ar@ar-train-v1-20261128`：YODAS 阿拉伯语（YouTube 字幕）训练版本。去掉阿拉伯语评测集（ar-eval-v1-20261127）的 Common Voice 24.0 / 17.0 dev+test 说话人（1,081 人），以及去元音符号、统一 alef / ya / ta marbuta、去标点后与评测句相同的句子（37,204 句：CV 24.0 dev/test、MGB-2 dev/test、FLEURS test、Casablanca、CV 17.0 test）；时长 0.3–30 秒。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9：阿拉伯语按 AmphionEval 原生打分口径统一写法后再比较），先抽样试跑、看过被拒样本；约四分之一被拒，主要是翻译字幕、音乐和片头。训练文本 ar-v1：去元音符号与延长符、东阿拉伯数字改西式、阿拉伯标点（، ؛ ؟）且句末有标点，与 AmphionEval 原生打分口径一致；含波斯 / 乌尔都字母的行（ar-4）和含阿拉伯、拉丁以外文字的行（ar-5）去掉。保留 196,073 句 / 203.45 h（源 269,419 句 / 284.07 h）。只含清洗通过的行；custom.hotwords 是 Qwen3.8-27B 标的热词（36,612 句有），custom.source_text 是规整前的原文。规则、试跑与质检见 run_dir README 和 finalize.json
- `yodas_ar@ar-train-v1.1-20261128`：yodas_ar@ar-train-v1-20261128 的修正版：去掉 wav 文件被截短的 377 条（0.467 h），其余行与 ar-train-v1-20261128 逐字相同。ar-train-v1-20261128 有 377 条（共 196,073 条）的 wav 文件比录音清单声明的短（中位数短 1.014 秒，最多 9.759 秒），转写却是整句：Lhotse 读取时报 AudioLoadingError，标注也不对。2026-11-28 构建阿拉伯语 TS 干扰人池时发现；其余 v1 版本逐条核对，文件长度与清单一致。 原版本说明：YODAS 阿拉伯语（YouTube 字幕）训练版本。去掉阿拉伯语评测集（ar-eval-v1-20261127）的 Common Voice 24.0 / 17.0 dev+test 说话人（1,081 人），以及去元音符号、统一 alef / ya / ta marbuta、去标点后与评测句相同的句子（37,204 句：CV 24.0 dev/test、MGB-2 dev/test、FLEURS test、Casablanca、CV 17.0 test）；时长 0.3–30 秒。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9：阿拉伯语按 AmphionEval 原生打分口径统一写法后再比较），先抽样试跑、看过被拒样本；约四分之一被拒，主要是翻译字幕、音乐和片头。训练文本 ar-v1：去元音符号与延长符、东阿拉伯数字改西式、阿拉伯标点（، ؛ ؟）且句末有标点，与 AmphionEval 原生打分口径一致；含波斯 / 乌尔都字母的行（ar-4）和含阿拉伯、拉丁以外文字的行（ar-5）去掉。保留 196,073 句 / 203.45 h（源 269,419 句 / 284.07 h）。只含清洗通过的行；custom.hotwords 是 Qwen3.8-27B 标的热词（36,612 句有），custom.source_text 是规整前的原文。规则、试跑与质检见 run_dir README 和 finalize.json
- `yodas_ar@ar-train-verbatim-20261214`：yodas_ar@ar-train-lid-20261130 只留逐字转写标签的版本（2026-12-14，交付线任务 43）。训练流抽样听审发现旧版本的答案很多不是逐字转写：翻译字幕（阿语音频配土耳其语字幕）、方言口语被改写成标准语、音乐段配文字。原因在 consensus-v9 清洗：只要一个引擎与标签的错误率 ≤50% 就保留，方言改写常在 30–50%；两个引擎都 >50% 但彼此不一致、长度正常时按“替换”保留（占旧版本 27% 时长，土耳其语字幕、拉丁字母音译都由此通过）；不到 2 个词的不比较。11-30 的语种重滤只去掉了外语语音。这里用清洗时两个引擎按 language=ar 在原始音频上的输出重新比较，比法与交付线 two_engine_check.py 相同（去元音符号、统一 alef / ya / ta marbuta 后按词算错误率，不到 5 个词按字符）：标签与 Qwen3-ASR-1.7B、whisper-large-v3 都在 0.3 以内的保留（24,652 条 / 31.74 h）；否则与其中一个在 0.1 以内也保留（2,331 条 / 2.85 h，抽读的都是另一个引擎听错：数字写成词、whisper 把方言改写成标准语、短句），其余丢（46,170 条 / 56.77 h）；保留的行里带字幕标记（♪、*、方括号引注、花括号、=、列表符号、表情）的再丢 125 条。保留 26,983 条 / 34.58 h（旧版本 73,278 条 / 91.57 h 的 38%）。阈值 0.2–0.3 之间的样本读过，差别多是字幕切点多一个或少一个词、引擎听错，标签是逐字的。复查：用交付线的 two_engine_check.py 原样（whisper-large-v3 transformers + Qwen3-ASR-1.7B vLLM，重新转写原始音频）抽 300 条新版本：通过 270 条（90%）；其中两个引擎都接近的 282 条通过 268 条（95%，没通过的 14 条读过，都在 0.5 以内，标签逐字，个别句首多或少一个词），一个引擎几乎一致的 18 条按设计只过 2 条（另一个引擎听错，脚本记为无法核对）；同样抽 100 条被丢的只通过 2 条。按比例估算旧版本约 34% 能通过，与交付线听审 10 条确认 2 条相符。文本只去掉 111 行里的 HTML 转义残留（&rlm），其余与旧版本逐字相同（热词、custom 字段不变，custom.verbatim 记两个错误率）。已知局限：字幕切点不准，句首句尾多一个或少一个词的仍在 0.3 以内保留。 旧版本说明：yodas_ar@ar-train-v1.1-20261128 只留阿拉伯语语音的版本（2026-11-30）。ar-train-v1 的清洗让 Qwen3-ASR 与 whisper 都按 language=ar 强制解码，英文等外语语音被直接“翻”成阿语，与翻译字幕对得上而通过；open-audio-llm-71 在阶段 2 定位（英文普通识别 8.07→28.15，英文口语三分之一被判成阿语并整句翻译）时发现。这里用不强制语种的两个判据重判全部 195,696 条：原版 Qwen3-ASR-1.7B 自动语种（与 71 的探针同一请求）和 whisper-large-v3 的语种概率；规则先在 71 的 300 条抽样上校准，每种拒绝原因抽样看过（run_dir README.md）。YODAS 的字幕常是翻译，所以 Qwen3 判为阿语才保留（输出是阿拉伯文、标签不是 Persian/Urdu、whisper 也判阿语 ≥0.5 的也保留，只是标签打错）；whisper 单独否决会误杀阿语短句，没有用。去掉 122,418 条 / 111.42 h：foreign speech (Qwen3 not Arabic) 116,984 条 / 107.51 h、no speech (Qwen3 empty) 5,434 条 / 3.90 h；保留 73,278 句 / 91.57 h。复查：按 71 的探针（同模型、同请求、种子 20261130）在新版本抽 300 条，297 条 Qwen3 标签为 Arabic（99.0%），输出为阿语文本 300/300；其余 3 条标签为 English 但输出是阿拉伯文（如 وعليكم السلام ورحمة الله وبركاته）。其余行与原版本逐字相同（文本、热词、custom 字段不变）；评测隔离 exclude 名单只保留仍在的行。 原版本说明：yodas_ar@ar-train-v1-20261128 的修正版：去掉 wav 文件被截短的 377 条（0.467 h），其余行与 ar-train-v1-20261128 逐字相同。ar-train-v1-20261128 有 377 条（共 196,073 条）的 wav 文件比录音清单声明的短（中位数短 1.014 秒，最多 9.759 秒），转写却是整句：Lhotse 读取时报 AudioLoadingError，标注也不对。2026-11-28 构建阿拉伯语 TS 干扰人池时发现；其余 v1 版本逐条核对，文件长度与清单一致。 原版本说明：YODAS 阿拉伯语（YouTube 字幕）训练版本。去掉阿拉伯语评测集（ar-eval-v1-20261127）的 Common Voice 24.0 / 17.0 dev+test 说话人（1,081 人），以及去元音符号、统一 alef / ya / ta marbuta、去标点后与评测句相同的句子（37,204 句：CV 24.0 dev/test、MGB-2 dev/test、FLEURS test、Casablanca、CV 17.0 test）；时长 0.3–30 秒。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9：阿拉伯语按 AmphionEval 原生打分口径统一写法后再比较），先抽样试跑、看过被拒样本；约四分之一被拒，主要是翻译字幕、音乐和片头。训练文本 ar-v1：去元音符号与延长符、东阿拉伯数字改西式、阿拉伯标点（، ؛ ؟）且句末有标点，与 AmphionEval 原生打分口径一致；含波斯 / 乌尔都字母的行（ar-4）和含阿拉伯、拉丁以外文字的行（ar-5）去掉。保留 196,073 句 / 203.45 h（源 269,419 句 / 284.07 h）。只含清洗通过的行；custom.hotwords 是 Qwen3.8-27B 标的热词（36,612 句有），custom.source_text 是规整前的原文。规则、试跑与质检见 run_dir README 和 finalize.json
- 有含标点版本
- 含派生版本（与源数据可能重叠）

### yodas_bn

YouTube 多语语音孟加拉语部分（YODAS）

语言：bn · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [yodas_bn@legacy](../../catalog/legacy_multilingual.yaml#L561) | 27.1 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/yodas_bn/` |

- 有含标点版本

### yodas_de

YouTube 多语语音德语部分（YODAS）

语言：de · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [yodas_de@legacy](../../catalog/legacy_multilingual.yaml#L847) | 3,062.9 | 已登记 | 快照 20260914 |

- 有含标点版本

### yodas_es

YouTube 多语语音西班牙语部分（YODAS）

语言：es · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [yodas_es@legacy](../../catalog/legacy_multilingual.yaml#L1298) | 3,737.8 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/yodas_es/` |

- 有含标点版本

### yodas_fr

YouTube 多语语音法语部分（YODAS）

语言：fr · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [yodas_fr@legacy](../../catalog/legacy_multilingual.yaml#L1660) | 2,423.7 | 已登记 | 快照 20260914 |

- 有含标点版本

### yodas_ja

日语普通识别训练 v1（清洗 + 热词）

语言：ja · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [yodas_ja@ja-train-v1-20261203](../../catalog/ja_train_v1.yaml#L573) | 211.8 | 已登记 | 没有 |
| [yodas_ja@ja-train-v1.1-20261214](../../catalog/ja_train_v1.yaml#L713) | 211.6 | 已登记 | 没有 |
| [yodas_ja@legacy](../../catalog/legacy_multilingual.yaml#L1883) | 1,094.2 | 已登记 | 快照 20260914、`amphion-audio-backup-1373259071:audio-data-contract/datasets/yodas_ja/` |

- `yodas_ja@ja-train-v1-20261203`：YODAS 日语（YouTube 字幕）训练版本（yodas_ja@legacy，音频不复制），按视频以同一比例 0.2633 抽取（scripts/build_manifests_ml.py）；清洗拒掉 63,637 行，主要是字幕与语音对不上。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点照原样），整理成书面形式但不改词：去掉零宽字符，句末没有 。？！…（及半角 ? ! .）时补「。」（句末的逗号类先去掉）（finalize_ml.written）。去掉与日语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 6 个字，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的（去掉 1,340 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉；YouTube 字幕里带括号或 ♪ 的行（说话人名、[音楽]、（笑）等）整行去掉（3,423 句）。保留 179,098 句 / 211.82 h（源 247,632 句 / 287.33 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按 NFKC 后去空格的子串在文本里出现才保留（48,384 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/ja/yodas_ja.json
- `yodas_ja@ja-train-v1.1-20261214`：yodas_ja@ja-train-v1-20261203 的修正版：去掉 wav 文件被截短的 154 条（0.258 h），其余行与 ja-train-v1-20261203 逐字相同；保留 178,944 句 / 211.56 h。ja-train-v1-20261203 有 154 条（共 179,098 条）wav 文件比清单声明的短：这些片段都是 YouTube 视频的最后一段，字幕时间超过了音频结尾，wav 只有实际存在的部分，清单却按字幕区间声明时长，转写也是整句。Lhotse 读取时报 AudioLoadingError（声明的样本数与读到的不符），训练中途崩溃（S1 对齐短跑第 ~150 步），标注也不对。短的中位数 1.077 秒，最多 14.963 秒。阿语 yodas_ar 11-28 修过同一问题（ar-train-v1.1-20261128）。全部文件逐条核对见 /workspace/workspace/mingdong/data/amphiondata/short-audio-20261214/README.md。原版本说明：YODAS 日语（YouTube 字幕）训练版本（yodas_ja@legacy，音频不复制），按视频以同一比例 0.2633 抽取（scripts/build_manifests_ml.py）；清洗拒掉 63,637 行，主要是字幕与语音对不上。Qwen3-ASR-1.7B + whisper-large-v3 双引擎清洗（consensus-v9，2026-12-03 起），只用清洗通过的行。训练文本：清洗输入的原文（标点照原样），整理成书面形式但不改词：去掉零宽字符，句末没有 。？！…（及半角 ? ! .）时补「。」（句末的逗号类先去掉）（finalize_ml.written）。去掉与日语评测句相同的行（NFKC、小写、去掉标点符号和空格后整句相同；至少 6 个字，scripts/ml_eval_text.py）、评测说话人（CV dev/test）和含本语种文字、拉丁字母以外文字的行。清洗对超短句（reason too_short）不拿引擎核对，这里补一道：只留至少一个引擎与标注完全一致的（去掉 1,340 句）。去掉事件标注：括号里的笑声、掌声、音乐等词和 ♪ 从文本里删掉，只剩事件标注的行去掉；YouTube 字幕里带括号或 ♪ 的行（说话人名、[音楽]、（笑）等）整行去掉（3,423 句）。保留 179,098 句 / 211.82 h（源 247,632 句 / 287.33 h）。custom.hotwords 是 Qwen3.8-27B 标的热词（amphiondata extract_hotword 提示词，12 句一批，不复核），按 NFKC 后去空格的子串在文本里出现才保留（48,384 句有），custom.hotword_labeling 记标注时的文本与模型原始抽取。评测隔离检查（open-audio-llm PR #175 规则，scripts/ml_eval_isolation.py）没有命中。多语种第一版（AF-302；用户 2026-12-03 确认全部来源都用，许可按原样登记）；规则、核对与质检见 run_dir README“收尾”与 finalize/ja/yodas_ja.json
- 有含标点版本
- 含派生版本（与源数据可能重叠）

### yodas_ko

YouTube 多语语音韩语部分（YODAS）

语言：ko · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [yodas_ko@legacy](../../catalog/legacy_multilingual.yaml#L2164) | 2,774.3 | 已登记 | 快照 20260914 |

- 有含标点版本

### yodas_ru

YouTube 多语语音俄语部分（YODAS）

语言：ru · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [yodas_ru@legacy](../../catalog/legacy_multilingual.yaml#L2423) | 5,596.0 | 已登记 | 快照 20260914 |

- 有含标点版本

### zeroth_korean

Zeroth-Korean 韩语朗读（评测留出）

语言：ko · 任务：语音识别

| 版本 | 时长（小时） | 口径 | COS |
|---|---:|---|---|
| [zeroth_korean@hf-1fe937899f82](../../catalog/ml_eval_v1.yaml#L2) | 52.9 | 已登记 | 没有 |
| [zeroth_korean@ko-eval-v1-20261203](../../catalog/ml_eval_v1.yaml#L1371) | — | 未登记 | 没有 |

- `zeroth_korean@hf-1fe937899f82`：Zeroth-Korean（OpenSLR 40）的 HF parquet 版：train 105 人 22,263 句约 51.6 小时、test 10 人 457 句约 1.2 小时，16 kHz，安静环境朗读新闻句子（train 的 3,000 句由多人重复朗读），每行带 speaker_id。韩语 CV 够 TS 条件的只有 34 人，所以整份留作评测说话人（zeroth_korean@ko-eval-v1-20261203），韩语训练不得使用
- `zeroth_korean@ko-eval-v1-20261203`：Zeroth-Korean（kresnik/zeroth_korean，CC BY 4.0，OpenSLR 40 的 parquet 版）全部 115 个说话人的 Lhotse 清单：test 为官方 test（10 人 457 句），heldout 为官方 train 的 105 人（22,263 句，同一批 3,000 句文本由多人朗读）。韩语 CV 只有 34 人够 TS 用，所以整份 Zeroth 留作评测：供韩语 TS-ASR、背景人声取说话人，test 另作普通 ASR 切片。韩语训练不得使用 Zeroth-Korean（说话人见 eval-speakers/ko.txt；heldout 与 test 文本也大量相同）。只用于评测，不进训练
- 含派生版本（与源数据可能重叠）

## 已记录的质量证据

文件校验通过，不等于内容正确。以下仅列有明确记录的版本，缺少记录不代表质量差。

| 数据版本 | 当前结论 | 证据 | 注意事项 |
|---|---|---|---|
| [aidatatang@clean-dual-qwen-moss-v1-20261008](../../catalog/zh_source_clean.yaml#L329) | 有自动筛选记录 | 自动筛选通过 236,834 条、拒绝 431 条，通过率 99.82% | 未登记人工抽检；筛选通过不等于转写完全正确 |
| [aishell2@clean-dual-qwen-moss-v1-20261009](../../catalog/zh_source_clean_20261009.yaml#L2) | 有自动筛选记录 | 自动筛选通过 1,006,205 条、拒绝 3,018 条，通过率 99.70% | 未登记人工抽检；筛选通过不等于转写完全正确 |
| [aishell3@clean-dual-qwen-moss-v1-20261008](../../catalog/zh_source_clean.yaml#L167) | 有自动筛选记录 | 自动筛选通过 63,219 条、拒绝 43 条，通过率 99.93% | 未登记人工抽检；筛选通过不等于转写完全正确 |
| [alimeeting@openslr-119-far-local-20260903](../../catalog/alimeeting_far_raw.yaml#L1) | 有已知标注问题 | 训练集 8 条标注越过音频边界；开发集 0 条；测试集 0 条 | 最大越界 269.375 秒，使用前应处理异常标注 |
| [ascend@clean-zhen-v1-20261117](../../catalog/zhen_cs_clean.yaml#L2) | 有自动筛选记录 | 自动筛选通过 9,340 条、拒绝 529 条，通过率 94.64% | 未登记人工抽检；筛选通过不等于转写完全正确 |
| [common_voice_zh@clean-dual-qwen-moss-v1-20261009](../../catalog/zh_source_clean_20261009.yaml#L338) | 有自动筛选记录 | 自动筛选通过 28,448 条、拒绝 1,112 条，通过率 96.24% | 未登记人工抽检；筛选通过不等于转写完全正确 |
| [commonvoice_en_clean@clean-v1-20260805](../../catalog/local_lhotse_derived.yaml#L311) | 有自动筛选记录 | 自动筛选通过 1,142,149 条、拒绝 1,127 条，通过率 99.90% | 未登记人工抽检；筛选通过不等于转写完全正确 |
| [cs_dialogue@clean-dual-qwen-moss-v1-20261009](../../catalog/zh_source_clean_20261009.yaml#L664) | 有自动筛选记录 | 自动筛选通过 13,948 条、拒绝 44 条，通过率 99.69% | 未登记人工抽检；筛选通过不等于转写完全正确 |
| [cs_dialogue_mix@clean-dual-qwen-moss-v1-20261009](../../catalog/zh_source_clean_20261009.yaml#L824) | 有自动筛选记录 | 自动筛选通过 4,941 条、拒绝 12 条，通过率 99.76% | 未登记人工抽检；筛选通过不等于转写完全正确 |
| [emilia2_zhen@clean-zhen-v1-20261117](../../catalog/zhen_cs_clean.yaml#L637) | 有自动筛选记录 | 自动筛选通过 428,874 条、拒绝 424 条，通过率 99.90% | 未登记人工抽检；筛选通过不等于转写完全正确 |
| [kespeech@clean-dual-qwen-moss-v1-20261009](../../catalog/zh_source_clean_20261009.yaml#L165) | 有自动筛选记录 | 自动筛选通过 882,365 条、拒绝 1,656 条，通过率 99.81% | 未登记人工抽检；筛选通过不等于转写完全正确 |
| [magicdata@clean-dual-qwen-moss-v1-20261008](../../catalog/zh_source_clean.yaml#L499) | 有自动筛选记录 | 自动筛选通过 572,637 条、拒绝 841 条，通过率 99.85% | 未登记人工抽检；筛选通过不等于转写完全正确 |
| [magicdata_ramc@clean-dual-qwen-moss-v1-20261008](../../catalog/zh_source_clean.yaml#L663) | 有自动筛选记录 | 自动筛选通过 166,711 条、拒绝 1,753 条，通过率 98.96% | 未登记人工抽检；筛选通过不等于转写完全正确 |
| [ntuml2021@clean-zhen-v1-20261117](../../catalog/zhen_cs_clean.yaml#L212) | 有自动筛选记录 | 自动筛选通过 17,384 条、拒绝 395 条，通过率 97.78% | 未登记人工抽检；筛选通过不等于转写完全正确 |
| [primewords@clean-dual-qwen-moss-v1-20261008](../../catalog/zh_source_clean.yaml#L1) | 有自动筛选记录 | 自动筛选通过 50,119 条、拒绝 265 条，通过率 99.47% | 未登记人工抽检；筛选通过不等于转写完全正确 |
| [talcs@clean-dual-qwen-moss-v1-20261009](../../catalog/zh_source_clean_20261009.yaml#L500) | 有自动筛选记录 | 自动筛选通过 347,533 条、拒绝 2,467 条，通过率 99.30% | 未登记人工抽检；筛选通过不等于转写完全正确 |
| [wenetspeech@clean-weak-v1-20260904](../../catalog/wenetspeech_weak.yaml#L49) | 有自动筛选和人工抽检记录 | 自动筛选通过 3,149,292 条、拒绝 73,468 条，通过率 97.72% | 人工抽检 10 条，其中确认 10 条；样本很小，不能代表整集准确率 |
| [yodas_zh_codeswitch@clean-zhen-v1-20261117](../../catalog/zhen_cs_clean.yaml#L424) | 有自动筛选记录 | 自动筛选通过 41,211 条、拒绝 5,372 条，通过率 88.47% | 未登记人工抽检；筛选通过不等于转写完全正确 |

CV EN 的 train/test 清单落地差异见 [CV EN 清洗说明](cv-en-cleaning.md)。

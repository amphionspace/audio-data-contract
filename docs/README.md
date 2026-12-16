# 文档

安装和基本命令见[项目 README](../README.md)。数据集、版本和时长见[数据总览](datasets/data-overview.md)。

## 使用指南

- [本地音频准备](guides/audio-preparation.md)：提取归档中的音频，按清单生成本地副本。
- [时长统计](guides/duration-statistics.md)：统计清单或音频目录，补齐 catalog 中的缺失时长。
- [数据入库](guides/data-intake.md)：把训练、评测数据放到 AIDC：上传到 COS 待入库目录，在 Flow 提交请求，由 AI 登记。
- [COS 恢复](guides/cos-restore.md)：查询备份位置、恢复文件、迁移清单路径。
- [评测集数据镜像](guides/eval-data-mirror.md)：用 ab 把评测集用到的数据集镜像到 COS，并在别处拉取完整评测集。
- [Lance 记录索引](guides/record-index.md)：把记录元数据和音频位置做成 Lance 表，训练启动直接读取。

## 数据集

| 文档 | 内容 |
|---|---|
| [数据总览](datasets/data-overview.md) | 从 catalog 生成的数据集、语言、任务、时长和一句话简介 |
| [数据版本明细](datasets/data-versions.md) | 每个数据集各版本的时长、口径、说明和质量证据 |
| [Common Voice EN](datasets/cv-en-cleaning.md) | 清洗结果、train/test 清单差异 |
| [远场与会议数据](datasets/farfield-data-preparation.md) | AliMeeting、AMI、NOTSOFAR、RealMAN、ViTW 的准备与使用 |
| [Target-ASR](datasets/target-asr.md) | LibriMix、AISHELLMix 的版本、记录格式和音频读取 |
| [公开 TS-ASR 评测集](datasets/public-ts-asr.md) | LibriSpeechMix、LibriMix 按论文通用测法的官方混音与注册列表，以及论文数字 |
| [TSE 评测集](datasets/tse-benchmark.md) | 目标说话人提取评测：近讲、小/中/大房间、室外五类环境，合成部分带对齐的干净目标 |
| [普通 ASR 背景人声评测集](datasets/asr-babble-bench.md) | 只有背景人声时的误输出率，以及一句话前后有背景人声时的字错率 |
| [目标说话人训练素材池](datasets/ts-robust-pools.md) | 干扰人、非人声、多句场景、DNS5 训练噪声与房间响应，与评测集的隔离 |
| [FSD50K 单一主事件片段](datasets/fsd50k-single-event.md) | 声音事件选择题训练素材：筛选规则、逐条许可与署名、200 类中文译名、构题时的层级注意 |
| [CREMA-D 情绪识别](datasets/crema-d.md) | 英文表演情绪：按演员留出的测试划分、四类映射、众包听感投票、许可义务 |
| [SmoothConv 情绪与事件标注段](datasets/smoothconv-s2.md) | 中文自然对话的情感、笑声咳嗽叹气等人工标注段；与 FastTurn、DuplexConv 同源录音的排除（仅研究用途） |
| [S2 内容问答评测集](datasets/s2-spoken-qa.md) | 中文真人常识题（VCB-Bench）、英文真人事实题（SD-QA）、OpenBookQA 合成语音版 |
| [说话人数据](datasets/speaker-preparation.md) | CN-Celeb、3D-Speaker、HI-MIA、CHiME-6 的训练和评测入口 |
| [Diarization 评测切片](datasets/diarization-benchmark.md) | 六组冻结的本地说话人分段评测切片的身份映射、格式和来源限制 |
| [SOT 时间戳](datasets/sot-timestamps.md) | 时间戳来源、版本状态和进度查询 |
| [警言警语 V6](datasets/police-v6.md) | expanded、8h 两批数据及测试范围 |
| [V6 指令验收](datasets/police-v6-acceptance.md) | 205 条指令验收集的生成与评测约定 |
| [警务数据统合版](datasets/police-unified.md) | 全部警务批次合并为 train/dev/test |
| [警务场景模拟评测集](datasets/police-scene-bench.md) | 鼎桥（td-tech）验收用：按验收表的具体使用场景逐个模拟，每个场景 100 条 |
| [鼎桥客户真实录音评测集](datasets/tdtech-customer-bench.md) | 鼎桥客户提供的真实录音（通用识别、警务指令），参考文本来源与筛选方式 |
| [伪造语音检测评测集](datasets/speech-deepfake-bench.md) | SpoofRadar、Speech-DF-Arena 两个排行榜的 16 个公开评测集：样本清单、标签来源与核对、音频来源 |
| [伪造语音检测训练数据](datasets/deepfake-training.md) | AF-642 入库的鉴伪训练集：条数、许可、能否训练，以及和鉴伪评测集的隔离名单 |
| [DATA-TTS-UNIFIED](datasets/tts-unified.md) | 18 个 TTS 数据集及其标注的登记、自动同步、读取方式和待办 |

## 协议与框架接入

- [数据声明格式](../catalog/README.md)：声明写法、评测留出、同句检查和构造记录。
- [数据组织规范](reference/data-organization.md)：Dataset、Layer、View 的身份、血缘和发布规则。
- [中英混说转写规范](reference/zh-en-transcription.md)：中文里夹英文时英文、缩写和"字母+数字"的写法，以及中英混说评测的计分方式。
- [JSON Schema](../src/audio_data_contract/schemas/)：数据声明、View、样本与运行状态的字段定义。
- [Icefall 运行快照](integrations/icefall-runtime.md)：已有消费配置和数据缺口。

## 历史记录

以下文档记录指定批次的范围和结果。文中的数量、状态和本机路径以记录日期为准。

| 日期 | 记录 |
|---|---|
| 2026-09-09 | [缺失时长核查](history/duration-missing-review.md) |
| 2026-09-10 | [COS 版本保留与去重审阅](history/cos-retention-review.md) |
| 2026-09-11 | [多语言数据补充下载](history/language-expansion-20260911.md) |
| 2026-09-11～12 | [说话人源包下载与校验](history/speaker-data-20260911.md) |
| 2026-09-14～15 | [COS 备份执行计划与记录](history/cos-upload-plan.md)，含原批次的上传命令 |

JSON、CSV 等核查证据保存在 [reports/](../reports/)，各文档链接到对应批次。

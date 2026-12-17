# 2026 年 12 月 17 日真人语音来源

AF-433 第 10 轮登记四份原始来源。按 `roots.json` 解析根目录，只读各划分声明的 `source`，显式应用 `exclude_records`。各版 `versions/<版本>/download_state/verified.jsonl` 保存逐个文件的上游校验值。Madd 使用 QML-1.0，原文见该版 `LICENSE` 和 `NOTICE`。其余三份发布方未写明许可。

| 数据集和版本 | 内容 | 读取方法 |
|---|---|---|
| [澳大利亚英语通话](https://huggingface.co/datasets/liva-ai/australian-accented-english/tree/194f0c0f9636ee9bc0a9bf2c79cb346a4f0fe320) `liva_au_conversations@hf-194f0c0f9636` | 3 段各 60 秒的双声道样本，合计 0.05 小时 | 按 `audio/metadata.jsonl` 的 `conversation_id` 配对 `audio/*.wav` 和 `transcripts/*.json`。左右声道分别对应两位说话人。 |
| [阿语朗读](https://huggingface.co/datasets/rabah2026/Quranic_Surah_Corpus_Exp/tree/9600c334c984a3c7fe5262ee80d8e04da369b2bd) `quranic_surah_exp@hf-9600c334c984` | 1 人朗读第 50 至 114 章，共 65 条，约 3.57 小时 | 读取 `Hafs_An_Assim/saad_al_ghamdi_murattal/*.parquet` 的 `audio.bytes`。音频为双声道 MP3，两个声道来自同一条朗读。 |
| [英语模拟面试](https://huggingface.co/datasets/vicky0710/IELTS-Speaking-Clean-1/tree/5045c70ea6875a3c0e5eacd95c44ba72754061f2) `ielts_speaking_clean@hf-5045c70ea687` | 94 条完整录音约 19.74 小时。排除一条后 93 条，面试时间窗合计 17.8120 小时 | 用 `transcriptions/*.json` 的 `file_name` 匹配 `data/*.wav`，按 `video_id` 排除 `text-overlap.txt` 中的录音。 |
| [阿语长音](https://huggingface.co/datasets/abdo666666666/quran-muaalem-ghunnah-madd-dataset/tree/1b8718ea7469bef2b4d924cb92514a33ad2d740c/madd) `quran_muaalem_duration@hf-1b8718ea7469` | Madd 原始 14,090 条约 15.8992 小时，过滤后 10,582 条约 8.2970 小时，仍有时间重叠 | 仅从 `madd` 目录读 6 个 `train-*.parquet` 的 `audio.bytes`，按 `clip_id` 排除 `madd-exclude.txt` 中的片段。 |

澳英 3 条 WAV 均已完整解码。发布方只在完整版规格中说明了两轮人工复核。公开样本的转写来源未知，交 AF-151 复核。53 条标注中有 8 条纯非语音事件。按 ADC 的同句规则，53 条标注与当天 AmphionEval 正式目录中提取的 486,603 条不同参考文本没有匹配。另有 113 个划分未解析、1,963 个划分未取到符合长度要求的参考。此结果只覆盖可读的参考文本。

阿语 65 条完整解码共 3.5709 小时，与音频头一致。发布方 `duration` 列合计 3.5586 小时。按 `verses_timings` 统计有 1,606 个正节号，另有 65 条编号 0 和 3 条 `istiadha` 时间记录。章节、音素和时间信息不足以作为人工逐字转写。由 AF-151 补标后，按朗读者、章节和节号核对同源录音及评测同句，再生成训练记录。勿将同一录音切成的片段重复累计。

英语模拟面试按同一批参考查了 11,658 句。有一句在面试时间窗外且已标为 `removed`，原始 WAV 仍含这段音频，因此整条录音排除。其余只取 `test_start_sec` 至 `test_end_sec` 内标为 `Examiner` 或 `Candidate` 的 10,468 句。原始转写来自 Whisper large-v3，自动校正角色和边界，交 AF-151 复核。模拟分数来自视频或标题，不能当成官方成绩。

Madd 的[生成代码](https://github.com/omar2004khaled/quran-muaalem/blob/74a3bba4a04ad26e77f56825e7c55da153c6e708/src/quran_muaalem/madd_dataset/pipeline.py)从原录音截取片段。实收朗读者编号为 0、3、6、11、25、28。`uthmani_text` 属于原段，须交 AF-151 重新核对片段文字。用原段文字与同一批参考比对，先排除 4 个 `source_id` 对应的 22 条，再按文件名、行号顺序保留每个 16 kHz 单声道 PCM16 波形的首次出现，排除另 3,486 条。派生前按 `source_id` 分组，复查与其他朗读库的重叠和补标后的同句。

下载状态覆盖两个目录和附属文件共 17 个文件。`ghunnah` 的 5,750 条全部标为 `cross_clip`，其中 1,008 条的朗读者编号 29 在发布说明里列作测试用途。整个目录未列入任何划分，勿递归加载上级目录。

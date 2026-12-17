# 2026 年 12 月 17 日真人语音来源

AF-433 第 10 轮先登记两份原始录音。取数时按 `roots.json` 中的数据集名解析根目录，再读取 `source/<版本>/`。各版 `versions/<版本>/download_state/verified.jsonl` 保存逐个文件的上游校验值。两份原仓库均未写明许可。

| 数据集和版本 | 内容 | 读取方法 |
|---|---|---|
| [澳大利亚英语通话](https://huggingface.co/datasets/liva-ai/australian-accented-english/tree/194f0c0f9636ee9bc0a9bf2c79cb346a4f0fe320) `liva_au_conversations@hf-194f0c0f9636` | 3 段各 60 秒的双声道样本，合计 0.05 小时 | 按 `audio/metadata.jsonl` 的 `conversation_id` 配对 `audio/*.wav` 和 `transcripts/*.json`。左右声道分别对应两位说话人。 |
| [阿语朗读](https://huggingface.co/datasets/rabah2026/Quranic_Surah_Corpus_Exp/tree/9600c334c984a3c7fe5262ee80d8e04da369b2bd) `quranic_surah_exp@hf-9600c334c984` | 1 人朗读第 50 至 114 章，共 65 条，约 3.57 小时 | 读取 `Hafs_An_Assim/saad_al_ghamdi_murattal/*.parquet` 的 `audio.bytes`。音频为双声道 MP3，两个声道来自同一条朗读。 |

澳英 3 条 WAV 均已完整解码。发布方只在完整版规格中说明了两轮人工复核。公开样本的转写来源未知，交 AF-151 复核。53 条标注中有 8 条纯非语音事件。按 ADC 的同句规则，53 条标注与当天 AmphionEval 正式目录中提取的 486,603 条不同参考文本没有匹配。另有 113 个划分未解析、1,963 个划分未取到符合长度要求的参考。此结果只覆盖可读的参考文本。

阿语 65 条完整解码共 3.5709 小时，与音频头一致。发布方 `duration` 列合计 3.5586 小时。按 `verses_timings` 统计有 1,606 个正节号，另有 65 条编号 0 和 3 条 `istiadha` 时间记录。章节、音素和时间信息不足以作为人工逐字转写。由 AF-151 补标后，按朗读者、章节和节号核对同源录音及评测同句，再生成训练记录。勿将同一录音切成的片段重复累计。

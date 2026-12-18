# 2026 年 12 月 17 日真人语音来源

AF-433 第 10 轮收集的原始来源按 `roots.json` 解析根目录，只读各划分声明的 `source`，显式应用 `exclude_records`。各版 `versions/<版本>/download_state/verified.jsonl` 保存逐个文件的上游校验值。Madd 使用 QML-1.0，原文见该版 `LICENSE` 和 `NOTICE`。澳英通话、阿语整章朗读和英语模拟面试的发布方未写明许可。Warsh 朗读的发布方不给音频许可，`LICENSE.md` 转述了两个来源站的条款。

| 数据集和版本 | 内容 | 读取方法 |
|---|---|---|
| [澳大利亚英语通话](https://huggingface.co/datasets/liva-ai/australian-accented-english/tree/194f0c0f9636ee9bc0a9bf2c79cb346a4f0fe320) `liva_au_conversations@hf-194f0c0f9636` | 3 段各 60 秒的双声道样本，合计 0.05 小时 | 按 `audio/metadata.jsonl` 的 `conversation_id` 配对 `audio/*.wav` 和 `transcripts/*.json`。左右声道分别对应两位说话人。 |
| [阿语朗读](https://huggingface.co/datasets/rabah2026/Quranic_Surah_Corpus_Exp/tree/9600c334c984a3c7fe5262ee80d8e04da369b2bd) `quranic_surah_exp@hf-9600c334c984` | 1 人朗读第 50 至 114 章，共 65 条，约 3.57 小时 | 读取 `Hafs_An_Assim/saad_al_ghamdi_murattal/*.parquet` 的 `audio.bytes`。音频为双声道 MP3，两个声道来自同一条朗读。 |
| [英语模拟面试](https://huggingface.co/datasets/vicky0710/IELTS-Speaking-Clean-1/tree/5045c70ea6875a3c0e5eacd95c44ba72754061f2) `ielts_speaking@hf-5045c70ea687` | 94 条完整录音约 19.74 小时。排除一条后 93 条，面试时间窗合计 17.8120 小时 | 用 `transcriptions/*.json` 的 `file_name` 匹配 `data/*.wav`，按 `video_id` 排除 `text-overlap.txt` 中的录音。 |
| [阿语长音](https://huggingface.co/datasets/abdo666666666/quran-muaalem-ghunnah-madd-dataset/tree/1b8718ea7469bef2b4d924cb92514a33ad2d740c/madd) `quran_muaalem_duration@hf-1b8718ea7469` | Madd 原始 14,090 条约 15.8992 小时，过滤后 9,794 条约 7.5529 小时，仍有时间重叠 | 仅从 `madd` 目录读 6 个 `train-*.parquet` 的 `audio.bytes`，按 `clip_id` 排除 `madd-exclude.txt` 和 `madd-verse-exclude-v2.txt` 中的片段。 |

澳英 3 条 WAV 均已完整解码。发布方只在完整版规格中说明了两轮人工复核。公开样本的转写来源未知，交 AF-151 复核。53 条标注中有 8 条纯非语音事件。按 ADC 的同句规则，53 条标注与当天 AmphionEval 正式目录中提取的 486,603 条不同参考文本没有匹配。另有 113 个划分未解析、1,963 个划分未取到符合长度要求的参考。此结果只覆盖可读的参考文本。

阿语 65 条完整解码共 3.5709 小时，与音频头一致。发布方 `duration` 列合计 3.5586 小时。按 `verses_timings` 统计有 1,606 个正节号，另有 65 条编号 0 和 3 条 `istiadha` 时间记录。章节、音素和时间信息不足以作为人工逐字转写。由 AF-151 补标后，按朗读者、章节和节号核对同源录音及评测同句，再生成训练记录。勿将同一录音切成的片段重复累计。

英语模拟面试按同一批参考查了 11,658 句。有一句在面试时间窗外且已标为 `removed`，原始 WAV 仍含这段音频，因此整条录音排除。其余只取 `test_start_sec` 至 `test_end_sec` 内标为 `Examiner` 或 `Candidate` 的 10,468 句。原始转写来自 Whisper large-v3，自动校正角色和边界，交 AF-151 复核。模拟分数来自视频或标题，不能当成官方成绩。

Madd 的[生成代码](https://github.com/omar2004khaled/quran-muaalem/blob/74a3bba4a04ad26e77f56825e7c55da153c6e708/src/quran_muaalem/madd_dataset/pipeline.py)从原录音截取片段。实收朗读者编号为 0、3、6、11、25、28。`uthmani_text` 属于原段，须交 AF-151 重新核对片段文字。用原段文字与同一批参考比对，先排除 4 个 `source_id` 对应的 22 条，再按文件名、行号顺序保留每个 16 kHz 单声道 PCM16 波形的首次出现，排除另 3,486 条。原段文字是原写法，和评测参考的现代写法对不上，同日改按章:节比对（见下文“古兰经评测隔离”），片段所跨任一节与评测重合即排除，`madd-verse-exclude-v2.txt` 共 1,089 条，涉及 76 节，其中 788 条是新增。派生前按 `source_id` 分组，复查与其他朗读库的重叠和补标后的同句。

下载状态覆盖两个目录和附属文件共 17 个文件。`ghunnah` 的 5,750 条全部标为 `cross_clip`，其中 1,008 条的朗读者编号 29 在发布说明里列作测试用途。整个目录未列入任何划分，勿递归加载上级目录。

## AQQD V3 阿语朗读

[`aqqd_v3@hf-0ce4d6cfddc7`](https://huggingface.co/datasets/nour-world/AQQD/tree/0ce4d6cfddc775b3ae0ad81d064b4a9318ae9f40) 来自 [Harvard Dataverse](https://doi.org/10.7910/DVN/A8GM5Y) 的镜像，发布方标注 CC0-1.0。30,357 条 WAV 合计 99.2860 小时，覆盖十种诵读风格。14 个分卷与三份说明文件均通过上游 SHA256 核验。压缩包内每条 WAV 均已核对路径、字节数和摘要。清单里的 PCM 摘要无重复。

在 `source/hf-0ce4d6cfddc7/` 下从 `AQQD_Dataset_v3.zip.001` 读取整个分卷包。用 `AQQD_V3_audio_manifest.csv` 的 `relative_path` 在 `AQQD V3.0/` 下定位文件，保留 `pcm_sha256`、`reciter`、`style` 及文件名中含前导零的章节、节号范围与片段后缀。`AQQDV3 details.xlsx` 只描述朗读者和章节范围，不能按行号匹配录音。

310 个朗读者编码不能直接当作人数。若按朗读者划分，须将同一编码下的全部风格放在同一侧，尤其是 `R000` 和 `R1000`。原始包没有逐字转写，交 AF-151 补标后再核对评测同句和其他版本、其他朗读库复用的录音。

## Quran Audio 阿语逐节朗读

[`quran_audio_ayah@hf-cddeaecdcb9a`](https://huggingface.co/datasets/nour-world/quran-audio/tree/cddeaecdcb9a36a79e728def5a4f001795a60085) 发布方标注 CC0-1.0，列出的来源为 EveryAyah 和 King Fahd Glorious Quran Printing Complex。`data/train-*.parquet` 的 261 个分片共 318,036 条，覆盖 51 个朗读者标签和 6,236 个章、节组合。

读取时用 `f"{reciter}:{chapter}:{verse}"` 构造 `id`，保留朗读者标签原样，两个整数不补零。跳过 `versions/hf-cddeaecdcb9a/isolation/ayah-exclude.txt` 的 2,984 个编号和同目录 `ayah-verse-exclude-v2.txt` 的 31,569 个编号（合并 32,065 个）后，取 `audio.bytes`，共 285,971 条、1,447.0057 小时。建议使用 PyAV 全段解码。`soundfile` 无法识别其中一部分 MP3 的文件头。转写的制作方式未说明，交 AF-151 复核，并按朗读者、章、节核对与其他朗读库重复的录音。

- 12 月 17 日按 ADC 同句规则分别核对 `transcription` 和 `text`。两列分别命中 1,377 和 1,326 条，合并排除 48 节的全部 2,448 条录音，涉及 Common Voice 阿语及相关评测集。4,396 个候选划分中，113 个未解析，1,963 个没有合格参考。结论仅覆盖可读参考。两列都是原写法，此法漏排，已由下文按章:节的结果取代。
- PyAV 19.0.1 逐条完整解码，317,571 条共 1,570.3397 小时。失败的 465 条中，4 条已因同句排除，另排除 461 条。
- 比较原始 MP3 的 SHA256，按分片名和行号顺序保留首次出现的录音，另排除 75 条。与同句命中项字节相同的音频也不得保留。

## Warsh 阿语朗读片段

[`warsh_recitations@hf-6b71aedbad1e`](https://huggingface.co/datasets/TalqinApp/warsh-recitations/tree/6b71aedbad1ec53cd0338e097bb8a1e795326c24) 是 Warsh 读法（北非常用）的整章朗读，按停顿切成片段，不另切音频文件。只下载了 `train` 划分 59 位朗读者的 `audio/` 整章 FLAC（16 kHz 单声道）、`clips/train.jsonl.gz` 和说明文件，共 6,405 个文件、128.7 GB。`clips/train.jsonl.gz` 有 585,180 个片段，合计 1,511.0288 小时。

读取时按 `id` 跳过 `versions/hf-6b71aedbad1e/isolation/clip-verse-exclude.txt` 的 50,211 个片段和 `clip-missing-audio.txt` 的 2,381 个片段（合并 52,417 个）。之后按 `file` 打开整章 FLAC，取 `start` 至 `end` 秒，共 532,763 条、1,375.1444 小时。

- `first_word`、`last_word` 写成 `章:节:词`，`basmala:n` 表示 basmala 的第 n 个词。有 55 处写成区间，如 `72:16:1-72:16:2`，表示两个词连读。
- 片段的词位置是语音模型对 Warsh 标准文本（King Fahd Complex）的匹配结果，`phonemes` 由文本生成，都不是听写。训练文字须交 AF-151 补标。
- 发布方把 10 个有缺节、错位的整章文件移到了 `audio_with_mistakes/`，但片段仍留在列表里。其中 7 个属于训练朗读者，没有下载，引用它们的 2,381 个片段（6.8558 小时）列入 `clip-missing-audio.txt`。`audio/` 里仍有较小的问题，发布方只人工检查了一部分朗读者，见上游 README 的 “Known problems”。
- 许可：37 位朗读者只来自 midad.com，条款是个人非商用并注明来源；另 22 位来自 midad.com 或 mp3quran.net，mp3quran.net 允许任何人使用。

## FinancialVoice 财报电话会

[`financial_voice_archive@hf-8f38e7df5f13`](https://huggingface.co/datasets/OperyaAI/FinancialVoiceArchive/tree/8f38e7df5f132857cc4624d8c31258073914386f) 来自 `OperyaAI/FinancialVoiceArchive`，是原始库 [`OperyaAI/FinancialVoice@d2aeddd254b9`](https://huggingface.co/datasets/OperyaAI/FinancialVoice/tree/d2aeddd254b9d92f4c7aa191dfc3b50ccb97c24c) 的重新打包，音频和转写字节原样保留。只下载 `train/*.tar`，共 412 个分包、493,126 条 WAV/TXT/JSON 样本、约 4,029.0636 小时。JSON 标注 491,359 条为 16 kHz、1,767 条为 24 kHz。以 `file_name` 原值为记录 ID，按 `recording_id` 追溯录音。应用两份排除名单后余 492,665 条、4,025.5968 小时。

- 英语为主，另见中、日、韩等语种。上游没有逐条语种标签，文字主要来自 TENET 机器转写。补标前按语种和质量筛选，留意 `speech_label` 标出的静音、音乐等片段。
- 原始库 `d2aeddd254b9` 的卡片列出 3 组重复通话（AVIFY 2025-Q3、IONQ 2026-Q3、SOUN 2026-Q3），保留发行方录音，备用录音按 `call_id` 排除 409 条、3.3858 小时，名单为 `versions/hf-8f38e7df5f13/isolation/duplicate-call-exclude.txt`。
- 12 月 18 日用 `ae eval-sets list --source catalog --group evaluation` 取目录，按 ADC 同句规则检查 4,399 个候选划分。排除 48 条英语、4 条日语，名单为 `eval-overlap-exclude-v3.txt`。用仓库声明补查 5 个划分后仍有 116 个划分不可读，详见 `scan-r10/financial_voice_eval-overlap-{v3,extra}/report.json`。补标后还需复查同句和同源。
- 许可为 CC BY-NC-SA 4.0。该许可只覆盖 OperyaAI 可授予的权利，发行方和原始录音权利人仍保留各自权利。下载状态和逐文件校验记录在 `versions/hf-8f38e7df5f13/download_state/`。

## Tadabur 阿语逐节朗读

[`tadabur_ar@hf-3beb78d1a5d3`](https://huggingface.co/datasets/nour-world/tadabur/tree/3beb78d1a5d31e0a11463f9ffbe582bc10d7c09f) 只读 `data/train-*.parquet` 的 385 个分片。共 384,450 条、1,445.8637 小时、671 个朗读者编号。时长取 `ayah_duration_s`，音频取 `audio.bytes`。许可为 CC BY-NC 4.0。

- 以 `audio.path` 原值为记录 ID。同一个人可能多次朗读同一节，用人名或编号加章、节号会误合并录音。
- `surah_dict.json` 的章号从 0 起，文件名里的 `S` 号也一样，标准章号是 `surah_id + 1`。按 `(surah_id + 1, ayah_id)` 对照下文的 619 节，611 节有录音（数据里没有第 1 章）。文件名和字段章节不一致的 23 条，任一方命中即排除。按 `versions/hf-3beb78d1a5d3/isolation/ayah-verse-exclude-v2.txt` 排除 40,801 条、132.3131 小时，余 343,649 条、1,313.5506 小时。
- 首版名单 `ayah-verse-exclude.txt` 直接用原章号对照，漏排 37,227 条、误排 25,515 条（如 2:2 的 214 条全部漏排），保留备查，不得使用。核对脚本和统计在 `scan-r10/tadabur_isolation_v2.py`、`tadabur_registration_stats-v2.json`。
- 自带文字来自标准经文和自动对齐，补标时还需核对实际朗读内容及与其他朗读库重复的录音。

## 古兰经评测隔离

古兰经数据自带的文字多为原写法（如 العلمين），评测参考是现代写法（如 العالمين），按自带文字做同句检查会漏排。12 月 17 日改用 Tanzil 1.1 的 Hafs 现代写法（`quran-simple`），去掉拼在每章第 1 节前的 basmala，按阿语 ar-v1 规整，再按 ADC 同句规则与 amphion-eval 全部 2,925 个评测条目的 15,555 句阿语参考比对。跨节包含也算重合。

- 6,236 节中 583 节与评测参考重合：562 节整句相同，21 节是评测句包含在经文内。主要来自 Common Voice 阿语测试集和多语种评测的 cv-ar 划分，另有热词、混噪和目标说话人评测。按原写法比只能查出 73 节。
- 再查反方向：26 节整节经文（或连续 2 至 3 节合起来，至少 6 词）包含在更长的评测句里，如评测句为 basmala 加 21:1，补标给第 1 节带上 basmala 后会整句相同；另有 17:81 统一 hamza、ى、ة 写法后重合。另有 9 节第 1 节前念 basmala 后与评测句整句相同或包含在评测句内：12:1、53:1、74:1、75:1、91:1、96:1、114:1 与 Common Voice 阿语测试句整句相同，26:1、28:1（断字母 طسم）在目标说话人评测的一条拼接参考里。录音可能在第 1 节前念 basmala，补标版本也会给第 1 节带上，故一并排除。其中 12:1、26:1、28:1 是断字母节，补标版本直接丢掉，这 3 节只按录音可能带 basmala 排除。basmala 这一类不设 6 词门槛：26:1、28:1 加 basmala 只有 5 个词，包含在 7 个词的拼接参考里，属于从严。合计 619 节。这一步对照 amphion-eval `0216ad0` 的 4,282 个评测条目，原 583 节全部复现。
- 逐节结果和脚本在 AIDC `/workspace/workspace/mingdong/data/amphiondata/af433-r10-relabel/eval-overlap/verses.jsonl`、`summary.json` 和 `scripts/verse_eval_overlap.py`；反方向补查的脚本、参考和结果在 `/workspace/data/staging/open-speech-20261113/scan-r10/verse-reverse/`（`reverse_check.py`、`basmala_check.py`、`extra-verses.jsonl`、`basmala-verses.tsv`、`lists/excluded-verses.tsv`）。两次都有 39 个评测条目无法读取，均为中文、英文集，结论只覆盖可读参考。
- Quran Audio 的 51 个朗读者都有全部 6,236 节，按章:节排除这 619 节的全部录音。Madd 按片段的 `sura_idx`、`start_aya_idx` 至 `end_aya_idx` 判断。原名单保留不动，新名单另列，两份须同时应用。
- Warsh 本按 Madani 末次计数，共 6,214 节，和 Hafs 的 Kufan 计数（6,236 节）对不上，要先换算。每章按片段边界取每节词数，用动态规划把 1 至 3 节一组和 Kufan 节对齐：6,025 节一对一，57 组两节对一节，72 组一节对两节，3 组一节对三节。法蒂哈章（Warsh 不给开头的 basmala 编号，把 Kufan 第 7 节拆成两节）和黄牛章开头（Warsh 不把 الم 单独算节）这两处已知分歧，对齐结果都正确。随机抽查 6 处节号有偏移的经节，音素和换算后的经文逐词相同。片段所跨任一 Warsh 节对应到 619 节内即排除。只念 basmala 的片段不对应经节，评测参考里没有单独的 basmala，所以保留。脚本和对照表在 `/workspace/data/staging/open-speech-20261113/scan-r10/warsh-verse/`（`align_clips.py`、`aligned/groups.tsv`）。
- 之后的古兰经来源一律按章:节做这项检查，不以自带文字为唯一依据。训练文字以 AF-151 补标版本为准。

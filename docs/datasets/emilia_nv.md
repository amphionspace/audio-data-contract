# Emilia-NV 普通话副语言语音

`emilia_nv@hf-cdd8b7a3` 对应 [Amphion/Emilia-NV](https://huggingface.co/datasets/Amphion/Emilia-NV) 的 NVSpeech。数据卡标 CC BY-NC-SA 4.0，说明可用于研究。174,179 段全部属于上游 train，未提供说话人身份。转写和 18 类行内事件都来自模型，不能计入人工核实的正例数。

## 读取

根目录为 `/workspace/data/datasets/emilia_nv/source/hf-cdd8b7a3/`。18 个 WebDataset tar 保持原样，`SHA256SUMS.upstream` 记录上游校验值。逐条清单在 `index/train.jsonl.gz`。按 `archive` 打开 tar，在 `offset` 位置读取 `size` 字节即为音频，或用 `member` 在 tar 里查找。文件名以 `.wav` 结尾，实际编码混有 MP3 和 PCM。`text` 保留原始行内标注，`tags` 来自同名 JSON 的 `category`。`id` 为上游样本键，不能据此还原跨片段的说话人。

全量共 573.425 小时，158,689 段 MP3、14,405 段 PCM 16 位、1,085 段 PCM 32 位。这份原始数据和 `tts-unified-v0.1` 的音频同源，旧版 Lance 仍在归档。构建派生训练清单时只取一份。

去掉行内事件后，本次与 486,603 条可读的评测参考未检出同句。118 个划分不可读，另有 1,959 个划分未取到符合长度要求的参考，详见 `/workspace/data/staging/s2-data-20261215/nv-reference-check.json`。没有说话人编号，无法证明说话人隔离。

## 2026-12-16 盲听记录（AF-894）

从先完成校验的 `webdataset-000003.tar` 中按上游单一类别抽样。使用 Python `random.Random(20261216)`，按笑声、咳嗽、叹气的顺序逐组打乱，取每组前 5 段长度在 4–12 秒的录音。混排后只给独立听审模型提供编号和 16 kHz 单声道音频。模型逐段原生听音后再与上游对照，未做人工复核。单一分片、时长和单标签筛选都限制了样本代表性。

| 上游单标签 | 录音编号（省略 `000003_`） | 盲听结果 |
|---|---|---|
| Laughter | 000217、005731、001986、001479、000080 | 5 段均听到笑声 |
| Sigh | 008785、004581、003930、005281、007681 | 5 段均听到叹气 |
| Cough | 007744 | 约 3.2–3.9 秒听到咳嗽 |
| Cough | 001908、002234、009193 | 分别在约 7.3、4.6、5.8 秒听起来像清嗓 |
| Cough | 002988 | 约 9.8 秒疑似打嗝，无法确认咳嗽 |

建议咳嗽类先按弱标签使用。15 段不足以估计整库准确率。抽样程序和原始记录在 `/workspace/data/staging/s2-data-20261215/scripts/nv_listen_sample.py` 和同级工作目录下的 `listen-emilia/`。

# SMIIP-NV 普通话表演副语言与情绪

`smiip_nv@hf-081cf86a` 来自 [xunyi/SMIIP-NV](https://huggingface.co/datasets/xunyi/SMIIP-NV)，数据卡标 CC BY-NC-SA 4.0。37 位说话人按脚本表演五类情绪。笑、哭、咳嗽等事件带人工时间标注，见 [Wu 等，ACM MM 2025](https://sites.duke.edu/dkusmiip/files/2025/08/SMIIP_NV__A_Multi_Annotation_Non_Verbal_Expressive_Speech_Corpus_in_Mandarin_for_LLM_Based_Speech_Synthesis-2.pdf) 第 3 页。

## 录音与划分

目录为 `/workspace/data/datasets/smiip_nv/source/hf-081cf86a/`。只读 `SMIIP_NV.zip` 的 17,377 段原始 WAV。`SMIIP_NV_SPK_finetune.zip` 只提供划分，每段录音的编号、字节数和 CRC 均与主包相符。旧 `tts-unified-v0.1` 归档也包含这些录音，不要叠加。

| 划分 | 录音数 | 小时 | 说话人 | 缺标 | 用途 |
|---|---:|---:|---:|---:|---|
| spk_train | 14,770 | 28.142 | 37 | 2 | 训练来源 |
| spk_test | 2,607 | 4.954 | 37 | 1 | 留出选模 |

两边录音 ID 和音频 SHA-256 的交集均为空。两边都有相同的 37 位说话人，不能用来推断未见说话人的效果。`index/spk_test.txt` 列出全部留出编号。训练取 `index/spk_train.jsonl.gz` 时还要排除 `index/spk_train_exclude.txt` 中 51 条，含与留出台词相同的 49 条以及缺标的 2 条。剩余 14,719 条。留出中缺标的 1 条保留原划分，不作带标签的判断题。

## 索引与标注

用 Python 3.11 以上的 `zipfile.ZipFile(path, metadata_encoding="gbk")` 读取主包，按 `index/<划分>.jsonl.gz` 中的 `member` 定位音频。`id` 为原文件名去掉后缀，`speaker` 和 `emotion` 来自父目录。`annotations` 保存原始转写和时间串。918 段有两行标注，点式标注和区间表示都保留，每段音频只计一次。`text` 取首行用于预览，`tags` 仅汇总能按原拼写识别的三类事件，原始标签有少量拼写和括号异常。

AF-894 的扩展查重已去掉事件标记，按音频的全部标注行分别比对。与本次可读的 486,603 条评测参考未发现同句。118 个划分不可读，另有 1,959 个划分未取到符合长度要求的参考，详见 `/workspace/data/staging/s2-data-20261215/nv-reference-check.json`。

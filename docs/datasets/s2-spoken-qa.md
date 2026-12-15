# S2 内容问答评测集（G7）

AmphionLive 下一代 S2 用这些集检查“加了新任务后内容理解有没有退化”（G7，Flow AF-795 / AF-894）。都只用于评测（`usage: evaluation_only`）。

| 版本 / 划分 | 语言 | 题数 | 语音 | 答案 | 许可 |
|---|---|---:|---|---|---|
| `vcb_bench@gk-20261216` `general_knowledge` | 中文 | 1,041 | 真人朗读 | 简短参考答案 | CC BY 4.0 |
| `voicebench@qa-20261216` `sd_qa_<口音>` | 英文 | 553 × 11 种口音 | 真人朗读 | 人工参考答案 | Apache-2.0 |
| `voicebench@qa-20261216` `openbookqa` | 英文 | 455 | 合成（Google TTS） | 选项字母 | Apache-2.0 |

- **VCB-Bench 常识题**（腾讯，arXiv 2510.11098）：全部真人录音，覆盖地理、历史、文化各 150 题，生物 125、物理 102、医学 77、体育 61、政治 59、经济 48、化学 46、法律 37、数学 36。答案是短语，判分要做同义和格式归一（如“黎曼猜想”“法国。”）。
- **SD-QA**（VoiceBench 子集）：TyDi-QA 的问题由真人用 11 种英语口音朗读（澳、英、印北、印南、爱尔兰、肯尼亚、尼日利亚、新西兰、菲律宾、美、南非）。同一行在各口音里是同一道题，`labels.question_id` 相同，可以逐题配对，也可以只用 `sd_qa_usa`。
- **OpenBookQA 语音版**（VoiceBench 子集）：题干、四个选项和“选出答案”的指令一起由 Google TTS 读出，是合成语音，不能当真人题；按规则只作选模（`allowed_uses: [model_selection]`），不作对外评测。
- 每条记录的 `labels.question_text` 是题面文字，可用于 G7 的“真实转写”和“只给选项”两种对照输入。
- 没有做“新评测集与训练来源”的同句检查：S2 的训练配置还没定，定了以后按 catalog/README.md 补跑。

重建：`scripts/s2/build_spoken_qa.py`（命令见 catalog 的 `provenance.build`）。

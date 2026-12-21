# Common Voice 训练录音的 Gemma v3 前 50 词与效用标签

`common_voice_{zh,en}@utility-top50-v1-20261221` 只允许训练。AF-980 沿用[首轮试跑](cv-hotword-utility-pilot.md)的 640 条录音和无提示初稿。两个版本的录音和标签有重合，训练时每种语言只选一版。音频及参考文本按 `source` 和 `id` 回查 `retrieval-v1-20261221` 的 `train`，约 59.9 分钟，未增加录音时长。完整来源、同句检查及 34 项未覆盖的历史声明见[源数据说明](cv-hotword-retrieval.md)。

|语种|训练词表|录音|无热词|有配对候选|已测词（含对照）|有排序信号|有效排序词对|涉及漏词的词对|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|中文|26,465|320|64|71|316|54|174|5|
|英文|449,034|320|64|53|210|43|126|27|

`top50.jsonl.gz` 按句保存检索顺序，`words` 有 50 个互异的词。`utility_labels.jsonl.gz` 按相同 ID 保存初稿漏词 `missed` 和实测 `candidates`。实测词按近音词、对照词分组，组内保持检索顺序。没有配对时保留空列表。排序只用句内 `u_add` 低于实测中位数的非正确近音词，与本句正确词配对。表中的词对数描述训练信号覆盖范围。机器标签未经人工审核。

## 复现与检查

1. 校验 `build.tar.gz`，核对快照中的语种报告、权重摘要和词表摘要。使用 RAG-ASR `6fe8f1d93168ac347679fd40ecd11ff31e03f02e` 和 AmphionEval `468dc5a51f05920dee2610fd1dd8fca59b58fc0b`。每种语言从训练划分抽取 256 条有热词和 64 条无热词录音，种子为 980。无提示初稿由 `ae open-audio-llm vllm` 生成，作业 `pt-wjqjla5q`。沿用原始训练 ID、参考、录音、词表及漏词清单，均做了逐字节核对。
2. 在 RAG-ASR 按 `docs/UTILITY_DATA.md` 运行 `python -m rag_asr.utility_pilot`，启用 `--mine --gemma-base` 和 `--v3-adapter`，作业 `pt-ltmshyjb`。按语种取完整训练词表，排除正确词与原文已出现的词，从本句前 50 词中各取至多 5 个近音词和等量对照。读音规则同首轮，使用 pypinyin 和 cmudict。Gemma v3 曾使用每种语言 2,000 条测试样本验证，需在后续报告中说明这一限制。
3. 使用 12 月 5 日的 `AmphionASR-1.7B@ar-r7-confgate-20261205` 交付包，关闭 MTP，使用快照内的模板。按各语种 `build.command` 调用 `ae open-audio-llm hotword-labels`，作业 `pt-7n6rgov3`。本次及首轮服务启动均出现分词器正则警告，保留交付包配置。各句空提示和单词提示下的参考 token 已核对一致，这一检查不能排除分词器本身的系统性偏差。换教师后重新打标、登记。

# Common Voice 热词效用训练标签试跑

`common_voice_{zh,en}@utility-pilot-v1-20261221` 是 AF-980 的小样本训练标签，仅允许训练。每种语言按种子 980 从同名 `retrieval-v1-20261221` 的 `train` 中分别抽取 256 条有热词句和 64 条无热词句。原音频与转写按 ID 回查，名单与原训练划分逐条对齐。继承[源训练数据](cv-hotword-retrieval.md)的授权、隔离范围和 34 项未覆盖旧评测声明的限制。未使用调参或测试样本。标签没有人工审核。

|语言|记录|有漏词|找到近音词|已测候选含对照|有效排序句|正负词对|含漏词的词对|
|---|---:|---:|---:|---:|---:|---:|---:|
|中文|320|23|112|616|86|390|29|
|英文|320|83|74|490|68|298|71|

`utility_labels.jsonl.gz` 每条包含训练来源 `source`、原监督 `id`、教师无提示转写漏掉的正确词 `missed` 和 `candidates`。每个候选有 `word`、`near_sound` 和 `u_add`。教师为 `AmphionASR-1.7B@ar-r7-confgate-20261205`。在相同音频及参考 token 上分别计算单词提示与空提示的条件对数概率之差。仅把句内低于已测中位数的非正确近音词用作排序负例。空候选保留。该版本从训练词表挖近音词，尚未按 Gemma 实际检索的前 50 词筛选。

## 复现

1. 校验 `builder` 的 SHA-256 后在独立目录解包。抽样与候选代码见 RAG-ASR `4be2b8dbfe305d7d03f1c786b6612c101a8bcc74`，打标入口见 AmphionEval `2816e9e56d2382d1fc16a9d88f6428806b1c8318`，上述源码与构建快照已逐字节核对。源数据声明见 ADC `7740df9`。使用 Python 3.12、pypinyin 0.55.0、cmudict 1.1.1。
2. 运行 `python -m rag_asr.utility_pilot --catalog registry/catalog --roots registry/roots.json --output train-pilot-v1`。每种语言的 ID 摘要须与快照 `zh.json` 和 `en.json` 一致。
3. 用教师交付包启动本机 ASR 服务，关闭 MTP 并使用快照内的 `tf_chat_template.jinja`。按 `teacher-pilot.sh` 的 `draft` 分支运行 `ae open-audio-llm vllm --task asr --no-hotwords --no-language`。核对无失败、ID 与参考逐条一致。原作业 `pt-wjqjla5q`。
4. 在步骤 2 的参数上把输出改为 `near-v1`，追加 `--mine --drafts pilot-1 --teacher AmphionASR-1.7B@ar-r7-confgate-20261205`。中文用无调拼音，英文用 CMU 第一读音去掉重音。至少两个单位的同音词，或三音节以上中文、四音素以上英文中差一个单位的词，剔除原文已有词后取至多五个，并抽等量训练词表对照。未知读音降低覆盖率。
5. 在同一教师设置下按目录声明的 `build.command` 跑两种语言，原作业 `pt-nrntiy2f`。产物按统计口径复现。每句带候选时都要求提示前后参考 token 完全相同。

# CSEMOTIONS 中文情绪识别

`csemotions@ser-split-20261216` 用于 AmphionLive S2 中文情绪训练和 G3 判定（AF-795 / AF-894）。`train` 只用于训练，`test` 只用于选模。四选一时保留 `labels.emotion4` 非空的记录，分别为 neutral、happy、angry、sad。`target` 和 `labels.emotion` 保留全部七类表演标签。

| 划分 | 演员 | 条数 | 时长 | 四类条数 |
|---|---:|---:|---:|---:|
| `train` | 6 | 2,142 | 4.895 h | 1,176 |
| `test` | 4 | 385 | 1.056 h | 255 |

按种子 20261216 的哈希顺序留出男女各两位演员，名单 `test-speakers.txt` 登记为 `provenance.holdout`。从留出演员的台词里按哈希抽约四分之一（218 句）做测试。台词按 NFKC 规范化，转小写并去掉非字词字符和下划线。其余演员只用没在测试中出现的台词。为此共舍弃 1,633 条，训练和测试之间没有共同演员或台词。

原始 1,296 句台词每句只对应一种情绪。即使隔离台词，词义仍可提示答案。G3 应同时报告每位演员的结果，单靠这个分数无法证明模型听出了语气。

原始版本 `csemotions@hf-19498e62` 来自 [ATH-MaaS/CSEMOTIONS](https://huggingface.co/datasets/ATH-MaaS/CSEMOTIONS/tree/19498e62e6745cf9ec9b69a44b826caa467eac31)，8 个 Parquet 文件已按上游 SHA-256 校验。数据卡标 Apache-2.0。随包 `NOTICE` 说明包含 Emotional-Speech-Data，并写明 “This database can only be used for research purpose.”，未逐条标明哪些录音来自 ESD。许可原文保留在源版本，登记用途为训练和选模。

重建命令为 `python -I scripts/s2/build_csemotions.py --source-dir <csemotions>/source/hf-19498e62 --version ser-split-20261216 --output-dir <csemotions>/versions/ser-split-20261216`。需要 PyArrow，WAV 按原始字节导出。

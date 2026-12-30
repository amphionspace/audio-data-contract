# 中文金融热词合成语音

训练视图 `cicc_wealth/asr-hotwords@train-v1-20261228` 对应 `cicc_wealth@train-v1-20261228` 的 `train`。清单、音频索引和 Lance 索引各 863,547 条，按 16 kHz FLAC 实际帧数合计 3,553.65 小时。训练须通过 `exclude_records` 使用评测排除名单并集，余 863,518 条。没有从这些语音切出 dev 或 test。

## 数据与用途

原文取自公开的金融研究、保荐和顾问材料。清洗后由 dots.tts-soar 合成，使用随机音色和 AISHELL-2、AISHELL-3、MagicData 的参考音色。仅用于内部训练，真人参考音色的对外交付授权未核实。已有回识别带本句热词提示，上游过滤忽略热词内部错误。未逐条听审。难度来自原始词表和自动预估。

`cicc_wealth@source-20261227` 保存原始清单、词表和说明，供追溯。原始音频仍在 `aidc_data` 下的 `cicc_wealth/audio/`。训练稿用 `target` 存转录，用 `hotwords` 及 `metadata.hotwords_hard` 存逐句标签，保留 `priority`、`tier`、`src`、`seed`、`voice`。同一 ID 在两批合成记录中出现时，按实际 FLAC 帧数核对，64 条时长修订都能找到原文、种子、实际时长一致的成功记录，详见 `duration-corrections.tsv`。

| 原始优先级 | 条数 | 小时 |
|---|---:|---:|
| 0，提及来源机构或含业务热词 | 100,134 | 399.97 |
| 1，其他非保荐文本 | 151,847 | 622.90 |
| 2，保荐或顾问文件 | 611,566 | 2,530.77 |

训练稿中有 489,855 条带逐句热词，353,415 条带难词。87,587 条至少含有 427 个业务词中的一个。`business-terms.tsv` 统计每个业务词的训练标注数和不同原文档数，词序不能用作评测词表顺序。

## 斜杠处理

881,427 条源记录中，20,905 条含正斜杠或相近字符，48 条含反斜杠，1 条兼有。合计 20,952 条。仅检查转录正文和词条本身，音频路径和词表来源字段保留原样。

- 3,072 条能从回识别的局部文本确认并列读法，保留原有字词，仅将分隔符改成顿号或逗号。对价值、质量、成长、动量这组因子，允许回识别相邻两项间没有标点。其余情形要求局部匹配只出现一次且有枚举分隔符。
- 17,880 条共 78.97 小时暂不进训练，`review-ids.txt` 保留 ID。包括数字、单位、公式、上下文不足或读法不明的句子。`slash-audit.jsonl` 给出逐条原文、上游回识别、改后文本或暂缓原因。可按 ID 回听后恢复。
- 13 个含斜杠的词条共涉及 115 句、121 个标签，均移到 `review-terms.tsv`，其中也有标准号和单位。没有把拆开的普通词自动升级为热词。训练词表保留 23,414 项，427 个业务词完整保留。
- 6 句带“成长/动量”标签的样本均保留。将并列项写作“成长、动量”，移除组合词标签，保留其余热词和难词。

## 重建训练清单

在安装了 `audio-data-contract[preparation]` 的环境中，令 `SOURCE` 指向 `aidc_data` 下的 `cicc_wealth` 原料目录，保留其 `audio/`、`text/`、`filter/`、`manifest_parts/`、`manifest_clean.jsonl` 和 `README.md`。首次运行使用空的头信息缓存和不存在的输出目录。

```bash
python scripts/cicc_headers.py "$SOURCE" headers
python scripts/cicc_register.py --source "$SOURCE" --headers headers --output rebuilt
```

按声明核对 `records/`、`audio_index/`、词表和质检文件的 SHA256。状态、Lance 索引与评测排除名单单独生成和检查。

## 评测隔离

按 `scripts/eval_overlap/check_text.py` 的规范化同句规则核对 4,283 个评测切片，共 407,761 条不同参考。四个 KeSpeech 切片命中同一条训练记录，已将其列入 `eval_overlap`。专项集另命中 28 条训练记录。训练时使用 `cicc_wealth_eval` 的 `exclude_train_v1`，它包含上述 29 条记录。原始训练版本保持不变。

```yaml
dataset_id: cicc_wealth
version: train-v1-20261228
split: train
exclude_records: /path/to/cicc_wealth_eval/versions/v1-20261228/exclude-train-v1.txt
```

## 专项测试集

`cicc_wealth_eval@v1-20261228` 的 `test` 保存 999 句、2,029 次热词标注及原顺序的 427 词表。仅供内部诊断。音频为 16 kHz 单声道 PCM16，共 161,264,640 帧。录音清单内的相对路径以数据集根目录为基准。逐句标注来自合成脚本，未逐条听审。427 词参与过训练标注，报告结果时应说明词表已知。真值提示只用于单独标识的诊断对照。

将测试 PCM 摘要与训练 FLAC 的 STREAMINFO 摘要比对，未命中相同音频。按同句规则归一化后，5 句测试文本对应 6 条完全相同的训练记录。以整句字符四元组集合的 Jaccard 大于 0.6 为阈值，共 22 句测试文本对应 28 条训练记录，含完全相同项。`heldout_training` 将这 28 个 ID 留出。保留测试集全部 999 句。此检查未覆盖同源文档、不同表述或音色重合。

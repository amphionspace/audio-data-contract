# EmiliaDuplex 双声道完整版

`emiliaduplex@hf-ac3e8aa9ee71` 供 AmphionLive 的全双工对话训练使用（AF-788）。这是合成语音，每条是一段 16 kHz 双声道 FLAC，左声道为用户，右声道为助手。时长按会话计一次。与 `emiliaduplex_compact@hf-2886d4dd33b0` 的同一会话只计一次，Compact 版只保留用户音频。

## 在 AIDC 取数

源目录为 `/workspace/data/datasets/emiliaduplex/source/hf-ac3e8aa9ee71/`。只读取 `data/` 下对应任务的 Parquet，保留 `timing_status == "training_aligned"` 且 `sampling_weight > 0` 的行。每条的 `audio.bytes` 是双声道 FLAC，解码后每路帧数应等于 `duration_samples`。如需助手音色，用 `session_id` 查 `release_info/metadata/p*.json`，有些会话缺少音色标注。

用 `resolve_split` 读取本划分 `exclude_records` 角色的**所有**文件，逐行合并为集合，跳过 `session_id` 在集合内的行。直接读 Parquet 时须显式执行这一步。名单在 `/workspace/data/datasets/emiliaduplex/versions/hf-ac3e8aa9ee71/isolation/`，每行是原始 `session_id`，不带划分前缀。

| 训练目录 | 过滤前 | 验证同源 | 评测同句 | 过滤后 | 过滤后会话小时 |
|---|---:|---:|---:|---:|---:|
| `data/delegation/` | 1,074,429 | 0 | 76 | 1,074,353 | 22,149.5269 |
| `data/qa/` | 915,430 | 302 | 79 | 915,049 | 21,083.6919 |
| `data/tool_use/` | 30,286 | 0 | 9 | 30,277 | 359.9115 |
| 合计 | 2,020,145 | 302 | 164 | 2,019,679 | 43,593.1303 |

`validation/` 的 80,124 条仅供选模。`filtered_out/` 的 769,219 条由发布方剔除，仅用于内部诊断。两者均不进训练。登记中的各划分条数和时长按原始快照统计。

## 隔离范围

- 以验证集 80,124 个 `session_id` 和 80,393 个非空来源编号为准。来源编号合并 `original_session_id` 和 `parent_session_id`。302 条英文训练问答与 257 个验证会话同源，清单为 `qa-validation.txt`。已核对上述 Compact 版也命中相同 302 条。其余同句统计只覆盖本次双声道版。
- 2026-12-17 通过 `ae eval-sets list --group evaluation --source catalog --json` 获取评测集目录。按 `scripts/eval_overlap/check_text.py` 的规则，将 `turns` 中的双方文本和 `events` 中的文本逐条归一化，与合格参考整句比对。含中日韩文字的参考至少 8 字，其他参考至少 6 词。命中任一文本就将整段会话列入 `<划分>-text.txt`。同句不代表相同录音。
- 4,396 个候选参考划分中，113 个在本机目录中无法解析，1,963 个没有提取到符合规则的参考。其余划分共得到 486,603 条不同的归一化参考。结果只覆盖这些参考。逐项记录在 AIDC `/workspace/data/staging/fullduplex-20261211/stats/eval-overlap-20261217/report.json`。

## 来源和核验

源自 Hugging Face 的 `AmphionLive/EmiliaDuplex`，固定版本 `ac3e8aa9ee7166fe6e4cf2bd82290da23481e8fe`。发布方标注原创部分使用 Apache 2.0，第三方材料沿用上游许可，包含 FlexiSLM-Data 英文问答和 AMI 背景人声片段（CC BY 4.0）。

四段清单按路径合并后共 32,053 个文件、3,751,990,856,571 字节。`download_state/verified.jsonl` 记录逐文件摘要，LFS 文件用 SHA256，普通 Git 文件用 blob SHA1。32,029 个 Parquet 的分片和行数均按 `release_info/coverage.json` 复核。版本目录中的 `download_state/` 和 `isolation/` 与源数据分开保存。

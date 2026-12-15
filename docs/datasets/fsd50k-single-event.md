# FSD50K 单一主事件片段（声音事件选择题训练素材）

`fsd50k@single-event-train-20261215` 给 AmphionLive 下一代 S2 的声音事件选择题（五选一，答字母）提供训练音频和答案标签（open-audio-llm / live-nextgen，Flow AF-795、AF-894）。只有 `train` 一个划分：14,500 条，27.76 h，193 个答案类。音频不复制，记录直接指向 `open_noise` 根下的 FSD50K 原始 wav。

## 怎么选的

输入是 FSD50K dev 里官方划分为 `train` 的 36,796 条。官方 `val` 的 4,170 条就是 probe-e1 `lists-dev` 的 val + test，全部不进。

| 步骤 | 剩下 | 去掉 |
|---|---:|---|
| dev 的 train 划分 | 36,796 | |
| 许可只取 CC0 1.0、CC BY 3.0 | 31,566 | CC BY-NC 3.0 4,038；Sampling+ 1,192 |
| 去掉祖先类后只剩一个被核实的事件，且至少两名标注员评为“主导”（`pp_pnp_ratings` 里两次 PP） | 24,303 | 多个事件 2,606；主导评分不足 4,657 |
| 原始标签在 AudioSet 本体里是一条链，最深的一个就是答案 | 24,151 | 有链外标签 100；本体分叉、有两个最深标签（如合唱 → 唱歌、乐器）52 |
| 答案不是 `Speech_synthesizer`（合成语音） | 24,103 | 48 |
| 每个答案类最多 120 条 | 14,500 | 9,603 |

- 按 Freesound 编号去重：FSD50K 的文件名就是 Freesound 编号，脚本逐条核对，没有重复。
- 每类 120 条的取法：类内按上传者轮流取（一个音效库不能占满一类），同一上传者内先取已在空输出池 `ts_nonspeech_pool@events-fsd50k-20261205` 里的片段，便于同一段音频配“转写 → 空”和“事件题 → 标签”两种指令（选中 1,218 条）。种子 20261215，重跑逐字节一致。
- 4 个文件比 FSD50K 文档说的 30 s 长（最长 160 s），记录只取前 30 s。

## 记录

| 字段 | 内容 |
|---|---|
| `id`、`audio_slots[0].ref.cut_id` | `fsd50k:dev:<Freesound 编号>` |
| `task` / `target` | `sound_event` / 答案标签（FSD50K 词表写法，如 `Snare_drum`） |
| `labels.event`、`labels.event_mid` | 答案标签和 AudioSet mid |
| `labels.fsd50k_labels`、`labels.fsd50k_mids` | 原始 ground truth 多标签（含祖先类），原样保留 |
| `metadata.pp_pnp_ratings` | 原始 PP/PNP 评分（1 = 主导，0.5 = 存在但不主导，0 = 不确定，−1 = 不存在），键是本体名和 mid |
| `metadata.license`、`license_name`、`title`、`uploader`、`freesound_url`、`attribution` | 逐条许可和署名，CC BY 的片段使用时要带上 `attribution` |
| `metadata.uploader_in_dev_val` | 上传者是否也有片段在官方 val（即 probe-e1 val/test）里：5,972 条为真 |
| `metadata.in_events_fsd50k_pool` | 是否在 `ts_nonspeech_pool@events-fsd50k-20261205` 里 |

`labels_zh.tsv` 是 200 类的中文译名表，带每类在词表内的全部祖先类，以及本版本选中条数和可选条数。

## 构题时要注意

- FSD50K 是层级、弱标注：答案的祖先类和子孙类都不能当干扰项（答案是 `Guitar` 时片段里可能就是电吉他）；`fsd50k_labels` 里的任何类也不能当干扰项。层级用 `labels_zh.tsv` 的祖先列或附带的 `audioset_ontology.json` 判断。
- 只保证“一个主导事件”，没有逐条核实其他声音不存在；FSD50K dev 的标签只来自核实任务，没有 eval 那样的补全标注。
- `Speech`、`Conversation`、`Singing`、`Whispering` 等类的片段里有人声，不能配“转写 → 空”。
- 封顶前乐器单音采样很多（如管乐器 2,271 条），封顶后音乐类 3,586 条（25%）、动物 1,323、人声 1,297，其余是物件和自然声。67 类到了 120 条上限，7 类一条都没有：`Speech_synthesizer` 是有意去掉的，另 6 个（Music、Cymbal、Pour 等）是父类，片段的最深标签都落在它们的子类上。

## 许可

逐条许可：CC0 1.0 6,920 条，CC BY 3.0 7,580 条，都允许商用，CC BY 要署名；FSD50K 整体 CC BY 4.0。层级来自 AudioSet 本体（CC BY-SA 4.0，提交 d417d32）。不含 CC BY-NC 和 Sampling+。

## 重建

```bash
python -I scripts/fsd50k/build_single_event.py \
    --fsd50k-dir <open_noise>/fsd50k/extracted \
    --ontology ontology.json \
    --events-pool <aidc_data>/datasets/ts_nonspeech_pool/versions/events-fsd50k-20261205/records_all.jsonl.gz \
    --version single-event-train-20261215 --output-dir <fsd50k>/versions/single-event-train-20261215
```

`ontology.json` 取自 https://github.com/audioset/ontology 提交 d417d32（版本目录里有副本 `audioset_ontology.json`）。`--cap` 调大可以把剩下的 9,603 条单一主事件片段加进来。

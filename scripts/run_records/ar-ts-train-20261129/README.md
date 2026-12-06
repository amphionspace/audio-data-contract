# 阿拉伯语 TS-ASR 训练数据（2026-11-29）

用葡语的方法（`../pt-ts-train-20261117`，audio-data-contract #270 / #273）给阿拉伯语制备目标说话人（TS-ASR）训练数据并登记。目标与干扰人的划分用 71 在 11-28 定的方案 A 选项 (b)。这里只做数据，不训练。

## 结论（第一批）

| 登记名 | 对应葡语 | 规模 | 说明 |
| --- | --- | --- | --- |
| `ts_scene_pool@ar-near-20261129`（训练用 `-punchw-20261129`） | pt-near | 60,000 条 / 58.36 h | 多句场景，目标在场 69.8% |
| `ts_scene_pool@ar-alt-twins-20261129`（`-punchw-`） | pt-alt-twins | 40,000 条 / 35.34 h | 轮流说话与插话，在场 70.0% |
| `ts_scene_pool@ar-hard-20261129`（`-punchw-`） | pt-hard | 25,000 条 / 21.54 h | 声音相近的他人，在场 45.5% |
| `ts_scene_pool@ar-handover-20261129`（`-punchw-`） | pt-handover | 20,000 条 / 17.52 h | 交接场景，在场 70.1% |
| `ts_scene_pool@ar-solo-20261129`（`-punchw-`） | pt-solo | 30,000 条 / 20.15 h | 单人短句，在场 70.3% |
| `ts_scene_pool@ar-1spk-v1-20261129` | pt-1spk-v1 | 48,867 条 / 45.1 h，22,163 个目标标签，9,234 条带热词 | 单人在线混音的目标；Emilia2 34,177 条 / CV 14,690 条 |
| `ts_interference_pool@ar-v1-20261129` | pt-v1 | 38,500 条 / 46.9 h | MGB-2、MASC、YODAS、Emilia2 各 8,000 条，CV 非目标说话人 6,500 条（171 人，占 16.9%） |
| `babble_noise_train@ar-v1-20261129` | pt-v1 | 3,000 段 × 30 s = 25.0 h，60,902 个说话人标签 | 房间背景人声素材，16–24 人同时说话 |
| `ts_nonspeech_pool@ar-babble-20261129`（第二批） | pt-babble | 12,000 条 / 19.4 h | 只有背景人声，目标为空 |
| `asr_babble_speech_pool@ar-v1-20261129`（第二批） | pt-v1 | 12,000 条 / 30.37 h | CV ar 的句子前后和下方都有背景人声；79% 阿语背景人声，2,477 条用中文或英文的；2 条 exclude |

- 每个场景池的在场比例与葡语同类池相差都在 0.02 以内。在场记录按目标来源算，Emilia2 约 0.7、CV 约 0.3（例如 near 为 29,925 / 11,964），每条记录都有 `labels.target_source`。
- punchw 中带目标热词的条数：near 18,102、alt-twins 5,776、hard 2,312、handover 2,638、solo 3,599。
- 评测隔离（open-audio-llm PR #175 规则，`scripts/ts_eval_isolation.py`）：near、near-punchw、1spk 各命中 3 条，作为 `train_exclude_records` 登记；其余版本和干扰池为 0（`eval-isolation-scenes.json`、`eval-isolation-interference.json`）。
- 第一批 adc PR #335（2732c56）合并，注册表已逐文件同步（`/workspace/data/migration/registry-sync-20261129-ar-ts-pools/`），版本、两个数和 es/pt 保留计划已发 71。
- 第二批（`ts_nonspeech_pool@ar-babble-20261129`、`asr_babble_speech_pool@ar-v1-20261129`）由 `scripts/build_stage2.sh` 建，`verify.py --stage 2` 通过（`verify-stage2.json`），评测隔离命中 2 条（`eval-isolation-babble-speech.json`），用 `scripts/register_stage2.py` 登记：adc PR #336（986f8e6）合并，注册表已同步（`/workspace/data/migration/registry-sync-20261129-ar-ts-babble/`），已发 71。阿语 TS 数据全部交付。

## 目标与干扰人划分（方案 A，选项 (b)）

- 说话人身份用 `scripts/ts_robust/ar_voice_identities.py` 确定，输出在 `ts_scene_pool/source/ar-voice-identities-20261128/`。Emilia2 的说话人标签是按约 1 分钟的片段分的，同一个人有几百个标签，所以要先按声纹聚类：leader 聚类，SAME_VOICE 0.7；纯度过滤 0.45；与评测说话人余弦 ≥0.8 的标签去掉。
- 结果是 45,222 个标签聚成 6,521 个声音，目标 22,216 个标签，他人 23,003 个。有 3 个 CV 标签因为声音像评测说话人被去掉。
- CV 说话人对半分：33 个标签当目标，36 个标签只当他人和干扰人，从不当目标。评测说话人不进任何一方。
  - 为什么是 33 / 36 而不是 36 / 36：句数够的 CV 标签共 72 个，其中 3 个在划分前就去掉了，因为它们与 CV dev/test 评测说话人的余弦 ≥0.8（0.826、0.805、0.877，可能是同一个人换了 CV ID）。剩下 69 个标签按声音分组，只有 65 个声音（4 个声音各含 2 个 CV 标签），划分是按声音配对的（同 pt_target_speakers：按句数排序两两配对，奇数的最后一个不当目标）。结果是 32 个目标声音（33 个标签）对 33 个他人声音（36 个标签）。不需要重建。
- MGB-2、MASC、YODAS 只当干扰人。干扰池的声纹检查：与任一目标的余弦 <0.7，与评测说话人的余弦 <0.8（GPU 7，约 2 h）。
- 场景内同一声音不会出现两次（按 centroids 实时屏蔽）。

## 零重叠核验（`scripts/verify.py --stage 1` → `verify-stage1.json`，通过）

- 对照集：CV 24.0 ar dev/test、17.0 dev/test 的说话人，`asr_babble_bench@ar-v1-20261127` 的背景人声说话人；评测句用 build_manifests.norm 规整后比对。
- 每个版本引用的每句话都还原到源行再比对，测试集说话人行和测试句行全部为 0；没有被去掉的评测相似标签；身份核验和分离检查也全部通过。
- 第一次核验报了两项，都已处理：
  - 干扰池有 10 段“达到目标声纹阈值”：这是误报。builder 用原始余弦判断（≥0.7 丢弃），存盘时四舍五入到 4 位，所以存的 0.7 实际低于阈值。核验改为存盘值 > 阈值才算失败。
  - babble 的 `emilia2_not_kept` 有 296,791 条：这一项只适用于场景池（身份只覆盖 Emilia2 的一个样本），对 babble 不适用。换成通用检查“没有任何一句来自被去掉的评测相似标签”后，查出 babble 有 17 句来自那 3 个 CV 标签。builder 加了 `--exclude-speakers`（名单 `babble-exclude-speakers.txt`），用 `scripts/babble.sh` 重建；旧输出（2.0 GB）在 PR #335 合并后已删除。

## 给 71

- 干扰池里 CV 的占比为 0.169；CV 目标在所有场景池加单人记录中的记录数中位数为 1,110（33 名 CV 目标都用到了）。
- 71 已接受第一批进 stage 2（11-29）。保留计划：只做 es，即 common_voice_es@es-train-v1-20261108 抽 12k、mls_es@es-train-v1-20261108 抽 8k，exclude 用 eval_overlap@oal-text-v1-20261128 的两个名单（如果 11.17 的配比里已经有这两个版本，由 71 判断）。这一轮不做 pt：用户定的顺序是先阿语后葡语，pt 的保留计划跟 pt 那一轮一起给。

## 脚本

`scripts/`：`env.sh`、`build_stage1.sh`（场景池 + 1spk + babble 并行）、`scenes.sh`、`interference.sh`（GPU）、`babble.sh`（重建）、`ts_eval_isolation.py`、`verify.py`、`register_pools.py`（写 `catalog/ts_scene_pool_ar.yaml`，并追加干扰池条目）、`record_indexes.sh`（登记后逐个建 Lance 记录索引）。日志在 `logs/`。

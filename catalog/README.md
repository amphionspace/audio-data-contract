# 数据声明目录

本目录保存 YAML 数据声明。每个声明对应一个 `dataset_id + version`，记录语言、任务、划分、文件位置和处理来源。已登记的数据见[数据总览](../docs/datasets/data-overview.md)。

## 文件格式

每个文件是一个 YAML 列表，可以包含多个版本。新文件按数据集命名，如 `example.yaml`：

```yaml
- schema_version: dataset-catalog/2.0
  dataset_id: example
  version: '1.0'
  languages: [zh]
  tasks: [asr]
  artifacts:
    - name: train_supervisions
      kind: lhotse-supervisions
      root_alias: legacy_asr
      relative_path: example/manifests/supervisions_train.jsonl.gz
  splits:
    train:
      artifacts:
        supervisions: [train_supervisions]
      statistics:
        duration_hours: 12.5
```

每个 split 只有五个字段：

| 字段 | 含义 |
|---|---|
| `artifacts` | 必填。按用途列出产物名，如 `recordings`、`supervisions`、`cuts`、`records`、`audio_index`，值总是列表；每个名字都必须在 `artifacts` 中登记 |
| `group` | 可选。子划分所属的上级划分，如 `test` |
| `task` | 可选。该划分对应的任务，必须是 `tasks` 之一 |
| `statistics` | 可选。时长、条数等统计 |
| `provenance` | 可选。只作说明的附加信息 |

有标点和无标点版本分别登记为 `supervisions` 与 `punctuated_supervisions`（cuts 同理），清洗版本登记为 `clean_supervisions` / `clean_no_punc_supervisions`；读取方按用途选择，不靠文件名推断。代码中用 `resolve_split(catalog, dataset_id, version, split, role, roots)` 取得绝对路径。

`root_alias` 在本机 `roots.json` 中配置，`relative_path` 相对于该根目录。版本号、日期和数字样式的 ID 若表示字符串，需要加引号，如 `'1.0'`、`'2026-09-22'`。完整字段定义见 [dataset-catalog Schema](../src/audio_data_contract/schemas/dataset-catalog-2.0.json)。

`views/` 同样使用 YAML 列表；参见 [View 声明](../views/local_lhotse_views.yaml)和[数据组织规范](../docs/reference/data-organization.md)。样本清单和文件级索引仍使用 JSONL 或 JSONL.gz，Schema 与备份回执保留 JSON。

读取器加载目录顶层的 `.yaml`、`.yml`，也支持旧 `.jsonl` 声明，以便读取历史快照。同一数据版本只能登记一次。时长回填和注册脚本写入 YAML 时保留已有注释。

## 现有文件

部分文件沿用历史导入来源命名。按 `dataset_id + version` 查找数据，文件名不参与身份解析。

| 文件 | 实际内容 | 如何理解 |
|---|---|---|
| `icefall_base.yaml` | 从旧 Icefall 注册表导入的基础数据清单 | LibriSpeech、MLS、Common Voice 等数据的历史入口；数据本身不属于 Icefall |
| `icefall_runtime.yaml` | 当前 Icefall 使用的产物引用和参数快照 | 同一数据的消费配置，不是新增源语料；其中也保留了尚未独立迁移的远场数据事实 |
| `icefall_traffic_derived.yaml` | 源语料加交通噪声的派生版本 | 归入源数据集，不重复计总时长 |
| `icefall_v10_replay.yaml` | 训练数据混合和采样配方 | 属于训练配置，单独展示，不计为源数据集 |
| `open_audio_eval.yaml` | 评测程序使用的测试集入口、热词和退化版本 | 任务和产物可复用；评测入口不等于新的源数据 |
| `download_queue.yaml` | 待获取版本的下载来源、预期产物位置 | 不是下载进度文件，不能据此判断已下载、已校验或可训练 |
| `legacy_multilingual.yaml` | 历史多语言数据登记 | 包含部分时长、样本数和标点信息 |
| `local_lhotse_derived.yaml` | 本地清洗、标点、热词等派生清单 | Lhotse 是产物格式；血缘与任务通过协议字段表达 |
| `wenetspeech_weak.yaml` | WenetSpeech W 子集及其清洗版本 | 分别记录源数据与筛选证据 |
| `multilingual_multispeaker.yaml`、`alimeeting_far_raw.yaml` | 多语言、多说话人和会议源数据 | 包含来源、许可证、原始文件及已知质量问题 |
| `synthetic_asr*.yaml` | 合成语音的版本和质检产物 | 同一数据集的不同版本可能复用音频 |
| `local_lhotse_scan.json` | 历史扫描报告 | 不参与 catalog 加载 |
| `inventory/` | 文件级校验清单 | 用于追溯完整性，不作为额外数据集 |
| `backups/cos-20260914.json` | 数据版本、产物与 COS 快照的绑定 | 文件位置由云端验收回执解析，绑定不代表上传已完成；见 [COS 恢复说明](../docs/guides/cos-restore.md) |
| `backups/ab-noise.json` | 噪声和 RIR 数据集在 COS 上的目录镜像 | 校验通过后才记录，可直接 `ab pull`；见[噪声镜像说明](../docs/guides/noise-data-mirror.md) |
| `backups/ab-mirror.json` | 全部已登记数据目录在 COS 上的镜像 | 同步循环每轮写出实时记录，这里是它的快照；见[COS 镜像说明](../docs/guides/cos-mirror.md) |
| `librimix.yaml`、`aishellmix.yaml` | target-ASR 源快照与通用 AudioRecord 版本 | 包含训练、测试、音频索引及组合关系，见[读取说明](../docs/datasets/target-asr.md) |
| `sot_multispeaker_zh_en.yaml` | 1～5 人中英混音及独立时间戳版本 | 原版已完成，时间戳版正在准备；版本、状态和读取入口见[时间戳说明](../docs/datasets/sot-timestamps.md) |
| `cnceleb1.yaml`、`cnceleb2.yaml`、`3dspeaker.yaml`、`hi_mia.yaml`、`chime6.yaml` | 说话人源包声明与处理后的通用 AudioRecord 版本 | 源包校验见[下载说明](../docs/history/speaker-data-20260911.md)，已准备入口、音频索引和配对规则见[处理说明](../docs/datasets/speaker-preparation.md) |

## 总览的统计规则

- 同一 `dataset_id` 的版本合并展示；派生身份沿 `derived_from` 归入源数据。历史评测别名、单通道版本等没有完整血缘时，用 `provenance.dataset_family` 明确展示归属，不按文件名猜测，也不改变解析 ID。
- 旧版本已并入合并版本时，在 provenance 写 `superseded_by: <dataset_id>@<version>`。总览不再列出这些旧版本，但仍可按原 ID 和版本解析；引用的版本必须已登记。
- 不同语言子集保留独立条目，便于选数据。任务列取各已登记版本的并集，不表示每个版本都支持全部任务。
- `provenance.inventory_status=download_planned` 单列下载来源声明；它表示登记用途，不代替运行状态。下载、校验和准备进度由 `dataset-state` 表达。
- `provenance.inventory_category=training_mixture` 单列训练混合配方，不计为源数据集。
- 各版本时长单独展示，不跨版本相加。会议标注片段可能因重叠语音和多麦克风重复计时；参考表数字不当作当前文件实测值。

## 新增与更新

在对应数据集的 YAML 列表中添加新版本，保留已发布版本。修改声明不需要搬迁音频或重建样本清单。

常用字段：

| 信息 | 登记位置 |
|---|---|
| 一句话简介 | `provenance.summary`：总览“简介”列，不超过 30 字，说明数据是什么；同一数据集写在一个版本上即可，版本细节写进 `description` |
| COS 地址 | 备份快照和目录镜像读 `catalog/backups/*.json`；其他 COS 副本写 `provenance.cos_locations`，每项 `uri: cos://桶/路径/` 加 `content`：`files`（本版本文件的副本）或 `source`（版本所依据的原始数据） |
| 语言、支持任务 | `languages`、`tasks` |
| 当前版本时长 | 顶层 split 的 `statistics.duration_hours`，并用 `duration_basis` 说明计时对象 |
| 过滤前参考时长 | `statistics.hours_before_filter` |
| 历史外部参考时长 | `provenance.reference_duration`：`hours`、`basis`、`url`、表格行号及查阅时间 |
| 特性和注意事项 | `provenance.description`；外部来源保留 `description_source` |
| 时长范围标签 | `provenance.duration_label`，例如“单远场麦克风标注片段” |
| 自动清洗证据 | `recipe_parameters` 中的引擎、规则；split 的通过/拒绝统计；`provenance` 中的报告位置和落地状态 |

这些展示信息使用现有 `provenance` 扩展对象，不新增必填字段。

## 评测留出与来源键

评测集从训练语料里切出来时（例如 `ts_asr_real@v2` 用了 Emilia2 对话的 260 段录音），训练必须避开这些录音。派生数据（窗口、混音、重仿真）会给记录换新 ID，原始录音只留在某个字段里，所以靠记录 ID 排除容易漏。两项声明让它可检查：

- 评测数据集在顶层 `provenance.holdout` 声明留出的来源键。键清单登记成 `kind: source-keys` 的产物（一行一个 ID，带 `sha256`），`pattern` 可选，从每行取出要比较的部分：

  ```yaml
  provenance:
    holdout:
    - namespace: emilia2                    # 键所属的原始素材集合
      artifact: emilia2-holdout-recordings  # kind: source-keys
      pattern: '^[0-9a-f]{16}'              # 取 16 位来源 hash，同一来源的其他窗口一并留出
  ```

- 训练数据集在顶层（或某个 split 的）`provenance.source_keys` 声明记录的来源键在哪些字段。`fields` 是记录字段路径（`id`、`metadata.recording_id`、`audio_slots` 等）；不写 `pattern` 时字段值本身是键，写了则取字段文本里所有匹配，混音的每个音频槽都能读到。split 的声明整体替换数据集的声明：

  ```yaml
  provenance:
    source_keys:
    - namespace: emilia2
      fields: [metadata.recording_id, audio_slots]
      pattern: '(?<![0-9a-f])[0-9a-f]{16}(?![0-9a-f])'
  ```

  每条记录在每项声明下至少要取到一个键，取不到就报错，避免声明写错后检查静默失效。

两边按 `<namespace>:<键>` 比较。`audio-data-contract check-holdout catalog <dataset_id> <version> <split> --roots roots.json` 统计一个划分里有多少记录用到留出键，有重叠时退出码为 1。Python 侧用 `load_holdouts(catalog, roots)` 和 `record_source_keys(record, source_key_specs(spec, split))`；open-audio-llm 训练读取时据此自动去掉这些记录，不再需要逐个配置排除清单。两项声明放在 `provenance` 里，是因为旧版读取器会拒绝未知的顶层字段，但接受任何 `provenance`。
协议不包含任何训练框架专用字段；选用哪个声道、是否建模标点等读取策略由各训练项目自己决定。

## 评测隔离：同句检查

来源键只能查出同一段录音。同一句话换了人、换了录音（例如朗读语料在各划分之间复用提示句）就查不出来，要按文本比。登记含文本的新版本时，用 `scripts/eval_overlap/check_text.py` 查一遍。

规则同 `eval_overlap@oal-text-v1-20261128`：NFKC、转小写、去掉非字词字符后整句相同；中文参考至少 8 字，其他语言至少 6 词。

- **新训练版本**：和 amphion-eval 内置评测集的全部参考比，列出文本与评测参考相同的记录 ID。

  ```bash
  python scripts/eval_overlap/check_text.py train catalog <dataset_id> <version> --roots roots.json \
      --eval-sets <amphion-eval>/src/amphion_eval/defaults/eval-sets --out <运行目录>/eval-overlap
  ```

  有重合时：
  - 把名单作为 `record-id-list` 产物登记在同一版本里；
  - 在 `provenance` 写明条数和主要来自哪些评测集；
  - 名单由训练配方用作 `exclude_records`，不从版本里删记录。

  名单里的记录 ID 是 open-audio-llm 读取时匹配的写法：records 用原 `id`，由 lhotse supervisions 或 cuts 构建的划分用 `<dataset_id>@<version>:<split>:<supervision id>`。
- **新评测集**：和指定训练配置（`train:` 列表）里的来源比，列出句子在训练文本里出现过的测试记录 ID，用于单独报干净子集上的成绩。

  ```bash
  python scripts/eval_overlap/check_text.py eval catalog <dataset_id> <version> --split <split> --roots roots.json \
      --configs <训练配置>... --out <运行目录>/eval-overlap
  ```

按录音或视频来源才能发现的重合（同一视频切出的训练和测试片段等），用上一节的来源键声明；做不到时登记来源名单，先例是 `eval_overlap@source-v1-20261128`。

## 构造记录（`provenance.build`）

由脚本从其他数据造出来的版本（`provenance.sources` 列出了输入数据），要写清怎么造的，别人才能重造或照着给新语种造。目标说话人素材池、混音、带标点 / 热词 / 最终文本的派生版本都属于这一类。输入数据就是 `provenance.sources`，不重复写。

```yaml
provenance:
  sources: [emilia2@ar-train-v1-20261128, common_voice_ar@ar-train-v1-20261128]
  build:
    repo: https://github.com/amphionspace/audio-data-contract
    commit: 0123456789abcdef0123456789abcdef01234567   # 远端能取到的提交
    script: scripts/ts_robust/build_ts_scene_pool.py
    command: python scripts/ts_robust/build_ts_scene_pool.py --lang ar --mode near --count 60000 --seed 20261129 --roots roots.json
    seed: 20261129              # 脚本不抽随机数时写 null
    determinism: statistical    # exact：重跑逐字节一致；statistical：条数、QC 统计一致，内容不保证逐字节一致（如用到 GPU 声纹）
    params_file: {path: datasets/ts_scene_pool/versions/ar-near-20261129/params.json, sha256: …}   # 可选
    qc: datasets/ts_scene_pool/versions/ar-near-20261129/qc.json   # 可选
    note: …                     # 可选：命令以外的手工步骤
```

| 字段 | 必填 | 说明 |
|---|---|---|
| `repo`、`commit` | 是 | 脚本所在仓库和 40 位提交号；提交要推到远端 |
| `script` | 是 | 主脚本在仓库里的路径 |
| `command` | 是 | 完整命令；本机路径用 `roots.json` 的根目录别名或相对路径写 |
| `seed` | 是 | 随机种子；不抽随机数写 `null` |
| `determinism` | 是 | `exact` 或 `statistical` |
| `params_file`、`qc`、`note` | 否 | 参数文件（带 `sha256`）、QC 报告位置、补充说明 |
| `origin` | 否 | `recorded`（登记时记下的实际命令，默认）或 `reconstructed`（事后按脚本、运行记录和登记说明推定，没有留存原始命令） |
| `evidence` | 否 | 推定依据列表：提交、文件路径、运行记录（`scripts/run_records/`） |

`check-registration` 检查 `build` 的格式；派生版本没写 `build` 时给出 warning，加 `--require-build` 则当作错误。新登记的派生版本应带上 `build`；已登记的版本被训练配方引用时补写（Flow「训练配方」登记前要求每个被引用的派生版本都有 `build`）。

## 登记检查

登记新版本时，在能访问数据的机器上运行 `audio-data-contract check-registration catalog <dataset_id> <version> --roots roots.json`。它检查：`audio-index` 中出现的每个 `root_alias` 都已在 `roots.json` 配置；每个索引按固定种子抽样 `--sample` 条（默认 20），确认文件存在且能读到头部；声明了 `sha256` 或 `metadata.tree_sha256` 的产物校验值一致。有问题时逐条列出并以非零状态退出。只检查当次新增的版本，必须指定数据集和版本。

`check-dangling` 对所有未停用版本做同样的存在性检查（不校验哈希），用于清理数据后确认没有索引指向空地址；删除或移动已登记数据前必须按[固定流程](../docs/guides/retire-data.md)先跑 `find-dependents`、停用或替换依赖方。

修改 catalog（含 `backups/`）后运行 `audio-data-contract generate-overview`，同步 `docs/datasets/data-overview.md`、版本明细 `data-versions.md` 及同目录 `assets/` 下的两张 SVG 图。`--check` 同时校验这些 Markdown 和图表，缺失或过期都会失败。

Top 20 每个数据集只取最大的单项完整版本登记、参考或估算时长，不累加版本，不纳入部分划分和过滤前时长；覆盖图按“至少一个版本有完整登记 / 仅参考、估算或部分时长 / 未登记”互斥分类。两图均排除下载来源声明和训练混合配方。

# 数据声明目录

本目录保存 YAML 数据声明。每个声明对应一个 `dataset_id + version`，记录语言、任务、划分、文件位置和处理来源。已登记的数据见[数据总览](../docs/datasets/data-overview.md)。

## 写法

字段以 [dataset-catalog Schema](../src/audio_data_contract/schemas/dataset-catalog-2.0.json) 为准，写法参照同类数据集的现有声明；`validate-catalog`、`generate-overview --check` 和测试会拒绝格式错误。检查不了的约定只有这几条：

- 清洗、标点、热词等处理结果登记为源 `dataset_id` 的新版本，`derived_from` 指向父版本；已发布版本不改写。
- 声明里只写 `root_alias` 加相对路径，别名在本机 `roots.json` 配置。
- `provenance.inventory_status: download_planned` 只表示计划下载，不代表文件已在；时长写在顶层 split 的 `statistics.duration_hours`，并用 `duration_basis` 说明计时对象。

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

按整句比较。先做 NFKC、转小写、去掉非字词字符，阿拉伯文另去延长符、变音符，合并常见字形和数字写法。中文和日文等含 CJK 字符的参考仍至少 8 字，其他参考只要规整后非空就检查，包括单词短句。旧版 `eval_overlap@oal-text-v1-20261128` 按 6 词筛选，沿用旧名单时应补查。规整只用于隔离，不改写原稿。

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

## 来源声明（五项必填）

每个版本都要写明音频怎么来的、文本怎么来的、说话人从哪来、有没有人听过、允许做什么。起因是交付线复盘（open-audio-llm 任务 42）：拼接朗读句被当成真实对话训练，“人工终版文本”被当成合格证，模拟评测被当成产品结论。

```yaml
provenance:
  audio_construction: real_recording     # 版本里有几种构造就写成列表
  text_source: human
  speaker_source: corpus_labels
  listening: {status: sampled, coverage: 0.02, records: [<听审记录文件或链接>]}
  allowed_uses: [train, model_selection]
```

| 字段 | 取值 |
|---|---|
| `audio_construction` | `real_recording` 真实录音（原样或按句切分）；`real_conversation` 真实多人对话录音，或按其时间线切的窗口；`concatenated` 把不同录音 / 句子拼在一起（如拼接朗读“对话”）；`tts` TTS 或其他模型生成的语音（含声音转换）；`simulated_mix` 真实语音叠加噪声、混响、他人语音、设备通道等模拟（在线或离线）；`unknown` |
| `text_source` | `human` 人工转写；`human_final` 人工转写经规则加工的终版；`machine` 机器转写（含多引擎一致）；`model_output` 其他模型写的或改写的文字（LLM、交付模型输出）；`tts_script` 合成用的稿件；`none` 没有文本；`unknown` |
| `speaker_source` | 可信：`corpus_labels` 发布方标注、`human_verified` 人工听审确定、`construction` 生成器放进去的说话人；不可信：`model_inferred` 说话人分离或声纹聚类、`unknown`；`none` 没有说话人维度 |
| `listening` | `status`：`none` 没听过、`sampled` 抽听过、`full` 全听过、`unknown`。`sampled` 要写 `coverage`（0–1 之间的比例）和 `records`（听审记录），`full` 要写 `records` |
| `allowed_uses` | `train` 训练、`model_selection` 选模、`external_evaluation` 对外评测（对外报告、交付验收）、`internal_diagnosis` 只作内部定位（不能和其他用途同写） |

某个 split 不同时，在这个 split 的 `provenance` 里写要改的几项，覆盖数据集级的值。

`validate-catalog`、`check-registration` 和测试会拒绝：

- 缺任何一项，或取值不在上表里；
- 机器、模型或未知文本标成人工：`text_source` 写 `human` / `human_final`，但 `derived_from` 和 `provenance.sources` 里登记过的父版本都没有人工文本（除非 `listening.status: full`，即人工逐条转写过）；TTS 音频标成人工文本；
- 拼接或 TTS 构造标成真实：`real_conversation` 的父版本都不是真实对话、`real_recording` 的父版本都不是真实录音；`provenance.synthetic: full` 却写了真实构造，`synthetic: none` 却写了拼接 / TTS / 模拟混音；
- 全合成（`synthetic: full`，或构造全是拼接 / TTS / 模拟混音）却允许 `external_evaluation`。

父版本只按 `id@version` 或 `id@version:split` 写法的条目查；父版本没声明时按 `unknown` 算，派生版本就不能声明人工文本或真实音频，要先给父版本补上。

**记录层**：记录的 `labels.reference_kind` 用 `text_source` 的取值（旧写法 `human_speaker_machine_text`、`machine_two_of_three` 按 `machine`；`machine_official_lexicon_aligned`（说话人照念的指令词按术语表自动对齐，没人核过）也按 `machine`，所以 `machine` 不只是 ASR 输出，泛指没经人工核验的自动参考；`tts_text` 按 `tts_script`，`delivered_model_output` 按 `model_output`）。不写的按 `unknown`，不默认人工。`check-registration` 逐条读 `records`，记录的来源不在该 split 的 `text_source` 里就报错。

**存量版本**：这几项出现之前登记的版本列在 [`provenance-undeclared.txt`](provenance-undeclared.txt)，读取时五项都是未知。清单只减不增：新登记必须写全；给旧版本补声明时同时删掉它那一行。

**读取**：`provenance_of(catalog, dataset_id, version, split=None)` 返回五项（缺的按未知）和 `training_risks()`，命令行是 `audio-data-contract provenance catalog <dataset_id> <version> [--split <split>]`。`training_risks()` 列出交付训练用之前要另行声明的风险：`undeclared`、`unknown_audio`、`synthetic_audio`、`unknown_text`、`machine_text`、`tts_text`、`unknown_speaker`、`model_speaker`、`not_for_training`。

## 登记检查

登记新版本时，在能访问数据的机器上运行 `audio-data-contract check-registration catalog <dataset_id> <version> --roots roots.json`。CI 没有数据，这一步只能在数据机器上做；检查项见 `--help`。

`check-dangling` 对所有未停用版本做同样的存在性检查（不校验哈希），用于清理数据后确认没有索引指向空地址；删除或移动已登记数据：先在数据机器上跑 `find-dependents --roots`（会扫描 audio-index 的每一行），确认替代版本里确实是同一份内容（不能只凭名字），再给不能继续读的版本写 `provenance.retired`（`date`、`reason`，确有同内容替代时才写 `superseded_by`）；合入后再动文件，最后跑 `check-dangling`。

修改 catalog（含 `backups/`）后运行 `audio-data-contract generate-overview`，同步 `docs/datasets/data-overview.md`、版本明细 `data-versions.md` 及同目录 `assets/` 下的两张 SVG 图。`--check` 同时校验这些 Markdown 和图表，缺失或过期都会失败。

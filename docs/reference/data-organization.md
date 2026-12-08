# 音频数据组织规范

同一数据集经过清洗、标点恢复、热词提取等处理会产生多份 manifest。本仓库用三类对象表达身份和血缘；下游只认 View ID 和版本，不保存绝对路径，不拼 `_clean`/`_hotwords` 文件名，也不自行解释变换顺序。

- **Dataset**（`catalog/*.yaml`）：不可变的源数据和物理产物。`dataset_id` 只表示来源，带变换后缀的新 ID 会被测试拒绝；现有 `_clean`/`_hotwords` ID 是兼容遗留。
- **Layer**：按记录 ID 的一次可复现变换，写 `AudioRecord` 规范字段（`target`、`hotwords`、`metadata.*`、`labels.*`、`$membership`）。两个 Layer 写同一字段时，后者必须声明 `overrides`，否则校验器拒绝。
- **View**（`views/*.yaml`）：源 Dataset 按顺序套上 Layer 得到的逻辑版本，用 `resolve-view` 解析。`lineage_status` 为 `exact`（全部可追溯）或 `inferred`（从历史文件推断，只用于迁移旧数据）；新流水线必须登记为 `exact`。

发布：任务只写 `work/<run-id>`；校验（gzip 完整可读，大小、SHA-256、记录数一致，记录 ID 唯一，计数守恒）通过后先原子发布文件，最后发布 catalog 和 view。已发布的 source、layers、views 不原地修改，半成品留在 `quarantine`，不进 catalog。

字段定义见 [schemas](../../src/audio_data_contract/schemas/)，校验逻辑见 `src/audio_data_contract/views.py` 和 `layers.py`；评测留出见[数据声明目录](../../catalog/README.md#评测留出与来源键)。

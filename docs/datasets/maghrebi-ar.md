# 北非阿语候选集

`maghrebi_ar@ar-cohere-batch1-20261230` 在 `aidc_data` 下的 `datasets/maghrebi_ar/versions/ar-cohere-batch1-20261230/` 保存 `state.json`、`candidates.jsonl` 和候选清单指向的 FLAC。原始训练源为 DarijaDz、MGB-5、MauriAI 和 ADI17。清单逐条记录原始版本和定位信息。16,320 段共 45.00312 小时，其中 ADI17 的 4,123 段无原稿。

该版本仅供内部质检。`preparation_status=building`，`training_ready=false`，无训练划分。`downloaded` 指候选录音已就位。重标后需复核方言与混语，并用新转写和原参考重新排查留出重叠。

以登记的 `provenance.build.commit` 下 `docs/maghrebi-batch.md` 为构建依据。在仓库根目录复查冻结内容，命令只读。

```bash
export AMPHIONDATA_BATCH=/workspace/data/datasets/maghrebi_ar/versions/ar-cohere-batch1-20261230
export INPUT_SHA256=10d4692aa62bbde6ea2a087a7a4e331764a917a8dc31aaf61fe35757065ae6a6
python scripts/af941_ar_cohere/maghrebi_state.py check
audio-data-contract check-registration catalog maghrebi_ar ar-cohere-batch1-20261230 --require-build --roots /workspace/data/registry/roots.json
```

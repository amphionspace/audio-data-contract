# Full-Duplex-Bench 公开留出集

`full_duplex_bench@hf-800e9b2d5493` 来自 `zhaochenyang20/full-duplex-bench` 的七个公开压缩包。仅允许内部诊断，禁止训练与再分发。ICC 沿用上游原始条款，另六包按 MIT 标注。未包含受限 CANDOR 内容。

所有路径相对 `aidc_data`，共同前缀为 `datasets/full_duplex_bench/versions/hf-800e9b2d5493/`。`archives/` 保存 ZIP，`audio/` 保存原始 WAV。`provenance.manifest_sha256` 标识迁移前的冻结输入。`portable_manifest` 指向改用 `root_alias` 和 `relative_path` 的 `fdb.jsonl`，其摘要单独登记。`records` 的 `target` 是原始 `ref` JSON，音频按 `cut_id` 连接 `audio_index`。`records_lance` 是七个划分共享的派生索引。

v1.0 共 392 题，每题一条输入。v1.5 共 498 题，每题的 `input` 和 `clean_input` 用 `metadata.case_id` 配对。`user_backchannel` 包实有 98 题。累计 890 题、1,388 条 WAV，逐条按帧数除以采样率合计 6.142373 小时，含对照音频。

`full_duplex_bench_case` 与 `wav_sha256` 分别留出 890 个题号和 1,388 个音频摘要。训练侧需接入同一组留出键，另查转码和切段。评测集自身应全量命中。可运行以下命令检查登记和所有索引行。

```bash
audio-data-contract check-registration catalog full_duplex_bench hf-800e9b2d5493 --roots /workspace/data/registry/roots.json --sample 1388 --require-build --require-record-index
```

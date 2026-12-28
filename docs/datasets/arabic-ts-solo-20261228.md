# 阿语普通识别选集与单人冷启动诊断

普通 ASR 单独取 2,689 条，去重 2.62452 小时。`ts_scene_pool@ar-solo-verified-v1-20261228:ar` 整版仅限 `internal_diagnosis`，包括排除重合后的 1,001 对。两者共用 1,107 段原录，时长不能相加。

## 来源核验

`common_voice_ar@legacy:train` 是迁移清单。录音路径指向 CV24，现有材料无法确认 CV24 官方分表。下表按文件名、语种、说话人标签和原稿对照 `common_voice_ar@hf-8262c16bf297` 的 CV17 分表，统计去重录音。跨版本匹配不证明波形相同。

| 范围 | train.tsv | other.tsv | dev.tsv | test.tsv | 仅 validated.tsv |
|---|---:|---:|---:|---:|---:|
| 迁移版 train | 28,073 | 207 | 588 | 0 | 2 |
| 普通 ASR 正选 | 2,689 | 0 | 0 | 0 | 0 |
| 单人诊断净集 | 2,986 | 17 | 0 | 0 | 0 |

普通 ASR 沿用朗读原稿。历史投票优先组有 2,722 条，与原排除名单重合 12 条，补查 MASC 原生 validation 和 test 同句后另排除 21 条。净集每条在 CV17 均有至少两票赞成且无反对票。投票和模型核对都不能替代逐词听审，也不能据此判定说话人身份。

## 单独读取普通 ASR

设置 `AUDIO_DATA_ROOTS_FILE` 指向本机根目录映射。在与数据盘布局匹配的 ADC 目录中运行以下命令。两份名单均使用带版本和划分前缀的记录键。

```bash
set -euo pipefail
version=ar-holdout-v1-20261228
audio-data-contract check-registration catalog common_voice_ar "$version" --require-build
include_records=$(audio-data-contract resolve catalog common_voice_ar "$version" include-priority)
exclude_records=$(audio-data-contract resolve catalog common_voice_ar "$version" exclude-legacy)
LC_ALL=C comm -23 "$include_records" "$exclude_records" | wc -l
```

配方只选 `common_voice_ar@legacy:train`，任务为 `asr`，将两个变量解析到的文件分别传给同名字段。`include_records` 必填。仅排除 5,326 条会留下正选范围以外的记录。名单版自身没有音频划分。复放依赖已登记的冻结名单，按 `expected_bytes` 和 `sha256` 验证后，读取结果应与正选名单完全一致。

## 单人诊断限制

原表 1,029 对，每对两条记录共用查询，分别配同标签和异标签注册音。保留早期去空格同句排除的 1 对。补入短句并归一阿语变音和字形后，余下 1,028 对在 37 个开放 ASR 划分的 254,784 条规整参考中没有命中。另查 `masc@hf-cb7f1f0618bd` 的 validation 和 test 共 37,527 段，注册音和查询音任一同句都排除整对，新增排除 27 对。用同版 `ar-exclude-records` 一次排除全部 56 条记录。封存材料未参与检查。

诊断净集共 2,002 条记录。查询去重 0.94873 小时，含注册音去重 3.06357 小时。匹配 `other.tsv` 的 17 段包括 3 段查询、5 段正例注册音和 9 段负例注册音。三段查询各引用两次，合计 20 次引用，涉及 16 对。整版禁止训练。声纹和盲转仅作核对，空答按配对规则生成，未核实真人身份、重叠语音或远场空答。

## 其他版本的隔离

`eval-recordings` 和 `sentence-recordings` 分别保存 20,717 个开发测试原录键和 5,616 个训练侧同句或旧排除键。`exclude-ar-train` 的 451 条仅用于 `common_voice_ar@ar-train-v1-20261128:train`，须与原排除取并集。历史场景按 `exclude-ts-*` 的 `metadata.applies_to` 分版追加排除，未命中也不构成放行依据。

`common_voice_ar` 和 `fleurs_ar` 的 `ar-train-v1-20261128` 均保留 `unknown_text`。`librispeech@train-punc-v1-20261102-final-v1-20261120` 使用书稿对齐、模型标点及原稿回退，保留 `unknown_text` 和 `machine_text`。三份成品的来源声明仅覆盖普通 ASR。

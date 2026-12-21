# Common Voice 中英文热词检索训练与调参

`common_voice_{zh,en}/hotword-retrieval@retrieval-v1-20261221` 分别解析到 `common_voice_{zh,en}@retrieval-v1-20261221`。两个版本都只含 `train` 与 `dev`。原始音频路径、说话人标识、文本和热词来自 AIDC 现有 `commonvoice_{zh,en}_hotwords@hotwords-v1-20260805`。源登记未证明录音构造、文本生产方式或听审覆盖率，新版本保留这些字段为 `unknown`。限定内部训练和模型选择。

| 语言 | 训练句数 | 训练时长（小时） | 调参句数 | 调参时长（小时） | 原始 train 条数 |
| --- | ---: | ---: | ---: | ---: | ---: |
| zh | 26,929 | 39.10 | 2,069 | 2.71 | 29,560 |
| en | 1,085,458 | 1,717.55 | 53,636 | 84.04 | 1,143,276 |

## 切分

RAG-ASR 的 `src/rag_asr/utility_data.py` 同时处理两种语言，命令见该仓库 `docs/UTILITY_DATA.md`。按顺序执行以下规则，统计每条记录首个命中的原因。

1. 英文必须通过质检，中文保留缺少 `clean` 字段的旧训练样本。去掉质检未通过或归一化后为空的句子，共英文 1,127 条。
2. 留出两种语言的完整原始 `test`。按录音 ID 或说话人排除中文 499 条、英文 1,716 条。再排除与测试文本同句的英文 173 条，和 M2 交接名单的 ID 摘要一致。归一化采用 NFKC、casefold，只保留字母和数字。
3. 排除其他评测参考同句的剩余中文 63 条、英文 1,083 条。源名单保留在 `source_overlap.txt`，使用原版本 ID。新划分已应用该名单。
4. 对 `AF-980/v1/<speaker>` 计算 SHA-256。摘要前 8 字节按大端无符号整数取模 20，余数 0 的说话人进入调参候选。排除与其余训练样本同句的英文调参候选 83 条。清单生成时核对录音对应关系和跨划分音频文件名。

## 读取与索引

训练和打标使用 Lhotse 清单，监督记录的 `custom.hotwords` 包含本句标注。Lance 索引供筛选、定位及分片，Lhotse 输入的自定义字段仍需从源清单读取。按[记录索引指南](../guides/record-index.md)在新版本目录生成索引，用 `check-registration --require-record-index` 检查行数和抽样音频。每种语言的两个划分共用一份索引，查询时指定 `split`。

重建时用 AIDC 的 `datasets.yaml`。迁移时改写了音频路径，构建脚本用 `SOURCE_SHA256` 校验两种语言共 8 份源清单。2026-12-21 在独立目录重建，逐文件核对了训练与调参清单、排除名单和 QC 报告，12 个文件均与 AIDC 上的产物逐字节一致。索引单独生成与校验。

## 评测同句检查

2026-12-21 使用 `ae eval-sets sync` 获取团队登记，按 `ae eval-sets check` 的仓库对照范围取 210 个版本。包含 `amphion-eval` 提交 `ddac371` 以外的四个团队版本及本次登记的 `asr/cv-hotword-retrieval@v1-20261221`。不含 EvalHub 单独维护的登记。`EVAL_SETS` 指向该快照，`CATALOG` 是 AIDC 的注册表副本，补入本仓库 `f54ed10` 的 `librimix_test.yaml`、`librispeechmix.yaml` 和 `0003818` 的 `hotword_bench@gsb-vd-v1-20261209` 声明。未改动共享注册表。

```bash
for lang in zh en; do
  python scripts/eval_overlap/check_text.py train "$CATALOG" \
    "commonvoice_${lang}_hotwords" hotwords-v1-20260805 --split train \
    --roots /workspace/data/registry/roots.json --eval-sets "$EVAL_SETS" --out "$OUT" --workers 4
done
```

4,316 个源划分中读到 4,282 个，共 492,492 条不同参考。另有 34 个 `contract-v1-20261113` 划分缺少目录声明。AmphionEval 的 `docs/eval-sets.md` 说明这批切片由既有清单转换，未直接核验该转换版本。源训练名单命中中文 63 条、英文 1,211 条，部分已因其他规则排除。两个 `source_overlap.txt` 的摘要均写入登记和构建脚本。新增评测参考导致名单变化时，重新核验后另发数据版本。

使用相同快照对最终 `common_voice_{zh,en}@retrieval-v1-20261221` 重跑 `check_text.py train`，不指定 `--split`。中文和英文的 `train`、`dev` 四个划分在上述可读范围内均命中 0 条。反向使用 `check_text.py eval` 检查两个源 `test`，满足工具长度条件的中文 8,909 句、英文 14,279 句均未在新训练清单中出现。对这两个测试集，构建脚本另外对包括短句在内的所有原始测试样本做隔离。

AmphionEval 的 `asr/cv-hotword-retrieval-dev@v1-20261221` 仅引用两个 `dev`，限定内部选模。`asr/cv-hotword-retrieval@v1-20261221` 仅引用旧版 `test` 中通过原始质检的记录。原始音频继续使用已有备份，新版本目录的清单、质检、排除名单和索引已按完整相对路径镜像，二次 `ab push --dry-run` 无待传或冲突文件。

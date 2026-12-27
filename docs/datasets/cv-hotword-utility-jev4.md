# Common Voice 四候选训练干预

`common_voice_{zh,en}@utility-jev4-v1-20261223:train` 只用于内部训练研究。复用[前 50 词试验](cv-hotword-utility-top50.md)每种语言的 320 个录音 ID，按 `source` 和 `id` 从 `retrieval-v1-20261221:train` 取原始录音与转写。未增加音频时长。旧初稿、`missed`、开发集及验收集均未参与构造。继承[来源与隔离限制](cv-hotword-retrieval.md)。Gemma v3 曾用每种语言各 2,000 句测试录音验证。上游 Jev 权重标记为 `cc-by-nc-sa-4.0`。

| 语种 | 完整录音 | 其中无热词 | 替换不齐整句排除 | 候选数 | 空提示和单词请求 | 替换请求 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 中文 | 315 | 64 | 5 | 1,260 | 1,600 | 2,520 |
| 英文 | 319 | 64 | 1 | 1,276 | 1,600 | 2,552 |

`interventions.jsonl.gz` 每行一条录音，包含原热词标注、空提示条件和四个候选。每个候选有词、19 维证据、合并后的 logit、单词提示及两个替换条件。各条件保留 `ae` 返回的替换、删除、插入数与服务输入 token 数。原标注供核对。机器标签未经人工复核。

## 复现

1. 校验 `builder` 摘要。在隔离目录准备 RAG-ASR `415439c19c127c0f70202b46e2e85409c19c457f` 和登记中的 AmphionEval 基线，按 `build.tar.gz` 还原本次插桩和输入 token 记录。快照的 `run.sh` 保留实际参数，目录按当前机器调整。用 `rag_asr.utility_interventions sample` 准备训练输入，校验来源和摘要。
2. 使用冻结的 Gemma v3 和 Jev 980。用 `ae open-audio-llm hotword-retrieve` 获取不设门限的前四个候选，`hotword-audit` 复核。`rag_asr.utility_interventions real` 构造空提示与四个单词条件。用 `build.command` 在 `AmphionASR-1.7B@ar-r7-confgate-20261205` 上解码，MTP 关闭。保留交付包原始分词配置及其正则警告。
3. `rag_asr.utility_interventions donor` 按单词相对空提示增加的实际 token 数分组。用种子 9804 为每个候选从另外两位说话人取两个词，排除原四词、本句转写内的词及本句已用的替换词。两个阶段分别以种子 9805 打乱请求。再次用 `ae` 解码替换组。全部 8,272 次请求成功。
4. 使用快照中的 `final/rag_asr/utility_interventions.py` 和 `build-skip.py` 核对词表、模型、映射、候选次序、参考、编辑数和 token 数后打包。GPU 解码具有批次波动，重跑不保证逐字节一致。换教师或候选后另登记版本。

```bash
audio-data-contract check-registration catalog/cv_hotword_utility_jev4.yaml common_voice_zh utility-jev4-v1-20261223 --roots roots.json --require-build
audio-data-contract check-registration catalog/cv_hotword_utility_jev4.yaml common_voice_en utility-jev4-v1-20261223 --roots roots.json --require-build
```

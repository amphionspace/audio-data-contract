# 训练文本终版 text-final-v1（2026-11-20）

用户要求（2026-11-20）：之前做过好几轮文本修正（标点、说字写法、中英写法等），要有一个规范的终版。

## 做法

- 规范：audio-data-contract `docs/reference/training-text.md`，把各轮规则合成一份。
- 范围：交付配方 v7set34（`open-audio-llm-ts-robust/runs/ts-robust-acp-20261015/configs/train-data-v7set34.yaml`）的
  `train` 列表里，74 个训练文本来源（数据集 + 版本）。西语、葡语下一轮再做。
- 版本名：`<配方原来用的版本>-final-v1-20261120`。
- 构建：audio-data-contract `scripts/text_final/build.py`。
  1. 每个来源沿修正链找到最深的已登记版本作为起点：`-ctxclean-20261110` 说字写法、`-zhenfix-20261117` 字母连写、
     `-zhenfix-20261119` WenetSpeech 英文写回。
  2. 对配方实际训练的划分里的文本文件补齐字母连写（zhen-fix-v1）。字母连写当时只给改动最多的 10 个来源建了版本，
     其余来源约 330 条没改。
  3. 规则没有改动的文本文件引用原路径，不复制；改了的写到 `<终版目录>/text/<产物名>.jsonl.gz`。
  4. 录音清单、音频和其他划分引用起点版本；每个终版重建 Lance 记录索引，因为索引里记着版本名。
  5. 顺带统计规则 5（汉字和英文之间有空格）、规则 7（非语音标记）的现状，只报告，不修。
- 拿不准的英文写成汉字（约 1 万条）不改：三个音频大模型校准都不合格，见 `zhen-fix-20261117/README.md` 最后一节。

## 进度

- 占位：PR #278（74 个终版，dataset-state，building）。
- 构建：74 个终版（build.log、review/build-summary.json）。字母连写补改 213 条，重写 10 个文本文件，其余引用原文件。
  空格（规则 5）141,704 行、非语音标记（规则 7）77 行，只统计，见规范“没有执行或只部分执行的”。
- 记录索引：68 个终版重建 Lance 记录索引（scripts/build_indexes.py，logs/index-*.log，全部 exit=0，约 3 小时 20 分）；
  另外 6 个的起点版本本来就没有索引。
- 被取代：scripts/mark_superseded.py 给 74 个旧版本（配方原版本和中间的 ctxclean/zhenfix 版本）写 superseded_by，
  总览把它们并到终版名下；底层原始数据集版本不动。
- 配方对照：train-data-v7set34-final.yaml，110 条 train 条目换成终版，只改版本名，权重不变（scripts/make_recipe.py）。
- 登记检查：74 个全部 ok（check-final.log）。chime6 终版照抄了起点登记里 duration_distribution 的 record_count: 1
  （文件是 JSON 对象），检查不通过，终版去掉该字段；起点 chime6@turn-taking-20261014 同样问题，未改。
- 正式登记：PR #280（merge 5e20079）已合并，注册表已同步（/workspace/data/migration/registry-sync-20261120-text-final-register/）。
- 待办：训练侧用 train-data-v7set34-final.yaml 切换配方；西语、葡语下一轮。
- 补标（PR #281，merge 6ec3354，已同步注册表）：配方里 10 个原始版本的终版文本有变，补写 superseded_by；文本相同的 10 个不标。
  上下文纠偏线的配置按 superseded_by 找要换的版本时漏了其中 7 个，才发现。vitw 终版 summary 改回数据集说明。
  注册表 amphionasr_v4.yaml / datasets.yaml 与 main 不同，只插入标记行（registry-sync-20261120-text-final-supersede-base/）。
- 下游（2026-11-20）：open-audio-llm 两个会话都不负责 ts-robust/v7set34，已训练的保持旧版本，新训练用终版；
  ts-robust 配方待负责人切换。icefall 建议暂不换，下次从头预训练时在无标点版本上补做 ctxclean、英文写回、字母连写，待用户定。
- icefall（2026-11-21）：用户决定留到下一次从头预训练再换。届时给 wenetspeech（v3-firered L_clean）和 police_asr_unified（v1-20261009）
  做无标点派生版本（ctxclean、英文写回、字母连写，去掉终版删掉的分段），并登记新的 icefall 视图。警务微调 v2（ACP pt-dq9uy4z8）仍用 icefall-20260908 原文本。
- 规范补充（PR #282）：从 Lhotse cut 构建的来源（如 wenetspeech_clean）记录 ID 带版本号，旧版本的 include/exclude 名单切终版要改写前缀；v7set34 不受影响。

## 2026-11-21：open-audio-llm 全部切到终版

用户要求 open-audio-llm 的所有任务都用终版文本（icefall 不在内，等下一次从头预训练）。

- ts-robust / v7set34：7f 会话在 runs/ts-robust-acp-20261015/configs/ 旁边新增 *-final-v1.yaml（v7set34、v96、v97、v98），数据预检全部通过。
- ts-overlap（7f）、上下文纠偏（7c）：新任务都用终版，已训完的实验按历史保留。
- context_correction_synth_zh 三个版本：规则没有改动，原版本即终版（ctxsynth/：扫描 0 命中）；
  train-v1 / ts-twins 约 2.2% 句子无标点，由 7c 在下一版合成数据里补。
- 西语 es-v1（es/）：PR #285 占位、#286 正式登记，12 个终版。cv27 按 27.0 tsv 恢复原句并规整 980,450 句；
  旧写法 á/é/ó→a/e/o（MLS 为主）；7 个记录索引重建；12 个原版本写 superseded_by；注册表已同步。
- 葡语：用户定原版本即终版；MLS 葡语改革前旧正字法记入规范"没有执行"（PR #287）。
- icefall：icefall/build_icefall.py 已写好未运行（70 个 icefall-20260908 条目、wenetspeech 分 4 类去段计数、train 改动来源清单），
  下一次预训练时用。

## 2026-11-23：终版 v2（空格规则 + 三个朗读语料）

7f 会话转来、用户确认的需求：中英终版补做规则 5（空格），并给 AISHELL-1、AISHELL-3、MagicData 朗读集建终版，供 7f 重叠仿真器用。

- 命名 `<配方原版本>-final-v2-20261123`；只给有改动的来源建 v2，没改动的 v1 继续用。脚本 adc 仓库 scripts/text_final/build_v2.py。
- 规则 5（中英规范编号；训练文本规范表里是规则 7）只作用于含汉字的文本：先合并连续空白，再去掉紧挨汉字和全角符号的空格，然后补一遍 zhen-fix R1；
  场景 targets 文本和热词列表同步改。纯英文句子不动（csd 英文场景池混用全角句号，第一版扫描误改，改为只看含汉字的文本）。
- 扫描 v2/scan-rule5.json、scan.json；抽样 v2/review/；构建 v2/build.log，产出 v2/text_final_v2.yaml（30 个）。
  空格 178,837 行（Emilia2 三个来源约 15.3 万、警务 15,371）、标点 756,837 行（三个朗读语料）、R1 9 行。
- 朗读语料只做 train：aishell 套 punc-written-v1-20261029、magicdata 套 punc-written-v1-20261102；
  aishell3 没有标点版本，本次在本机 0 号卡跑 punc-student-v1（v2/aishell3-punc/，与同事任务共卡，服务用完即停），
  63,262 条逐条回读通过，模型改字 29 条按字对齐搬回，补句末 。16 条；问号每百字 1.04（语音助手式提问多，抽查 25 条都是真问句）。
- 记录索引：scripts/build_indexes.py catalog/text_final_v2.yaml（23 个）+ 三个朗读语料，全部 exit=0，约 2 小时 5 分（v2/build_indexes.log）。
- 被取代：scripts/mark_superseded_v2.py 给 27 个 v1 终版插入 superseded_by（文本插入，不整份重写）。
- 登记检查：v2/check-final.log（31 个 ok，3 个无索引来源只有警告）。占位 PR #292；正式 PR #295（merge f7eb32e），注册表已同步（registry-sync-20261123-text-final-v2-register/）。已通知 7f、7c。

- 下游（2026-11-23）：7f 已接上 v2（映射脚本读全部 text_final_v*.yaml 沿 superseded_by 取最新；重叠模拟器说话人池预检通过：aishell3 142 人、kespeech+magicdata+aishell2 26,103 人、aishell 340 人，55 种场景可生成）。ts-robust 正式配方切 v2 时先改写 Lhotse 来源 include/exclude 前缀。

## 2026-11-24：终版 v3（fleurs_zh 拉丁文括注，issue #299）

open-audio-llm-1c 转来、用户在 issue #299（boxpkaka 发布）要求交给数据侧：fleurs_zh 训练文本的“孙德尔本斯（Sundarbans）”这类括注朗读人多数没读，
11.17 交付包在 FLEURS 中文 test 上凭空输出括注 49/945 条（原版 Qwen3-ASR 11 条），CER 4.10，删掉输出里的括注 3.04。

- 范围：括号里有拉丁字母、没有汉字的括注（规范规则 8）。fleurs_zh train 3,246 条里 399 条、559 处（另有括号里夹汉字的 7 种 12 处不改）。
- 判定（v3/decide.py → decisions.json，按录音逐处；FLEURS 每句约 3 人读，读法不同）：
  - 先用 Qwen3-ASR-1.7B（语种自动，v3/asr/）全量转写：166 条输出带括号，多是“中文（English）”括注，
    复现 FLEURS 写法（很可能训练过 FLEURS），单独作证据不可靠。
  - 再用 whisper-large-v3（language zh，v3/whisper/）全量转写：输出没有括号，写出括注字母即算读了（63 处）。
  - 两个 ASR 都在括注处多出 ≥2 个音译汉字也算读了（11 处：费卢杰费卢贾、比达尔歪掉、丹麦法区域淡落、133 m/s; 300 mph 读成米每秒和迈）。
  - 两个 ASR 写出的括注逐处人工复核（去重约 60 句），改判 13 处：Ephesus（字母巧合）、Sirena、Henry Louis Gates（只读一遍，分不出中英）、
    Cinque Terre（配上后面的村名）按没读；Merenid（whisper 写 Marinette）、Chiao（两者都写“齐奥”）按读了。
  - 只有 Qwen 写出的 37 处：whisper 在同一位置只写一遍中文，确实没读（Qwen 的括注习惯）。
  - 两个都没写出的 446 处抽 30 处：29 处确实没读，1 处（Fallujah）读成音译，已由音译规则补上；估计余下漏判很少。
  - 对照：括号外的拉丁字母词 whisper 写出 180/216；没写出的多是朗读人改读汉字或跳过（La Leona→拉里奥纳、eBay→易贝），记入规范“没有执行”。
- 结果：改 399 条，没读整段删 480 处（86%），读了只去括号 79 处；汉字逐条核对不变；dev/test 不动。抽样 v3/build-review.json。
- GPU：本机 GPU 0（与他人任务共用，各约 12 GB），Qwen 和 whisper 服务用完即停。
- 登记：占位 PR #300（已同步 registry-sync-20261124-text-final-v3-placeholder）；正式 PR #301（merge c0b34ed，关闭 #299），注册表已同步（registry-sync-20261124-text-final-v3-register/）。

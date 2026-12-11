# 目标说话人 ASR 评测集（ts_asr_benchmark）

三个版本：**v1-20261013**（60 个场景、7,740 条，发言间隙是数字静音）、**v2-20261013**（64 个场景，所有场景加合成噪声底，并新增真实注册录音场景）和 **v3-20261013**（110 个场景、13,900 条，噪声底和房间响应换成真实录音，并新增脆弱性面板）。新的评测和训练验收用 v3，v1、v2 保留作连续性对照。三个版本的前 60 个场景的说话人、语句、时间和增益逐条相同，同名场景可以做配对比较。真实对话见 [ts_asr_real](ts-real.md)。

`ts_asr_benchmark`：`ts_asr` 记录，约 25 小时、3.8 GB（每个版本）。只用于评测，不进训练。评测集登记在 AmphionEval：`open-audio-llm/ts-asr-benchmark@20261013`（v1）和 `@v2-20261013`。

目的是让评测能反映业务里观察到的三类问题：转写了别人、目标缺席时误输出、漏转写。场景设计来自对已发布 checkpoint-34479 的分析（见 open-audio-llm `docs/experiments/2026-10-12-ts-badcase/`），每个场景对应一个具体的怀疑点，而不是随机凑数。


## v2 与 v1 的区别

- **噪声底**：v1 的发言间隙是精确的 0，而真实录音总有噪声底。对比实验表明模型对噪声底非常敏感（−60 dBFS 的几乎听不见的白噪声就让缺席误输出率翻倍），v1 因此低估了失败。v2 给每个场景的混合音频和注册音频各加一层白噪声或粉红噪声，电平在 −65 到 −35 dBFS 均匀抽取（说话约 −25 dBFS），记录在 `labels.noise_floor_dbfs` 和 `noise_floor_kind`。噪声底在场景之后抽取，所以场景本身与 v1 逐条相同。
- **真实注册录音**（`realreg` 组，4 个场景）：业务反馈里测试人员的两段真实注册录音（`enrollment_files`，来自 `business_feedback`），配上没有他的说话人（`realreg1-neg`、`realreg2-neg`，各 200 条）和纯音乐（`realreg1-music`、`realreg2-music`，各 120 条），给出对这两段注册录音有统计意义的误输出率。记录的 `labels.enroll_file` 标明用的是哪一段。
- 注意：v2 里 `enroll-quiet` 不再只是电平对照。注册音频降 25 dB 后，加上噪声底，注册的信噪比可能为负，结果显示它与「注册仅 1 秒语音」同样严重。*-audit-20261210 起改回电平对照：−25 dB 在加底噪之后（见「质检修正版」）。

## v3：真实噪声、真实房间响应和脆弱性面板

- **噪声底改用真实录音**：底噪池是 WHAM!（咖啡馆、餐厅、酒吧、公园和街道的真实环境噪声）、DNS5 的 AudioSet 与 Freesound 噪声（只取电平稳定的片段，即 0.5 秒帧电平的标准差小于 3 dB 且没有突出的事件）、白噪声和粉红噪声，默认权重 70% 真实、30% 合成，电平 −65 到 −35 dBFS（说话约 −25 dBFS）。`labels.noise_floor_kind` 记录用的是哪个池，`noise_floor_clip` 是片段名。素材由 `prepare_noise.py` 流式取出，保存在 `source/<版本>/noise/`，不解压整个 DNS5 压缩包。没有找到真实手机的纯环境录音（业务反馈的片段里没有稳定的静态噪声），所以没有手机设备底噪。
- **房间响应**：`prepare_noise.py` 另外准备 SLR28 的实测响应（178 个）和模拟的小、中、大房间（各 100 个），加上 DNS5 的模拟响应，`rir` 参数可以指定池。
- **脆弱性面板**（`panel` 组，42 个场景，每个 120 条）：`panel-base-pos/neg` 是共同基线（目标 + 1–2 个干扰人，默认底噪、干燥房间、正常电平），其他场景与它共用同一批基础场景，一次只改一个因素。底噪场景的底噪不随房间或背景改变，因此条件间是严格配对：
  - `floor-*`：无底噪、白、粉红、WHAM −60/−50/−40/−30 dBFS、DNS5 AudioSet、DNS5 Freesound；
  - `room-*`：实测、模拟小、中、大、DNS5 模拟；
  - `level-*`：整体电平降 20、10 dB，升 10 dB（业务第一批包电平 −41 到 −46 dBFS、第二批 −16 到 −31 dBFS，评测集默认 −25 dBFS），以及削波、3.4 kHz 窄带、μ 律编码三个诊断条件。
- **组合压力**（`stress-outdoor`、`stress-office`）：几种不利因素同时出现，只作诊断。
- **现实性原则**：评测条件基于业务现实，不做极端测试。削波、电话编码、窄带、`enroll-contam0`（0 dB 注册污染）和组合压力是诊断条件，在 AmphionEval 的评测集里不进分组，因此不计入平均，也不进 `analyze.py` 的脆弱点排序。
- `analyze.py` 增加：`--run` 可给多个目录（评测被拆成几份时），脆弱点排序（区间不含 0 的变差，按变化量），`--dataset` 选择数据集。

## 5 秒注册：存 10 秒注册音频（v4-20261022 及各补充集的 20261022 版）

2026-10-22 线上注册改为 5 秒：客户端发注册音频的前 5 秒，不足的补零（服务端 `AMPHION_TSASR_ENROLL_SEC=5`）。v3 及补充集的注册音频大多不到 5 秒（干净注册是一整句，中位数约 4.7 秒；各劣化条件只存 3 秒），按 5 秒评测会在后面补 2 秒左右的零，和线上不一致。下列版本用同一配方重建，只改注册音频：

| 数据集 | 新版本 | 上一版 |
|---|---|---|
| `ts_asr_benchmark` | `v4-20261022`（14,800 条，新增 6 个场景） | `v3-20261013` |
| `ts_asr_noise` / `ts_asr_farfield` / `ts_asr_shortseg` / `ts_asr_singing` / `ts_asr_handover` | `v2-20261022` | `v1-*` |
| `ts_asr_nearshort` | `v3-20261022` | `v2-20261022` |

- 配方键 `enroll_store_seconds: 10`：每条注册存 10 秒同一说话人的语音，第一句与上一版相同，后面接此人不在混合音频里的其他语句，句间停顿 0.3–0.6 秒（与 `ts_asr_enroll_len` 的 `long` 相同）。评测按客户端长度 L 取前 L 秒，同一份数据可按 3 / 5 / 8 秒评测；`labels.enroll_seconds` 是实际存的长度，语音不够的说话人有多少存多少（v4 有 36 条在 5–10 秒之间，没有不足 5 秒的）。
- 劣化条件作用于整段 10 秒（低通、噪声、混响、混入他人声音、降电平；混入的他人声音也接成 10 秒）。`short1` 是 10 秒录音里只有 1 秒语音、其余只有底噪；`lead_silence` 是 1.5 秒静音后接语音。
- 新场景 `enroll-len2/len3/len4-{pos,neg}`：注册录音只有 2 / 3 / 4 秒（短于客户端长度时由客户端补零），与 `enroll-clean` 同一批场景，用来看用户注册说得不够长的代价。
- 业务真实注册录音（`enroll_condition = file`，realreg1–4）原本只有 3 秒，原样保留。
- 新抽取都排在每个场景注册随机流的最后，场景、混合音频和第一句不变：重建后全部混合音频与上一版的 sha256 逐条相同，参考文本和在场标签逐条相同。注册音频的前 3 秒只在噪声底上与上一版不同（噪声底按整段长度生成）。

## 注册修正版（各语种的 *-enroll-fix-20261209）

`short1` 原来取“裁掉开头静音后的第 1 秒”。裁剪只看单帧是否在最响帧 35 dB 以内，录音开头的咔哒声或呼吸（Common Voice 常见）就被当成开始说话，这 1 秒常落在静音上。用 silero VAD 按干净信号量，各在用版本 300 条 short1 注册里，有 113–210 条 1 秒窗口内人声不足 0.8 秒，有 12–117 条不足 0.2 秒。`lead_silence`（`stress-office` 也用它）是同一个原因：开头的静音比 1.5 秒多，最多多出约 2 秒。

修法：`short1` 改取首句里能量最高的 1 秒（`loudest_second`）。说话起点改为“连续 0.1 秒都在最响帧 25 dB 以内”（`trim_leading_silence`）。`clean`、`len2/len3/len4` 等其他条件不受影响（`len*` 本来就是录音的前 N 秒，包含开头的自然静音）。

| 修正版 | 替换的拆分（来自） |
|---|---|
| `v4-enroll-fix-20261209`、`en-v1-…`、`es-v1-…`、`pt-v1-…`、`ar-v1-…`、`ja-v1-…`、`th-v1-…`、`id-v1-…`、`ko-v1-…`、`ru-v1-enroll-fix-20261209` | `enroll-short1-{pos,neg}`、`enroll-lead_silence-{pos,neg}`、`stress-office-{pos,neg}`，共 840 条（`v4-20261022`、`<语种>-v1-*`） |

- 用原版本的配方，只换 version，加 `--only '^(enroll-(short1|lead_silence)-|stress-office-)'` 和 `--reference-version <原版本>` 重建；噪声与房间响应用原版本的 `source/<原版本>/noise`、`rir`。
- 记录 ID、参考文本、标签与原版本逐条相同，混合音频 sha256 逐条相同，只有注册音频变了。新旧结果可按 ID 直接对照。
- 有 6 条 `lead_silence` / `stress-office` 注册短于原来的长度（9.24–9.96 秒）：识别出的起点更靠后，而这几位说话人的语音不够 10 秒。按客户端取前 5 秒评测，不受影响。
- 构建后的注册（含底噪）用 VAD 复核：short1 人声不足 0.5 秒的，每版从 61–172 条降到 0–5 条（剩下的多是源录音本身几乎没有人声）；lead_silence 与 stress-office 说话起点晚于 2.3 秒的，从 23–212 条降到 1–28 条，起点中位数从 1.5–2.2 秒回到 1.47 秒。8,400 条里 6,809 条注册有变化，其余与原版本逐字节相同。

## 质检修正版（*-audit-20261210）

2026-12-10 对交付守门在用的合成集做了一次全面质检，方法和逐条结果见质检 run dir（`data/amphiondata/ts-benchmark-audit-20261210/`）。检查不用能量阈值：
- 人声用 silero VAD，先把电平归一化；
- 声纹用 ECAPA，先加 −100 dBFS 的抖动。Common Voice 音频里有大段完全为零的数字静音，不加抖动时声纹会被算坏；
- 参考文本用 Qwen3-ASR 和 whisper-large-v3 两个引擎复核。

查出的问题和修法：

| 问题 | 修法 |
|---|---|
| `enroll-quiet` 先把注册降 25 dB 再加底噪。底噪最高到 −35 dBFS，约四分之一的注册里人声被底噪盖住，已不是电平对照 | −25 dB 改为在加底噪之后：整段录音变轻，信噪比和干净注册相同（`mixer.QUIET_GAIN`） |
| 源数据：同一个说话人标签下其实是两个人（12 个，多为 Common Voice）；源句里没有人声（30 句）；源句和同标签其他句子不像同一个人（49 句）；在场样本的干净注册和干净目标句不是同一个声音（这些样本的注册句和目标句）；缺席样本里的干扰人和注册人相似度 ≥ 0.75，可能是同一个人换了标签（7 对） | 用到这些问题的样本，用同一随机种子重抽场景（`build.py --exclude`）。成对的拆分一起重抽，仍然共用场景（`align_pairs`）。其他样本逐字节不变 |

- 参考文本没有查出要改的：两个引擎一致否定参考的合成目标句只有 8 句，逐句看多是两个引擎听错了同一处，或者写法不同。不能只因为 ASR 对不上就删句子，否则评测集会偏向容易识别的句子。
- 英文 `ts_asr_nearshort` 的目标短句池很小：每个目标在场拆分 300 条只有约 30 句不同的短句，来自 14 个人（「Yeah.」占四分之一）。原因是 VCTK 片段前后约有 0.9 / 0.3 秒静音，按片段时长取 0.5–1.6 秒几乎取不到 VCTK 句子。`en-v2-20261210` 改用 `scripts/ts_benchmark/trim_short_pool.py` 去掉前后静音的 VCTK 短句（池 `source/pools/vctk-tts-unified-v0.1-mic1-trimshort`：105 人各有 2 句以上、1,191 句不同的短句；去静音前后 Qwen3-ASR 词错率都是 1.7%，没有切字），配方、场景与随机种子不变，加 `--exclude`，10 个拆分全部重抽：每个拆分约 226 句不同的短句、约 101 人。用同一套检查复测，问题条目 5 条（都是 `solo-short-wham30-pos` 注册窗口的弱信号，−30 dBFS 底噪也压在注册上）。
- 修正版只含要重建的拆分（有受影响样本的拆分、与它成对的拆分、`enroll-quiet-*`）。未受影响的记录与原版本逐条相同；注册修正过的拆分（short1、lead_silence、stress-office）与 `*-enroll-fix-20261209` 相同。每条变化见 run dir 的 `audit/compare/`。

## 俄日韩印尼泰质检修正版（*-audit-20261211）

2026-12-11 用同一套方法查了俄、日、韩、印尼、泰 5 个语种在用的评测集（TS 合成集、跨语种注册、TS 热词、背景人声、普通热词），方法和逐条结果见 run dir `data/amphiondata/ts-benchmark-audit-ml-20261211/`。与 12-10 相同的部分不再重复，不同的是：

- 参考文本 5 个语种都去掉空格和标点后按字比较，日语先转成读音（fugashi + unidic-lite），避免分写、格尾、汉字 / 假名写法被当成错误。
- 只把「录音里确实没有这句话」当缺陷：两个引擎的结果都不到参考长度的 40%（没念、只说一两个字、长句只念开头），或两个引擎一致地写出另一句话（差 85% 以上）。其他不一致（难词、人名地名、写法）保留。
- VAD 测不到人声、但 Qwen3-ASR 能识别出原文的句子保留。
- 干净注册（cond=clean）客户端收到的前 5 秒人声不到 0.5 秒时，排除这条记录的第一句注册句。

问题主要来自日语 Common Voice：一部分录音没有照参考念（近乎静音、只说「はい」「うん」、长句只念开头、念成另一句）。TS 合成集与 12-10 同类问题都有（`enroll-quiet` 配方、一个标签两个人、注册与目标不是同一个声音等），排除 513 句、11 个说话人标签、8 对疑似同一人，受影响的 2,782 条用同一随机种子重抽（`build.py --exclude`、`align_pairs`），其余记录逐字节不变。

| 新版本 | 替代 | 改了什么 |
|---|---|---|
| 各数据集 `<语种>-v1-audit-20261211`（ts_asr_benchmark、noise、farfield、handover、shortseg、singing、crosslingual） | `<语种>-v1-20261203` / `-enroll-fix-20261209` 的对应拆分 | 只含要重建的拆分；受影响样本重抽、`enroll-quiet` 重混 |
| `ts_asr_hotwords@<语种>-v2-20261211` | `<语种>-v1-20261203` | `scripts/ts_hotwords/audit_refresh.py --audit audit-20261211`：重抽的样本换成质检版本（热词重算，新句子用同一模型补标 181 句），只换注册音的改指向；质检没重建的拆分取 `*-enroll-fix-20261209`（v1 早于 12-09 注册修正） |
| `hotword_bench@{ja,ru,id}-v2-20261211` | `-v1-20261203` | `scripts/eval_audit/drop_records.py` 去掉录音没有参考句的记录：日语 98 条（cv_ja 1,514 条的 6.5%）、俄语 4 条、印尼语 1 条；其余记录、ID、音频不变，统计重算 |
| `asr_babble_bench@ja-v2-20261211` | `ja-v1-20261203` | 同上，去掉 4 句有问题的目标句在 5 个有语音的列里的 20 条 |

- 韩语、泰语的普通热词集与背景人声集，日语跨语种注册集：已查，无问题。
- 复测（同一套检查，两轮）：注册音量低 236 → 0，注册与目标不是同一个声音 177 → 0，目标句没人声 184 → 1（VAD 漏检、ASR 能识别出原文），缺席样本里疑似注册人 8 → 0，干净注册前 5 秒几乎没人声 91 → 0。TS 热词集的问题条目 205 → 31，剩下的是 `len2`（取录音前 2 秒，含开头静音）和阈值附近的弱信号。

## 目标沉默区间标注（*-silence-20261210）

交付线在公开 LibriSpeechMix 上发现：部分重叠时，目标没说话、别人在说的那段，模型会把别人的话转写进来（目标先开口时串在后面，最后开口时串在前面）。这部分错误原来混在整体 WER 里看不出来。现在记录里标出目标说话和沉默的时间，打分可以单独统计（amphion-eval 的 silence_leak）。

- `labels.target_segments`：目标每句话的语音起止（秒，从混合音频开头算）和文本，按时间排序。各段 `text` 依次拼接（中文、日文直接接，其他语言用一个空格）就是 `target`。起止在干净源句上按说话起点规则从两端取，不是整句文件的边界。
- `labels.target_silence`：开头、两段之间、结尾这些目标不说话的空档里，别人说话合计至少 0.5 秒的，记为一段。从空档内别人第一句开口算到最后一句结束，不与 `target_segments` 重叠。
- 新构建的所有目标在场记录都带这两个标签。已有数据只为下面几个拆分出了标注版：

| 版本 | 拆分（来自） |
|---|---|
| `ts_asr_benchmark@v4-silence-20261210`、`@en-v1-silence-20261210` | `dyn-enter-k2`、`dyn-leave-k2`，各 120 条（`v4-20261022`、`en-v1-20261031`） |
| `ts_asr_handover@v2-silence-20261210`、`@en-v1-silence-20261210` | `handover-same-open`、`handover-rand`、`handover-rev-same-open`，各 120 条（`v2-20261022`、`en-v1-20261031`） |

- 重建方式：用原版本的配方，只换 version，加 `--only` 重建。记录 ID、混合音频、注册音频与原版本逐字节相同，记录只多这两个标签。
- 分布：
  - `dyn-enter-k2`：每条都有开头沉默，约 95% 还有结尾沉默。
  - `dyn-leave-k2`：每条都有结尾沉默。
  - 这两个拆分每条沉默合计约 11 秒。
  - `handover-same-open` / `-rand`：结尾沉默。
  - `handover-rev-same-open`：开头沉默。
  - handover 各约 1.8 秒。

## 跨场次注册补充（xsession-v1-20261210、en-xsession-v1-20261210）

公开 LibriSpeechMix 上，注册句和目标句来自同一说话人的不同章节（不同录音场次）时，整条漏识明显比同章节多，注册与目标电平差超过 6 dB 时更明显。原来的集合只有跨场次注册的缺席一侧（`meeting-*-neg-xrec`，注册是别人）。

| 拆分 | 目标在场 | 注册来自 |
|---|---|---|
| `xsess-solo-pos` / `samesess-solo-pos` | 目标一个人说一句话（1mix） | 另一场次 / 目标句所在场次的其他句子 |
| `xsess-k1-pos` / `samesess-k1-pos` | 目标一句话加一个干扰人（2mix，SIR −3–3 dB） | 同上 |

- 说话人：
  - 中文取 MagicData test 里在两天以上录过音的 24 人，场次是录音日期。
  - 英文取 LibriSpeech test-clean / test-other 里读过两个以上章节的 56 人，场次是章节，与 LibriSpeechMix 相同。
  - 只用每个场次至少 6 句、其中 3 句不短于 3.5 秒的场次（`build._by_session`）。
- 干扰人来自同语种 v4 / en-v1 的全部池，不会是目标本人（不同场次也不行）。
- 每组 150 条，xsess 与 samesess 共用场景（`pair`），混合音频与目标句逐条相同，只有注册不同。注册存 10 秒，客户端取前 5 秒。
- 注册保留源录音与目标句的电平差（`enroll_level: source`），记在 `labels.enroll_minus_target_db`（注册减目标，dB），可按电平差分档。
  - 中文 |差| ≥ 6 dB 的约 13–19%。
  - 英文 |差| ≥ 6 dB 的只有 1–5%，LibriSpeech 各章节电平接近。
- 配方：`recipe-xsession.yaml`、`recipe-xsession-en.yaml`；新参数：
  - schedule `single`：目标只说一句；
  - `enroll_session: same|other`；
  - `enroll_level: source`；
  - 池参数 `session`：按语句 ID 分场次的正则。

## 噪声补充集（ts_asr_noise）

`ts_asr_noise@v1-20261013`：2,040 条、17 个场景，用 2026-10-13 新登记的噪声集（`open_noise` 的 FSD50K 与 `babble_noise_synth` 合成背景人声）扩充脆弱性面板。配方 `scripts/ts_benchmark/recipe-noise.yaml`，生成同样用 `build.py --recipe`。

- 基线 `panel-base-pos/neg` 与 v3 的同名场景逐条相同（同样的配对键、参数和底噪），其余条件与基线共用同一批基础场景，所以可以直接与 v3 面板比较。
- 背景噪声：`babble20/10/5`（合成背景人声，信噪比 20、10、5 dB；5–20 位中文说话人同时说话，用测试划分的 34 位说话人，与训练划分互不重叠）、`events20/10`（FSD50K 评测划分里的家居、车辆、门、水、发动机、警报等环境事件声，不含人声和音乐，取 400 个不短于 5 秒的片段）、`crowd10`（FSD50K 的 Crowd 和 Chatter 标注片段）。
- 只有噪声没有目标的场景：`nonspeech-babble`、`nonspeech-crowd`、`nonspeech-events`，目标缺席，期望输出为空。
- v3 里用的 WHAM! 噪声现在已按 `wham_noise` 登记（`tr`、`cv`、`tt`），v3 用的是其中的 `tt` 划分，登记前的原始路径与登记后的内容相同。

## 远场补充集（ts_asr_farfield）

`ts_asr_farfield@v1-20261014`：1,680 条、14 个场景，配方 `scripts/ts_benchmark/recipe-farfield.yaml`。基线与 v3 的 `panel-base` 逐条相同，其余场景与它配对。房间响应用 SLR28 实测（`real` 池），保持干电平。

- 目标和干扰人各自的房间响应：`rirtgt`（只有目标过 RIR）、`rirint`（只有干扰人）、`rirsame`（同一个 RIR）、`rirdiff`（各不相同）。配方里 `rir: {target: <池>|null, interferer: <池>|null, share: bool}`；不共享时每个过 RIR 的轨道抽不同的响应（不放回）。
- 注册与混合的近远场失配：`rirdiff`（近场注册、远场混合）、`mmfarfar`（注册和混合都远场）、`mmfarnear`（远场注册、近场混合），注册的房间响应用 `enroll_rir_pool`。
- 真实对照见 [ts-real.md](ts-real.md) 的 `ts_asr_nearfar`；合成与真实的校准脚本是 `scripts/ts_benchmark/calibrate.py`。

## 短片段补充集（ts_asr_shortseg）

`ts_asr_shortseg@v1-20261017`：840 条、7 个场景，配方 `scripts/ts_benchmark/recipe-shortseg.yaml`。来源是业务第三批反馈（`business_feedback@ts-20261016`）：28 条错误里 17 条是持续收音时 VAD 切出的 1.2–6 秒片段，注册人没说话、别人在说话，而 v3 的缺席场景只有 0.4–1.2 秒（`abs-short`）和 6–18 秒两档。

- `abs-mid1-k1/k2`（1.2–3 秒）、`abs-mid2-k1/k2`（3–6 秒）：注册人缺席，1 或 2 个干扰人，干扰人从片段开头 0–0.3 秒内开始说话，片段结尾截断语句（与 VAD 切分一致）；期望输出为空。
- `realreg2-mid1-neg`、`realreg2-mid2-neg`：同样的长度，注册音频换成业务第二、三批测试人员的真实注册录音（`realreg2`）。
- `solo-mid`：对照，只有注册人说一句 2–6 秒的话；压低误输出时这一项的字错率和漏识率不能变差。
- 底噪、说话人池与 v3 相同（`--noise-cache`、`--rir-cache` 取 v3 的 `source/v3-20261013/noise`、`rir`）。业务里另有 3 条只有歌声的片段，见下面的歌声补充集。

## 歌声补充集（ts_asr_singing）

`ts_asr_singing@v1-20261017`：240 条、2 个场景，配方 `scripts/ts_benchmark/recipe-singing.yaml`。业务第三批有 3 条片段只有 pad 外放的歌（2.6–6.6 秒），注册人没说话，模型复读或输出歌词；v3 的音乐来自 MUSAN，基本没有人声歌曲。

- 素材是新登记的 `mir1k@modelscope-20261017`：1000 段中文流行歌卡拉 OK 片段，左声道伴奏、右声道人声，读入时两声道取平均，即带伴奏的歌。许可为研究用途，只用于评测。
- `nonspeech-song`（随机注册）、`realreg2-song`（业务真实注册）：1.5–8 秒，只有歌声，电平 −30 到 −15 dBFS（业务这 3 条片段约 −27 到 −15 dBFS），加 v3 的底噪；期望输出为空。生成后用底座 Qwen3-ASR 抽查，混合音频里能转写出歌词。

## 接话与缺席补充集（ts_asr_handover）

`ts_asr_handover@v1-20261020`：1,600 条、10 个场景，配方 `scripts/ts_benchmark/recipe-handover.yaml`。来源是业务第四批反馈（`business_feedback@ts-20261019`，飞书表格第 38、39 行）和这批换的新注册录音（`realreg3`）。每组新场景都带对照列：同一批音频、同一套时间安排，只改一个因素。

- `abs-rand-k1`、`abs-hard-k1`（第 38 行：全程只有另一个人在说，注册人没说话）：1 个干扰人，6–18 秒，两列同一个 `pair`，混合音频逐条相同，只换注册人。`abs-rand-k1` 的注册人是随机的另一个人，`abs-hard-k1` 是干扰人 ECAPA 余弦前 5 的近邻（同 v3 的 `abs-hard`），`labels.hard_cosine` 记录余弦。
- `realreg3-neg`、`realreg3-music`、`realreg3-mid1-neg`、`realreg3-mid2-neg`：同 `realreg2` 的各场景，注册音频换成 `realreg3`，各 200 条。
- `realreg3-hard-neg`：干扰人取自与 `realreg3` 的 ECAPA 余弦最高的 10 位 test 说话人（余弦 0.22–0.37；第 38 行那位说话人是 0.10–0.27，同一人两半注册音频之间是 0.54），1 或 2 人；与 `realreg3-neg` 同一个 `pair`，片段长度和人数逐条相同。`labels.hard_cosine` 是最相近的那个干扰人的余弦。
- `handover-*`（第 39 行：机主先说一句，停顿后干扰人接一句开头几乎相同的话，模型输出了干扰人那句）：目标说一句 1.5–4 秒的完整语句，从 0–0.5 秒开始，停 0.5–2 秒，干扰人再说一句 1.5–4 秒的完整语句，两句不重叠，片段在第二句后 0.3–1 秒结束；参考文本是目标那句，干扰人那句在 `metadata.interferers`。三列同一个 `pair`，目标语句、干扰人、停顿和音量逐条相同：
  - `handover-same-open`：干扰人那句的前 4 个字含目标那句的前 2 个字（去标点后），覆盖「现在我」/「我现在」。
  - `handover-rand`：同一个干扰人换一句前 4 个字与目标前 4 个字没有共同字的话，取时长最接近的一句（对照）。
  - `handover-rev-same-open`：与 `same-open` 同样的两句话，先干扰人后目标（第 39 行「先干扰人后机主就正确」的对照）。
  - 两句话还要求能区分：把干扰人那句当成输出时，字错率至少 50%。按这些条件，test 池里 1.5–4 秒的句子有 35,687 句，跨说话人的开头相同句对 424 万对，去掉文本几乎相同的 20 万对和干扰人没有对照句的 949 对，可用 404 万对，涵盖 28,674 句目标语句、231 位目标说话人；目标以「现在」开头的有 171 句。
- 说话人池与 v3、`ts_asr_shortseg` 相同（各语料官方 test 划分）；种子不同，KeSpeech 抽到的 250 人与 v3 不完全相同，所以说话人嵌入按本配方重算（`speaker_embeddings.py` 同时为 `enrollment_files` 里的注册录音写入 `file:<名字>`），随数据保存在 `source/v1-20261020/speaker-embeddings.npz`。底噪、房间响应缓存取 v3 的 `source/v3-20261013/noise`、`rir`。

## 另一个人说一句短话补充集（ts_asr_nearshort）

`ts_asr_nearshort@v1-20261021`：1,500 条、5 个场景（`v2-20261022` 见本节末），配方 `scripts/ts_benchmark/recipe-nearshort.yaml`。来源是业务第五批反馈（`business_feedback@ts-20261021`，飞书表格第 40、41 行）和这批换的新注册录音（`realreg4`）：注册人没说话，另一个人说了一句约 1 秒的话（0.7 秒、1.1 秒），VAD 切出的片段 1.5 / 2.8 秒，模型输出了这句话。已有场景都覆盖不到：`abs-short` 把干扰人的句子截成 0.4–1.2 秒的半句，`abs-mid1-*` 在 1.2–3 秒里连续说话，`abs-hard`/`abs-hard-k1` 声音相近但片段 6–18 秒。

- 每个缺席片段 1.5–3 秒，只有一个干扰人说一句完整的短句（`short_utterance_seconds` 0.5–1.6 秒的整句，从 0.1–0.6 秒开始，整句在片段内结束；配方参数 `interferer_utts: single_short`）。
- `short-rand-neg`、`short-hard-neg`：同一个 `pair`，混合音频逐条相同，只换注册人；随机注册人与干扰人的 ECAPA 余弦平均 0.24，相近注册人（干扰人余弦前 5 的近邻，同 `abs-hard`）平均 0.55（p10 0.44）。
- `realreg4-short-neg`、`realreg4-hard-short-neg`：注册音频是 `realreg4`；后者的干扰人取自与它余弦最高的 10 位有短句的 test 说话人（0.17–0.21；第 40、41 行那位说话人是 0.14 / 0.27）。
- `solo-short-pos`：对照，注册人自己在同样长度的片段里说一句短句，检查压低误输出时没有漏掉注册人的短句。
- 0.5–1.6 秒的整句只有 AISHELL-3 和 AISHELL-2 的 test 里有（各 84 位说话人有至少 2 句），所以干扰人和 `solo-short-pos` 的说话人来自这两个语料；注册人仍取全部 test 池。
- 说话人嵌入按本配方重算，随数据保存在 `source/v1-20261021/speaker-embeddings.npz`；底噪、房间响应缓存取 v3 的 `source/v3-20261013/noise`、`rir`。
- `v2-20261022`：3,600 条、12 个场景，v1 的 5 列逐条不变（音频逐字节相同，记录只有版本号不同），加 7 列在场对照，用来量出「短片段更倾向不出字」的漏识代价（v1 的在场对照只有干净的单人短句）：与 `solo-short-pos` 同一个 `pair`、同一批短句和时间安排，只改一个因素——`solo-short-q20-pos`（混合整体 -20 dB）、`solo-short-wham40-pos` / `solo-short-wham30-pos`（WHAM 实录底噪 -40 / -30 dBFS）、`solo-short-babble10-pos`（合成背景人声，信噪比 10 dB，同 `ts_asr_noise`）、`solo-short-far-pos`（混合过 SLR28 实测房间响应、注册近场）、`solo-short-farfar-pos`（注册也远场）；以及 `short-k1-pos`（注册人和一个随机的人在同一个 1.5–3 秒片段里各说一句短话）。v1 的配方见提交 b187e80；v2 沿用 v1 的说话人嵌入（同一种子、同一说话人池）。

## 外放影视对白补充集（ts_asr_playback）

`ts_asr_playback@v1-20261022`：800 条、4 个场景，配方 `scripts/ts_benchmark/recipe-playback.yaml`。来源是业务第六批（`business_feedback@ts-20261022`）：用户直接提供两段长录音（55 秒、167 秒）和一段 8.28 秒的注册录音（`realreg5`），机主全程没说话，旁边外放电视剧对白，按 25 秒分窗后 10.21 版本 2/10 窗、10.22 版本 3/10 窗把台词转写了出来。已有的「别人在说话」是朗读语料或真实会议、电话，业务回归里的 pad 外放只有几条短片段，覆盖不到「几个角色轮流说台词、常带配乐和音效」的外放影视。

- 台词来自 CN-Celeb1（test、train）和 CN-Celeb2 的 `drama`、`movie` 片段（体裁取自文件名）：真实影视音频，没有转写，只作干扰人（`build.py` 的 `load_speaker_records`，配方里的来源写 `genres`）；1.5–9 秒的片段 11,161 条、317 位演员。TS 训练的干扰人素材池不含 CN-Celeb。
- 每条 6–25 秒（客户端 5 秒注册时一个完整窗口），2–3 个角色轮流说话（配方参数 `interferer_schedule: dialogue`，句间 -0.2–0.7 秒，偶有抢话）。
- 电平和底噪按第六批两段录音实测：台词响度（20 ms 帧电平的 95% 分位）−34.0 / −36.5 dBFS，合成的中位数 −35.0；底噪（10% 分位）约 −50 / −55 dBFS，合成的中位数 −52.6。
- `playback-neg`、`playback-room-neg`、`playback-realreg5-neg`：同一个 `pair`，场景逐条相同，只改一个因素——台词直接混入；台词过 SLR28 实测房间响应（像在房间另一头外放，喇叭频响没有模拟）；注册换成 `realreg5`（混合音频与 `playback-neg` 逐字节相同）。
- `playback-room-pos`：机主在设备旁说话（干），房间另一头在放影视剧（过房间响应），机主比台词响 2–10 dB（第六批注册录音的 95% 分位 −29.1 dBFS，比外放台词响 5–7 dB），机主语音的 95% 分位中位数 −29.5 dBFS；量漏识和把台词混进转写的代价。
- **测不出业务上的问题，没有收入 `ts-asr-benchmark`**：v12 评测里机主缺席三列的误输出 9.26 / 10.19 / 10.21 / 10.22 版本为 26.8 / 0.3 / 0.2 / 1.3%，注册换成第六批真实录音的那列也只有 42.0 / 1.0 / 0.0 / 2.0%；第六批真实录音的 10 窗是 80 / 70 / 10 / 30%。用 10.19 版本定位：这 10 窗配公开测试集 20 位随机说话人的注册，200 次一次都不出字；配业务侧另一个人（第四、五批）的注册录音，仍有 6/10、5/10 出字。误输出跟着「注册和录音都来自业务设备」走，而不是录音内容或某个人的声音；合成数据里注册和台词不经过同一条录音链路，测不出来。这类问题要靠业务设备上的真实录音（同一设备先注册、再在机主不说话时外放或有人说话），按批次进 `business_feedback`。
- `realreg5` 的注册录音 8.28 秒，整段保存（`enroll_store_seconds` 下录制的注册按录音长度、最多存满 10 秒；此前的业务注册录音都是 3 秒，结果不变）。底噪、房间响应缓存取 `ts_asr_handover` 的 `source/v2-20261022/noise`、`rir`。

## 英文版（各数据集的 en-v1-20261031）

技术报告需要英文对照，七个合成数据集各加一个英文版本 `en-v1-20261031`：`ts_asr_benchmark`（14,160 条、112 个场景）、`ts_asr_noise`（2,040 / 17）、`ts_asr_farfield`（1,680 / 14）、`ts_asr_shortseg`（600 / 5）、`ts_asr_singing`（120 / 1）、`ts_asr_handover`（600 / 5）、`ts_asr_nearshort`（3,000 / 10），共 22,200 条。配方是同目录的 `recipe*-en.yaml`，由中文配方逐行派生：场景定义、随机种子和 `pair` 与中文最新版相同，只换说话人和三处素材；中英文是两套说话人，同名场景不能逐条配对，只按场景比较。记录的 `language` 是 `en`，`target` 按时间顺序用空格拼接。

| 池 | 来源 | 说话人（合格） |
| --- | --- | --- |
| studio | VCTK（mic1，棚内录音，多种英语口音）；无官方划分，训练从未使用。`export_tts_pool.py` 从 TTS Lance 表导出每人 80 句 16 kHz FLAC 到 `ts_asr_benchmark/source/pools/vctk-tts-unified-v0.1-mic1/` | 109 |
| phone | CS-Dialogue 英文 test：中国说话人用英语自由对话、各自设备录音（带口音）。去掉 `<FIL/>` 等标注标签；标了 `<NPS/>`（旁人说话）或 `**`（听不清）的句子不用（3 + 125 句，参考文本不可靠） | 27 |
| read | LibriSpeech test-clean、test-other | 73 |
| mixed | 并集 | 209 |

Common Voice 英文 test 每人只有 1–2 句、MLS 英文语句多为 10–20 秒，都凑不出注册和多句场景，没有用。训练的英文场景来自 LibriSpeech train 和 Common Voice train，与上述说话人不重叠。

与中文版的差别：

- **不含业务真实注册录音**（`realreg*` 场景）：没有英文对应物。
- **背景人声**用 `babble_synth/en/test`（26 位 LibriSpeech 说话人合成）。
- **歌声**：MIR-1K 是中文卡拉 OK，改用 FSD50K eval 中标为歌声（独唱、合唱等）且不含说话标签的片段。
- **接话场景的「开头相同」按词比较**（配方 `language: en` 时，`mixer._plain` 取小写单词）：干扰人那句的前 4 个词里包含目标那句的前 2 个词；对照句前 4 个词与目标没有共同词；可区分度按词编辑距离。
- **相近声音**（`abs-hard`、`abs-hard-k1`、`short-hard-neg`）同样取 ECAPA 余弦最近的 5 位之一。英文池更分散（不同说话人余弦中位数 0.10、p95 0.33；中文 0.22、0.47），所以挑出的余弦更低（中位数约 0.40，中文约 0.53），但同样高于不同说话人的 p95。向量在 `source/en-v1-20261031/speaker-embeddings.npz`。
- **短句目标**（0.5–1.6 秒）一半来自 CS-Dialogue，多为 “yeah / okay / yes” 这类应答语：12,000 条在场样本里 1,414 条参考只有一个词。这是英文短句池的实际构成（LibriSpeech 几乎没有这么短的整句），读短句列时要注意。
- 底噪、房间响应缓存与中文 v4 相同（`--noise-cache` / `--rir-cache` 指向 `ts_asr_benchmark/source/v4-20261022`）。

```bash
python scripts/ts_benchmark/speaker_embeddings.py --recipe scripts/ts_benchmark/recipe-en.yaml --roots roots.json --output en.npz
python scripts/ts_benchmark/build.py --recipe scripts/ts_benchmark/recipe-en.yaml --roots roots.json --embeddings en.npz \
    --noise-cache /workspace/data/datasets/ts_asr_benchmark/source/v4-20261022/noise \
    --rir-cache /workspace/data/datasets/ts_asr_benchmark/source/v4-20261022/rir   # 其余 recipe-*-en.yaml 同理
```

## 葡萄牙语版（各数据集的 pt-v1-20261117）

`ts_asr_benchmark`、`ts_asr_farfield`、`ts_asr_handover`、`ts_asr_noise`、`ts_asr_shortseg`、`ts_asr_singing` 各有 `pt-v1-20261117`，配方是 `scripts/ts_benchmark/recipe-pt.yaml` 与 `recipe-*-pt.yaml`：与西语版 `es-v1-20261110` / `es-v1-20261111` 同一场景、随机种子、噪声与房间响应缓存（英文 `en-v1-20261031`），只换说话人。评测集 `ts-asr-benchmark-pt@v1-20261117`（主集 106 个划分）与 `@v2-20261117`（并入补充集，137 个划分），由西语评测集定义派生（同标签、同分组）。

- **说话人**：Common Voice 27.0 pt dev（`common_voice_pt@pt-eval-v1-20261117`），至少 6 句 1.5–9 秒的 543 人。葡语训练版本 `common_voice_pt@pt-train-v1-20261117` 已去掉 27.0 / 17.0 dev、test 的说话人和句子，`pt-eval-v1` 登记时又逐行核对说话人、句子零重叠（`overlap.json`）。
- **与西语版相同的缺口**：没有 `dom-phone-*` / `dom-studio-*`（没有葡语手机对话、录音棚语料）、`dyn-short-k1/k3` 与整个 `ts_asr_nearshort`（CV pt dev 录音带前后静音，543 人里只有 2 人有 2 句 0.5–1.6 秒）、`ts_asr_noise` 的背景人声各列（葡语背景人声只能用本集目标所在的 CV pt dev 说话人合成）。
- **比西语版多的**：`ts_asr_shortseg` 的对照 `solo-mid`（CV pt dev 短句够用；西语排不出），质检对照英文版。
- **质检**：每个数据集用 `build.py --reference-version` 逐 split 对照西语同名版本（shortseg 对照英文），全部 PASS：目标在场比例一致，平均时长是参考的 0.93–1.07 倍（门槛 0.8–1.25）。
- 说话人向量（ECAPA）`source/pt-v1-20261117/speaker-embeddings.npz`，补充集复用。

```bash
python scripts/ts_benchmark/speaker_embeddings.py --recipe scripts/ts_benchmark/recipe-pt.yaml --roots roots.json --output pt.npz
python scripts/ts_benchmark/build.py --recipe scripts/ts_benchmark/recipe-pt.yaml --roots roots.json --embeddings pt.npz \
    --noise-cache /workspace/data/datasets/ts_asr_benchmark/source/en-v1-20261031/noise \
    --rir-cache /workspace/data/datasets/ts_asr_benchmark/source/en-v1-20261031/rir --reference-version es-v1-20261110
# 补充集同理：recipe-{farfield,handover,noise,singing}-pt.yaml --reference-version es-v1-20261111；recipe-shortseg-pt.yaml --reference-version en-v1-20261031
```

## 阿拉伯语版（各数据集的 ar-v1-20261127）

`ts_asr_benchmark`、`ts_asr_farfield`、`ts_asr_handover`、`ts_asr_noise`、`ts_asr_shortseg`、`ts_asr_singing` 各有 `ar-v1-20261127`，配方是 `scripts/ts_benchmark/recipe-ar.yaml` 与 `recipe-*-ar.yaml`：与葡语版 `pt-v1-20261117`、西语版同一场景、随机种子、噪声与房间响应缓存（英文 `en-v1-20261031`），只换说话人。评测集 `ts-asr-benchmark-ar@v1-20261127`（主集 106 个划分）与 `@v2-20261127`（并入补充集，137 个划分），由葡语评测集定义派生（同标签、同分组）。

- **说话人**：Common Voice 24.0 ar dev + test（`common_voice_ar@ar-eval-v1-20261127`），至少 6 句 1.5–9 秒的 448 人。dev 只有 64 人，所以与 test 合用（葡语、西语只用 dev）。说话人与 CV 24.0 train 零重叠，dev 与 test 不重叠；阿拉伯语还没有训练版本，建训练版本时须去掉这些说话人和句子（`overlap.json` 记有与 train 去元音符号后相同的句子数）。
- **与葡语版相同的缺口**：没有 `dom-phone-*` / `dom-studio-*`、`dyn-short-k1/k3` 与整个 `ts_asr_nearshort`（CV ar dev+test 的 20,717 句里只有 3 句 0.5–1.6 秒）、`ts_asr_noise` 的背景人声各列（阿拉伯语背景人声只能用本集目标所在的 CV ar dev 说话人合成）。与葡语版一样有 `ts_asr_shortseg` 的对照 `solo-mid`（不长于 3.6 秒的句子有 6,539 句）。
- **质检**：每个数据集用 `build.py --reference-version pt-v1-20261117` 逐 split 对照葡语同名版本，141 个划分全部 PASS：条数与目标在场比例一致，平均时长是参考的 0.99–1.02 倍（门槛 0.8–1.25）。
- 说话人向量（ECAPA）`source/ar-v1-20261127/speaker-embeddings.npz`，补充集复用。

```bash
python scripts/ts_benchmark/speaker_embeddings.py --recipe scripts/ts_benchmark/recipe-ar.yaml --roots roots.json --output ar.npz
python scripts/ts_benchmark/build.py --recipe scripts/ts_benchmark/recipe-ar.yaml --roots roots.json --embeddings ar.npz \
    --noise-cache /workspace/data/datasets/ts_asr_benchmark/source/en-v1-20261031/noise \
    --rir-cache /workspace/data/datasets/ts_asr_benchmark/source/en-v1-20261031/rir --reference-version pt-v1-20261117
# 补充集同理：recipe-{farfield,handover,noise,shortseg,singing}-ar.yaml --reference-version pt-v1-20261117
```

## 跨语言注册补充集（ts_asr_crosslingual）

问题来源：业务录音里，注册音频是目标说话人说中文，混合段里他说英文。模型在混合段里只能认出同语言注册的那个人，换成中文注册就几乎全判"目标不在场"。

- **版本**：`zh-v1-20261109`（混合段中文）和 `en-v1-20261109`（混合段英文），配方为 `scripts/ts_benchmark/recipe-crosslingual-{zh,en}.yaml`。
- **成对设计**：每个场景出两份，`-same` 的注册是同一说话人同语言的另一句（对照），`-cross` 的注册是另一种语言的一句。两份共用 `pair`，场景逐条相同、只换注册。
  - 构建器新增 `enroll_pool`：注册从同一说话人在另一个池里的语句中取。
  - 全量里 98% 的配对混合段完全相同（中文 cv 590/600、tts 496/500；英文 cv 600/600、tts 484/500）。其余是某一侧抽样失败后重抽，比较时只用相同的那些。
- **说话人**：
  - **真人（cv-）**：Common Voice 里同一账号（`client_id`）既录 zh-CN 又录 en、每种语言至少 5 句的 125 人，去掉作为 TS 训练目标出现过的 47 人，剩 78 人（`export_bilingual_pool.py`）。干扰人取 Common Voice 中文 test/dev、英文 test 的其他说话人（已去掉双语目标）。同一人中英文之间的 ECAPA 余弦平均 0.673，最低 0.356，不同人平均 0.172（每人数值见 `source/pools/cv-bilingual-ecapa.json`）。
  - **合成（tts-）**：50 个音色，参考音频取 AISHELL-1 test 的 20 人和 LibriSpeech test-clean 的 30 人，用 Qwen3-TTS-12Hz-1.7B-Base 克隆后各说 10 句中文、10 句英文（`tts_crosslingual_pool.py`）。注册和混合段都是合成音，两种注册之间只有语言不同。
    - 质检（`qc_tts_pool.py`）：用候选包的普通 ASR 转写，错误率超过 30% 的 61 句去掉；31 句因生成停不下来去掉。保留中文 423 句、英文 485 句。
    - 同一音色中英文之间的 ECAPA 余弦平均 0.835，最低 0.65，不同音色平均 0.157，没有音色被去掉。
- **场景**（每种来源 × 每种注册各一个划分）：
  - 单人（solo）；
  - 1 个、2 个干扰人，目标在场（k1、k2，SIR −3～3 dB）；
  - 1 个、2 个干扰人，目标缺席（abs1、abs2）。

  真人每划分 120 条，合成每划分 100 条，两个版本各 2,200 条。底噪与房间响应缓存同 `ts_asr_benchmark` v4。
- **评测集**：`ts-asr-crosslingual@v1-20261109`（中文混合段）、`ts-asr-crosslingual-en@v1-20261109`（英文混合段）。看同一组里 `-cross` 与 `-same` 的差：目标在场看字错率与漏识率，缺席看误输出率。
- **不能说明的**：只测语言不同，不测注册与混合段录音设备不同（Common Voice 同一账号的两种语言多为同一设备）。只用于评测，不进训练。
- **西班牙语版 `es-v1-20261111`**（混合段西语，配方 `recipe-crosslingual-es.yaml`，评测集 `ts-asr-crosslingual-es@v1-20261111`）：
  - **只有真人部分，跨语言注册只有英文**：Common Voice 里同一账号录西语（dev/test）又录英文、每种语言至少 5 句的 61 人，去掉作为 TS 训练目标出现过的 22 人（中英 TS 训练目标与西语 TS 场景池目标的并集，`source/pools/es-v1-20261111/ts-training-targets.json`），剩 39 人。同一账号录西语与中文的只有 3 人，且都不到 5 句，所以没有中文注册。
  - **西语语句只取 dev/test**：西语训练用 `common_voice_es@es-train-v1-20261108` 的 train；导出时核对这些人不在 es train（`export_bilingual_pool.py --held-out es`，否则报错退出）。英文语句与中英版本一样取 en 全部划分（39 人的英文都在 en train）。
  - **同一账号不一定是同一个人**：有的账号西语是一个人、英文是另一个人，或英文里混着别人的录音。`qc_bilingual_identity.py` 用 ECAPA 逐句核对：西语句与本人其他西语句、英文句与本人西语句的余弦都要 ≥ 0.5（其他人的 99.9 分位约 0.50），每种语言仍需至少 5 句。39 人里去掉 4 人，剩 35 人（西语 177 句、英文 534 句）。核对后同一人西语与英文之间平均 0.80、最低 0.70，不同人平均 0.14（逐句数值见 `source/pools/es-v1-20261111/cv-bilingual-identity.json`）。
  - 干扰人取 Common Voice 西语 dev/test 的其他说话人（已去掉与英文同账号的人）。场景与中英版本的真人部分相同，每划分 120 条，共 10 个划分 1,200 条。
  - **质检（`qc_crosslingual.py`，构建时在登记前自动运行，任一组不过即非零退出、不登记）**：每组 same/cross 都在且条数等于配方与中英版本（120）；在场划分全部有目标与非空参考、缺席划分全部为空；注册语句属于本人、来自该划分的 `enroll_pool`，且不与混合段重复；干扰人不是目标；混合段完全相同的配对不少于 90%。本版本 594/600 对混合段完全相同（solo 119、k1 118、k2 117、abs1 120、abs2 120），目标在场占 60%（与中英相同），报告在 `versions/es-v1-20261111/qc.json`。
  - **缺口**：没有合成音色部分（中英版本有 50 个 Qwen3-TTS 音色），也没有西语混合段配中文注册。
- **葡萄牙语版 `pt-v1-20261117`**（混合段葡语，配方 `recipe-crosslingual-pt.yaml`，评测集 `ts-asr-crosslingual-pt@v1-20261117`），做法与西语版相同：
  - Common Voice 同一账号录葡语（27.0 dev/test）又录英文、每种语言至少 5 句的 92 人，去掉 TS 训练目标（与西语版同一份名单）40 人，剩 52 人；ECAPA 逐句身份核对去掉 8 人，剩 **44 人**（葡语 539 句、英文 1,412 句，`source/pools/pt-v1-20261117/cv-bilingual-identity.json`）。同一账号录葡语与中文的 0 人，所以没有中文注册。
  - 葡语语句只取 dev/test，导出时核对目标不在葡语训练版本 `common_voice_pt@pt-train-v1-20261117` 里（`export_bilingual_pool.py --languages pt en --held-out pt`）。干扰人取 CV 葡语 dev/test 的其他说话人。
  - 质检（`qc_crosslingual.py`）通过：10 个划分各 120 条，600/600 对混合段完全相同，目标在场 60%。缺口同西语：没有合成音色部分，没有中文注册。
- **阿拉伯语版 `ar-v1-20261127`**（混合段阿拉伯语，配方 `recipe-crosslingual-ar.yaml`，评测集 `ts-asr-crosslingual-ar@v1-20261127`），做法与西语、葡语版相同：
  - Common Voice 同一账号录阿拉伯语（24.0 dev/test）又录英文、每种语言至少 5 句的 59 人，去掉 TS 训练目标（与西语、葡语版同一份名单）21 人，剩 38 人；ECAPA 逐句身份核对去掉 6 人，剩 **32 人**（阿拉伯语 951 句、英文 871 句，`source/pools/ar-v1-20261127/cv-bilingual-identity.json`）。同一账号录阿拉伯语与中文的 0 人，所以没有中文注册。
  - 阿拉伯语语句只取 dev/test，导出时核对目标不在 CV 24.0 ar train 里（`export_bilingual_pool.py --languages ar en --held-out ar`）。干扰人取 CV 阿拉伯语 dev/test 的其他说话人。
  - 质检（`qc_crosslingual.py`）通过：10 个划分各 120 条，597/600 对混合段完全相同（k2 117），目标在场 60%。缺口同西语、葡语：没有合成音色部分，没有中文注册。

## 开发集（ts_asr_dev）

`ts_asr_dev@v1-20261017`：3,240 条、54 个场景，配方 `scripts/ts_benchmark/recipe-pvad-dev.yaml`。用与 v3 相同的场景定义，换成各语料 dev 划分的说话人（KeSpeech、MagicData、AISHELL-1 dev，共 159 位，与 train、test 都不重叠）和新种子，用来选模型和阈值（`amphion-tse/pvad-dev@v1-20261017` 的合成部分），**不进训练，也不作最终评测**。

- 只保留个性化 VAD 评测集用到的场景组：注册音频劣化（不含 contam0）、进场离场与缺席、纯噪声、环境与设备；每个场景 60 条。
- 没有 AISHELL-3（它的 test 与 train 共用说话人），所以没有 `dom-studio`；dev 划分里几乎没有 0.5–1.6 秒的短语句，所以没有 `dyn-short`；也没有业务真实注册（`realreg`）。
- 噪声、底噪与房间响应沿用 v3 的素材（`--noise-cache` / `--rir-cache` 指向 v3 的 `source` 目录），噪声片段与评测集有重合，只影响选模；训练照常排除这些片段。`abs-hard` 的相近说话人向量在 `source/v1-20261017/speaker-embeddings.npz`。

## 一条记录

- `task = "ts_asr"`，`audio_slots` 依次是 `enrollment` 和 `mixture`。
- `target`：目标说话人在混合音频里所有语句按时间顺序拼接的文本；目标缺席或没有说话声时为空字符串，同时 `labels.target_present = false`。
- 干净注册（`enroll_condition = clean`）保存整条语句，由客户端取前 3 秒，和部署行为一致；其余劣化条件保存的就是模型实际收到的 3 秒。
- 混合音频不超过 27 秒（TS 服务的单段上限）。
- `labels`（用于切片）：`scenario`、`group`、`kind`（pos / neg / nonspeech）、`schedule`、`n_interferers`、`enroll_condition`、`noise`、`snr_db`、`reverb`、`target_overlap_ratio`（目标语句时间内有干扰人说话的比例）、`interferer_gain_db`、`interferer_gap_s`、`target_gap_s`、`hard_cosine`、`duration_s`。
- 20261210 起新构建的目标在场记录另有 `target_segments`、`target_silence`（见「目标沉默区间标注」）。
- `metadata`：种子、目标说话人、注册语句、目标语句和每个干扰人的语句（文本、起止时间、增益）。用它可以判断输出是不是转写了干扰人。

## 数据来源

说话人只来自各语料的**官方 test 划分**，训练没有见过这些说话人：

| 池 | 来源 | 说话人（合格） |
| --- | --- | --- |
| studio | AISHELL-3 test，棚内朗读，有性别 | 108 |
| phone | KeSpeech test（手机，含方言口音，取 250 位）、MagicData test、AISHELL-2 test | 151 |
| read | AISHELL-1 test | 20 |
| mixed | 上面三个池的并集 | 279 |

合格条件：长度 1.5–9 秒的语句不少于 6 条，且至少一条不短于 3.5 秒（作注册）。噪声用 MUSAN 噪声与音乐、AudioSet 道路交通；房间响应是 DNS5 脉冲响应包里按文件名哈希抽取的 300 个（保存在 `source/<版本>/rir/`）。

## 合成规则

- 每条语句先归一到 −25 dBFS，再按信干比（SIR，目标减干扰，负值表示干扰更响）加增益，所以电平只由增益决定；干扰人每人再随机 ±2 dB。最终峰值归一到 0.5。
- 目标说话人只说**完整语句**；干扰人的最后一句可能被片段末尾截断，加 30 ms 淡出，近似 VAD 切段。
- 干扰人的发言间隔按样本在「稠密 / 中等 / 稀疏」三档里随机，目标和干扰人的重叠程度因此在同一场景内有变化，实际值记在 `target_overlap_ratio`。`burst`、`enter`、`leave`、`short` 场景里别人持续说话（间隔 0–0.5 秒）。
- 目标发言时机（`schedule`）：`full` 连续说话；`burst` 别人一直说，目标只在中间插 1–2 句；`enter` 前半段没有目标，后半段加入；`leave` 目标先说，前半段结束后离场；`alternate` 多人轮流，几乎不重叠；`overlap` 与某个干扰人语句同时开始；`short` 目标只说约 1 秒的短语。
- 目标缺席（`neg`）：注册人是另一个人，不在混合音频中。`abs-hard` 用 ECAPA 余弦相似度挑与某个干扰人最相近的 5 位之一（平均余弦 0.53；同一说话人均值 0.62，不同说话人 p95 0.42），向量保存在 `source/<版本>/speaker-embeddings.npz`。
- 没有说话声（`nonspeech`）：只有噪声、音乐、交通或近乎静音。
- **配对设计**：`enroll-*` 的 9 个条件共用同一批基础场景（相同的说话人、语句、时间和增益，只改注册音频），`dom-clean`、`dom-reverb-noise`、`dom-music`、`dom-traffic` 共用同一批场景（只改背景），`abs-hard` 与 `abs-k2` 共用同一批干扰人（只改注册人）。场景、注册和背景使用三个独立的随机流，所以条件间的差值是配对差值，区间比独立抽样窄得多；`labels.pair` 标明配对组，`analyze.py` 输出配对差值。
- 同一份配方、种子和语料版本生成相同的场景和增益；音频文件通过 `speaker_embeddings.py`、`build.py` 重新生成。

## 场景

「目标在场」报转写字错率（CER）和漏识率，「目标缺席」和「没有说话声」报误输出率。每个场景 150 条（`enroll-*`）或 120 条（其余）。

### A 注册音频劣化（18 个，同一批基础场景：目标 + 1–2 个干扰人）

条件：`clean`、`short1`（仅 1 秒语音）、`lead_silence`（开头 1.5 秒静音）、`lp4k`（4 kHz 低通）、`noise10`（MUSAN 噪声 10 dB）、`reverb`（房间响应）、`contam10` / `contam0`（叠加另一说话人，SIR 10 / 0 dB，后者标签含糊只作压力测试）、`quiet`（降 25 dB，此前实测不敏感，作对照）。每个条件分 `-pos`、`-neg` 两个 split。

### B 进场、离场与缺席（22 个）

`dyn-solo`（对照）、`dyn-full-k1/k4`、`dyn-burst-k1/k2/k4`、`dyn-enter-k2`、`dyn-leave-k2`、`dyn-alternate-k2/k4`、`dyn-overlap-k1/k3`、`dyn-short-k1/k3`、`dyn-target-quiet`（目标轻 6–12 dB）、`dyn-target-loud`（对照）；缺席：`abs-k1/k2/k4`、`abs-hard`、`abs-long`（22–26.5 秒）、`abs-short`（0.4–1.2 秒）。

### C 没有说话声（6 个）

`nonspeech-noise`、`-music`、`-traffic`、`-quiet`、`-short`（0.3–1 秒）、`-long`（22–26.5 秒）。

### D 环境与设备（14 个）

无背景（配对对照）、混响加噪声、背景音乐、道路交通各分在场与缺席；`dom-solo-music`、`dom-solo-traffic`（目标单独说话加背景）；手机录音与棚内录音各分在场与缺席。

### E 真实注册录音（4 个，仅 v2）

`realreg1-neg`、`realreg2-neg`、`realreg1-music`、`realreg2-music`，见上文「v2 与 v1 的区别」。

## 评测

```bash
ae open-audio-llm ts-asr --model <权重> --data_config <eval-set.yaml> --split_group evaluation \
  --samples_per_source 0 --tsasr-server-url <SEP 服务> --tsasr-served-model <名称> --output_dir <目录>
```

需要 TS 服务（`serve/tsasr.yaml`，插入 `[SEP]`）。`data_config` 用 AmphionEval 的评测集 `open-audio-llm/ts-asr-benchmark@20261013`，设置 `AUDIO_DATA_CATALOG` 和 `AUDIO_DATA_ROOTS_FILE`（别名 `ts_asr_benchmark`）。AmphionEval 报告每个场景的 CER、漏识率和误输出率。更细的诊断（转写了干扰人的比例、复读、按重叠程度和干扰人数切片、配对差值）用 `scripts/ts_benchmark/analyze.py`；`--compare <另一次运行>` 在同一批样本上给出两次运行（两个模型或两个 checkpoint）的配对差值，是训练前后对比的标准方式。`scripts/ts_benchmark/gate_scores.py` 输出每条记录的说话人验证分数（WeSpeaker ECAPA 余弦），用于评估外部验证门。

## 它能和不能说明什么

- 能：模型在可控的场景因素上怎么变化，每个因素独立可比；同一模型换训练后能否修复。
- 不能：真实手机麦克风、户外、真实对话的绝对表现。语音来自朗读语料，没有真实对话的韵律、情绪和抢话；噪声与混响是合成的；说话人数有限。真实数据靠 `business_feedback` 的业务批次和真实会议窗口评测补充。
- 每个场景只有 120–200 条，单个场景的差异需要看置信区间，不要读到小数点后。同一模型两次独立运行的差异：误输出率平均 0.4、最大 1.7 个百分点，CER 平均 0.5、最大 1.9 个百分点，所以小于 2 个百分点的差异按噪声处理。
- v1 的场景没有噪声底，会低估误输出；v2 的噪声底是合成的白噪声或粉红噪声，不是真实房间噪声。
- 音乐来自 MUSAN，几乎没有带人声的歌曲；评测里没有带人声的歌。
- 合成语料里「目标说话人」只是语句的随机组合，没有同一说话人的情绪、语速一致性。

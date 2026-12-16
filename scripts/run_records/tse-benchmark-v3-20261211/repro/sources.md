# TSE benchmark v3：输入音频可复现性审计（2026-12-15）

## 结论摘要

1. **只靠“清单 + 混合脚本 + seed + 公开原始语料”不能让用户得到逐位一致的输入音频。** 12 类输入里，直接读公开原始文件就一致的有 6 类（LibriSpeech test-clean、AISHELL-3、MUSAN、DNS5 噪声、babble 噪声、VCTK 池），真实部分的 5 个公开来源（AliMeeting、AMI、CHiME-6、DiPCo、NOTSOFAR）的混合音也是纯切片、逐位一致。这些我们都用本机原始文件重生成并逐样点比对过。
2. **三处靠不住，需要随包交付派生音频**：(a) **Emilia2 是内部数据，不公开**（m4a→16 kHz FLAC 的转码链本机文档齐全，但用户拿不到源），涉及合成 1,658 个文件（182 MB）+ 真实部分 105 个窗口混合音（75 MB）+ 94 个注册段切片（33 MB）；(b) **DeepFilterNet3（SE）只在 GPU 上逐位复现**：同机 A800（GPU 3/7，torch 2.10.0+cu128）重跑 18 个样本（合成 6 + 真实注册段 12），GPU 全部与已存文件逐位相同（最大差 0），多次重跑也相同；**CPU 全部不同**（最大绝对差 1e-5～1.5e-3，相对误差 −62～−96 dB，与线程数 1/2/8 无关、CPU 自身可重复）。用户的 GPU/torch 版本不同时能否一致没有测过，不能保证；(c) 真实注册段的“切片起点”在记录里按毫秒四舍五入，75/193 条重切会差 1–8 个样点，已用搜索还原出精确样点（`real_cuts.json`）。
3. **推荐交付**：Emilia2 派生 FLAC（需先确认许可，见下）+ SE 输出（合成 518 个 float32 wav，176 MB；真实 222 个最终注册段 wav）+ `real_cuts.json` + `input_hashes.json`（6,636 条，含原文件 sha256 与渲染器实际读到的 float32 样点 sha256，用户在渲染前先校验输入）+ babble 池的话语顺序表（或直接发 test 400 条 babble，约 260 MB）。SE 脚本可作为可选项发给用户，但要写明它与我们的结果不是逐位一致（−62～−96 dB）。
4. 路径是本机绝对路径，用户需要按 `input_hashes.json` 里的 `path` 做一次映射。本机原始文件是否与官方下载包字节一致，本地没有官方校验值可比（MUSAN、LibriSpeech、AISHELL 目录里没有 md5 清单）；用户侧用 `sha256_f32` 校验即可发现不一致。
5. 顺带发现（不在本次范围）：合成噪声用的 `dns5_noise_train/v1-20261016` 是“训练用噪声”集（其 README 写明它避开旧 ts_asr_benchmark v3 的片段），本 benchmark 又取自同一目录，若训练线用了这个噪声集，评测噪声与训练噪声有重合，需另核。

## 逐来源表（合成部分）

读取方式统一为 `gen/build.py:read_segment`（soundfile float32 → 多通道取平均 → 采样率≠16 k 时 `scipy.signal.resample_poly(float32)`）。计划里用到的文件数：见 `used_inputs.json`。

| 来源（计划中用到） | 原始语料及是否公开 | 从原始文件到我们读取的文件 | 逐位可复现？（证据） | 补救 |
|---|---|---|---|---|
| aishell2-test（SE 档，225 个文件；`screen/full-out/se/zh-aishell2-test/*.wav`） | AISHELL-2 的 DEV-TEST-SET（Android/test，10 名说话人）。OpenSLR 56（凭记忆，需核对许可；本地无 URL 记录） | 原始 16 kHz int16 wav → `tools/se.py`（`gen/run_screen.py` 调用）：读入→ 16k→48k（torchaudio resample）→ DeepFilterNet3 0.5.6（`init_df()` 默认，GPU 0，`torch.set_num_threads(2)`）→ 48k→16k → 写 **float32 wav**（无量化）。文件名为 `<corpus>:<id>.wav` | **GPU 逐位一致；CPU 不一致。** 3 个文件 ×（GPU7 两次、GPU3 一次）与已存文件 `np.array_equal` 全真，最大差 0；CPU（1/2/8 线程）最大差 6e-6～2.5e-5，int16 量化后仍有 909～1208 个样点不同。证据 `/tmp/tse-se-test/cmp.json`（摘要见本文末） | 随包交付这 225 个 SE 后 float32 wav（51 MB）；AISHELL-2 许可需核对能否再分发派生音频。SE 脚本仅作可选（与我们的结果相差 −62～−96 dB，不逐位一致） |
| librispeech-test-other（SE 档，293 个文件） | LibriSpeech test-other，OpenSLR 12，CC BY 4.0，公开 | 原始 16 kHz flac → 同上 SE → float32 wav | 同上：3 个文件 GPU 一致，CPU 不一致（最大差 1.4e-5～1.5e-3；最差一条 9,056 个 int16 样点不同） | 随包交付 293 个 SE 后 wav（125 MB，CC BY 允许） |
| aishell3（540） | AISHELL-3 test，OpenSLR 93，公开（Apache 2.0，凭记忆） | 原始文件**直接读**，44.1 kHz int16 单声道 wav；渲染时 `resample_poly(160/441)` 到 16 k（不落盘） | **一致，且与 scipy 版本无关**：同 12 个文件在 scipy 1.15.3/1.17.1/1.18.1（numpy 1.26/2.4/2.5）下重采样结果 sha1 全相同 | 无需交付音频；校验用 `input_hashes.json` 的 `sha256_f32`。注意：用户必须用 `resample_poly` 的同样参数，不能换别的重采样器 |
| librispeech-test-clean（286） | LibriSpeech test-clean，OpenSLR 12，公开 | 原始 flac 直接读（16 kHz，无处理） | **一致**（无处理；flac 无损） | 无 |
| vctk（483；`ts_asr_benchmark/source/pools/vctk-tts-unified-v0.1-mic1/audio/<spk>/<id>.flac`） | CSTR VCTK Corpus 0.92（Edinburgh DataShare，CC BY 4.0；本地登记为 `DATA-TTS/VCTK`，来源版本号凭 Lance 里的 48 kHz FLAC 推断），公开 | 内部 Lance 发布 `vctk@tts-unified-v0.1`（48 kHz FLAC，`source_key` 以 `_mic1` 结尾）→ `adc-ctx-clean/scripts/ts_benchmark/export_tts_pool.py`：`resample_poly(1/3)`(float32) → clip → PCM_16 FLAC，每说话人按 sample_id 的 sha256 最小取 80 条 | **池文件可由 Lance 逐位重生成**：随机 8 个文件，用 Lance 里的 48 k 音频重做上述步骤，解码样点与池文件 8/8 完全一致。**未能验证的一环**：Lance 里的 48 kHz FLAC 是否与官方 `p225_001_mic1.flac` 逐位相同（本机没有官方包） | 用户端：官方 `<id>_mic1.flac` →同样的 resample_poly→clip→PCM16；先对 `sha256_f32` 校验，不一致再改发 483 个池文件（32 MB，CC BY 允许）。建议直接发这 483 个文件更稳 |
| emilia2-short（814；`sources/audio/emilia2-short/<lang>/<episode>/<id>.flac`） | **Emilia2：内部数据，不公开**（登记里来源为 DATA-TTS/Emilia2，AAC m4a 44.1 kHz）。公开的 Emilia（HF `amphion/Emilia-Dataset`）切分与文件不同，对不上 | 内部 Lance `short-lance-20261023`（44.1 kHz，所有行 `source_sample_rate=44100`）→ `sources/tools/emilia_short.py`：读入 → 取均值 → `resample_poly(160/441)` → PCM_16 FLAC | 用户**无法**从公开数据重生成。我们这边链条脚本齐全（可内部重做，未重测） | **必须随包交付** 814 个 FLAC（89 MB）。许可需先确认（Emilia 为 CC BY-NC；内部 Emilia2 的再分发权限未知） |
| emilia2-long（844） | 同上，Emilia2 long（`m4a-128k`，AAC-LC 128 kbps 44.1 kHz） | m4a → `emilia2-extracted-flac16k-20261012/scripts/convert.py`：FFmpeg 7.0.2 内 soxr(precision 28) 重采样到 16 k、单声道，`round(gain*x*32768)` 量化（峰值超限整条降增益；m4a 已删）→ 16 k FLAC；再按 carrier json 的 `rel_start/end_samples`（44.1 k 样点→`round(x*16000/44100)`）切句，写 PCM_16 FLAC（`sources/tools/emilia_long.py`） | 同上，**公开用户不可复现**。另：AAC 解码依赖 FFmpeg 版本，m4a 已删，本机也不能再核 | **必须随包交付** 844 个 FLAC（93 MB），许可同上 |

## 逐来源表（噪声）

| 来源 | 原始语料及是否公开 | 派生 | 逐位可复现？（证据） | 补救 |
|---|---|---|---|---|
| MUSAN noise（595 文件/831 段）、music（425 文件/827 段） | MUSAN，OpenSLR 17，公开。本地 `musan-c1ede262`：noise 843+87=930 个，music 660 个（官方 music 660；noise 数与官方是否一致未核） | 无处理：原始 16 kHz int16 wav，计划里给 `start/end` 秒，按 `round(秒*16000)` 取样点（`noise-pool.json` 里的人声概率筛选只决定窗口，窗口已写进计划） | **一致**（无处理）。证据：计划自带窗口；本地没有 md5 可与官方包比对，用 `input_hashes.json` 校验 | 无；随包附 `noise-pool.json` 的窗口表（计划里已有） |
| DNS5 audioset（705）、freesound（142） | DNS-Challenge 5 fullband 噪声包 `datasets_fullband.noise_fullband.{audioset_000..006,freesound_000,001}.tar.bz2`（microsoft/DNS-Challenge，公开）。原始包在本机 `/workspace/data/DATA-TTS/dns5/` | `adc-ctx-clean/scripts/ts_robust/prepare_training_noise.py:noise_job`：tar 内 wav（48 kHz）→ `resample_poly(1/3)` → 截 30 s → RMS 归一到 −30 dBFS（float64 求 RMS）→ clip → 16 k PCM_16 FLAC；**文件名 = `dns5_<pool>-` + sha256(`<tar 名>/<成员名>`)前 12 位**（用户可由原包算出，无需改名表） | **一致**：从原始 tar 流式重生成 audioset 6/6、freesound 6/6 个文件（跳过前 80 个被旧基准占用的成员），解码样点与已存 FLAC 全同（scipy 1.17.1）。脚本 `repro/test_dns5.py` | 发布 `prepare_training_noise.py` 的 `noise_job` 逻辑（或精简版）+ 说明跳过规则（旧基准用过的成员不生成）。用户需下载 ~39 GB DNS5 噪声包；可只留计划里的 847 个 id 的成员名表（我们可以用同一 sha 规则导出 `id→tar 成员` 对照） |
| babble（en/zh test 各 200 条，计划用到 314 个文件） | 合成：LibriSpeech train-clean-100（en，OpenSLR 12）+ AISHELL-1 train（zh，OpenSLR 33），都公开。脚本 `adc-ctx-clean/scripts/synthesize_babble_noise.py`，seed 20261013 | 按 seed 的 `random.Random(str)`：选说话人、挑句子、随机间隔、增益，叠加后缩放到 −25 dBFS RMS，峰值>0.95 则整体缩放，写 16 k PCM_16 FLAC | **脚本与输入顺序一致时逐位一致**：en/zh test 的第 0、1、7 条（共 6 条）用该脚本在 Python 3.11/numpy 2.4.6/scipy 1.17.1 和 Python 3.12/numpy 2.5.3/scipy 1.18.1 下重生成，解码样点和元数据都与已存文件完全一致。**但**脚本依赖内部 lhotse 清单 `librispeech@legacy-20260804`、`aishell@legacy-20260804` 里**话语的存放顺序**（`rng.choice` 按下标取），公开用户没有这份顺序，拿官方目录排序会得到不同结果 | 二选一：(a) 发 test 的 en/zh 各 200 条 babble flac（约 260 MB，CC BY/Apache 派生，可发）；(b) 发“说话人→话语 id 有序列表”（几百 KB）+ 脚本。推荐 (a)，更简单 |

## 逐来源表（真实场景）

窗口混合音 = 原始录音某通道的一段样点，`real/scripts/write_audio.py: read()` → PCM_16 wav → `gen/real_build.py` 再 `read_segment`→`write_wav(PCM_16)`。我们对**全部 300 个窗口**（zh 150、en 150）从本机原始录音重做，与 `release/real-*/audio/*/mixture/*.wav` 逐样点比较：**300/300 一致**，采样率均为 16 kHz，无重采样（`repro/test_real_mix.py`，结果 `repro/real_mix_test.json`）。

| 来源（窗口数） | 原始语料及是否公开 | 混合音的取法 | 混合音逐位一致？ | 注册段链条与结论 |
|---|---|---|---|---|
| AliMeeting（75） | OpenSLR 119（Eval_Ali、Test_Ali），公开（CC BY-SA 4.0，凭记忆） | `*_far/audio_dir/*_MS*.wav` 8 通道 WAVEX，取通道 0，按样点范围切 | 75/75 | 注册段取自耳麦 `*_near/audio_dir/<会议>_N_SPKxxxx.wav`；见下“注册段” |
| AMI（37） | AMI 会议语料（公开，CC BY 4.0）。本地是官方目录结构 `ami_sdm/.../<会议>/audio/<会议>.Array1-01.wav`（本机拷贝来源无记录） | Array1-01 单通道 16 k wav 直接切 | 37/37 | 注册段取自 HF `edinburghcstr/ami` ihm 的整句 parquet（commit 46f28f25，CC BY 4.0，公开，`hf-snapshot.json` 有 sha256）；该步骤 29/29 逐位一致（不重采样） |
| CHiME-6（9） | OpenSLR 150（CHiME-6，dev/eval tar.gz），公开（需遵守其使用条款，需核对） | `<场>_U01.CH1.wav` 单通道 16 k 切 | 9/9 | 注册段取自 `<场>_Pxx.wav`（双耳取通道 0），先 −26 dBFS RMS 固定增益（`write_audio.level`，增益由切片自身 RMS 决定，纯 numpy 运算）；3 条里 3 条需修正毫秒取整（见下） |
| DiPCo（37） | Zenodo 8122551（`zenodo-record.json`：CDLA-Permissive-1.0），公开 | `<场>_U01.CH1.wav` 切 | 37/37 | 近讲 `<场>_Pxx.wav`，同样 −26 dBFS 增益；16/16 条重切一致 |
| NOTSOFAR-1（37） | NOTSOFAR-1 官方 `240825.1_eval_full_with_GT`（Microsoft 发布，公开；本地目录名带 hf 前缀，具体下载地址本地没有记录，需核对） | `mc_plaza_0/ch0.wav` 切 | 37/37 | 近讲 `close_talk/CT_*.wav`；35 条里 30 条需修正毫秒取整 |
| Emilia2-dialog（zh 75 + en 30） | **内部，不公开** | 原始对话 16 k FLAC（内部转码，见上）直接切 | 105/105（用我们本机原始） | 用户无法重做：**必须发 105 个窗口混合音（75 MB）和 94 个注册段切片（33 MB）** |

### 真实注册段链条（三步）与逐位复现情况

| 步骤 | 做法 | 结果 |
|---|---|---|
| A 原始→切片（`real/audio/enroll/<id>.wav`，PCM_16） | `write_audio.do_enroll` / `refine_offsets`：近讲（或混合音同通道）取 `[起点−0.25 s, 终点+0.25 s]`，AliMeeting/NOTSOFAR/CHiME-6 再按近远场 GCC-PHAT 偏移平移（偏移可能在 refine 阶段被改成本场中位数），CHiME-6/DiPCo 加固定增益 | 清单里记录的 `src_start/src_end` 只保留到毫秒。222 个去重注册段中，用记录值重切：147 条一致，75 条（AliMeeting 42、NOTSOFAR 30、CHiME-6 3）起点差 1–8 个样点（长度相同）；用 ±40 样点搜索，75/75 都找到使其逐位一致的精确起点（`repro/real_enroll_lags.json`）。精确样点范围已写入 `repro/real_cuts.json`（`start_sample`、`n_samples`、`gain_db`） |
| B SE | `tools/se.py`，与合成相同（GPU 0；`real-out-fix` 有 19 条后来重跑） | 12 个注册段（每个来源 2 条，含 CHiME-6/DiPCo 的增益切片，其中 4 条来自 `real-out-fix`；GPU 7）**12/12 逐位一致**；CPU 12/12 不一致（最大差 2.5e-5～1.2e-3） |
| C 裁静音+峰值 | `gen/prep_pool.features`（silero VAD v6.3，`min_silence_duration_ms=100, speech_pad_ms=30`，首尾保留 0.5 s）→ 乘 `min(1, 0.9/peak)` → PCM_16 | 用已存 SE 输出重做，222 条中 **222/222 逐位一致**（`repro/test_real_enroll.py`）。注意：裁剪区间没有写进清单，需要重算 VAD（silero 的 CPU/GPU 与版本影响未测），建议把区间随 `real_cuts.json` 发出 |

**真实注册段总结**：来源是公开语料的（AliMeeting、AMI、CHiME-6、DiPCo、NOTSOFAR，共 128 个）A、C 步可逐位复现（A 需用精确样点表），B 步（SE）仅 GPU 一致 → **发 128 个最终注册段 wav 最省事**（含 SE，几十 MB）；Emilia2-dialog 的 94 个必须发。加上 `enroll_degraded` 条件是由同一注册段 + 随包房间响应 + 噪声渲染，已验证渲染逐位一致，不在本审计范围。

## 复现环境记录

- SE：`tools/env`：Python 3.11.17、torch 2.10.0+cu128、deepfilternet 0.5.6（torchaudio 垫片）、numpy 2.4.6、scipy 1.17.1、soundfile 0.14.0/libsndfile 1.2.2；GPU A800-SXM4-80GB（sm_80）。
- 没有测的：其他 GPU 型号/CUDA/cuDNN/torch 版本下 SE 是否一致；libsndfile ≠1.2.2 时 float→int16 量化与 FLAC 解码是否一致（三个 Python 环境实测都是 1.2.2，写出的 PCM16 wav md5 相同，但没有旧版对照）；silero VAD 在不同机器上的裁剪边界。

## 附：SE 重跑明细（合成 6 条，`/tmp/tse-se-test`，结果 cmp.json）

| 文件 | GPU7 第 1 次 | GPU7 第 2 次 | GPU3 | CPU（1/2/8 线程相同） 最大绝对差 / 不同的 int16 样点 |
|---|---|---|---|---|
| aishell2-test:AT0022W0290 | 相同 | 相同 | 相同 | 2.5e-5 / 1100 |
| aishell2-test:AT0024W0243 | 相同 | 相同 | 相同 | 6.0e-6 / 909 |
| aishell2-test:AT0022W0473 | 相同 | 相同 | 相同 | 1.8e-5 / 1208 |
| librispeech-test-other:8188-269288-0024 | 相同 | 相同 | 相同 | 4.9e-5 / 2558 |
| librispeech-test-other:8461-281231-0037 | 相同 | 相同 | 相同 | 1.5e-3 / 9056 |
| librispeech-test-other:7975-280057-0010 | 相同 | 相同 | 相同 | 1.4e-5 / 1261 |

“相同”均指与 `screen/full-out/se/...` 里已存的 float32 wav `np.array_equal` 为真。

## 本目录文件

`sources.json`（同内容）、`used_inputs.json`（计划实际引用的输入，按类别）、`input_hashes.json`（6,636 条 sha256）、`real_cuts.json`（300 窗口 + 222 注册段的精确样点范围）、`real_mix_test.json`、`real_enroll_AC.json`、`real_enroll_lags.json`，以及测试脚本 `collect_used.py`、`hash_inputs.py`、`test_real_mix.py`、`test_real_enroll.py`、`test_real_enroll_lag.py`、`test_dns5.py`、`make_real_cuts.py`。

# 伪造语音检测训练数据（AF-642）

AF-642 入库的伪造语音检测训练数据：前三批由马浚杰从官方源下载后传到 COS 暂存目录，开发机拉取后逐个文件对照上传清单的 SHA256 核对；第四批由开发机直接从官方源下载，和发布方公布的校验值核对。所有版本的记录都是 `audio-record/1.0`，`task: deepfake_detection`，`target` 为 `bonafide`（真人）或 `spoof`（伪造），`labels` 里有来源、生成系统或攻击编号、说话人（有的话）。评测用 [speech_deepfake_bench](../../catalog/speech_deepfake_bench.yaml)，不进训练。

| 版本 | 语言 | 条数 | 真人 / 伪造 | 小时 | 许可 | 训练 |
|---|---|---:|---|---:|---|---|
| `ljspeech@1.1` | en | 13,100 | 13,100 / 0 | 23.9 | 公有领域 | 可 |
| `wavefake@zenodo-5642694` | en、ja | 101,700 | 0 / 101,700 | 181.1 | CC BY-SA 4.0 | `train_ljspeech` 91,700 条和 `train_jsut` 10,000 条均可，按各自的源录音编号检查留出 |
| `asvspoof2019_la@datashare-10283-3336` | en | 25,380 | 2,580 / 22,800 | 24.2 | ODC-By 1.0 | 可 |
| `asvspoof2015@datashare-10283-853` | en | 263,151 | 16,651 / 246,500 | 232.9 | CC BY 4.0 | 可（train、dev、eval 三个划分） |
| `asvspoof5@zenodo-14498691` | en | 182,357 | 18,797 / 163,560 | 604.0 | ODC-By 1.0 | 可 |
| `dfadd@hf-dfc1eeab3cb0` | en | 200,465 | 42,965 / 157,500 | 213.3 | MIT（真人 VCTK，CC BY 4.0） | 可 |
| `librisevoc@zenodo-15127251` | en | 92,407 | 13,201 / 79,206 | 242.9 | CC BY-SA 4.0 | train 73,920 条可；`spoofradar_test` 18,487 条不可 |
| `fakeorreal_norm@yorku-20250429` | en | 53,868 | 26,941 / 26,927 | 47.6 | 发布方未写明 | 可 |
| `speechfake@modelscope-master-20261215` | en、zh 等 18 种 | 869,790 | 240,636 / 629,154 | 1,098.0 | CC BY 4.0，部分生成工具为 GPL-3.0 / MPL-2.0 | 可 |
| `add2023_track1_2@zenodo-12151404` | zh | 27,084 | 3,012 / 24,072 | 23.7 | CC BY-NC-ND 4.0（非商用） | 可（创始人 12-15 决定） |
| `add2023_track3@zenodo-12179632` | zh | 22,397 | 3,200 / 19,197 | 34.9 | CC BY-NC-ND 4.0（非商用） | 可（创始人 12-15 决定）；7 类算法标签，类 6 是真人 |
| `replaydf@hf-7e9b41244104` | en、de、fr、es、it、pl | 52,800 | 26,400 / 26,400 | 133.8 | CC BY-NC 4.0（非商用） | 可（创始人 12-15 决定） |
| `codecfake_ucas@zenodo-13838106` | zh、en | 740,747 | 105,821 / 634,926 | 706.5 | CC BY-NC-ND 4.0（非商用、不得演绎） | 可。对 `codecfake` 做源语句隔离的盲测时排除整版 |

[CodecFake（UCAS）](../../catalog/codecfake_ucas.yaml) 只收 `label/train.txt` 列出的训练录音。`train_aishell3` 有 492,716 条中文，`train_vctk` 有 248,031 条英文。每条真人录音对应 F01–F06 六种重合成版本，`metadata.original_file` 指向原始文件名。未下载开发集和测试集音频。

CodecFake 的中文真人录音为 44.1 kHz，英文真人录音为 48 kHz，重合成录音均为 16 或 24 kHz。模型可能只靠采样率或带宽差异判断真伪。比较鉴伪效果时要考虑这一风险。

## 和评测集的隔离

- **同一文件**：按音频 SHA256 和 speech_deepfake_bench 比对，只有 LibriSeVoc 重合：它的 92,407 个文件和评测集里的 LibriSeVoc 逐字节相同。SpoofRadar 用的 18,487 条单列为 `spoofradar_test`，只作内部定位；df-arena 的 librisevoc-all 用了全部 92,407 条，用 LibriSeVoc 训练后那一项不再是盲测。
- **同一句源录音**（编码、采样率不同，哈希比不出）：按 LibriTTS、VCTK、AISHELL-1/3、LJSpeech 的原始语句编号比对。重合的记录登记为各版本的 `bench-overlap-<评测划分>` 名单（`record-id-list`），记录仍留在 train：

  | 版本 | codecfake | librisevoc-all | librisevoc-test | dfadd | xmad-bench |
  |---|---:|---:|---:|---:|---:|
  | speechfake | 333,576 | 134,625 | 23,187 | 9,297 | 3,818 |
  | dfadd | 196,439 | — | — | — | — |
  | librisevoc | — | 92,407 | 18,487 | — | — |
  | add2023_track3 | 12,800 | — | — | — | 178 |
  | codecfake_ucas | 740,747 | — | — | 4,235 | 5,509 |

  做源语句隔离的盲测时，训练端须对每份训练数据应用对应划分的 `exclude_records` 名单。`codecfake_ucas` 与评测集的音频 SHA256 没有重合，但全部 105,821 条原录音都出现在 `codecfake` 的来源中。对该划分做盲测时，直接从训练配方中去掉 `codecfake_ucas` 的两个划分，其他训练数据仍须按表排除。若使用了同源记录，报告结果时须注明“训练见过源语句”。
- ASVspoof 2019 LA 的真人也来自 VCTK，但文件名是匿名编号，没法按语句比对，和 codecfake 的重合情况未知。

## 许可要点

- ADD 2023 两个赛道、ReplayDF 和 CodecFake 均有非商用条款。创始人 12-15 决定可以入库并用于训练。用它们训出的权重能不能商用，许可没有明说，商用前另行确认。
- SpeechFake：用 ChatTTS、EdgeTTS、Seed-VC（GPL-3.0）和 FireRedTTS（MPL-2.0）生成的部分，再分发数据时要遵守这些工具的许可。
- FakeOrReal 的许可发布方未写明。创始人 12-16 决定可用于训练。

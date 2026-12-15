# CREMA-D 情绪识别（crema_d）

`crema_d@ser-split-20261215` 给 AmphionLive 下一代 S2 的英文情绪四选一训练和 G3 表演类、留出说话人测试用（Flow AF-795 / AF-894）。原始音频是 `crema_d@github-1658cd34`：官方 GitHub 仓库的 7,442 段 WAV，逐个按 Git LFS 指针的 sha256 校验过。

| 划分 | 演员 | 条数 / 时长 | 四类（中性、高兴、生气、悲伤） |
|---|---:|---|---:|
| `train` | 61（男 33、女 28） | 4,989 条 / 3.50 h | 3,285 条 |
| `test` | 30（男 15、女 15） | 2,452 条 / 1.75 h | 1,614 条 |

- 测试演员按性别各取 15 位（种子哈希顺序），名单是 `test-speakers.txt`，并声明为 `provenance.holdout`（命名空间 `crema_d_speaker`）：任何训练读到这些演员的 CREMA-D 记录都会被去掉。
- `target`、`labels.emotion` 是演员被要求表演的情绪（六类）；`labels.emotion4` 是四类映射，厌恶和害怕为 `null`，四选一时按它过滤。
- `metadata.voice_vote` 是众包只听声音时的多数票。听感和表演标签一致的：训练 2,416 / 4,989、测试 1,147 / 2,452，其余多被听成中性。要用“听得出来的情绪”训练或测试时按它过滤。
- 12 句话在训练和测试里都出现，每句都有全部情绪，文字不泄露情绪。
- 去掉 1 条：`1076_MTI_SAD_XX` 的 WAV 全是零（README 也写了没有声音）。

许可：ODbL 1.0（数据库）/ DbCL 1.0（单条内容），允许商用。对外使用或分发本数据库或改编后的数据库（含这里整理的记录清单）要署名、按 ODbL 发布；用它做出的成果公开时要注明含 CREMA-D 数据。

重建：`python -I scripts/s2/build_crema_d.py --source-dir <crema_d>/source/github-1658cd34 --version ser-split-20261215 --output-dir <crema_d>/versions/ser-split-20261215`。

# 4Hz 多人会议真实录音（fourhz_meeting）

`fourhz_meeting@v1-20261214`：旧多人会议服务 speaker-enroll 的 39 段回归录音（10.45 小时），整理给 fourhz-solution 对齐新旧服务用（Flow AF-766）。**没有参考答案，只作内部定位**，不能算准确率，不进训练，不对外展示。

## 内容

| 划分 | 条数 | 时长 | 已知的人 | 来源 |
|---|---|---|---|---|
| `web_demo` | 28 | 4.67 h | — | 网页演示页录音（11 月），页面写明录音会保存并公开列出 |
| `meeting` | 5 | 5.36 h | 4 段（6、14、16、16 人） | 11-12 会议；4Hz 桌面端问题反馈里的 11-18、11-19、12-01、12-02 会议（最长 4 小时） |
| `kith_phone` | 3 | 0.08 h | 2 段（7、10 人） | Kith 安卓端内部手机（11-14，同一机主） |
| `api_feedback` | 3 | 0.33 h | — | 接口客户端反馈（11-16），是否含外部客户的数据没有核实 |

每条记录是一整段会议，可以按原样重放给会议服务：

- `audio_slots[0]`（`mixture`）：整段录音，16 kHz 单声道。opus、m4a 原件用 ffmpeg 转成 PCM，命令在 `metadata.conversion`。
- 其余槽位（`enrollment`）：客户端在推音频前发送的已知的人，按发送顺序排列；`labels.known_speakers` 里是每人的编号、名字、热词和对应槽位，`labels.known_speaker_thresholds` 是当时的认出 / 疑似阈值（不知道的不写）。
- `hotwords`：旧回放实际发送的会议热词，按发送顺序。旧回放发了什么见 `metadata.old_replay`；m1112 输入里有、但旧回归没发的 15 个会议热词在 `metadata.unsent_hotwords`。
- `metadata`：问题反馈编号、已知问题、适用的子任务（`useful_for`），以及旧服务结果在 amphion-119 上的路径（`old_results`）。旧结果只是旧服务当时的行为，不是答案。

## 注意

- 已知的人的注册音频来自客户端人物记忆（旧服务自动选的段，名字由用户或客户端填写），没有核对是否本人；12-02 那份 16 人名单里有 3 人注册音频只有 2.0–2.4 秒，同一人有两份档案（`4a2927e8`、`9c4bbb7a`）。
- 反馈录音（`meeting` 里除 m1112 外的 4 段、`kith_phone`、`api_feedback`）本身带已知问题（`metadata.known_issue`）。
- 都是真人语音和声纹。反馈录音的参会人、是否含外部客户的数据都没有核实，只在团队内部使用。

## 来源与重建

输入从 `amphion-119:/home/ubuntu/workspace/speaker-enroll/runs/` 原样复制到 `source/v1-20261214/speaker-enroll-runs/`（清单见该服务器 `align-fourhz-preview/README.md`），逐个核对 sha256，见 `source/v1-20261214/SOURCE.json`；`llm.json` 含密钥，Kith 的会议结果和会后人物档案是旧服务输出，都没有复制。清单和声明由 `scripts/fourhz_meeting/build.py` 生成。

# 真实重叠成对 TS 训练样本（试跑 + 全量，2026-12-09）

请求方 open-audio-llm-55（交付线第十一轮对照方案）。先做 1,000 窗试跑，55 dry-run 加载核对后再定全量。

## 结论

版本 `ts_scene_pool@realoverlap-pair-trial-20261209`，存放于 `/workspace/data/datasets/ts_scene_pool/versions/realoverlap-pair-trial-20261209/`。

| split | 来源 | 窗口 | 记录 | 正样本 | 负样本（占比） | 成对完整 | 混合音时长 | 重叠占比（能量 / 语句边界） |
|---|---|---|---|---|---|---|---|---|
| zh | duplexconv | 700 | 1,644 | 1,416 | 228（13.9%） | 700/700 | 12.83 h | 3.8% / 25.0% |
| en | seamless_interaction | 300 | 693 | 600 | 93（13.4%） | 300/300 | 6.90 h | 4.2% / 16.9% |

- 每窗口都有 ≥1 秒“两人同时有声”（能量口径）。zh 中位 1.9 秒，en 中位 2.9 秒。真实对话里的重叠主要是附和、抢话，单段很短。按语句边界算的占比是上限，因为句内停顿也算在里面。
- 评测隔离：同句命中 13 窗 30 条，都是 5–6 字口头语，如“呵呵呵呵呵”“我也不知道”；长句包含命中 0 条。这 30 条按规则整窗登记为 `zh_exclude_records`。
- 语种不强制的抽查没有发现语种问题：zh 150 条里 148 条判为中文，另 2 条是中英混说；en 100 条全部判为英文。没有出现 yodas_ar 那种“外语音频配译文”的情况。

## 构造

- **候选窗口**
  - duplexconv 用最深的修订版 `train-label-v1-20261201-ctxclean-20261202-nolyrics-20261203`：
    - 歌词去除动过的 14,159 窗整窗不用；
    - 解码循环名单 21 窗不用；
    - 父版本已去掉评测隔离的 24 窗。
  - seamless 用 `train-label-v1-20261203`。
- **混合音**：引用原版本的 `audio16k_mix`，即各轨直接相加、整段统一限峰。取原窗口内的一段，不重新对齐。
  - 段的边界切在所有人都不说话的空隙里，并避开本窗口各人的注册片段。
  - 时长 ≥8 秒，且至少 2 人说话。
- **目标文本**：目标说话人自己那一轨、在这一段里的已核对文本。zh 直接拼接，en 用空格拼接。
- **注册音**：
  - 取同一录音里该说话人最早的一段合格单人片段，长 3–10 秒，不与混合音重叠。
  - 单人的判定：语句前后 0.3 秒内没有别人的语句。
  - 音频检查：本人轨有声帧 ≥40%；别人轨“响度 >−50 dBFS 且不低于本人 10 dB”的帧 ≤10%。
  - 音频取自混音本身，和部署时“从对话里截首句”一致。
  - 注册正好是首句的：zh 31%，en 35%。首句常是不到 3 秒的“嗯/喂”，或与别人重叠。
  - 注册在混合音之前的：zh 72%，en 89%。
- **成对**：同一窗口里每个在场说话人各出一条正样本。`labels.pair_window` 相同；`pair_role` 是 first（窗口里先开口的人）或 other。
- **负样本**：约 30% 的窗口加 1 条负样本，注册换成另一段录音的说话人，target 为空。
  - seamless 按参与者 ID 排除窗口里的人。
  - duplexconv 没有说话人 ID，同一老师或主播可能出现在多段录音里。所以用 ERes2NetV2 声纹核对：与窗口内各人的余弦 ≥0.5 就重抽（重抽 23 次）。最终最大余弦中位 0.30，最高 0.4995。
- **剔除**
  - 能量重叠 <1 秒的窗口。
  - 有人被压住的窗口：说话时本人比别人轨中位高不到 6 dB，约 2%。
  - 抽样阶段：每段录音最多 1 窗；zh 按 Edu / edu / none_Edu 的池子比例抽。
- **文本修正**：duplexconv 上游有孤立的 “the”（前后都是汉字、中文标点或句子边界），是上游残留。
  - 首轮选出的 55 个这样的语句，Qwen3-ASR（不指定语种）一次也没写出 “the”；整句只有 “the” 的语句是静音。
  - 处理：删掉这种 “the”；删完为空的语句整句不用。全库 7,936 句受影响，其中 7,629 句整句去掉。

## 检查

- **语种抽查**（`work/lid/`）：用原版 Qwen3-ASR-1.7B，不给语种，输入目标本人轨、该段内的语句拼接。
  - zh 字错中位 10%，en 词错中位 11%。
  - 偏差大的多是上游文本残缺，比如英语课学生跟读。
- **评测隔离**（`isolation/`）
  - 参考文本：ts-asr-benchmark v17、v18 全部 split；ts_asr_nearfar 所有 firstother* 版本；filler-v2 / filler-own-v2。共 388 个 split，去重后 53,222 句。
  - 被检查的文本：每个窗口里所有人的语句。
  - 规则：同句（≥5 字）；包含（≥20 字连续相同）。
- **20 条抽查**（`spot/spot.jsonl`，音频在 `spot/audio/`）：4 个 zh 窗口 ×2、4 个 en 窗口 ×2，另有 zh、en 负样本各 2 条。
  - 注册片段的转写只有本人的话，与标注一致。
  - 目标文本与本人轨转写基本一致。个别上游错字，如“8h”“唱歌”，在核对门槛（agg ≤30）的范围内。

## 全量估计

- 按同样规则，候选池（每窗只算语句边界重叠 ≥1 秒、首个注册片段可用）为：zh 约 19,500 窗，en 约 2,600 窗。
- 试跑时实际检查过的窗口里，最终合格比例：Edu 35%、edu 31%、none_Edu 29%、seamless 51%。不合格的主要原因有两个：能量重叠不到 1 秒，或注册片段音频没通过检查（none_Edu 别人轨常有背景音乐）。
- 预计全量约 zh 6,000 窗 / 1.4 万条、en 1,300 窗 / 3,000 条。全量时同一段录音可以出多窗。
- duplexconv 的主要损失是“有一方在整段录音里没有 ≥3 秒的单人片段”（约 4.8 万窗）。放宽到拼接多段（类似 firstother-pair 的 enrollment_pieces）可以多拿。

## 全量（12-09，55 预检通过后）

55 的要求：混合音 ≤45 秒（和 firstother 一致）、负样本约 13%。其余规则同试跑。

版本 `ts_scene_pool@realoverlap-pair-v1-20261209`，存放于 `/workspace/data/datasets/ts_scene_pool/versions/realoverlap-pair-v1-20261209/`。试跑版本写了 `superseded_by` 指向它，两个版本不要同时用。

| split | 段 | 记录 | 正 / 负（负占比） | 成对完整 | 混合音 | 重叠占比（能量 / 语句边界） |
|---|---|---|---|---|---|---|
| zh | 6,963 | 16,297 | 14,185 / 2,112（13.0%） | 6,963/6,963 | 64.03 h | 5.6% / 30.8% |
| en | 2,045 | 4,718 | 4,090 / 628（13.3%） | 2,045/2,045 | 21.17 h | 6.1% / 21.5% |

**和试跑不同的地方**
- **切段**（`scripts/pick_full.py`，`intervals.chunk_intervals`）：每个源窗口里，避开注册片段的语句段在无人说话的空隙处依次切成 8–45 秒。
  - 空隙取中点，离语音不超过 1 秒。
  - 不间断的语音块超过 45 秒时切不开，整块不用。这部分约占 duplexconv 语音时长的 13%。
- 同一段录音可以出多段；不再抽样，全部合格段都收。
- 每人从前 4 段候选单人片段里取第一段合格的做注册（试跑是前 3 段）。
- **修了一个边界问题**：注册片段可能把本人隔着不到 0.8 秒停顿的两句连在一起，尾部落进空隙，越过空隙中点。
  - 第一次全量有 22 段和这种注册尾部重叠了几十毫秒静音。
  - 现在段边界会让开注册片段。修后 0 段；试跑数据复查也是 0。
- 注册正好是首句的：zh 29%、en 32%。注册在混合音之前的：zh 68%、en 87%。
- 负样本声纹重抽 165 次，没有丢弃；最大余弦中位 0.28。
- **评测隔离**：同句命中 73 段 177 条，都是口头语（如“嗯，我也不知道”“差不多差不多”），整段列入 `zh_exclude_records`。长句包含 0 条。
- 不强制语种的抽查沿用试跑结果，来源和规则相同。

**合格比例**（分母是有注册、语句边界重叠 ≥1 秒、进入能量检查的段）
- zh：6,963 / 26,370（26%）。主要损失是能量重叠不到 1 秒，共 18,574 段；Edu 只有 22% 合格：辅导课按语句边界算有重叠，但两轨实际同时出声的不多。
- en：2,045 / 4,352（47%）。能量重叠不到 1 秒的 1,954 段。
- 更早的损失：zh 有 75,761 个候选段里有人在整段录音里找不到合格注册片段，其中 none_Edu 占 45,316 段（注册候选片段里别人轨响度高，多半是背景音乐或噪声）。

**命令**
```
$PY -I scripts/pick_full.py --cands work/candidates.jsonl.gz --max-mix 45 --workers 48 --out work/full/selected.jsonl
CUDA_VISIBLE_DEVICES=6 $PY scripts/neg_voice.py work/full/selected.jsonl --out work/full/selected_neg.jsonl
$PY -I scripts/build.py work/full/selected_neg.jsonl --out-dir work/full/build
python3 isolation/check.py isolation/input_full.jsonl --refs isolation/refs.jsonl --out isolation/hits_full.jsonl
$PY -I scripts/catalog_entry.py <版本目录> --commit <sha> ...   # 登记条目
```

## 脚本和命令（`scripts/`，同一份收在 adc `scripts/run_records/ts-real-overlap-20261209/`）

```
PY=/workspace/workspace/mingdong/miniconda3/envs/oal-train/bin/python
$PY -I scripts/plan.py --out work/candidates.jsonl.gz
$PY -I scripts/pick.py --cands work/candidates.jsonl.gz --zh 700 --en 300 --oversample 4 --out work/selected.jsonl
CUDA_VISIBLE_DEVICES=6 $PY scripts/neg_voice.py work/selected.jsonl --out work/selected_neg.jsonl
$PY -I scripts/build.py work/selected_neg.jsonl --out-dir work/build
$PY -I scripts/lid_items.py work/selected.jsonl --zh 150 --en 100 --out work/lid   # 然后 qwen3_lid.py --items（vLLM :18321，GPU 6）
python3 isolation/check.py isolation/input.jsonl --refs isolation/refs.jsonl --out isolation/hits.jsonl
$PY -I scripts/spot.py work/build --url http://127.0.0.1:18321 --out spot
```

随机种子：pick 20261209，负样本声纹重抽 11，语种抽样 7，抽查 2026。

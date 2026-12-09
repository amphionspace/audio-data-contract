"""Print the catalog/ts_scene_pool.yaml entry of the full version from its directory (stats.json, files).

    python catalog_entry.py VERSION_DIR --commit SHA --neg-cos-p50 X --redrawn N --excl-windows N >> catalog/ts_scene_pool.yaml
"""
import argparse
import gzip
import hashlib
import json
import os

RUN = "/workspace/workspace/mingdong/data/amphiondata/ts-real-overlap-20261209"


def index_art(rel, ri_path, ri):
    return (f"  - name: record_index\n    kind: lance-record-index\n    root_alias: aidc_data\n"
            f"    relative_path: {rel}/record_index/index.json\n    expected_bytes: {os.path.getsize(ri_path)}\n"
            f"    sha256: {hashlib.sha256(open(ri_path, 'rb').read()).hexdigest()}\n    metadata:\n"
            f"      snapshot_version: {ri['snapshot_version']}\n      rows: {ri['record_count']}\n"
            f"      schema_hash: {ri['schema_hash']}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--commit", required=True)
    ap.add_argument("--neg-cos-p50", required=True)
    ap.add_argument("--redrawn", required=True)
    ap.add_argument("--excl-windows", type=int, required=True)
    ap.add_argument("--first-utt", required=True, help="zh/en share of positives whose enrollment is the first turn, e.g. 30%/34%")
    ap.add_argument("--before-mix", required=True, help="zh/en share of positives whose enrollment precedes the mixture")
    a = ap.parse_args()
    D = a.dir.rstrip("/")
    V = os.path.basename(D)
    st = json.load(open(f"{D}/stats.json"))
    rel = f"datasets/ts_scene_pool/versions/{V}"

    def art(name, kind, fn, count, desc=None):
        p = f"{D}/{fn}"
        s = (f"  - name: {name}\n    kind: {kind}\n    root_alias: aidc_data\n    relative_path: {rel}/{fn}\n"
             f"    expected_bytes: {os.path.getsize(p)}\n    sha256: {hashlib.sha256(open(p, 'rb').read()).hexdigest()}\n"
             f"    metadata:\n      record_count: {count}\n")
        return s + (f"      description: {desc}\n" if desc else "")

    nidx = {sp: sum(1 for _ in gzip.open(f"{D}/audio_index_{sp}.jsonl.gz", "rt")) for sp in ("zh", "en")}
    nex = sum(1 for line in open(f"{D}/exclude-records-eval-isolation.txt") if line.strip())
    ri_path = f"{D}/record_index/index.json"
    has_ri = os.path.exists(ri_path)  # first pass (before build-record-index) has none
    ri = json.load(open(ri_path)) if has_ri else {}
    z, e = st["zh"], st["en"]
    pct = lambda x: f"{x * 100:.1f}%"  # noqa: E731

    lance = "        records_lance:\n        - record_index\n" if has_ri else ""

    def split(sp, s):
        return f"""    {sp}:
      artifacts:
        records:
        - {sp}-records
        audio_index:
        - {sp}-audio-index
{lance}      task: ts_asr
      statistics:
        records: {s['records']}
        duration_hours: {s['record_hours']}
        duration_basis: sum of mixture durations over records (each window counted once per record)
        windows: {s['windows']}
        positive_records: {s['pos']}
        negative_records: {s['neg']}
        mixture_hours: {s['mixture_hours']}
        overlap_share: {s['overlap_share']}
        overlap_utt_share: {s['overlap_utt_share']}
"""

    print(f"""- schema_version: dataset-catalog/2.0
  dataset_id: ts_scene_pool
  version: {V}
  languages:
  - zh
  - en
  tasks:
  - ts_asr
  aliases: []
  artifacts:
  - name: preparation_state
    kind: dataset-state
    root_alias: aidc_data
    relative_path: {rel}/state.json
{art('zh-records', 'audio-records', 'records_zh.jsonl.gz', z['records'])}{art('zh-audio-index', 'audio-index', 'audio_index_zh.jsonl.gz', nidx['zh'], '引用 duplexconv@train-label-v1-20261201 的 audio16k_mix 录音级混音（各声道直接相加、整段统一限峰），不复制音频')}{art('en-records', 'audio-records', 'records_en.jsonl.gz', e['records'])}{art('en-audio-index', 'audio-index', 'audio_index_en.jsonl.gz', nidx['en'], '引用 seamless_interaction@train-label-v1-20261203 的 audio16k_mix（两位参与者音轨直接相加），不复制音频')}{art('zh_exclude_records', 'record-id-list', 'exclude-records-eval-isolation.txt', nex, f'训练时的 exclude_records 名单（{a.excl_windows} 窗 {nex} 条，整窗）：窗口里有一句与 TS 评测参考文本整句相同（5–6 字口头语）；长句包含 0 条，见 provenance.eval_isolation')}{index_art(rel, ri_path, ri) if has_ri else ""}  splits:
{split('zh', z)}{split('en', e)}  provenance:
    status: complete
    synthetic: none
    snapshot_date: '2026-12-09'
    owner: mingdong
    summary: 真实重叠成对 TS 训练样本（全量，≤45 秒）
    derived_from_trial: ts_scene_pool@realoverlap-pair-trial-20261209
    description: >-
      realoverlap-pair-trial-20261209 的全量版，应 open-audio-llm-55 要求混合音限长 ≤45 秒（与 firstother 窗口一致）。规则同试跑：每个说话人单独一轨、文本已核对的两份对话数据，混合音取原录音各轨直接相加的混音（audio16k_mix），
      保留真实重叠、不重新对齐；每个源窗口里避开注册片段的语句段，在所有人都不说话的空隙处依次切成 8–45 秒的段（空隙中点，离语音不超过 1 秒；单个不间断语音块超过 45 秒的切不开，整块不用，约占 duplexconv 语音时长 13%），
      每段要求 ≥2 人说话、能量口径重叠（两轨在各自语句内同时有声）≥1 秒、每人说话时比别人轨中位高 ≥6 dB。同一录音可出多段（试跑每段录音只取 1 窗）。目标文本是目标说话人那一轨在这一段里的已核对语句（zh 直接拼接，en 空格拼接）；
      注册音取同一录音里该说话人前 4 段候选单人片段（3–10 秒，语句前后 0.3 秒内没有别人的语句）中最早一段通过音频检查的（本人轨有声帧 ≥40%，别人轨响度 >−50 dBFS 且不低于本人 10 dB 的帧 ≤10%），从混音本身截取，和混合音不重叠；
      正好是首句的 {a.first_utt}（zh/en），注册在混合音之前的 {a.before_mix}。成对：同一段每个在场说话人各出一条正样本（labels.pair_window 相同，pair_role 为 first / other，pair_size 为在场人数），zh {z['windows_fully_paired']}/{z['windows']}、en {e['windows_fully_paired']}/{e['windows']} 段成对完整。
      负样本约 30% 的段各 1 条（zh {pct(z['neg_share'])}、en {pct(e['neg_share'])}）：注册换成另一段录音的说话人，target 为空；seamless 按参与者编号排除段里的人，duplexconv 用 ERes2NetV2 声纹与段内各人余弦 ≥0.5 即重抽（重抽 {a.redrawn} 次，最终最大余弦中位 {a.neg_cos_p50}）。
      能量口径重叠占混合音时长 zh {pct(z['overlap_share'])}、en {pct(e['overlap_share'])}（语句边界口径 {pct(z['overlap_utt_share'])} / {pct(e['overlap_utt_share'])}，含句内停顿，是上限）。duplexconv 文本去掉了上游残留的孤立 “the”（同试跑），删空的语句整句不用。
      音频、文本都引用来源版本；metadata.window_utts 是段内所有人的语句（相对混合音起点），metadata.source_window 是源窗口，metadata.enrollment 是注册片段在源录音里的位置和音频检查值。
    sources:
    - duplexconv@train-label-v1-20261201-ctxclean-20261202-nolyrics-20261203
    - seamless_interaction@train-label-v1-20261203
    source_exclusions: duplexconv 歌词去除动过的窗口（metadata.lyrics_removal，14,159 窗）和解码循环名单（exclude-records-label-loops.txt，21 窗）不进候选；父版本评测隔离的 24 窗在 ctxclean 版本里已去掉
    language_check: 试跑（realoverlap-pair-trial-20261209）已做不指定语种的抽查，来源和规则相同：zh 150 条 148 条判中文、2 条中英混说判英文（不是译文），en 100 条全判英文
    eval_isolation: 参考文本为 ts-asr-benchmark v17、v18 全部 split，ts_asr_nearfar 全部 firstother* 版本，ts_asr_real filler-v2 / filler-own-v2（388 个 split，53,222 句）；被查文本是每段里所有人的语句。同句（≥5 字）命中 {a.excl_windows} 窗 {nex} 条，都是口头语，整窗列入 zh_exclude_records；长句包含（≥20 字连续相同）0 条
    training_exclusions: exclude_records exclude-records-eval-isolation.txt in this version directory (zh_exclude_records, {nex} records = {a.excl_windows} windows)
    run_dir: {RUN}
    build:
      repo: https://github.com/amphionspace/audio-data-contract
      commit: {a.commit}
      script: scripts/run_records/ts-real-overlap-20261209/build.py
      command: python -I plan.py --out work/candidates.jsonl.gz; python -I pick_full.py --cands work/candidates.jsonl.gz --max-mix 45 --out work/full/selected.jsonl; python neg_voice.py work/full/selected.jsonl --out work/full/selected_neg.jsonl; python -I build.py work/full/selected_neg.jsonl --out-dir work/full/build
      seed: 20261209
      determinism: statistical
      note: 负样本声纹重抽用 GPU 上的 ERes2NetV2（种子 11），重跑条数一致、个别负样本注册人可能不同；评测隔离 check.py + build_refs.py，名单按命中整窗展开；产物从 run_dir work/full/build 复制到版本目录
""", end="")


if __name__ == "__main__":
    main()

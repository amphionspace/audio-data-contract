#!/usr/bin/env python3
"""Register fourhz_meeting@v1-20261214: real recordings sent to the 4Hz multi-speaker meeting service.

The old meeting service (speaker-enroll, stopped 2026-12-08) kept its regression inputs on amphion-119 under
``/home/ubuntu/workspace/speaker-enroll/runs/``. Its owner listed them for the move to fourhz-solution
(Flow AF-766, ``runs/align-fourhz-preview/README.md``): 35 recordings with ``samples.json``, plus four longer
recordings in feedback packages. Only the inputs were copied into ``source/v1-20261214/speaker-enroll-runs/``
with their runs-relative paths (sha256 checked against the server); ``llm.json`` was left out because it holds an
API key, and Kith's meeting results and post-meeting profiles because they are outputs. The old service's results
stay on amphion-119 and are only referenced by path in ``metadata``.

Each record is one whole recording (``mixture``) followed by the known people the client sent before the audio
(``enrollment`` slots, in send order), with their ids, names and hotwords in ``labels.known_speakers``, and the
meeting-wide hotwords in ``hotwords`` when the old replay sent them (``metadata.old_replay`` says what it sent).
There is no reference: ``target`` is empty and nobody has reviewed the recordings.
Opus / m4a recordings are converted to 16 kHz mono PCM under ``converted/``; the 11-18 list keeps its enrollment
audio as base64 inside JSON, decoded into ``known-1915/``.

    python scripts/fourhz_meeting/build.py --roots /workspace/data/registry/roots.json
"""

from __future__ import annotations

import argparse
import base64
import gzip
import hashlib
import io
import json
import subprocess
from pathlib import Path

import soundfile as sf
import yaml

from audio_data_contract import AudioRecord, load_catalog
from audio_data_contract.catalog import validate_catalog
from audio_data_contract.types import DatasetSpec

REPO = Path(__file__).resolve().parents[2]
DATASET_ID, VERSION, SAMPLE_RATE = "fourhz_meeting", "v1-20261214", 16000
SOURCE = f"source/{VERSION}"
RUNS = f"{SOURCE}/speaker-enroll-runs"  # inputs copied from amphion-119 speaker-enroll/runs/
SERVER_RUNS = "/home/ubuntu/workspace/speaker-enroll/runs/"
OLD_RESULTS_ROOT = "amphion-119:" + SERVER_RUNS
TASK = "speaker_attributed_asr"
SPLITS = {
    "web_demo": "网页演示页录音 28 段（11 月），页面写明录音会保存并公开列出；没有已知的人。",
    "meeting": "会议录音 5 段：11-12 会议（6 位已知的人），以及 4Hz 桌面端问题反馈里的 11-18 19:15（14 位）、11-19 16:36"
               "（不带名单）、12-01 14:32 与 12-02 11:02（同一份 16 位名单）。名单和热词里多是团队成员的名字，"
               "但参会人和授权没有逐一核实，不能当作确认过的内部数据。",
    "kith_phone": "Kith 安卓端、同一台内部手机 3 段（11-14，同一机主）：s0 安静单人对照，s1、s2 嘈杂，分别带 7、10 位已知的人。",
    "api_feedback": "接口客户端反馈 3 段（11-16）。是否含外部客户的数据没有核实，不能提供给团队以外的人。",
}
SOURCE_SPLIT = {"网页演示页录音": "web_demo", "11-12 会议录音": "meeting",
                "反馈：Kith 安卓端（内部手机）": "kith_phone", "反馈：接口客户端": "api_feedback"}
KNOWN_1202 = "align-fourhz-preview/known-20261202"
KNOWN_1915 = "feedback/20261118-060940-71ed36/files/known_speakers_1915.json"
# the client did not send thresholds for Kith; the old service then used match 0.6 / suspect 0.45
KITH_THRESHOLDS = {"match": 0.6, "suspect": 0.45, "sent_by_client": False}
# what the old regression sent for samples.json's recordings (regress-real/stream_record.py, jobs*.txt)
STREAM_RECORD = ("regress-real/stream_record.py：实时推送；有名单时只发 known_speakers（编号、名字、逐人热词、注册音频），"
                 "不发阈值和会议热词，不回答疑似确认")
# 12-02 sessions (known-20261202/session.json, feedback 8d21fa metadata)
REPLAY_1202 = ("4Hz 网页 main 321f23f 桌面配置：推音频前发 16 位已知的人（阈值认出 0.5、疑似 0.3）和 30 个会议热词；"
               "旧服务注册门槛 2 秒；没有人回答疑似确认；")
# the four recordings outside samples.json (README「有什么」and「各子任务可用的材料」)
EXTRA = [
    {"name": "m1202-17386c", "audio": "feedback/20261202-021024-8d21fa/files/17386c-audio.opus", "known": "20261202",
     "recorded": "2026-12-02 11:02", "feedback": "20261202-021024-8d21fa", "useful_for": ["AF-833", "AF-835"],
     "known_issue": "4 小时长会：全局热词里的人名单独冒出；0:29:10 起约 28% 输出是英文；旧服务按 8 倍速推送，耗时不可比",
     "old_replay": REPLAY_1202 + "经网页发送路径按 8 倍速推送 PCM",
     "old_results": {"debug": "feedback/20261202-021024-8d21fa/files/debug-17386c-27724a.zip", "pushed": "8 倍速",
                     "server": "a813677"}},
    {"name": "m1201-27724a", "audio": "feedback/20261202-021024-8d21fa/files/27724a-audio.opus", "known": "20261202",
     "recorded": "2026-12-01 14:32", "feedback": "20261202-021024-8d21fa", "useful_for": ["AF-833", "AF-835"],
     "known_issue": "实时推送也出现全局热词人名单独冒出（7 句）和西班牙语输出",
     "old_replay": REPLAY_1202 + "经模拟麦克风实时推送",
     "old_results": {"debug": "feedback/20261202-021024-8d21fa/files/debug-17386c-27724a.zip", "pushed": "实时",
                     "server": "a813677"}},
    {"name": "m1119-1636", "audio": "feedback/20261119-180643-1bf70d/files/meeting-20261119-1636.m4a", "known": None,
     "recorded": "2026-11-19 16:36", "feedback": "20261119-180643-1bf70d", "useful_for": ["AF-833", "AF-837"],
     "known_issue": "合并声纹未生效：最终 12 个说话人编号，同一人出现在多个编号下",
     "old_replay": "原音按 4 倍速推送，不带已知的人",
     "old_results": {"feedback": "feedback/20261119-180643-1bf70d/feedback.json", "pushed": "4 倍速",
                     "server": "a18abfc"}},
    {"name": "m1118-1915", "audio": "feedback/20261118-060940-71ed36/files/meeting_1915_16k.wav", "known": "1915",
     "recorded": "2026-11-18 19:15", "feedback": "20261118-060940-71ed36", "useful_for": ["AF-835", "AF-837"],
     "known_issue": "已知的人凭 1.2 秒语音被认出后，该编号的注册音频换成了另一个人，身份没跟着变",
     "old_replay": ("files/replay3.py：实时推送，推音频前发 14 位已知的人（阈值认出 0.5、疑似 0.3）和 20 个会议热词；"
                    "两次回放分别不回答、全部确认疑似"),
     "old_results": {"replays": ["feedback/20261118-060940-71ed36/files/replay_1915_no_answer_4ce969.jsonl",
                                 "feedback/20261118-060940-71ed36/files/replay_1915_confirm_all_421eb0.jsonl"],
                     "server": "7558391"}},
]
FFMPEG = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", "{src}", "-map_metadata", "-1", "-ac", "1", "-ar",
          str(SAMPLE_RATE), "-c:a", "pcm_s16le", "-fflags", "+bitexact", "-flags:a", "+bitexact", "{dst}"]


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def write_jsonl_gz(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.GzipFile(path, "wb", mtime=0) as raw, io.TextIOWrapper(raw, encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


class Builder:
    def __init__(self, root):
        self.root = root
        self.index = {}

    def wav(self, relative_path, cut_id):
        """Index a 16 kHz mono PCM WAV under the dataset root once; return its cut id and duration."""
        if cut_id not in self.index:
            path = self.root / relative_path
            info = sf.info(path)
            if (info.samplerate, info.channels, info.subtype) != (SAMPLE_RATE, 1, "PCM_16"):
                raise ValueError(f"{path}: expected 16 kHz mono PCM_16, got {info}")
            self.index[cut_id] = {"cut_id": cut_id, "root_alias": DATASET_ID, "relative_path": relative_path,
                                  "sample_rate": SAMPLE_RATE, "channels": 1, "num_frames": info.frames,
                                  "duration": round(info.frames / SAMPLE_RATE, 4), "sha256": sha256_file(path)}
        elif self.index[cut_id]["relative_path"] != relative_path:
            raise ValueError(f"cut id {cut_id} used for two files")
        return self.index[cut_id]

    def recording(self, runs_path, name):
        """The mixture WAV: as copied when already 16 kHz PCM WAV, otherwise converted with ffmpeg."""
        if runs_path.endswith(".wav"):
            return self.wav(f"{RUNS}/{runs_path}", name), None
        relative = f"{SOURCE}/converted/{name}.wav"
        target = self.root / relative
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            command = [a.format(src=self.root / RUNS / runs_path, dst=target) for a in FFMPEG]
            subprocess.run(command, check=True)
        return self.wav(relative, name), " ".join(a.format(src=runs_path, dst=f"converted/{name}.wav") for a in FFMPEG)


def runs_relative(path):
    if not path.startswith(SERVER_RUNS):
        raise ValueError(f"{path}: not under {SERVER_RUNS}")
    return path.removeprefix(SERVER_RUNS)


def known_lists(builder):
    """Known people per list, in client send order: (slot id, name, hotwords, entry from the audio index)."""
    runs = builder.root / RUNS
    lists = {}
    for group, file, prefix in [("m1112", "regress-real/inputs/m1112.known.json", "m1112"),
                                ("kith-s1", "regress-real/inputs/kith-s1_2033.known.json", "kith"),
                                ("kith-s2", "regress-real/inputs/kith-s2_2042.known.json", "kith"),
                                ("20261202", f"{KNOWN_1202}/known.json", "20261202")]:
        people = json.loads((runs / file).read_text(encoding="utf-8"))
        lists[group] = [(p["id"], p["name"], p["hotwords"],
                         builder.wav(f"{RUNS}/{runs_relative(p['audio'])}", f"known-{prefix}-{p['id']}")) for p in people]
    sent = json.loads((runs / KNOWN_1915).read_text(encoding="utf-8"))
    lists["1915"] = []
    for person in sent["known"]:
        relative = f"{SOURCE}/known-1915/{person['id']}.wav"
        target = builder.root / relative
        audio = base64.b64decode(person["audio"], validate=True)
        if target.exists() and target.read_bytes() != audio:
            raise ValueError(f"{target}: differs from {KNOWN_1915}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(audio)
        lists["1915"].append((person["id"], person["name"], person["hotwords"],
                              builder.wav(relative, f"known-1915-{person['id']}")))
    return lists, sent


def unique(words, where):
    if len(set(words)) != len(words):
        raise ValueError(f"{where}: duplicate hotwords")
    return list(words)


def samples(builder):
    """One entry per recording: samples.json's 35 and the four longer ones in EXTRA."""
    runs = builder.root / RUNS
    lists, sent_1915 = known_lists(builder)
    session_1202 = json.loads((runs / f"{KNOWN_1202}/session.json").read_text(encoding="utf-8"))
    # meeting hotwords the old replay sent; m1112's list was in its inputs but stream_record.py never sent it
    hotwords = {"20261202": session_1202["hotwords"], "1915": sent_1915["hotwords"]}
    unsent = {"m1112": json.loads((runs / "regress-real/inputs/m1112/hotwords.json").read_text())["hotwords"]}
    thresholds = {"20261202": session_1202["known_speakers"]["thresholds"], "1915": sent_1915["thresholds"],
                  "kith-s1": KITH_THRESHOLDS, "kith-s2": KITH_THRESHOLDS}
    out = []
    for sample in json.loads((runs / "align-fourhz-preview/samples.json").read_text(encoding="utf-8")):
        known = sample["known_speakers"]
        group = None
        if known:
            group = {"regress-real/inputs/m1112.known.json": "m1112",
                     "regress-real/inputs/kith-s1_2033.known.json": "kith-s1",
                     "regress-real/inputs/kith-s2_2042.known.json": "kith-s2"}[known["file"]]
            if len(lists[group]) != known["people"]:
                raise ValueError(f"{sample['name']}: {known['people']} known people in samples.json")
        out.append({"name": sample["name"], "split": SOURCE_SPLIT[sample["source"]], "audio": sample["audio"],
                    "known": group, "recorded": None, "feedback": sample["feedback"],
                    "useful_for": sample["useful_for"], "known_issue": sample["known_issue"],
                    "old_results": {**sample["old_results"], "model_reference": sample["model_reference"]},
                    "listed_seconds": sample["seconds"], "source_label": sample["source"], "old_replay": STREAM_RECORD})
    for extra in EXTRA:
        out.append({**extra, "split": "meeting", "source_label": "反馈：4Hz 桌面端"})
    return out, lists, hotwords, unsent, thresholds


def build(root):
    builder = Builder(root)
    entries, lists, hotwords, unsent, thresholds = samples(builder)
    records = {split: [] for split in SPLITS}
    for entry in entries:
        mixture, conversion = builder.recording(entry["audio"], entry["name"])
        if "listed_seconds" in entry and abs(mixture["duration"] - entry["listed_seconds"]) > 0.1:
            raise ValueError(f"{entry['name']}: {mixture['duration']} s, samples.json says {entry['listed_seconds']}")
        split, group = entry["split"], entry["known"]
        ref = {"dataset_id": DATASET_ID, "version": VERSION, "split": split}
        slots = [{"name": "mixture", "purpose": "mixture", "ref": {**ref, "cut_id": mixture["cut_id"],
                                                                   "duration": mixture["duration"]}}]
        people = []
        for person_id, name, words, audio in lists.get(group, []):
            slot = f"known:{person_id}"
            slots.append({"name": slot, "purpose": "enrollment",
                          "ref": {**ref, "cut_id": audio["cut_id"], "duration": audio["duration"]}})
            people.append({"id": person_id, "name": name, "hotwords": words, "slot": slot})
        list_key = "kith" if group and group.startswith("kith") else group
        labels = {"reference_kind": "none", "known_speakers": people}
        if group in thresholds:
            labels["known_speaker_thresholds"] = thresholds[group]
        metadata = {"source": entry["source_label"], "source_path": f"{RUNS}/{entry['audio']}",
                    "source_sha256": sha256_file(root / RUNS / entry["audio"]), "known_list": group,
                    "feedback": entry["feedback"], "known_issue": entry["known_issue"],
                    "useful_for": entry["useful_for"], "old_replay": entry["old_replay"],
                    "old_results_root": OLD_RESULTS_ROOT, "old_results": entry["old_results"]}
        if group in unsent:
            metadata["unsent_hotwords"] = unique(unsent[group], entry["name"])
        if entry["recorded"]:
            metadata["recorded"] = entry["recorded"]
        if conversion:
            metadata["conversion"] = conversion
        record = {"schema_version": "audio-record/1.0", "id": f"{split}:{entry['name']}", "task": TASK,
                  "audio_slots": slots, "target": "", "language": "zh", "labels": labels, "metadata": metadata}
        if list_key in hotwords:
            record["hotwords"] = unique(hotwords[list_key], entry["name"])
        records[split].append(AudioRecord.from_dict(record).to_dict())
    return builder.index, records


def declaration(root, index, records):
    artifacts = [{"name": "audio-index", "kind": "audio-index", "root_alias": DATASET_ID,
                  "relative_path": f"versions/{VERSION}/audio-index.jsonl.gz",
                  "sha256": sha256_file(root / "versions" / VERSION / "audio-index.jsonl.gz"),
                  "metadata": {"record_count": len(index)}}]
    splits = {}
    for split, rows in records.items():
        relative = f"versions/{VERSION}/records/{split}.jsonl.gz"
        artifacts.append({"name": f"{split}-records", "kind": "audio-records", "root_alias": DATASET_ID,
                          "relative_path": relative, "sha256": sha256_file(root / relative),
                          "metadata": {"record_count": len(rows)}})
        mixtures = [r["audio_slots"][0]["ref"]["duration"] for r in rows]
        splits[split] = {
            "artifacts": {"records": [f"{split}-records"], "audio_index": ["audio-index"]}, "task": TASK,
            "statistics": {"records": len(rows), "recordings": len(rows),
                           "duration_hours": round(sum(mixtures) / 3600, 4),
                           "duration_basis": "whole-recording (mixture) duration; enrollment audio not counted",
                           "known_speaker_records": sum(1 for r in rows if r["labels"]["known_speakers"])},
            "provenance": {"description": SPLITS[split]}}
    total = sum(len(rows) for rows in records.values())
    hours = sum(s["statistics"]["duration_hours"] for s in splits.values())
    return {
        "schema_version": "dataset-catalog/2.0", "dataset_id": DATASET_ID, "version": VERSION, "languages": ["zh"],
        "tasks": [TASK], "artifacts": artifacts, "splits": splits,
        "provenance": {
            "summary": "4Hz 会议服务真实录音回归，无参考答案",
            "status": "complete", "synthetic": "none",
            # kith-s0 is one person alone; the rest are conversations
            "audio_construction": ["real_conversation", "real_recording"], "text_source": "none",
            "speaker_source": "unknown",
            # no systematic review; some reporters listened to parts of their own recordings
            "listening": {"status": "unknown"}, "allowed_uses": ["internal_diagnosis"],
            "description": (
                f"{total} 段真实录音，共 {hours:.2f} 小时。旧多人会议服务 speaker-enroll（12-08 停止，不再恢复）的回归输入，整理给 fourhz-solution 对齐用（Flow AF-766 及子任务 "
                "AF-833/835/837/839/841/843）。每条是一整段录音（mixture），加上客户端在推音频前发送的已知的人（enrollment，按发送顺序，"
                "labels.known_speakers 里是编号、名字和各人热词），以及旧回放实际发送的会议热词（hotwords；旧回放怎么发的见 "
                "metadata.old_replay，m1112 输入里有但没发送的会议热词在 metadata.unsent_hotwords）。没有参考答案，没有做过系统听审；旧服务的结果"
                "不是标准答案，只按路径记在 metadata.old_results（在 amphion-119，不随本数据集复制）。12-02 两场的 16 人名单里有 3 人"
                "注册音频只有 2.0–2.4 秒，且同一人有两份档案（4a2927e8、9c4bbb7a）。"),
            "limitations": [
                "没有参考答案：只能比较新旧服务的行为（分出几个人、何时注册好、认没认出已知的人），不能算准确率。",
                "已知的人的注册音频来自客户端人物记忆（旧服务自动选段，名字由用户或客户端填写），没有核对是否本人；11-18 那场就是注册音频混入别人的反馈。",
                "反馈录音（meeting 里除 m1112 以外的 4 段、kith_phone、api_feedback）本身就带已知问题（metadata.known_issue），旧结果不要当目标。",
                "都是真人语音和声纹；反馈录音的参会人、是否含外部客户的数据都没有核实。只在团队内部使用，不对外展示、不进训练。",
            ],
            "sources": [f"amphion-119:{SERVER_RUNS} (inputs only; list and sha256 in {SOURCE}/SOURCE.json)",
                        f"amphion-119:{SERVER_RUNS}align-fourhz-preview/README.md (2026-12-14)"],
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--roots", type=Path, required=True)
    args = parser.parse_args()
    root = Path(json.loads(args.roots.read_text())[DATASET_ID])
    if (root / "versions" / VERSION).exists():
        raise FileExistsError(f"refusing to replace {DATASET_ID}@{VERSION}")
    index, records = build(root)
    write_jsonl_gz(root / "versions" / VERSION / "audio-index.jsonl.gz", sorted(index.values(), key=lambda e: e["cut_id"]))
    for split, rows in records.items():
        write_jsonl_gz(root / "versions" / VERSION / "records" / f"{split}.jsonl.gz", rows)
    spec = declaration(root, index, records)
    path = REPO / "catalog" / f"{DATASET_ID}.yaml"
    if path.exists():
        raise FileExistsError(f"{path} exists")
    validate_catalog([*load_catalog(REPO / "catalog"), DatasetSpec.from_dict(spec)])
    path.write_text(yaml.safe_dump([spec], allow_unicode=True, sort_keys=False, width=512), encoding="utf-8")
    print("registered", DATASET_ID, VERSION, {k: len(v) for k, v in records.items()}, "cuts", len(index))


if __name__ == "__main__":
    main()

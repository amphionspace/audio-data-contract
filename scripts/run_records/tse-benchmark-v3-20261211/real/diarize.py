#!/usr/bin/env python
"""Overlap-aware diarization recheck (DiariZen wavlm-large-s80-md-v2 + VBx).

Usage: env-diar/bin/python diarize.py IN_JSONL OUT_JSONL [--device cuda:0] [--num-speakers-max N]
"""
import argparse, json, os, sys, time
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "0")  # GPU 0 only unless caller overrides
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

DZ_REPO, DZ_REV = "BUT-FIT/diarizen-wavlm-large-s80-md-v2", "027b3e221b9d81dce2be794084f1dbd3ba2da403"
EMB_REPO, EMB_REV = "pyannote/wespeaker-voxceleb-resnet34-LM", "837717ddb9ff5507820346191109dc79c958d614"
MODEL_NAME = f"{DZ_REPO}@{DZ_REV[:8]}+{EMB_REPO.split('/')[1]}@{EMB_REV[:8]}"


def sweep(segs):
    """Return (max_concurrent, over2_s, overlap_s) from [start,end,label] segments."""
    ev = []
    for s, e, _ in segs:
        ev += [(s, 1), (e, -1)]
    ev.sort(key=lambda x: (x[0], x[1]))  # ends before starts at equal time
    cur = mx = 0; over2 = ov = 0.0; prev = 0.0
    for t, d in ev:
        if cur >= 3: over2 += t - prev
        if cur >= 2: ov += t - prev
        cur += d; mx = max(mx, cur); prev = t
    return mx, over2, ov


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--device", default="cuda:0")
    ap.add_argument("--num-speakers-max", type=int, default=None)
    ap.add_argument("--online", action="store_true", help="allow network (default: local cache only)")
    a = ap.parse_args()
    if not a.online:
        os.environ["HF_HUB_OFFLINE"] = "1"

    import torch, torchaudio
    from pathlib import Path
    from huggingface_hub import snapshot_download, hf_hub_download
    from diarizen.pipelines.inference import DiariZenPipeline

    hub = snapshot_download(DZ_REPO, revision=DZ_REV)
    emb = hf_hub_download(EMB_REPO, "pytorch_model.bin", revision=EMB_REV)
    pipe = DiariZenPipeline(diarizen_hub=Path(hub).absolute(), embedding_model=emb)
    pipe.to(torch.device(a.device))
    if a.num_speakers_max:
        pipe.max_speakers = a.num_speakers_max

    done = set()
    if os.path.exists(a.out):
        with open(a.out) as f:
            for l in f:
                try:
                    d = json.loads(l)
                    if "error" not in d: done.add(d["id"])  # error rows are retried
                except Exception: pass
    rows = [json.loads(l) for l in open(a.inp) if l.strip()]
    todo = [r for r in rows if r["id"] not in done]
    print(f"{len(rows)} rows, {len(done)} done, {len(todo)} todo", file=sys.stderr)
    t0 = time.time(); audio_s = 0.0
    with open(a.out, "a") as fo:
        for i, r in enumerate(todo):
            row = {"id": r["id"], "model": MODEL_NAME}
            try:
                info = torchaudio.info(r["audio"]); audio_s += info.num_frames / info.sample_rate
                ann = pipe(r["audio"], sess_name=r["id"])
                segs = sorted([round(s.start, 3), round(s.end, 3), f"spk{lab}"] for s, _, lab in ann.itertracks(yield_label=True))
                mx, o2, ov = sweep(segs)
                row.update(segments=segs, n_speakers=len({s[2] for s in segs}),
                           max_concurrent=mx, over2_s=round(o2, 3), overlap_s=round(ov, 3))
            except Exception as ex:  # keep going; error rows are retried on next run
                row.update(segments=[], n_speakers=0, max_concurrent=0, over2_s=0.0, overlap_s=0.0,
                           error=f"{type(ex).__name__}: {ex}"[:300])
                print(f"ERR {r['id']}: {row['error']}", file=sys.stderr)
            fo.write(json.dumps(row, ensure_ascii=False) + "\n"); fo.flush()
            if (i + 1) % 20 == 0:
                dt = time.time() - t0
                print(f"{i+1}/{len(todo)} {dt:.0f}s {(i+1)/dt:.2f} win/s {audio_s/dt:.1f}x RT", file=sys.stderr)
    dt = time.time() - t0
    print(f"done {len(todo)} in {dt:.0f}s ({len(todo)/max(dt,1e-9):.2f} win/s, {audio_s/max(dt,1e-9):.1f}x realtime)", file=sys.stderr)


if __name__ == "__main__":
    main()

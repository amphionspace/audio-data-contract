#!/usr/bin/env python3
"""Screening driver (scheme section 6): SE for the screen_se tier, then screen.py on every row; the screen_se rows
are scored on the SE output with the original as pre_path. Run with the tools env.

    python run_screen.py --inputs ../screen/calib --out ../screen/calib-out
"""
import argparse, json, subprocess, sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "tools"
PY = str(TOOLS / "env/bin/python")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=24)
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    for f in sorted(Path(args.inputs).glob("*.jsonl")):
        name = f.stem
        rows = [json.loads(l) for l in open(f)]
        if rows[0]["tier"] == "screen_se":
            se_out = out / f"{name}.se.jsonl"
            subprocess.run([PY, str(TOOLS / "se.py"), "--in", str(f), "--out-dir", str(out / "se" / name),
                            "--out", str(se_out)], check=True)
            se = {r["id"]: r["se_path"] for r in map(json.loads, open(se_out))}
            rows = [{**r, "path": se[r["id"]], "start": None, "end": None, "pre_path": r["path"],
                     "pre_start": r.get("start"), "pre_end": r.get("end")} for r in rows if r["id"] in se]
        scr_in = out / f"{name}.in.jsonl"
        with open(scr_in, "w") as w:
            for r in rows:
                w.write(json.dumps(r, ensure_ascii=False) + "\n")
        subprocess.run([PY, str(TOOLS / "screen.py"), "--in", str(scr_in), "--out", str(out / f"{name}.scores.jsonl"),
                        "--emb-out", str(out / f"{name}.emb.npz"), "--workers", str(args.workers)], check=True)
        print("done", name, len(rows), flush=True)

if __name__ == "__main__":
    main()

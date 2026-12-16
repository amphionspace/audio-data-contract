"""Leakage check of the SE'd enrollment candidates (scheme §6 last row).

  (1) DiariZen on the SE'd cut: speakers with >= 0.5 s total speech; diar_ok if exactly 1.
  (2) WeSpeaker ResNet221 cosine (screen.py embeddings of the SE'd cut) to the centroid of each OTHER speaker's
      candidates in the same recording (Emilia2: same episode = all dialogs of one recording, since Emilia speaker
      ids are episode-level); other_ok if max < 0.60 (vacuously true when no other speaker has candidates).
      same_cos = cosine to the centroid of the same speaker's other candidates (info only).
SE'd audio / embeddings: screen/real-out/<lang>-real-enroll.*; ids re-cut on 12-11 (CHiME-6/DiPCo level fix) are
taken from screen/real-out-fix/en-real-enroll-fix.*.
  prep:  python leak_check.py prep V      -> real/leak/diar-in-<lang>.jsonl
  final: python leak_check.py final V     -> real/leak-<lang>.jsonl   (needs real/leak/diar-out-<lang>.jsonl)
"""
import json
import os
import sys
from collections import Counter, defaultdict

import numpy as np

MIN_SPK_S = 0.5
OTHER_MAX = 0.60


def rows(V, lang):
    out = {json.loads(l)["id"]: json.loads(l) for l in open(f"{V}/screen/real-out/{lang}-real-enroll.in.jsonl")}
    emb = dict(np.load(f"{V}/screen/real-out/{lang}-real-enroll.emb.npz"))
    fix = f"{V}/screen/real-out-fix/{lang}-real-enroll-fix.in.jsonl"
    if os.path.exists(fix):
        for l in open(fix):
            r = json.loads(l)
            out[r["id"]] = r
        emb.update(dict(np.load(f"{V}/screen/real-out-fix/{lang}-real-enroll-fix.emb.npz")))
    return out, emb


def group(r):
    return r["rec"].split("_dlg_")[0] if r.get("corpus") == "emilia2_dialog" else r["rec"]


def prep(V):
    os.makedirs(f"{V}/real/leak", exist_ok=True)
    for lang in ("zh", "en"):
        rs, _ = rows(V, lang)
        with open(f"{V}/real/leak/diar-in-{lang}.jsonl", "w") as f:
            for i, r in sorted(rs.items()):
                f.write(json.dumps({"id": i, "audio": r["path"]}) + "\n")
        print(lang, len(rs))


def unit(v):
    return v / (np.linalg.norm(v) + 1e-12)


def final(V):
    for lang in ("zh", "en"):
        rs, emb = rows(V, lang)
        diar = {}
        for l in open(f"{V}/real/leak/diar-out-{lang}.jsonl"):
            d = json.loads(l)
            diar[d["id"]] = d
        by = defaultdict(lambda: defaultdict(list))
        for i, r in rs.items():
            if i in emb:
                by[group(r)][r["speaker"]].append(i)
        out, stat = [], defaultdict(Counter)
        for i, r in sorted(rs.items()):
            d = diar.get(i)
            if d and "segments" in d and "error" not in d:
                dur = Counter()
                for s, e, lab in d["segments"]:
                    dur[lab] += e - s
                nspk = sum(v >= MIN_SPK_S for v in dur.values())
            else:
                nspk = None
            g, spk = group(r), r["speaker"]
            mo = mo_spk = same = None
            if i in emb:
                x = emb[i]
                cos = {o: float(unit(np.mean([emb[j] for j in ids], 0)) @ x) for o, ids in by[g].items() if o != spk}
                if cos:
                    mo_spk = max(cos, key=cos.get)
                    mo = round(cos[mo_spk], 4)
                mates = [j for j in by[g][spk] if j != i]
                if mates:
                    same = round(float(unit(np.mean([emb[j] for j in mates], 0)) @ x), 4)
            row = {"id": i, "source": r.get("corpus"), "rec": r["rec"], "speaker": spk,
                   "diar_speakers": nspk, "diar_ok": None if nspk is None else nspk == 1,
                   "max_other_cos": mo, "max_other_speaker": mo_spk, "n_other_speakers": len(by[g]) - 1,
                   "other_ok": None if i not in emb else (mo is None or mo < OTHER_MAX),
                   "same_cos": same, "n_same_others": len(by[g][spk]) - 1 if i in emb else 0}
            out.append(row)
            st = stat[row["source"]]
            st["n"] += 1
            st["diar_ok"] += bool(row["diar_ok"])
            st["other_ok"] += bool(row["other_ok"])
            st["both_ok"] += bool(row["diar_ok"] and row["other_ok"])
            st["no_other"] += row["n_other_speakers"] == 0
        with open(f"{V}/real/leak-{lang}.jsonl", "w") as f:
            for row in out:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        for s, c in sorted(stat.items()):
            print(lang, s, dict(c))


if __name__ == "__main__":
    {"prep": prep, "final": final}[sys.argv[1]](sys.argv[2])

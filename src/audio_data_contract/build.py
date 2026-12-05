"""``provenance.build``: how a derived version was produced, so others can rebuild it.

A version whose ``provenance.sources`` names other data was made by a script.
``build`` pins that script and its run (catalog/README.md "构造记录")::

    provenance:
      sources: [aishell2:legacy-20260804, ...]   # the inputs
      build:
        repo: https://github.com/amphionspace/audio-data-contract
        commit: <40-hex commit reachable on the remote>
        script: scripts/ts_robust/build_ts_scene_pool.py
        command: python scripts/ts_robust/build_ts_scene_pool.py --mode near ...
        seed: 20261129          # null when the script draws no random numbers
        determinism: exact      # or statistical (rerun matches counts / QC, not bytes)
        params_file: {path: ..., sha256: ...}   # optional
        qc: ...                                 # optional
        note: ...                               # optional
        origin: recorded        # or reconstructed (inferred afterwards); optional
        evidence: [...]         # optional, what a reconstruction rests on

It lives in ``provenance`` because older readers accept any provenance; the
loader never validates it, so a bad record cannot break training.
"""

import re

COMMIT = re.compile(r"[0-9a-f]{40}")
SHA256 = re.compile(r"[0-9a-f]{64}")
DETERMINISM = {"exact", "statistical"}
# reconstructed: inferred afterwards from scripts and run records; no command was kept at the time
ORIGINS = {"recorded", "reconstructed"}


def build_problems(spec):
    """Malformed ``provenance.build`` fields of one version; empty when absent or valid."""
    build = spec.provenance.get("build")
    if build is None:
        return []
    where = f"{spec.key}: provenance.build"
    if not isinstance(build, dict):
        return [f"{where} must be a mapping"]
    problems = []
    for key in ("repo", "script", "command"):
        if not isinstance(build.get(key), str) or not build[key].strip():
            problems.append(f"{where}.{key} is missing")
    if not COMMIT.fullmatch(str(build.get("commit", ""))):
        problems.append(f"{where}.commit must be a 40-hex commit")
    if "seed" not in build or isinstance(build["seed"], bool) or not (
        build["seed"] is None or isinstance(build["seed"], int)
    ):
        problems.append(f"{where}.seed must be an integer, or null when nothing is random")
    if build.get("determinism") not in DETERMINISM:
        problems.append(f"{where}.determinism must be exact or statistical")
    params = build.get("params_file")
    if params is not None and not (
        isinstance(params, dict)
        and isinstance(params.get("path"), str)
        and SHA256.fullmatch(str(params.get("sha256", "")))
    ):
        problems.append(f"{where}.params_file needs path and a 64-hex sha256")
    if build.get("origin", "recorded") not in ORIGINS:
        problems.append(f"{where}.origin must be recorded or reconstructed")
    evidence = build.get("evidence")
    if evidence is not None and not (isinstance(evidence, list) and all(isinstance(e, str) for e in evidence)):
        problems.append(f"{where}.evidence must be a list of strings")
    return problems


def build_gaps(spec):
    """A derived version (it names ``provenance.sources``) without ``provenance.build``."""
    if spec.provenance.get("sources") and "build" not in spec.provenance:
        return [f"{spec.key}: derived from provenance.sources but has no provenance.build"]
    return []

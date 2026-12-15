#!/usr/bin/env python3
"""compare.py [--conds a,b,...] [judge-dir ...] -> per-task and overall coverage by condition.

Overall = mean of per-task means, so tasks with more repeats do not weigh more.
A per-task gap below NOISE is not a finding: the same condition swung up to 0.12
between runs in the 2026-09 pilot, and the judge itself varies about 0.03 (max 0.11).
"""
import glob, json, os, statistics as st, sys
from collections import defaultdict

NOISE = 0.15
E = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
only = None
if args[:1] == ["--conds"]:
    only, args = set(args[1].split(",")), args[2:]
dirs = args or [f"{E}/judge"]

cov = defaultdict(list)  # (task, cond) -> [coverage]
err = defaultdict(list)
for d in dirs:
    for p in glob.glob(f"{d}/*.json"):
        task, cond, _ = os.path.basename(p)[:-5].split("__")
        if only and cond not in only:
            continue
        j = json.load(open(p))
        cov[(task, cond)].append(j["coverage"])
        err[(task, cond)].append(len(j["errors"]))

tasks = sorted({t for t, _ in cov})
conds = sorted({c for _, c in cov})
w = max(len(c) for c in conds) + 10
print(f"{'task':22}" + "".join(f"{c:>{w}}" for c in conds))
for t in tasks:
    cells = []
    for c in conds:
        v = cov.get((t, c))
        cells.append(f"{st.mean(v):.2f} (n={len(v)})".rjust(w) if v else "-".rjust(w))
    print(f"{t:22}" + "".join(cells))

print(f"\n{'overall (task-weighted)':22}")
common = [t for t in tasks if all((t, c) in cov for c in conds)]
for c in conds:
    tm = [st.mean(cov[(t, c)]) for t in tasks if (t, c) in cov]
    tc = [st.mean(cov[(t, c)]) for t in common]
    e = [x for t in tasks for x in err.get((t, c), [])]
    print(f"  {c:20} all-tasks={st.mean(tm):.2f} (k={len(tm)})  common-tasks={st.mean(tc):.2f} (k={len(tc)})"
          f"  errors/answer={st.mean(e):.1f}" if tc else f"  {c:20} all-tasks={st.mean(tm):.2f} (k={len(tm)})")
print(f"\nPer-task gaps under {NOISE} are noise; read only the common-tasks line as a comparison.")

#!/usr/bin/env python3
"""batch.py <cond:model:mode,...> <reps> <task-filter> [par]  mode = cmd|casual|base"""
import subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
from tasks import tasks, casual
E = os.path.dirname(os.path.abspath(__file__))
specs = [s.split(":") for s in sys.argv[1].split(",")]; reps = int(sys.argv[2]); flt = sys.argv[3].split(",")
par = int(sys.argv[4]) if len(sys.argv) > 4 else 4
groups = {}
for tid, repo, cmd, args, base in tasks():
    if tid not in flt: continue
    for cond, model, mode in specs:
        prompt = base if mode == "base" else casual(tid) if mode == "casual" else f"/atlas.{cmd} {args}".strip()
        for r in range(1, reps + 1):
            groups.setdefault((f"{repo}-{cond}", model), []).append((f"{tid}__{cond}__{r}", prompt))
def run_group(item):
    (wt, model), jobs = item
    for rid, prompt in jobs:
        print(subprocess.run([f"{E}/run.sh", wt, rid, prompt], capture_output=True, text=True, env={**os.environ, "MODEL": model}).stdout.strip(), flush=True)
        subprocess.run(["python3", f"{E}/summ.py", rid], capture_output=True)
        print(subprocess.run([f"{E}/judge.sh", rid], capture_output=True, text=True).stdout.strip(), flush=True)
with ThreadPoolExecutor(par) as ex: list(ex.map(run_group, groups.items()))
print("BATCH_DONE")

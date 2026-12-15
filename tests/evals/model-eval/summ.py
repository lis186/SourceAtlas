#!/usr/bin/env python3
"""Summarize run transcripts: cost, duration, turns, models, whether command expanded, final text -> runs/<id>.md"""
import json, sys, glob, os

E = os.path.dirname(os.path.abspath(__file__))
rows = []
for p in sorted(glob.glob(f"{E}/runs/*.jsonl")):
    rid = os.path.basename(p)[:-6]
    res = None; tools = 0; models = set()
    for line in open(p):
        try: d = json.loads(line)
        except Exception: continue
        if d.get("type") == "assistant":
            m = d.get("message", {})
            models.add(m.get("model"))
            tools += sum(1 for c in m.get("content", []) if c.get("type") == "tool_use")
        if d.get("type") == "result": res = d
    if not res:
        rows.append((rid, "NO RESULT")); continue
    open(f"{E}/runs/{rid}.md", "w").write(res.get("result") or "")
    rows.append((rid, f"${res['total_cost_usd']:.2f} {res['duration_ms']//1000}s turns={res['num_turns']} tools={tools} "
                      f"models={sorted(x for x in models if x)} usage_models={list(res.get('modelUsage',{}))} "
                      f"denials={len(res.get('permission_denials',[]))} err={res.get('is_error')} out={len(res.get('result') or '')}ch"))
for r in rows:
    if len(sys.argv) < 2 or any(a in r[0] for a in sys.argv[1:]): print(*r)

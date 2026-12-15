#!/bin/bash
# usage: plugin-smoke.sh <plugin-dir> [out-dir]
#   Loads a packaged plugin with --plugin-dir in a clean umami worktree (./setup.sh plug none first) and checks
#   the release compat conditions: command list, pattern --brief, --no-save, subdir cache name, cache hit,
#   natural-language triggering, ${CLAUDE_PLUGIN_ROOT} script resolution. Read the printed file lists and
#   each $OUT/<test>.jsonl result; ~$2 on Sonnet.
E=$(cd "$(dirname "$0")" && pwd); PLUG=$(cd "${1:?plugin-dir}" && pwd); OUT=${2:-$E/smoke}; mkdir -p "$OUT"
cd "$E/wt/umami-plug" || { echo "run ./setup.sh plug none first"; exit 1; }
git clean -fdxq; rm -rf .sourceatlas
run() { claude -p "$2" --model "${MODEL:-claude-sonnet-5-5}" --plugin-dir "$PLUG" --setting-sources project --permission-mode acceptEdits \
  --allowedTools Bash,Read,Grep,Glob,Write,Edit,Skill --no-session-persistence --output-format stream-json --verbose < /dev/null > "$OUT/$1.jsonl" 2>"$OUT/$1.err"
  echo "== $1 exit=$? files: $(find .sourceatlas -type f 2>/dev/null | tr '\n' ' ')"; }
run t2-brief '/sourceatlas:pattern "api endpoint" --brief'          # expect: no files
run t3-nosave '/sourceatlas:overview src/lib --no-save'              # expect: no files
run t4-subdir '/sourceatlas:overview src/lib'                        # expect: overview-src-lib.yaml
run t5-cache '/sourceatlas:overview src/lib'                         # expect: "Loaded from cache" in result
rm -rf .sourceatlas
run t6-natural 'What is this project and how is the codebase structured? Give me an overview.'   # expect: Skill sourceatlas:overview
rm -rf .sourceatlas
run t7-seam '/sourceatlas:seam src/lib/auth.ts'                      # expect: detect-zones.sh runs from the plugin dir
python3 - "$OUT" <<'PY'
import json, glob, os, sys
for p in sorted(glob.glob(sys.argv[1] + "/t*.jsonl")):
    init = res = None; skills = []
    for l in open(p):
        try: d = json.loads(l)
        except Exception: continue
        if d.get("subtype") == "init": init = d
        if d.get("type") == "result": res = d
        if d.get("type") == "assistant":
            skills += [c["input"].get("skill") for c in d["message"]["content"] if c.get("type") == "tool_use" and c["name"] == "Skill"]
    cmds = [c for c in (init or {}).get("slash_commands", []) if c.startswith("sourceatlas:")]
    print(os.path.basename(p), f"commands={len(cmds)} skill_calls={skills} cache_hit={'Loaded from cache' in (res or {}).get('result', '')} err={(res or {}).get('is_error')}")
PY

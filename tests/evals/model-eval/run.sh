#!/bin/bash
# usage: run.sh <worktree-name> <run-id> <prompt>
# Runs one headless claude session in eval/wt/<worktree>, saves transcript to eval/runs/<run-id>.jsonl
E=$(cd "$(dirname "$0")" && pwd)
WT="$E/wt/$1"; ID="$2"; PROMPT="$3"
mkdir -p "$E/runs"
OUT="$E/runs/$ID.jsonl"
[ -s "$OUT" ] && grep -q '"type":"result"' "$OUT" && { echo "skip $ID"; exit 0; }
cd "$WT" || exit 1
git clean -fdxq -e .claude
rm -rf .sourceatlas
start=$(date +%s)
claude -p "$PROMPT" --model "${MODEL:-sonnet}" --setting-sources project \
  --permission-mode acceptEdits --allowedTools Bash,Read,Grep,Glob,Write,Edit --no-session-persistence \
  --max-budget-usd "${BUDGET:-5}" --output-format stream-json --verbose > "$OUT" 2> "$E/runs/$ID.err"
echo "done $ID exit=$? $(( $(date +%s) - start ))s"
# guard: a run with no tools, or a command run whose command never loaded, is invalid, not a low score
python3 - "$OUT" "$PROMPT" <<'PY' || { mv "$OUT" "$OUT.invalid"; echo "INVALID $ID"; exit 3; }
import json, sys
init = next((d for d in map(json.loads, open(sys.argv[1])) if d.get("subtype") == "init"), {})
cmd = sys.argv[2].split()[0][1:] if sys.argv[2].startswith("/") else None
ok = bool(init.get("tools")) and (cmd is None or cmd in init.get("slash_commands", []))
sys.exit(0 if ok else 1)
PY

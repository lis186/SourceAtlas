#!/bin/bash
# usage: rubric.sh <task_id> <repo> <cmd> <base_prompt>  -> rubrics/<task_id>.json
E=$(cd "$(dirname "$0")" && pwd)
ID=$1; REPO=$2; CMD=$3; TASK=$4
R=${RDIR:-rubrics}; OUT="$E/$R/$ID.json"; mkdir -p "$E/$R"
[ -s "$OUT" ] && { echo "skip $ID"; exit 0; }
EXTRA=""
[ "$CMD" = history ] && EXTRA="For history, compute ground truth yourself with git (e.g. git log --since='12 months ago' --name-only) — exact top hotspot files with commit counts, strongest co-change pairs, and top contributors per major area. Treat 'today' as the date of the newest commit."
cd "$E/repos/$REPO" || exit 1
claude -p "You are building a grading rubric for a codebase-understanding eval. The system under test will receive this request about the repository in the current directory:

<request>
$TASK
</request>

Investigate the repository thoroughly (no time limit; read the actual code). $EXTRA
Then output ONLY a JSON object (no prose, no code fence):
{\"facts\": [{\"id\": \"F1\", \"fact\": \"specific verifiable statement a good answer must contain\", \"evidence\": \"path:line\", \"weight\": 1|2|3}],
 \"common_errors\": [\"plausible but wrong claims an answer might make\"]}
Rules: 8-12 facts; weight 3 = essential (answer is seriously deficient without it), 2 = important, 1 = nice to have.
Facts must be about substance (files, functions, steps, relationships, numbers), never about formatting or style.
Each fact must be checkable against the repo, and phrased so an answer can cover it without using the exact same words." \
  --model claude-opus-5-5 --setting-sources project --permission-mode acceptEdits --allowedTools Bash,Read,Grep,Glob,Write,Edit --no-session-persistence \
  --output-format json < /dev/null > "$E/$R/$ID.raw" 2>&1
python3 - "$E/$R/$ID.raw" "$OUT" <<'PY'
import json, sys, re
t = open(sys.argv[1]).read(); r = json.loads(t[t.index("{"):])["result"]
m = re.search(r"\{.*\}", r, re.S)
j = json.loads(m.group(0))
json.dump(j, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
print("ok", sys.argv[2].split("/")[-1], len(j["facts"]), "facts")
PY

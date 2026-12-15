#!/bin/bash
# usage: judge.sh <run-id>   (run-id = <task_id>__<cond>__<n>) -> judge/<run-id>.json
E=$(cd "$(dirname "$0")" && pwd)
RID=$1; TASK=${RID%%__*}; REPO=${TASK%-*}
J=${JDIR:-judge}; R=${RDIR:-rubrics}; OUT="$E/$J/$RID.json"; mkdir -p "$E/$J"
[ -s "$OUT" ] && { echo "skip $RID"; exit 0; }
[ -s "$E/runs/$RID.md" ] || { echo "no answer $RID"; exit 1; }
grep -q '"is_error":false' "$E/runs/$RID.jsonl" || { echo "failed run $RID"; exit 1; }
REQ=$(python3 -c "import sys; sys.path.insert(0, \"$E\"); from tasks import tasks, casual; t=[x for x in tasks() if x[0]==\"$TASK\"][0]; print(casual(t[0]) if \"${REQMODE:-base}\"==\"casual\" else t[4])")
# blind: drop branding / header / footer lines that reveal the condition
ANS=$(grep -v -E 'SourceAtlas|🗺️|^─+$|constitution|Constitution' "$E/runs/$RID.md")
cd "$E/repos/$REPO" || exit 1
claude -p "You are grading an answer in a codebase-understanding eval. The repository is the current directory.

<request>
$REQ
</request>

<rubric>
$(cat "$E/$R/$TASK.json")
</rubric>

<answer>
$ANS
</answer>

Grade the answer's substance only; ignore formatting, headers, and length. For each rubric fact, score 1 (clearly covered and correct), 0.5 (partially / vaguely covered), or 0 (missing or wrong). Rubric facts may be phrased differently than the answer — judge meaning.
Then verify the answer's own most important specific claims against the repo (read the code; check at least 6 claims, prioritizing ones not covered by the rubric). Count claims that are factually wrong (wrong file, wrong function, nonexistent behavior, wrong numbers). Do not count omissions as errors.
Output ONLY JSON (no fence): {\"facts\": {\"F1\": 1, ...}, \"errors\": [{\"claim\": \"...\", \"why\": \"...\"}], \"extra_value\": \"one sentence on anything useful beyond the rubric\", \"usefulness\": 1-10}" \
  --model claude-opus-5-5 --effort medium --setting-sources project --permission-mode acceptEdits --allowedTools Bash,Read,Grep,Glob,Write,Edit --no-session-persistence \
  --output-format json < /dev/null > "$E/$J/$RID.raw" 2>&1
python3 - "$E/$J/$RID.raw" "$OUT" "$E/$R/$TASK.json" <<'PY'
import json, sys, re
t = open(sys.argv[1]).read(); raw = json.loads(t[t.index("{"):]); r = raw["result"]
j = json.loads(re.search(r"\{.*\}", r, re.S).group(0))
w = {f["id"]: f["weight"] for f in json.load(open(sys.argv[3]))["facts"]}
j["coverage"] = round(sum(w[k] * float(j["facts"].get(k, 0)) for k in w) / sum(w.values()), 3)
j["judge_cost"] = raw.get("total_cost_usd")
json.dump(j, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
print("judged", sys.argv[2].split("/")[-1], j["coverage"], len(j["errors"]))
PY

#!/bin/bash
# usage: setup.sh <cond> <cmd-dir|none>
#   Clones the eval repos at pinned SHAs (once), then creates worktrees wt/<repo>-<cond>.
#   cmd-dir: a directory of atlas.<cmd>.md files to install as project commands (none = bare model).
#   `model:` pins are stripped so every condition runs on the model the batch asks for.
#   Single-file SKILL.md (e.g. skill-slim): flatten first, e.g. for c in overview ...; do cp plugin/commands/$c/SKILL.md DIR/atlas.$c.md; done
#   and replace ${CLAUDE_PLUGIN_ROOT} with an absolute path.
#   Multi-file skill trees (e.g. main's PDA plugin/commands/<c>/{SKILL,workflow,...}.md): pass the dir that holds <c>/SKILL.md.
#   Each <c>/ is copied whole to .claude/skills/atlas.<c>/ (name: rewritten to atlas.<c>); set SA_SCRIPTS=/abs/scripts/atlas
#   to point ~/.claude/scripts/atlas and scripts/atlas references at it, so the analyzed repo is not polluted.
set -e
E=$(cd "$(dirname "$0")" && pwd); COND=${1:?cond}; CMDS=${2:?cmd-dir or none}
PINS="Swiftfin https://github.com/jellyfin/Swiftfin.git ac467f6b
AntennaPod https://github.com/AntennaPod/AntennaPod.git d3c01a5cd
fastapi https://github.com/fastapi/fastapi.git a3d205bf1
umami https://github.com/umami-software/umami.git ec0ff5038
miniflux https://github.com/miniflux/v2.git 4e6d7f93"
mkdir -p "$E/repos" "$E/wt"
echo "$PINS" | while read -r r url sha; do
  [ -d "$E/repos/$r" ] || { git clone -q "$url" "$E/repos/$r"; git -C "$E/repos/$r" checkout -q "$sha"; }
  WT="$E/wt/$r-$COND"
  [ -d "$WT" ] || git -C "$E/repos/$r" worktree add -q --detach "$WT" "$sha"
  [ "$CMDS" = none ] && continue
  if ls "$CMDS"/*/SKILL.md >/dev/null 2>&1; then
    for d in "$CMDS"/*/; do c=$(basename "$d"); S="$WT/.claude/skills/atlas.$c"; mkdir -p "$S"
      for f in "$d"*.md; do sed -e '/^model: /d' -e "s/^name: .*/name: atlas.$c/" \
        ${SA_SCRIPTS:+-e "s#~/\.claude/scripts/atlas#__SA__#g" -e "s#scripts/atlas#__SA__#g" -e "s#__SA__#$SA_SCRIPTS#g"} \
        "$f" > "$S/$(basename "$f")"; done; done
    continue
  fi
  mkdir -p "$WT/.claude/commands"
  for f in "$CMDS"/atlas.*.md; do sed '/^model: /d; /^name: /d' "$f" > "$WT/.claude/commands/$(basename "$f")"; done
done
echo "ready: $COND"

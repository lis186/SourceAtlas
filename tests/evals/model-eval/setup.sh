#!/bin/bash
# usage: setup.sh <cond> <cmd-dir|none>
#   Clones the eval repos at pinned SHAs (once), then creates worktrees wt/<repo>-<cond>.
#   cmd-dir: a directory of atlas.<cmd>.md files to install as project commands (none = bare model).
#   `model:` pins are stripped so every condition runs on the model the batch asks for.
#   Plugin-style SKILL.md trees: flatten first, e.g. for c in overview ...; do cp plugin/commands/$c/SKILL.md DIR/atlas.$c.md; done
#   and replace ${CLAUDE_PLUGIN_ROOT} with an absolute path.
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
  mkdir -p "$WT/.claude/commands"
  for f in "$CMDS"/atlas.*.md; do sed '/^model: /d; /^name: /d' "$f" > "$WT/.claude/commands/$(basename "$f")"; done
done
echo "ready: $COND"

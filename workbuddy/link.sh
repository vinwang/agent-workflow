#!/bin/sh
# WorkBuddy 尚无独立的 skills CLI 目标，逐个复用共享副本。
set -eu
cd "$HOME/.workbuddy/skills"
for name in design-principles project-goals empirical-research verification; do
  src="../../.agents/skills/$name"
  test -f "$src/SKILL.md" || { echo "请先安装 $name" >&2; exit 1; }
  if [ -e "$name" ] || [ -L "$name" ]; then
    [ -L "$name" ] && [ "$name" -ef "$src" ] || { echo "同名项冲突：$name" >&2; exit 1; }
  fi
done
for name in design-principles project-goals empirical-research verification; do
  if [ ! -L "$name" ]; then
    ln -s "../../.agents/skills/$name" "$name"
  fi
done

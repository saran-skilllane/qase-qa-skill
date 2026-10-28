#!/usr/bin/env bash
# Install both skills for Claude Code.
#   tools/install_claude_code.sh            copy into ~/.claude/skills        (personal: every project)
#   tools/install_claude_code.sh --link     symlink instead of copy           (git pull updates the skills)
#   tools/install_claude_code.sh --project  install into ./.claude/skills     (only the current project)
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
dest="$HOME/.claude/skills"
mode="copy"
for arg in "$@"; do
  case "$arg" in
    --link) mode="link" ;;
    --project) dest="$PWD/.claude/skills" ;;
    -h|--help) sed -n '2,6p' "${BASH_SOURCE[0]}"; exit 0 ;;
    *) echo "Unknown option: $arg" >&2; exit 2 ;;
  esac
done

mkdir -p "$dest"
for skill in qase-testcase qase-create-test-run; do
  target="$dest/$skill"
  if [ -e "$target" ] || [ -L "$target" ]; then
    echo "Already exists, leaving it alone: $target  (remove it first to reinstall)" >&2
    continue
  fi
  if [ "$mode" = "link" ]; then
    ln -s "$repo/$skill" "$target"
  else
    cp -R "$repo/$skill" "$target"
    find "$target" -name __pycache__ -type d -prune -exec rm -rf {} +
  fi
  echo "Installed ($mode): $target"
done
echo "Open Claude Code and run /skills to see qase-testcase and qase-create-test-run."

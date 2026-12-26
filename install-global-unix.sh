#!/usr/bin/env bash
set -euo pipefail

SKILL_NAME="ai-builder-studio"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AGENTS_SRC="$SCRIPT_DIR/.agents/skills/$SKILL_NAME"
CLAUDE_SRC="$SCRIPT_DIR/.claude/skills/$SKILL_NAME"

TARGET="agents"
DRY_RUN=0

usage() {
  cat <<EOF
Usage: $(basename "$0") [--target <name>] [--dry-run] [--help]

Install the $SKILL_NAME master skill globally for AI coding agents.

Targets:
  agents       Universal Agent Skills path (~/.agents/skills/$SKILL_NAME) [default]
               Used by Codex, Gemini CLI, OpenCode, Cursor, VS Code Copilot
  claude       Claude Code (~/.claude/skills/$SKILL_NAME)
  antigravity  Google Antigravity (~/.gemini/antigravity/skills/$SKILL_NAME)
  codex        OpenAI Codex (~/.codex/skills/$SKILL_NAME)
  cursor       Cursor (~/.cursor/skills/$SKILL_NAME)
  vscode       VS Code GitHub Copilot (~/.copilot/skills/$SKILL_NAME)
  opencode     OpenCode (~/.config/opencode/skills/$SKILL_NAME)
  windsurf     Windsurf (~/.codeium/windsurf/skills/$SKILL_NAME)
  all          Install to all targets listed above

Options:
  --target <name>  Target agent name (or --target=<name>)
  --dry-run        Print actions without modifying the filesystem
  -h, --help       Show this help message and exit
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      if [[ $# -lt 2 ]]; then
        echo "ERROR: --target requires a value" >&2
        exit 1
      fi
      TARGET="$2"
      shift 2
      ;;
    --target=*)
      TARGET="${1#*=}"
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "ERROR: Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

target_dest() {
  case "$1" in
    agents)      printf '%s\n' "$HOME/.agents/skills/$SKILL_NAME" ;;
    claude)      printf '%s\n' "$HOME/.claude/skills/$SKILL_NAME" ;;
    antigravity) printf '%s\n' "$HOME/.gemini/antigravity/skills/$SKILL_NAME" ;;
    codex)       printf '%s\n' "$HOME/.codex/skills/$SKILL_NAME" ;;
    cursor)      printf '%s\n' "$HOME/.cursor/skills/$SKILL_NAME" ;;
    vscode)      printf '%s\n' "$HOME/.copilot/skills/$SKILL_NAME" ;;
    opencode)    printf '%s\n' "$HOME/.config/opencode/skills/$SKILL_NAME" ;;
    windsurf)    printf '%s\n' "$HOME/.codeium/windsurf/skills/$SKILL_NAME" ;;
    *)           return 1 ;;
  esac
}

install_one() {
  local name="$1"
  local src="$AGENTS_SRC"
  local dest

  if [[ "$name" == "claude" ]]; then
    src="$CLAUDE_SRC"
  fi
  dest="$(target_dest "$name")"

  if [[ ! -d "$src" ]]; then
    echo "ERROR: Source directory not found: $src" >&2
    exit 1
  fi

  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[dry-run] $name: replace $dest with $src"
    return 0
  fi

  local parent
  parent="$(dirname "$dest")"
  mkdir -p "$parent"
  rm -rf "$dest"
  cp -r "$src" "$dest"
  echo "Installed [$name]: $src -> $dest"
}

case "$TARGET" in
  all)
    for t in agents claude antigravity codex cursor vscode opencode windsurf; do
      install_one "$t"
    done
    ;;
  agents|claude|antigravity|codex|cursor|vscode|opencode|windsurf)
    install_one "$TARGET"
    ;;
  *)
    echo "ERROR: Unknown target '$TARGET'" >&2
    usage >&2
    exit 1
    ;;
esac

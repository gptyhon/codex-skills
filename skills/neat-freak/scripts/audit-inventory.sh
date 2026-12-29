#!/usr/bin/env bash
# Read-only inventory for neat-freak. Prints metadata and paths only; never reads file contents.

set -euo pipefail

usage() {
  echo "usage: $0 <project-root>" >&2
  exit 64
}

# Match a full directory component, including a project root reached by symlink.
outside_progress() {
  case "/$1/" in
    */.codex-progress/*) return 1 ;;
    *) return 0 ;;
  esac
}

in_scope() {
  local resolved
  outside_progress "$1" || return 1
  if resolved="$(realpath "$1" 2>/dev/null)"; then
    outside_progress "$resolved"
  else
    # Keep ordinary broken-link diagnostics without following a progress link.
    [[ ! -L "$1" ]] || outside_progress "$(readlink "$1")"
  fi
}

[[ $# -eq 1 ]] || usage
outside_progress "$1" || exit 0
[[ -d "$1" ]] || { echo "[ERR] project root is not a directory: $1" >&2; exit 66; }

PROJECT_ROOT="$(cd "$1" && pwd -P)"
outside_progress "$PROJECT_ROOT" || exit 0
SEEN_RULE_FILES=$'\n'

section() {
  printf '\n## %s\n' "$1"
}

file_size() {
  local file="$1"
  local lines bytes
  lines="$(wc -l < "$file" | tr -d ' ')"
  bytes="$(wc -c < "$file" | tr -d ' ')"
  printf '%s\tlines=%s\tbytes=%s\n' "$file" "$lines" "$bytes"
}

describe_rule_file() {
  local file="$1"
  [[ -e "$file" || -L "$file" ]] || return 0
  in_scope "$file" || return 0
  case "$SEEN_RULE_FILES" in
    *$'\n'"$file"$'\n'*) return ;;
  esac
  SEEN_RULE_FILES+="$file"$'\n'
  if [[ -L "$file" ]]; then
    local target state
    target="$(readlink "$file")"
    if [[ -e "$file" ]]; then state="valid"; else state="broken"; fi
    printf '%s\tsymlink=%s\tstate=%s\n' "$file" "$target" "$state"
  elif [[ -f "$file" ]]; then
    file_size "$file"
  fi
}

printf '# neat-freak inventory v2\n'
printf 'project_root=%s\n' "$PROJECT_ROOT"
printf 'generated_at=%s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"

section "platform-directories"
# Common agent home dirs; nonexistent ones are skipped silently.
for dir in "$HOME/.agents" "$HOME/.claude" "$HOME/.codex" "$HOME/.cursor" "$HOME/.gemini" \
  "$HOME/.qoder" "$HOME/.trae" "$HOME/.iflow" "$HOME/.codebuddy"; do
  [[ -d "$dir" ]] && in_scope "$dir" && printf '%s\n' "$dir"
done

section "other-agent-rule-artifacts"
# Platform-specific rule forms at the project root (existence only).
for rel in .claude/rules .claude/skills .agents/skills .github/copilot-instructions.md .github/instructions .cursorrules .windsurfrules .cursor/rules .qoder .trae .iflow; do
  [[ -e "$PROJECT_ROOT/$rel" ]] && in_scope "$PROJECT_ROOT/$rel" && printf '%s\n' "$PROJECT_ROOT/$rel"
done
true

section "git"
if git -C "$PROJECT_ROOT" rev-parse --show-toplevel >/dev/null 2>&1; then
  GIT_ROOT="$(git -C "$PROJECT_ROOT" rev-parse --show-toplevel)"
  printf 'git_root=%s\n' "$GIT_ROOT"
  printf 'branch=%s\n' "$(git -C "$PROJECT_ROOT" branch --show-current 2>/dev/null || true)"
  printf 'head=%s\n' "$(git -C "$PROJECT_ROOT" rev-parse HEAD)"
  printf 'status_entries=%s\n' "$(git --no-optional-locks -C "$GIT_ROOT" status --porcelain=v1 -- . ':(exclude,glob)**/.codex-progress' ':(exclude,glob)**/.codex-progress/**' | wc -l | tr -d ' ')"
  printf 'worktrees=%s\n' "$(git -C "$PROJECT_ROOT" worktree list --porcelain | awk '$1 == "worktree" {n++} END {print n+0}')"
else
  printf 'git_root=none\n'
fi

section "rule-chain-candidates"
cursor="$PROJECT_ROOT"
while :; do
  for rel in AGENTS.override.md AGENTS.md CLAUDE.md CLAUDE.local.md .claude/CLAUDE.md GEMINI.md; do
    describe_rule_file "$cursor/$rel"
  done
  [[ "$cursor" == "/" ]] && break
  parent="$(dirname "$cursor")"
  [[ "$parent" == "$cursor" ]] && break
  cursor="$parent"
done
for file in \
  "$HOME/.codex/AGENTS.override.md" \
  "$HOME/.codex/AGENTS.md" \
  "$HOME/.claude/CLAUDE.md" \
  "$HOME/.gemini/GEMINI.md"; do
  describe_rule_file "$file"
done

list_markdown() {
  find "$PROJECT_ROOT" \
    \( -name .codex-progress -o -name .git -o -name node_modules -o -name .next -o -name dist -o -name build -o -name .venv -o -name venv -o -name __pycache__ -o -name target -o -name vendor -o -name .turbo -o -name .cache \) -prune \
    -o -type f \( -name '*.md' -o -name '*.mdx' \) -print
}

section "project-markdown"
list_markdown | LC_ALL=C sort

section "project-markdown-count"
list_markdown | awk 'END {print NR+0}'

section "root-entries"
find "$PROJECT_ROOT" -mindepth 1 -maxdepth 1 ! -name .codex-progress -print0 |
  while IFS= read -r -d '' entry; do
    if [[ ! -L "$entry" ]] || in_scope "$entry"; then
      printf '%s\n' "$entry"
    fi
  done | LC_ALL=C sort

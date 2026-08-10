#!/usr/bin/env bash
# Install Specialist Prompt Library personas into a target agent harness.
#
# Usage:
#   ./scripts/install.sh                          # interactive wizard
#   ./scripts/install.sh --tool claude-code       # all personas to Claude Code
#   ./scripts/install.sh --tool hermes            # all personas to Hermes skills
#   ./scripts/install.sh --tool claude-code --section F-security
#   ./scripts/install.sh --tool claude-code --persona F2-incident-responder
#   ./scripts/install.sh --list sections          # list sections
#   ./scripts/install.sh --list tools             # list supported tools

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
PERSONAS_DIR="$ROOT/personas"

# Defaults
TOOL=""
SECTION=""
PERSONA=""
LIST=""

# Parse args
while [[ $# -gt 0 ]]; do
  case "$1" in
    --tool) TOOL="$2"; shift 2;;
    --section) SECTION="$2"; shift 2;;
    --persona) PERSONA="$2"; shift 2;;
    --list) LIST="$2"; shift 2;;
    -h|--help) head -20 "$0" | tail -16; exit 0;;
    *) echo "Unknown arg: $1" >&2; exit 1;;
  esac
done

# Target dirs per tool
target_dir() {
  case "$1" in
    claude-code) echo "$HOME/.claude/agents";;
    hermes) echo "$HOME/AppData/Local/hermes/skills";;
    cursor) echo "$HOME/.cursor/agents";;
    gemini-cli) echo "$HOME/.gemini/agents";;
    opencode) echo "$HOME/.opencode/agents";;
    codex) echo "$HOME/.codex/agents";;
    *) echo "";;
  esac
}

# List mode
if [[ -n "$LIST" ]]; then
  case "$LIST" in
    sections)
      echo "Sections:"
      for d in "$PERSONAS_DIR"/*/; do
        name=$(basename "$d")
        count=$(find "$d" -maxdepth 1 -name "*.md" | wc -l)
        printf "  %-15s %2d personas\n" "$name" "$count"
      done
      ;;
    tools)
      echo "Supported tools:"
      echo "  claude-code   -> ~/.claude/agents/"
      echo "  hermes        -> ~/AppData/Local/hermes/skills/"
      echo "  cursor        -> ~/.cursor/agents/"
      echo "  gemini-cli    -> ~/.gemini/agents/"
      echo "  opencode      -> ~/.opencode/agents/"
      echo "  codex         -> ~/.codex/agents/"
      ;;
  esac
  exit 0
fi

if [[ -z "$TOOL" ]]; then
  echo "Error: --tool required (try --list tools)" >&2
  exit 1
fi

DEST="$(target_dir "$TOOL")"
if [[ -z "$DEST" ]]; then
  echo "Error: unknown tool '$TOOL' (try --list tools)" >&2
  exit 1
fi

mkdir -p "$DEST"

# Build file list
FILES=()
if [[ -n "$PERSONA" ]]; then
  # Single persona
  found=$(find "$PERSONAS_DIR" -name "${PERSONA}-*.md" -o -name "${PERSONA}.md" | head -1)
  if [[ -z "$found" ]]; then
    echo "Error: persona '$PERSONA' not found" >&2
    exit 1
  fi
  FILES=("$found")
elif [[ -n "$SECTION" ]]; then
  # Single section
  if [[ ! -d "$PERSONAS_DIR/$SECTION" ]]; then
    echo "Error: section '$SECTION' not found (try --list sections)" >&2
    exit 1
  fi
  while IFS= read -r f; do FILES+=("$f"); done < <(find "$PERSONAS_DIR/$SECTION" -maxdepth 1 -name "*.md" | sort)
else
  # All personas
  while IFS= read -r f; do FILES+=("$f"); done < <(find "$PERSONAS_DIR" -name "*.md" | sort)
fi

# Install each file
INSTALLED=0
for f in "${FILES[@]}"; do
  # Filename without section prefix (e.g. "F2-incident-responder.md")
  fname=$(basename "$f")
  # Persona id is the prefix before the first dash
  pid="${fname%%-*}"
  # For Hermes: install as skills/<id>/SKILL.md (wrap with skill structure)
  # For others: copy as flat file
  case "$TOOL" in
    hermes)
      skill_dir="$DEST/$pid"
      mkdir -p "$skill_dir"
      # Wrap as SKILL.md with minimal frontmatter
      {
        echo "---"
        echo "name: $(echo "$fname" | sed -E 's/^[A-H][0-9]+-//; s/\.md$//; s/-/ /g; s/\b./\U&/g')"
        echo "id: $pid"
        echo "version: 1.0.0"
        echo "license: MIT"
        echo "source: https://github.com/aldow3n-a11y/prompt-library"
        echo "---"
        echo ""
        cat "$f"
      } > "$skill_dir/SKILL.md"
      ;;
    *)
      cp "$f" "$DEST/$fname"
      ;;
  esac
  INSTALLED=$((INSTALLED + 1))
done

echo "Installed $INSTALLED persona(s) to $DEST"
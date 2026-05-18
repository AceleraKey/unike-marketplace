#!/usr/bin/env bash
# fetch_docs.sh — Baixa as 12 páginas autoritativas do Claude Code
# Uso: bash scripts/fetch_docs.sh
# Output: references/.snapshots/AAAA-MM-DD/*.html
set -euo pipefail

DATE="$(date +%F)"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_ROOT="$(dirname "$SCRIPT_DIR")"
SNAP_DIR="$SKILL_ROOT/references/.snapshots/$DATE"
mkdir -p "$SNAP_DIR"

declare -A PAGES=(
  [overview]="https://code.claude.com/docs/en/overview"
  [cli-reference]="https://code.claude.com/docs/en/cli-reference"
  [slash-commands]="https://code.claude.com/docs/en/slash-commands"
  [hooks]="https://code.claude.com/docs/en/hooks"
  [sub-agents]="https://code.claude.com/docs/en/sub-agents"
  [mcp]="https://code.claude.com/docs/en/mcp"
  [settings]="https://code.claude.com/docs/en/settings"
  [discover-plugins]="https://code.claude.com/docs/en/discover-plugins"
  [headless]="https://code.claude.com/docs/en/headless"
  [agent-sdk]="https://code.claude.com/docs/en/agent-sdk/overview"
  [vs-code]="https://code.claude.com/docs/en/vs-code"
  [memory]="https://code.claude.com/docs/en/memory"
)

echo "[$(date +%FT%T%z)] Baixando ${#PAGES[@]} páginas pra $SNAP_DIR"

for name in "${!PAGES[@]}"; do
  url="${PAGES[$name]}"
  out="$SNAP_DIR/$name.html"
  echo "  → $name"
  curl -fsSL -A "claude-code-commands-reference-skill/1.0" "$url" -o "$out" \
    || echo "  ✗ Falhou: $url"
done

echo "[$(date +%FT%T%z)] Concluído. Snapshot em $SNAP_DIR"

# Diff contra snapshot anterior (se existir)
PREV=$(ls -1 "$SKILL_ROOT/references/.snapshots/" 2>/dev/null | grep -v "^$DATE\$" | sort -r | head -1 || true)
if [[ -n "$PREV" ]]; then
  DIFF_DIR="$SKILL_ROOT/references/.changes"
  mkdir -p "$DIFF_DIR"
  DIFF_FILE="$DIFF_DIR/$DATE.diff"
  echo "[$(date +%FT%T%z)] Diff contra $PREV → $DIFF_FILE"
  diff -ruN "$SKILL_ROOT/references/.snapshots/$PREV" "$SNAP_DIR" > "$DIFF_FILE" || true
  if [[ -s "$DIFF_FILE" ]]; then
    echo "  ⚠ Mudanças detectadas. Rode o sumarizador LLM."
  else
    echo "  ✓ Sem mudanças. Removendo diff vazio."
    rm "$DIFF_FILE"
  fi
fi

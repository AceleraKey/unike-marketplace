#!/usr/bin/env bash
# telemetry.sh — Log JSONL de consulta à skill
# Uso: bash scripts/telemetry.sh --ref <ref_file> --section <section> --query "<prompt original>"
# Privacy: o prompt nunca é gravado em texto cru — só sha256 hash

set -euo pipefail

REF_FILE=""
SECTION=""
QUERY=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --ref)     REF_FILE="$2"; shift 2 ;;
    --section) SECTION="$2"; shift 2 ;;
    --query)   QUERY="$2"; shift 2 ;;
    *)         echo "Flag desconhecida: $1" >&2; exit 64 ;;
  esac
done

if [[ -z "$REF_FILE" ]]; then
  echo "--ref obrigatório" >&2
  exit 64
fi

TELEMETRY_DIR="${HOME}/.unike/skill-telemetry"
mkdir -p "$TELEMETRY_DIR"
LOG="$TELEMETRY_DIR/claude-code-commands.jsonl"

TS="$(date -u +%FT%TZ)"
PROJECT="$(basename "$(pwd)")"
USER_NAME="${USER:-unknown}"

# Hash do prompt (sem armazenar texto)
if [[ -n "$QUERY" ]]; then
  QUERY_HASH="sha256:$(printf '%s' "$QUERY" | shasum -a 256 | awk '{print $1}')"
else
  QUERY_HASH="sha256:empty"
fi

# JSON line — escape via jq
jq -nc \
  --arg ts "$TS" \
  --arg ref "$REF_FILE" \
  --arg section "$SECTION" \
  --arg project "$PROJECT" \
  --arg user "$USER_NAME" \
  --arg query_hash "$QUERY_HASH" \
  '{ts:$ts, ref_file:$ref, section:$section, project:$project, user:$user, query_hash:$query_hash}' \
  >> "$LOG"

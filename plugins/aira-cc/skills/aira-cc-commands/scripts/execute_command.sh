#!/usr/bin/env bash
# execute_command.sh — Wrapper de execução pro modo executor da skill
# Uso:
#   bash scripts/execute_command.sh [--dry-run] [--cwd <dir>] -- <comando>
#
# Saída JSON:
#   {"exit_code": N, "stdout_tail": "...", "stderr_tail": "...", "duration_ms": N}

set -uo pipefail

DRY_RUN=0
CWD="$(pwd)"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY_RUN=1; shift ;;
    --cwd)     CWD="$2"; shift 2 ;;
    --)        shift; break ;;
    *)         echo "Flag desconhecida: $1" >&2; exit 64 ;;
  esac
done

CMD="$*"

if [[ -z "$CMD" ]]; then
  echo "Comando vazio" >&2
  exit 64
fi

if [[ $DRY_RUN -eq 1 ]]; then
  cat <<EOF
{"dry_run": true, "command": $(printf '%s' "$CMD" | jq -Rs .), "cwd": $(printf '%s' "$CWD" | jq -Rs .)}
EOF
  exit 0
fi

# Validação básica de pré-condição
if [[ ! -d "$CWD" ]]; then
  echo "{\"error\": \"cwd_not_found\", \"cwd\": \"$CWD\"}"
  exit 65
fi

STDOUT="$(mktemp)"
STDERR="$(mktemp)"
trap "rm -f $STDOUT $STDERR" EXIT

START=$(date +%s%3N)
( cd "$CWD" && bash -c "$CMD" ) >"$STDOUT" 2>"$STDERR"
EXIT_CODE=$?
END=$(date +%s%3N)
DURATION=$((END - START))

STDOUT_TAIL=$(tail -n 50 "$STDOUT" | jq -Rs .)
STDERR_TAIL=$(tail -n 20 "$STDERR" | jq -Rs .)

cat <<EOF
{
  "exit_code": $EXIT_CODE,
  "duration_ms": $DURATION,
  "cwd": $(printf '%s' "$CWD" | jq -Rs .),
  "command": $(printf '%s' "$CMD" | jq -Rs .),
  "stdout_tail": $STDOUT_TAIL,
  "stderr_tail": $STDERR_TAIL
}
EOF

exit $EXIT_CODE

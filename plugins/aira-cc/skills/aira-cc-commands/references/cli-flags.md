# CLI Reference — `claude` binário

**Snapshot da doc oficial**: 2026-05-17 · Fonte: https://code.claude.com/docs/en/cli-reference

## Índice
- [Subcomandos](#subcomandos)
- [Flags principais (alfabético)](#flags-principais-alfabético)
- [System prompt flags](#system-prompt-flags)
- [Print mode (-p) flags exclusivos](#print-mode--p-flags-exclusivos)
- [Permission flags](#permission-flags)
- [Worktree flags](#worktree-flags)
- [Removidos/depreciados](#removidosdepreciados)

## Subcomandos

| Comando | Função |
|---|---|
| `claude` | Sessão interativa |
| `claude "query"` | Sessão interativa com prompt inicial |
| `claude -p "query"` | Query via SDK, depois sai |
| `cat file \| claude -p "query"` | Processa stdin |
| `claude -c` | Continua conversa mais recente do diretório |
| `claude -c -p "query"` | Continua via SDK |
| `claude -r "<session>" "query"` | Resume por ID ou nome |
| `claude update` | Atualiza pra última versão |
| `claude install [version]` | Instala/reinstala binário nativo (`stable`, `latest`, ou ex `2.1.118`) |
| `claude auth login` | Login. Flags: `--email`, `--sso`, `--console` |
| `claude auth logout` | Logout |
| `claude auth status` | JSON status (`--text` pra humano). Exit 0 se logado |
| `claude agents` | Abre agent view. `--cwd <path>` filtra |
| `claude attach <id>` | Attach a sessão em background |
| `claude auto-mode defaults` | Imprime regras built-in do auto-mode classifier |
| `claude logs <id>` | Output recente de sessão em background |
| `claude mcp` | Configura MCP servers (subcomandos: add, add-json, remove, list, get) |
| `claude plugin` (alias `claude plugins`) | Gerencia plugins |
| `claude project purge [path]` | Deleta state local do projeto (transcripts, tasks, debug, history). Flags: `--dry-run`, `-y`, `-i`, `--all` |
| `claude remote-control` | Inicia Remote Control server |
| `claude respawn <id>` | Reinicia sessão background parada. `--all` para todas |
| `claude rm <id>` | Remove sessão background da lista |
| `claude setup-token` | Gera OAuth token de longa duração pra CI (precisa Claude subscription) |
| `claude stop <id>` (alias `kill`) | Para sessão background |
| `claude ultrareview [target]` | Ultrareview não-interativo. Exit 0/1. `--json`, `--timeout <min>` (default 30) |

**Mistyped**: `claude udpate` → "Did you mean claude update?" e sai sem iniciar sessão.

## Flags principais (alfabético)

| Flag | Descrição |
|---|---|
| `--add-dir` | Adiciona diretórios. Concede acesso a arquivos; `.claude/` NÃO é descoberto neles. Persistir via `permissions.additionalDirectories` |
| `--agent` | Especifica agent pra sessão atual (override do setting `agent`) |
| `--agents` | Define subagents inline via JSON. Mesmos campos do frontmatter + `prompt` |
| `--allow-dangerously-skip-permissions` | Adiciona bypassPermissions ao ciclo Shift+Tab sem começar nele |
| `--allowedTools` | Tools que executam sem prompt. Usa sintaxe de regras de permissão |
| `--append-system-prompt` | Anexa texto ao system prompt default |
| `--append-system-prompt-file` | Anexa conteúdo de arquivo ao system prompt |
| `--bare` | Modo mínimo: pula auto-discovery de hooks/skills/plugins/MCP/auto memory/CLAUDE.md. Seta `CLAUDE_CODE_SIMPLE`. Bash/Read/Edit apenas |
| `--betas` | Beta headers (só API key users) |
| `--bg` | Inicia como background agent, retorna imediatamente. Combinar com `--agent` |
| `--channels` | (Research preview) Escuta channel notifications. `plugin:<name>@<marketplace>` |
| `--chrome` / `--no-chrome` | Habilita/desabilita integração Chrome browser |
| `--continue`, `-c` | Carrega conversa mais recente do diretório atual |
| `--dangerously-load-development-channels` | Habilita channels fora da allowlist |
| `--dangerously-skip-permissions` | Equivalente a `--permission-mode bypassPermissions` |
| `--debug` | Filtro de categoria opcional ex `"api,hooks"` ou `"!statsig,!file"` |
| `--debug-file <path>` | Escreve debug em arquivo; precedência sobre `CLAUDE_CODE_DEBUG_LOGS_DIR` |
| `--disable-slash-commands` | Desabilita todas as skills/commands na sessão |
| `--disallowedTools` | Tools removidas do contexto do modelo |
| `--effort` | `low\|medium\|high\|xhigh\|max`. Override de `effortLevel`. Níveis dependem do modelo |
| `--exclude-dynamic-system-prompt-sections` | Move seções per-machine (cwd, env, memory) pra primeira mensagem. Melhora cache. Só com system prompt default |
| `--fallback-model` | Auto-fallback quando default overloaded (só print mode) |
| `--fork-session` | Ao resumir, cria novo session ID em vez de reusar |
| `--from-pr` | Resume sessões linkadas a PR. Aceita número, GitHub/GHE/GitLab/Bitbucket URL |
| `--ide` | Auto-conecta se houver exatamente 1 IDE válida |
| `--init` | Roda Setup hooks com matcher `init` (só print mode) |
| `--init-only` | Roda Setup + SessionStart hooks e sai sem iniciar conversa |
| `--include-hook-events` | Inclui todos eventos de hook lifecycle no stream. Requer `--output-format stream-json` |
| `--include-partial-messages` | Inclui partial streaming events. Requer `--print` + `--output-format stream-json` |
| `--input-format` | `text` ou `stream-json` (print mode) |
| `--json-schema` | Output JSON validado contra schema (só print mode) |
| `--maintenance` | Roda Setup hooks com matcher `maintenance` (só print mode) |
| `--max-budget-usd` | Máximo USD antes de parar (só print mode) |
| `--max-turns` | Limita turnos agênticos. Exit com erro ao bater. Sem default |
| `--mcp-config` | Carrega MCP servers de arquivos/strings JSON (space-separated) |
| `--model` | Seta modelo (`sonnet`, `opus`, ou nome completo). Override de `model` e `ANTHROPIC_MODEL` |
| `--name`, `-n` | Display name. Resume com `claude --resume <name>`. `/rename` mid-session |
| `--no-session-persistence` | Não salva sessão em disco (só print mode). Igual a `CLAUDE_CODE_SKIP_PROMPT_HISTORY` |
| `--output-format` | `text`, `json`, `stream-json` (print mode) |
| `--permission-mode` | `default`, `acceptEdits`, `plan`, `auto`, `dontAsk`, `bypassPermissions`. Override de `defaultMode` |
| `--permission-prompt-tool` | MCP tool pra lidar com prompts de permissão em non-interactive |
| `--plugin-dir` | Carrega plugin de diretório ou .zip pra sessão apenas. Repete pra múltiplos |
| `--plugin-url` | Fetcha plugin .zip de URL pra sessão apenas |
| `--print`, `-p` | Print mode (non-interactive) |
| `--remote` | Cria nova web session em claude.ai com descrição |
| `--remote-control`, `--rc` | Interativa com Remote Control habilitado |
| `--remote-control-session-name-prefix` | Prefixo pra auto-generated names. Default: hostname. Env: `CLAUDE_REMOTE_CONTROL_SESSION_NAME_PREFIX` |
| `--replay-user-messages` | Re-emite user msgs do stdin pro stdout. Requer ambos formatos stream-json |
| `--resume`, `-r` | Resume por ID/nome, ou picker interativo |
| `--session-id` | UUID específico |
| `--setting-sources` | Lista comma: `user,project,local` |
| `--settings` | Path pra JSON ou inline JSON. Override de `settings.json` na sessão |
| `--strict-mcp-config` | Só usa MCP servers de `--mcp-config` |
| `--system-prompt` | Substitui system prompt inteiro |
| `--system-prompt-file` | Substitui via arquivo |
| `--teleport` | Resume web session em terminal local |
| `--teammate-mode` | `auto` (default), `in-process`, `tmux`. Override de `teammateMode` |
| `--tmux` | Cria tmux session pro worktree. Requer `--worktree`. Usa iTerm2 native panes; `--tmux=classic` pra tradicional |
| `--tools` | Restringe built-in tools. `""` desabilita tudo, `"default"` ativa tudo, ou `"Bash,Edit,Read"` |
| `--verbose` | Output turn-by-turn completo. Override de `viewMode` |
| `--version`, `-v` | Número da versão |
| `--worktree`, `-w` | Worktree isolado em `<repo>/.claude/worktrees/<name>`. Passa `#<number>` ou GitHub PR URL pra fetch |

## System prompt flags

| Flag | Comportamento |
|---|---|
| `--system-prompt` | Substitui prompt default inteiro |
| `--system-prompt-file` | Substitui via conteúdo de arquivo |
| `--append-system-prompt` | Anexa ao default |
| `--append-system-prompt-file` | Anexa arquivo ao default |

**Mutuamente exclusivos**: `--system-prompt` e `--system-prompt-file`. Append combinam com qualquer replacement.

**Armadilha**: substituir DERRUBA tool guidance e safety instructions. Use append para "coding assistant + extras"; replace só pra agent não-coding em pipeline.

## Print mode (-p) flags exclusivos

Estes só funcionam com `-p`:
- `--fallback-model`
- `--init`, `--init-only`, `--maintenance`
- `--input-format`, `--json-schema`
- `--max-budget-usd`
- `--no-session-persistence`
- `--output-format`
- `--include-partial-messages`

## Permission flags

- `--permission-mode <mode>` — onde `<mode>` ∈ `default`, `acceptEdits`, `plan`, `auto`, `dontAsk`, `bypassPermissions`
- `--permission-prompt-tool <mcp_tool>` — usado em non-interactive
- `--allowedTools "Bash(git diff *),Read"` — sintaxe de regra de permissão
- `--disallowedTools "WebFetch"` — remove tool do contexto

**Armadilha — espaço antes do `*`**: `Bash(git diff *)` ≠ `Bash(git diff*)`. O segundo matcha `git diff-index` também.

## Worktree flags

- `-w` / `--worktree <name>` — worktree em `<repo>/.claude/worktrees/<name>`
- `--worktree "#123"` ou URL PR — fetcha PR como worktree
- `--tmux` — splits iTerm2 (ou `--tmux=classic` pra tradicional)

## Removidos/depreciados

- `--enable-auto-mode` removido em v2.1.111 → use `--permission-mode auto`

# Hooks — Referência completa

**Snapshot da doc oficial**: 2026-05-17 · Fonte: https://code.claude.com/docs/en/hooks

## Índice
- [Conceito](#conceito)
- [Eventos (30 ao todo)](#eventos-30-ao-todo)
- [Localização e escopo](#localização-e-escopo)
- [Sintaxe de matcher](#sintaxe-de-matcher)
- [Tipos de handler (5)](#tipos-de-handler-5)
- [Common input fields](#common-input-fields)
- [Exit codes](#exit-codes)
- [Universal JSON output](#universal-json-output)
- [Decision control por evento](#decision-control-por-evento)
- [Permission update entries](#permission-update-entries)
- [Path placeholders](#path-placeholders)
- [Hooks em skills/agents](#hooks-em-skillsagents)
- [Schemas selecionados](#schemas-selecionados)
- [Armadilhas comuns](#armadilhas-comuns)

## Conceito

Hooks são shell commands, HTTP endpoints, MCP tool calls, prompts ou agent invocations que rodam automaticamente em pontos do lifecycle do Claude Code. Eventos têm 3 cadências: **once-per-session**, **once-per-turn**, **every tool call**.

## Eventos (30 ao todo)

| Evento | Quando dispara |
|---|---|
| `SessionStart` | Sessão inicia ou resume |
| `Setup` | `--init-only`, ou `--init`/`--maintenance` em -p mode |
| `UserPromptSubmit` | Usuário submete prompt, antes de Claude processar |
| `UserPromptExpansion` | Comando do usuário expande pra prompt, antes de chegar ao Claude. Pode bloquear |
| `PreToolUse` | Antes de tool call. Pode bloquear |
| `PermissionRequest` | Quando dialog de permissão aparece |
| `PermissionDenied` | Tool call negado pelo auto-mode classifier. Retornar `{retry: true}` deixa modelo tentar de novo |
| `PostToolUse` | Após tool call com sucesso |
| `PostToolUseFailure` | Após tool call falhar |
| `PostToolBatch` | Após batch completo de tool calls paralelos, antes da próxima chamada ao modelo |
| `Notification` | Quando Claude envia notification |
| `SubagentStart` | Subagent spawned |
| `SubagentStop` | Subagent termina |
| `TaskCreated` | Task criada via `TaskCreate` |
| `TaskCompleted` | Task marcada completed |
| `Stop` | Claude termina de responder |
| `StopFailure` | Turno termina por API error. Output/exit code ignorados |
| `TeammateIdle` | Teammate prestes a ficar idle |
| `InstructionsLoaded` | CLAUDE.md ou .claude/rules/*.md carregado no contexto |
| `ConfigChange` | Config file muda durante sessão |
| `CwdChanged` | Working directory muda (ex `cd`) |
| `FileChanged` | Arquivo monitorado muda em disco. `matcher` especifica filenames |
| `WorktreeCreate` | Worktree sendo criado via `--worktree` ou `isolation: "worktree"`. Substitui comportamento git default |
| `WorktreeRemove` | Worktree sendo removido (no exit da sessão ou fim do subagent) |
| `PreCompact` | Antes de compactação de contexto |
| `PostCompact` | Após compactação completar |
| `Elicitation` | MCP server pede input do usuário durante tool call |
| `ElicitationResult` | Após usuário responder elicitation MCP, antes da response voltar |
| `SessionEnd` | Sessão termina |

## Localização e escopo

| Localização | Escopo | Compartilhável |
|---|---|---|
| `~/.claude/settings.json` | Todos seus projetos | Não (local da máquina) |
| `.claude/settings.json` | Projeto único | Sim (commitável) |
| `.claude/settings.local.json` | Projeto único | Não (gitignored) |
| Managed policy | Org-wide | Sim (admin) |
| Plugin `hooks/hooks.json` | Plugin ativo | Sim (bundled) |
| Skill/agent frontmatter | Componente ativo | Sim |

**Enterprise**: `allowManagedHooksOnly` bloqueia hooks user/project/plugin; hooks de plugins managed (`enabledPlugins`) são exempt.

## Sintaxe de matcher

| Valor do matcher | Avaliação |
|---|---|
| `"*"`, `""`, ou omitido | Match all |
| Só letras, dígitos, `_`, `|` | Exact string ou lista `|`-separada |
| Qualquer outro caractere | JavaScript regex |

**Matchers por evento**:

| Evento | O que matcher filtra | Exemplos |
|---|---|---|
| `PreToolUse`, `PostToolUse`, `PostToolUseFailure`, `PermissionRequest`, `PermissionDenied` | Tool name | `Bash`, `Edit\|Write`, `mcp__.*` |
| `SessionStart` | Como sessão iniciou | `startup`, `resume`, `clear`, `compact` |
| `Setup` | Qual flag CLI disparou | `init`, `maintenance` |
| `SessionEnd` | Razão do fim | `clear`, `resume`, `logout`, `prompt_input_exit`, `bypass_permissions_disabled`, `other` |
| `Notification` | Tipo | `permission_prompt`, `idle_prompt`, `auth_success`, `elicitation_dialog`, `elicitation_complete`, `elicitation_response` |
| `SubagentStart`, `SubagentStop` | Agent type | `general-purpose`, `Explore`, `Plan`, customs |
| `PreCompact`, `PostCompact` | O que disparou compaction | `manual`, `auto` |
| `ConfigChange` | Fonte da config | `user_settings`, `project_settings`, `local_settings`, `policy_settings`, `skills` |
| `CwdChanged` | (sem matcher) | Sempre dispara |
| `FileChanged` | Filenames literais | `.envrc\|.env` |
| `StopFailure` | Tipo de erro | `rate_limit`, `authentication_failed`, `oauth_org_not_allowed`, `billing_error`, `invalid_request`, `server_error`, `max_output_tokens`, `unknown` |
| `InstructionsLoaded` | Razão | `session_start`, `nested_traversal`, `path_glob_match`, `include`, `compact` |
| `UserPromptExpansion` | Nome do comando | Skills/commands names |
| `Elicitation`, `ElicitationResult` | MCP server name | Servers configurados |
| `UserPromptSubmit`, `PostToolBatch`, `Stop`, `TeammateIdle`, `TaskCreated`, `TaskCompleted`, `WorktreeCreate`, `WorktreeRemove` | (sem matcher) | Sempre disparam |

**Armadilha MCP**: `mcp__memory__.*` matcha todas tools de `memory`; `mcp__memory` sozinho **NÃO matcha nada** (regra de exact-string). Precisa do `.*`.

## Tipos de handler (5)

- `command` — shell command. Stdin = JSON input. Comunica via exit codes + stdout
- `http` — POST. Body = JSON input. Response body usa mesmo JSON output schema
- `mcp_tool` — chama tool de MCP server já conectado. Output texto tratado como stdout do command
- `prompt` — single-turn LLM. Retorna yes/no JSON
- `agent` — spawn subagent com Read/Grep/Glob. **Experimental**

**Common handler fields**:

| Campo | Required | Descrição |
|---|---|---|
| `type` | sim | `command`, `http`, `mcp_tool`, `prompt`, `agent` |
| `if` | não | Sintaxe de permission rule (`"Bash(git *)"`, `"Edit(*.ts)"`). Só em tool events. Spawn se pattern matcha OU Bash complexo demais pra parsear |
| `timeout` | não | Segundos. Defaults: 600 (command/http/mcp_tool), 30 (prompt), 60 (agent). UserPromptSubmit baixa default de command/http/mcp_tool pra 30 |
| `statusMessage` | não | Spinner message custom |
| `once` | não | Roda uma vez por sessão, depois remove. Só honrado em **skill** frontmatter |

`if` aceita exatamente UMA regra. Sem `&&`/`||` — defina handlers separados pra múltiplas condições.

**Command hook fields**:

| Campo | Required | Descrição |
|---|---|---|
| `command` | sim | Shell command, ou executable quando `args` presente |
| `args` | não | Lista de args. Triggera exec form (sem shell) |
| `async` | não | Background sem bloquear |
| `asyncRewake` | não | Background + acorda Claude no exit 2. Implica async. stderr (ou stdout vazio) mostrado como system reminder |
| `shell` | não | `bash` (default) ou `powershell`. Ignorado quando `args` set |

**Exec vs shell form**: `args` presente → exec form (sem shell, paths com espaço não precisam quote, $/backticks passam direto). Ausente → shell form (sh -c macOS/Linux, Git Bash Windows, PowerShell se Git Bash faltar).

**Windows gotcha**: Exec form requer executable real (`.exe`). `.cmd`/`.bat` em `node_modules/.bin` NÃO são executables — invoque `node` com path do script.

**HTTP hook fields**:

| Campo | Required | Descrição |
|---|---|---|
| `url` | sim | URL POST |
| `headers` | não | Key-value. Interpolação env via `$VAR`/`${VAR}` |
| `allowedEnvVars` | não | Whitelist pra interpolação. Vars fora dela → string vazia. Required pra qualquer interpolação |

**Erro semântico**: non-2xx, falha de conexão, timeout = erros não-bloqueantes, execução continua. Pra bloquear: retorne 2xx + JSON com `decision: "block"` ou `hookSpecificOutput.permissionDecision: "deny"`.

**MCP tool hook fields**:

| Campo | Required | Descrição |
|---|---|---|
| `server` | sim | Nome do MCP server conectado (não triggera OAuth/connection) |
| `tool` | sim | Nome da tool |
| `input` | não | Args. Strings suportam `${tool_input.file_path}` |

**Prompt/agent hook**: `prompt` (text, `$ARGUMENTS` = hook input JSON), `model` (default fast).

**Deduplicação**: command hooks por `command`+`args`, HTTP por URL.

## Common input fields

| Campo | Descrição |
|---|---|
| `session_id` | ID da sessão atual |
| `transcript_path` | Path do JSON da conversa |
| `cwd` | Working dir quando invocou |
| `permission_mode` | `default`, `plan`, `acceptEdits`, `auto`, `dontAsk`, `bypassPermissions` |
| `effort` | `{level: "low"\|"medium"\|"high"\|"xhigh"\|"max"}`. Downgrade se modelo não suporta. Env `$CLAUDE_EFFORT` |
| `hook_event_name` | Nome do evento |
| `agent_id` | (só subagent) ID único |
| `agent_type` | (subagent ou `--agent`) nome do agent |

**Só SessionStart** recebe `model`. Não há `$CLAUDE_MODEL` env.

## Exit codes

- **0** — sucesso. Stdout parseado pra JSON output. Pra `UserPromptSubmit`, `UserPromptExpansion`, `SessionStart`, stdout vira contexto pra Claude
- **2** — erro bloqueante. Stdout/JSON ignorados. Stderr alimentado ao Claude
- **Qualquer outro** — erro não-bloqueante na maioria dos eventos. Transcript mostra `<hook> hook error` + primeira linha de stderr

**Exceção**: `WorktreeCreate` trata qualquer non-zero como falha.

### Exit code 2 — comportamento por evento

| Evento | Bloqueia? | O que acontece no exit 2 |
|---|---|---|
| `PreToolUse` | Sim | Bloqueia tool call |
| `PermissionRequest` | Sim | Nega permissão |
| `UserPromptSubmit` | Sim | Bloqueia + apaga prompt |
| `UserPromptExpansion` | Sim | Bloqueia expansion |
| `Stop` | Sim | Previne Claude de parar, continua conversa |
| `SubagentStop` | Sim | Previne subagent de parar |
| `TeammateIdle` | Sim | Previne teammate de ficar idle |
| `TaskCreated` | Sim | Rollback da criação |
| `TaskCompleted` | Sim | Previne marcação completed |
| `ConfigChange` | Sim | Bloqueia config change (exceto `policy_settings`) |
| `StopFailure` | Não | Output/exit ignorados |
| `PostToolUse` | Não | Mostra stderr ao Claude |
| `PostToolUseFailure` | Não | Mostra stderr ao Claude |
| `PostToolBatch` | Sim | Para loop agêntico antes do próximo modelo |
| `PermissionDenied` | Não | Ignorado. Use JSON `hookSpecificOutput.retry: true` |
| `Notification` | Não | stderr só pro usuário |
| `SubagentStart` | Não | stderr só pro usuário |
| `SessionStart` | Não | stderr só pro usuário |
| `Setup` | Não | stderr só pro usuário |
| `SessionEnd` | Não | stderr só pro usuário |
| `CwdChanged` | Não | stderr só pro usuário |
| `FileChanged` | Não | stderr só pro usuário |
| `PreCompact` | Sim | Bloqueia compaction |
| `PostCompact` | Não | stderr só pro usuário |
| `Elicitation` | Sim | Nega elicitation |
| `ElicitationResult` | Sim | Bloqueia response (vira decline) |
| `WorktreeCreate` | Sim | **Qualquer non-zero falha** |
| `WorktreeRemove` | Não | Falhas só em debug mode |
| `InstructionsLoaded` | Não | Exit ignorado |

## Universal JSON output

| Campo | Default | Descrição |
|---|---|---|
| `continue` | true | Se false, Claude para de processar inteiramente. Precedência sobre decisões event-specific |
| `stopReason` | none | Mostrado ao usuário quando `continue: false`. Não ao Claude |
| `suppressOutput` | false | Omite stdout do debug log |
| `systemMessage` | none | Warning mostrado ao usuário |
| `terminalSequence` | none | Escape sequence (OSC 0/1/2/9/99/777 e BEL apenas). Substitui writes ao /dev/tty |

**Cap de 10.000 chars** em outputs (additionalContext, systemMessage, plain stdout); overflow salvo em arquivo com preview + path.

**`additionalContext` placement por evento**:
- SessionStart, Setup, SubagentStart → início da conversa, antes do primeiro prompt
- UserPromptSubmit, UserPromptExpansion → junto do prompt submetido
- PreToolUse, PostToolUse, PostToolUseFailure, PostToolBatch → junto do tool result

## Decision control por evento

| Eventos | Padrão | Campos chave |
|---|---|---|
| UserPromptSubmit, UserPromptExpansion, PostToolUse, PostToolUseFailure, PostToolBatch, Stop, SubagentStop, ConfigChange, PreCompact | top-level `decision` | `decision: "block"`, `reason` |
| TeammateIdle, TaskCreated, TaskCompleted | exit code ou `continue: false` | exit 2 stderr; `{"continue": false, "stopReason": "..."}` |
| PreToolUse | `hookSpecificOutput` | `permissionDecision: allow\|deny\|ask\|defer`, `permissionDecisionReason`, `updatedInput`, `additionalContext` |
| PermissionRequest | `hookSpecificOutput` | `decision.behavior: allow\|deny`, `updatedInput`, `updatedPermissions`, `message`, `interrupt` |
| PermissionDenied | `hookSpecificOutput` | `retry: true` |
| WorktreeCreate | path return | command stdout = path; HTTP retorna `hookSpecificOutput.worktreePath` |
| Elicitation | `hookSpecificOutput` | `action: accept\|decline\|cancel`, `content` |
| ElicitationResult | `hookSpecificOutput` | `action`, `content` (override) |
| WorktreeRemove, Notification, SessionEnd, PostCompact, InstructionsLoaded, StopFailure, CwdChanged, FileChanged | None | Side effects apenas |

**PreToolUse precedência**: `deny > defer > ask > allow`.

`"defer"` requer v2.1.89+, só honrado em -p mode. Single-tool-call apenas — ignorado com warning em parallel. Processo sai com `stop_reason: "tool_deferred"` + `deferred_tool_use` payload.

**`AskUserQuestion` e `ExitPlanMode` em -p mode**: precisam retornar `"allow"` + `updatedInput`. Pra AskUserQuestion, ecoe `questions` e adicione `answers` mapeando text → label.

## Permission update entries

| `type` | Campos | Efeito |
|---|---|---|
| `addRules` | `rules`, `behavior`, `destination` | Adiciona regras. `behavior`: `allow`/`deny`/`ask` |
| `replaceRules` | `rules`, `behavior`, `destination` | Substitui regras de behavior no destination |
| `removeRules` | `rules`, `behavior`, `destination` | Remove regras matching |
| `setMode` | `mode`, `destination` | `default`, `acceptEdits`, `dontAsk`, `bypassPermissions`, `plan` |
| `addDirectories` | `directories`, `destination` | Adiciona working dirs |
| `removeDirectories` | `directories`, `destination` | Remove working dirs |

`setMode bypassPermissions` só funciona se sessão iniciou com ele. Nunca persiste como `defaultMode`.

**Destinations**: `session` (memória), `localSettings`, `projectSettings`, `userSettings`.

## Path placeholders

- `${CLAUDE_PROJECT_DIR}` — raiz do projeto
- `${CLAUDE_PLUGIN_ROOT}` — install dir do plugin (muda em update)
- `${CLAUDE_PLUGIN_DATA}` — dados persistentes do plugin (sobrevive updates)

Também exportados como env vars no processo spawnado. **Prefira exec form** quando usar placeholders.

## Hooks em skills/agents

YAML frontmatter:

```yaml
---
name: secure-operations
description: Operações com checks de segurança
hooks:
  PreToolUse:
    - matcher: "Bash"
      hooks:
        - type: command
          command: "./scripts/security-check.sh"
---
```

Subagent `Stop` hooks são auto-convertidos pra `SubagentStop`.

**Disable global**: `disableAllHooks: true` em settings. Respeita hierarquia — hooks managed só desabilitam via managed-level `disableAllHooks`.

## Schemas selecionados

**SessionStart**:
```json
{
  "session_id":"abc123",
  "transcript_path":"...",
  "cwd":"...",
  "hook_event_name":"SessionStart",
  "source":"startup",
  "model":"claude-sonnet-4-6"
}
```
`source` ∈ {startup, resume, clear, compact}.

**PreToolUse Bash**:
```json
{
  "command":"npm test",
  "description":"Run tests",
  "timeout":60000,
  "run_in_background":false
}
```

**Outros PreToolUse**:
- Write: `file_path`, `content`
- Edit: `file_path`, `old_string`, `new_string`, `replace_all`
- Read: `file_path`, `offset`, `limit`
- Glob: `pattern`, `path`
- Grep: `pattern`, `path`, `glob`, `output_mode` (`content`/`files_with_matches`/`count`), `-i`, `multiline`
- WebFetch: `url`, `prompt`
- WebSearch: `query`, `allowed_domains`, `blocked_domains`
- Agent: `prompt`, `description`, `subagent_type`, `model`
- AskUserQuestion: `questions` (`question`, `header`, `options`, `multiSelect`), `answers`
- ExitPlanMode: `plan` (Markdown), `planFilePath`, `allowedPrompts`

**SessionStart env pattern** (persistir env vars):
```bash
#!/bin/bash
if [ -n "$CLAUDE_ENV_FILE" ]; then
  echo 'export NODE_ENV=production' >> "$CLAUDE_ENV_FILE"
fi
exit 0
```

`CLAUDE_ENV_FILE` aceita `export` statements que persistem em todos Bash subsequentes. Também disponível em Setup, CwdChanged, FileChanged.

## Armadilhas comuns

- Exit code **1** é **não-bloqueante** na maioria dos eventos; só exit **2** bloqueia (exceto WorktreeCreate)
- JSON output **ignorado** em exit não-zero
- Hook stdout DEVE ser só JSON object — texto de startup do shell profile quebra parsing
- `additionalContext` é salvo no transcript — resumed sessions REPLAY values stale pra PostToolUse/UserPromptSubmit. **Só SessionStart re-roda no resume**
- `terminalSequence` requer v2.1.141+
- PostToolUse `updatedToolOutput` só muda o que Claude vê — telemetria captura original
- Pra built-in tools, output fora do schema é silently ignorado; MCP output não é validado
- `/hooks` menu = read-only browser. Cada hook labeled com source: `User`, `Project`, `Local`, `Plugin`, `Session`, `Built-in`

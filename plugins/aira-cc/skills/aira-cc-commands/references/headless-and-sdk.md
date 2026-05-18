# Headless mode + Agent SDK

**Snapshot da doc oficial**: 2026-05-17
**Fontes**:
- https://code.claude.com/docs/en/headless
- https://code.claude.com/docs/en/agent-sdk/overview

## ⚠️ Mudança de billing

**A partir de 2026-06-15**: Agent SDK e `claude -p` em planos de subscription consomem um **crédito mensal Agent SDK separado** do uso interativo.

## Headless básico (`-p` / `--print`)

```bash
claude -p "Find and fix the bug in auth.py" --allowedTools "Read,Edit,Bash"
```

Todas as flags CLI funcionam com `-p` — incluindo `--continue`, `--allowedTools`, `--output-format`.

## Bare mode (`--bare`)

Pula auto-discovery de:
- Hooks
- Skills
- Plugins
- MCP servers
- Auto memory
- CLAUDE.md

**Recomendado pra CI/SDK**. Virará default pra `-p` em release futura. Em bare mode Claude tem só Bash, Read file, Edit file.

| Pra carregar | Use |
|---|---|
| System prompt extra | `--append-system-prompt`, `--append-system-prompt-file` |
| Settings | `--settings <file-or-json>` |
| MCP servers | `--mcp-config <file-or-json>` |
| Custom agents | `--agents <json>` |
| Plugin | `--plugin-dir <path>`, `--plugin-url <url>` |

Bare mode **pula OAuth/keychain reads**. Auth precisa vir de `ANTHROPIC_API_KEY` ou `apiKeyHelper` em `--settings` JSON. Bedrock/Vertex/Foundry usam credenciais usuais do provider.

## Pipe stdin

```bash
cat build-error.txt | claude -p 'concisely explain the root cause of this build error' > output.txt
```

**Stdin cap: 10MB** (v2.1.128+). Excedendo → erro claro + non-zero exit. Pra inputs maiores, escreva em arquivo e referencie o path.

## Build script wrap (npm/Makefile)

```json
{
  "scripts": {
    "lint:claude": "git diff main | claude -p \"you are a typo linter. for each typo in this diff, report filename:line on one line and the issue on the next. return nothing else.\""
  }
}
```

## Output formats (`--output-format`)

- `text` (default)
- `json` — inclui `result`, `session_id`, metadata, `total_cost_usd`, breakdown por modelo
- `stream-json` — newline-delimited JSON

```bash
claude -p "Summarize this project" --output-format json
```

## JSON Schema (`--json-schema`)

```bash
claude -p "Extract the main function names from auth.py" \
  --output-format json \
  --json-schema '{"type":"object","properties":{"functions":{"type":"array","items":{"type":"string"}}},"required":["functions"]}'
```

Response: structured output em `structured_output`.

## jq parsing examples

```bash
# Só a resposta texto
claude -p "Summarize this project" --output-format json | jq -r '.result'

# Structured output
claude -p "Extract function names from auth.py" \
  --output-format json \
  --json-schema '{"type":"object","properties":{"functions":{"type":"array","items":{"type":"string"}}},"required":["functions"]}' \
  | jq '.structured_output'
```

## Streaming

```bash
claude -p "Explain recursion" --output-format stream-json --verbose --include-partial-messages

# Filtrar só text deltas
claude -p "Write a poem" --output-format stream-json --verbose --include-partial-messages | \
  jq -rj 'select(.type == "stream_event" and .event.delta.type? == "text_delta") | .event.delta.text'
```

## `system/api_retry` event schema

| Campo | Tipo | Descrição |
|---|---|---|
| `type` | `"system"` | — |
| `subtype` | `"api_retry"` | — |
| `attempt` | int | Começa em 1 |
| `max_retries` | int | Total permitido |
| `retry_delay_ms` | int | ms até próxima tentativa |
| `error_status` | int\|null | HTTP status; null pra connection errors |
| `error` | string | `authentication_failed`/`oauth_org_not_allowed`/`billing_error`/`rate_limit`/`invalid_request`/`server_error`/`max_output_tokens`/`unknown` |
| `uuid` | string | Event id |
| `session_id` | string | — |

## `system/init` event

Primeiro evento (a menos que `CLAUDE_CODE_SYNC_PLUGIN_INSTALL` setado):

| Campo | Tipo | Descrição |
|---|---|---|
| `plugins` | array | Cada com `name`, `path` |
| `plugin_errors` | array | Cada com `plugin`, `type`, `message`; ausente quando none |

## `system/plugin_install` event

Quando `CLAUDE_CODE_SYNC_PLUGIN_INSTALL` setado:

| Campo | Descrição |
|---|---|
| `status` | `"started"`/`"installed"`/`"failed"`/`"completed"` |
| `name` | (opcional, em installed/failed) |
| `error` | (opcional, em failed) |

## Auto-approve tools

```bash
claude -p "Run the test suite and fix any failures" --allowedTools "Bash,Read,Edit"
```

## Permission modes em headless

```bash
# Aceita edits + auto-aprova mkdir/touch/mv/cp
claude -p "Apply the lint fixes" --permission-mode acceptEdits

# Locked-down CI: nega tudo que não tá em permissions.allow
claude -p "..." --permission-mode dontAsk
```

## Commit example (CI/CD)

```bash
claude -p "Look at my staged changes and create an appropriate commit" \
  --allowedTools "Bash(git diff *),Bash(git log *),Bash(git status *),Bash(git commit *)"
```

**Espaço antes do `*` é crítico** — sem ele, `Bash(git diff*)` matcha `git diff-index`.

## ⚠️ Skills user-invocable em -p

Skills como `/commit` e built-in commands são **interactive-mode only**. Em -p mode, descreva a task em texto livre.

## System prompt customization

```bash
gh pr diff "$1" | claude -p \
  --append-system-prompt "You are a security engineer. Review for vulnerabilities." \
  --output-format json
```

`--system-prompt` substitui inteiro; `--append-system-prompt` anexa ao default.

## Continue conversations

```bash
claude -p "Review this codebase for performance issues"
claude -p "Now focus on the database queries" --continue
claude -p "Generate a summary of all issues found" --continue

# Por session_id
session_id=$(claude -p "Start a review" --output-format json | jq -r '.session_id')
claude -p "Continue that review" --resume "$session_id"
```

---

# Agent SDK

## Install

```bash
npm install @anthropic-ai/claude-agent-sdk
pip install claude-agent-sdk
```

TypeScript SDK bundla binário nativo do Claude Code como optional dep.

## API key

```bash
export ANTHROPIC_API_KEY=your-api-key
```

## Third-party providers

| Provider | Env vars |
|---|---|
| Amazon Bedrock | `CLAUDE_CODE_USE_BEDROCK=1` + AWS creds |
| Claude Platform on AWS | `CLAUDE_CODE_USE_ANTHROPIC_AWS=1` + `ANTHROPIC_AWS_WORKSPACE_ID` + AWS creds |
| Google Vertex AI | `CLAUDE_CODE_USE_VERTEX=1` + GCP creds |
| Microsoft Azure | `CLAUDE_CODE_USE_FOUNDRY=1` + Azure creds |

**Restrição**: Anthropic não permite third-party developers oferecerem claude.ai login ou rate limits em produtos sobre Agent SDK (a menos que pré-aprovados). Use API key auth.

## Built-in tools

| Tool | Função |
|---|---|
| Read | Lê arquivo no working dir |
| Write | Cria novo arquivo |
| Edit | Edits precisas em arquivos existentes |
| Bash | Roda comandos, scripts, git |
| Monitor | Watch background script, reage a cada linha de output como event |
| Glob | Find por pattern (`**/*.ts`) |
| Grep | Search com regex |
| WebSearch | Busca web |
| WebFetch | Fetch + parse de página |
| AskUserQuestion | Pergunta multiple-choice |

## Python quickstart

```python
import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions

async def main():
    async for message in query(
        prompt="Find and fix the bug in auth.py",
        options=ClaudeAgentOptions(allowed_tools=["Read", "Edit", "Bash"]),
    ):
        print(message)

asyncio.run(main())
```

## Hooks (Python)

```python
async def log_file_change(input_data, tool_use_id, context):
    file_path = input_data.get("tool_input", {}).get("file_path", "unknown")
    with open("./audit.log", "a") as f:
        f.write(f"{datetime.now()}: modified {file_path}\n")
    return {}

options = ClaudeAgentOptions(
    permission_mode="acceptEdits",
    hooks={"PostToolUse": [HookMatcher(matcher="Edit|Write", hooks=[log_file_change])]},
)
```

## Subagents via SDK

Inclua `Agent` em `allowed_tools`. Messages do subagent context têm `parent_tool_use_id`.

```python
options = ClaudeAgentOptions(
    allowed_tools=["Read", "Glob", "Grep", "Agent"],
    agents={
        "code-reviewer": AgentDefinition(
            description="Expert code reviewer for quality and security reviews.",
            prompt="Analyze code quality and suggest improvements.",
            tools=["Read", "Glob", "Grep"],
        )
    },
)
```

## MCP servers

```python
options = ClaudeAgentOptions(
    mcp_servers={"playwright": {"command": "npx", "args": ["@playwright/mcp@latest"]}}
)
```

## Sessions

Capture session ID da `SystemMessage` com `subtype="init"` (`message.data["session_id"]`), resume com `options=ClaudeAgentOptions(resume=session_id)`.

## Features do filesystem carregadas

Defaults: `.claude/` + `~/.claude/`. Restringir via `setting_sources` (Python) / `settingSources` (TS).

| Feature | Path |
|---|---|
| Skills | `.claude/skills/*/SKILL.md` |
| Slash commands | `.claude/commands/*.md` |
| Memory | `CLAUDE.md` ou `.claude/CLAUDE.md` |
| Plugins | Programático via `plugins` option |

## Quando usar o quê

| Cenário | Melhor |
|---|---|
| Dev interativo | CLI |
| CI/CD | SDK |
| Apps custom | SDK |
| Tarefa one-off | CLI |
| Automação production | SDK |

## Agent SDK vs Client SDK

```python
# Client SDK: você implementa o tool loop
response = client.messages.create(...)
while response.stop_reason == "tool_use":
    result = your_tool_executor(response.tool_use)
    response = client.messages.create(tool_result=result, **params)

# Agent SDK: Claude lida com tools autonomamente
async for message in query(prompt="Fix the bug in auth.py"):
    print(message)
```

## Agent SDK vs Managed Agents

|  | Agent SDK | Managed Agents |
|---|---|---|
| Roda em | Seu process, sua infra | Anthropic-managed |
| Interface | Python/TS library | REST API |
| Agent mexe em | Files na sua infra | Managed sandbox per session |
| Session state | JSONL no seu filesystem | Anthropic-hosted event log |
| Custom tools | In-process functions | Claude triggera; você executa e retorna |

## Branding

**Permitido**: "Claude Agent" (preferred), "Claude" (quando dentro de menu "Agents"), "Powered by Claude" (com nome do seu agent).

**Não permitido**: "Claude Code", "Claude Code Agent", Claude Code-branded ASCII art/visuals.

## Changelogs

- TS: https://github.com/anthropics/claude-agent-sdk-typescript/blob/main/CHANGELOG.md
- Python: https://github.com/anthropics/claude-agent-sdk-python/blob/main/CHANGELOG.md

License: Anthropic Commercial Terms of Service.

## Exemplo Unike — pre-commit hook via SDK

```python
# .git/hooks/pre-commit
import subprocess, asyncio, sys
from claude_agent_sdk import query, ClaudeAgentOptions

async def main():
    diff = subprocess.check_output(["git", "diff", "--cached"], text=True)
    if not diff.strip():
        return 0

    failed = False
    async for msg in query(
        prompt=f"Review this staged diff. If you find anti-patterns, security issues or hardcoded secrets, respond exactly with FAIL: <reason>. Otherwise respond exactly with OK.\n\n{diff}",
        options=ClaudeAgentOptions(allowed_tools=[], max_turns=1),
    ):
        if hasattr(msg, "text") and msg.text.startswith("FAIL:"):
            print(msg.text, file=sys.stderr)
            failed = True

    return 1 if failed else 0

sys.exit(asyncio.run(main()))
```

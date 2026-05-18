# Sub-agents

**Snapshot da doc oficial**: 2026-05-17 · Fonte: https://code.claude.com/docs/en/sub-agents

## Conceito

Subagents são agents AI especializados pra workflows task-specific e melhor gestão de contexto. Preservam contexto principal mantendo exploração/implementação fora da conversa main, **enforçam constraints** limitando tools, e são reusáveis entre projetos.

## Definição

Arquivos Markdown com YAML frontmatter. Body vira system prompt.

## Localização (precedência mais alta → mais baixa)

1. Managed settings (org-wide)
2. `--agents` CLI flag (sessão atual)
3. `.claude/agents/` (projeto)
4. `~/.claude/agents/` (todos projetos)
5. Plugin `agents/` (quando plugin ativo)

## Frontmatter — campos suportados

| Campo | Função |
|---|---|
| `name` | Identificador |
| `description` | Quando Claude deve delegar (auto-trigger key) |
| `prompt` | System prompt (equivalente ao body) |
| `tools` | Tools comma-separated permitidas (omitir = herda tudo) |
| `disallowedTools` | Tools bloqueadas |
| `model` | Alias (`sonnet`, `opus`) ou full ID |
| `permissionMode` | `default`, `acceptEdits`, `plan`, `auto`, `dontAsk`, `bypassPermissions` |
| `mcpServers` | MCP servers pro subagent |
| `hooks` | PreToolUse, PostToolUse, Stop (Stop auto-vira SubagentStop) |
| `maxTurns` | Limite de turnos agênticos |
| `skills` | Skills disponíveis ao subagent |
| `initialPrompt` | Primeiro prompt entregue |
| `memory` | Config de memory |
| `effort` | `low`/`medium`/`high`/`xhigh`/`max` |
| `background` | Roda em background |
| `isolation` | `worktree` roda em git worktree isolado |
| `color` | Identificador visual no agent view |

## Exemplo canônico

```yaml
---
name: code-reviewer
description: Reviews code for quality and best practices
tools: Read, Glob, Grep
model: sonnet
---

You are a code reviewer. When invoked, analyze the code and provide specific, actionable feedback on quality, security, and best practices.
```

## Invocação

- **Auto-delegate**: Claude decide baseado em `description` matching
- **Manual**: `--agent <name>` na CLI ou Agent tool
- **Inline JSON**: `--agents '{"meu-agent": {...}}'`

## Best practices oficiais

- Uma task específica por subagent
- `description` detalhada — é o que triggera auto-delegação
- Limite tools por security e foco
- `model: sonnet` balanceia capacidade + velocidade pra code analysis
- Use `isolation: worktree` quando o subagent vai mexer em arquivos enquanto você continua trabalhando no principal

## Exemplo Unike — agent de deploy à pauline-vps

```yaml
---
name: deploy-pauline
description: Deploya código pra VPS pauline (srv1591828) via SSH. Use quando o usuário pedir "deploya isso", "sobe pra produção", "atualiza o pauline"
tools: Bash, Read
model: sonnet
permissionMode: acceptEdits
hooks:
  PreToolUse:
    - matcher: "Bash"
      hooks:
        - type: command
          command: "test -f deploy.sh || echo 'deploy.sh faltando' && exit 2"
---

Você é o engenheiro de deploy da Unike. Roteiro:
1. Validar `git status` clean
2. Rodar `npm run build` localmente
3. Rsync `dist/` pra `pauline-vps:/opt/pauline`
4. `ssh pauline-vps "pm2 reload pauline-app"`
5. Curl health-check e reportar
```

## Armadilhas

- `Stop` em subagent frontmatter é **auto-convertido** pra `SubagentStop` — não confunda com Stop do main thread
- `--agents` JSON inline precisa escapar quotes — use single quote no shell pra evitar parser quebrar
- `isolation: worktree` cria branch novo de `origin/<default>` por padrão — pra branch de feature, use `--worktree feature-X` no parent ao spawnar
- `tools` omitido **herda todas** — se quer minimal, declare explicitamente
- `description` curta = baixa taxa de auto-trigger; capriche com phrasings reais que o usuário diria

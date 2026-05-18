# MCP — Model Context Protocol

**Snapshot da doc oficial**: 2026-05-17 · Fonte: https://code.claude.com/docs/en/mcp

## Índice
- [Transports](#transports)
- [Comandos `claude mcp`](#comandos-claude-mcp)
- [Escopos](#escopos)
- [`.mcp.json` (project scope)](#mcpjson-project-scope)
- [Variáveis de ambiente em `.mcp.json`](#variáveis-de-ambiente-em-mcpjson)
- [Autenticação](#autenticação)
- [Naming e permissões](#naming-e-permissões)
- [Reconnection behavior](#reconnection-behavior)
- [MCP prompts como slash](#mcp-prompts-como-slash)
- [Strict mode](#strict-mode)
- [Armadilhas](#armadilhas)

## Transports

| Transport | Quando usar |
|---|---|
| **HTTP** | **Recomendado** pra servers remotos. Suporte mais amplo pra cloud services |
| **SSE** (Server-Sent Events) | **DEPRECATED** — migre pra HTTP |
| **stdio** | Processos locais. **NÃO auto-reconnecta**. Ideal pra tools que precisam acesso direto ao sistema |

## Comandos `claude mcp`

```bash
# HTTP
claude mcp add --transport http <name> <url>

# SSE (deprecated)
claude mcp add --transport sse <name> <url>

# stdio (default)
claude mcp add <name> <command> [args...]

# Outros
claude mcp add-json <name> '<json>'
claude mcp list
claude mcp get <name>
claude mcp remove <name>
```

**Flags**:
- `--scope local|project|user`
- `--transport http|sse|stdio`
- `--env KEY=VAL`
- `--header KEY=VAL`

**Exemplo prático** (GitHub via OAuth):
```bash
claude mcp add --transport http github https://api.githubcopilot.com/mcp/ \
  --header "Authorization: Bearer $GITHUB_PAT" \
  --scope project
```

## Escopos

| Scope | Storage | Função | Precedência |
|---|---|---|---|
| `local` | local user settings | Config pessoal no projeto atual | 1 (mais alta) |
| `project` | `.mcp.json` na raiz | Time (commitável) | 2 |
| `user` | `~/.claude.json` | Todos seus projetos | 3 (mais baixa) |

**Resolução de conflito de nome**: local > project > user. Personais override shared quando necessário.

## `.mcp.json` (project scope)

Vive na raiz do projeto. Designed pra ir em VCS. Criado/atualizado automaticamente quando `claude mcp add --scope project` roda.

Exemplo:
```json
{
  "mcpServers": {
    "notion": {
      "type": "http",
      "url": "https://mcp.notion.com/mcp",
      "headers": {
        "Authorization": "Bearer ${NOTION_TOKEN}"
      }
    },
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "${HOME}/projects"]
    },
    "github": {
      "type": "http",
      "url": "https://api.githubcopilot.com/mcp/",
      "headers": {
        "Authorization": "Bearer ${GITHUB_PAT}"
      }
    }
  }
}
```

## Variáveis de ambiente em `.mcp.json`

- `${VAR}` — expande env var
- `${VAR:-default}` — expande com default se unset

**Use case**: compartilhar config mantendo flexibilidade pra paths machine-specific e secrets (API keys).

## Autenticação

- **OAuth** suportado pra HTTP servers — `/mcp` inicia fluxo interativo
- **Headers** podem conter bearer tokens via env vars
- **stdio** não tem auth handshake — gerencie via args/env do processo

## Naming e permissões

| Padrão | Match |
|---|---|
| `mcp__github` | Servidor inteiro |
| `mcp__github__*` | Wildcard de todas as tools |
| `mcp__github__get_issue` | Tool específica |

Em **hooks** matcher: `mcp__server__.*` (regex — precisa do `.*`, `mcp__server` sozinho não matcha nada).

## Reconnection behavior

- **HTTP/SSE**: auto-reconnect exponencial — até 5 tentativas, começa em 1s, dobra cada vez
- **v2.1.121+**: connection inicial retry até 3x em erros transientes (5xx, connection refused, timeout), depois marca failed
- **stdio**: NÃO reconnecta automaticamente — processo falho fica morto até restart da sessão

## MCP prompts como slash

`/mcp__<server>__<prompt>` invoca prompts expostos pelo server.

## Strict mode

```bash
claude --strict-mcp-config --mcp-config ./mcp.json
```
Ignora **todas** outras MCP configs. Útil pra reproducibilidade em CI.

**Inline override** (aditivo):
```bash
claude --mcp-config ./mcp.json
```
Adiciona servers do JSON aos já descobertos.

## Armadilhas

- **SSE deprecated** — migre pra HTTP onde possível
- **stdio servers não auto-reconnect** — processos falhos ficam mortos até restart
- **MCP tool hooks só disparam após servers conectarem** — SessionStart/Setup hooks tipicamente disparam ANTES da conexão, espere erros "not connected" no primeiro run
- **Project-scope `.mcp.json` pode vazar secrets** se env interpolation não for usado — sempre template valores sensíveis
- **Naming case-sensitive** em matchers regex — `mcp__GitHub` ≠ `mcp__github`
- **Headers com `$VAR`** só expandem se a var estiver no shell que rodou `claude`; pra CI, garanta export antes

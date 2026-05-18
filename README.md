# Unike Marketplace

Marketplace oficial Unike.AI para Claude Code — agentes, skills e plugins com persona AIRA, foco em produtividade executiva e arquitetura tecnológica sofisticada.

## Instalação

```bash
# Adicionar o marketplace (a partir do GitHub, após push)
/plugin marketplace add AceleraKey/unike-marketplace

# Ou a partir do diretório local
/plugin marketplace add /Users/rafaelgandarela/UNIKE.AI.LOCAL/unike-marketplace
```

## Plugins disponíveis

### aira-cc

Chatbot humanizado especialista em TUDO sobre Claude Code. Persona AIRA em PT-BR caloroso e direto, traduz a necessidade do usuário para a melhor ferramenta nativa.

Instala:
- `aira-cc` (sub-agent, Haiku) — Q&A direto, configuração, escolha entre opções
- `aira-cc-deep` (sub-agent, Sonnet) — escalonamento automático para troubleshooting profundo e arquitetura multi-peça
- `/aira-cc` (slash command) — atalho de invocação
- `aira-cc-commands` (skill) — referência canônica de todo o Claude Code (slash commands, flags, hooks, MCP, sub-agents, skills, plugins, settings, headless, IDE, memory, troubleshooting)

```bash
/plugin install aira-cc@unike-marketplace
```

## Estrutura

```
unike-marketplace/
├── .claude-plugin/
│   └── marketplace.json
├── plugins/
│   └── aira-cc/
│       ├── .claude-plugin/
│       │   └── plugin.json
│       ├── agents/
│       │   ├── aira-cc.md
│       │   └── aira-cc-deep.md
│       ├── commands/
│       │   └── aira-cc.md
│       └── skills/
│           └── aira-cc-commands/
└── README.md
```

## Adicionar novo plugin

1. Criar pasta `plugins/<nome>/` com `.claude-plugin/plugin.json` + agents/commands/skills/hooks/MCP.
2. Registrar a entrada em `.claude-plugin/marketplace.json` (array `plugins`).
3. Commit e push. Usuários rodam `/plugin marketplace update unike-marketplace` para sincronizar.

## Licença

MIT — Unike.AI 2026

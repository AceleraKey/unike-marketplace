# claude-code-commands-reference

Skill Unike — referência autoritativa de TUDO no Claude Code: CLI, slash commands, hooks, sub-agents, MCP, plugins, settings, headless mode, Agent SDK, IDE integrations, CLAUDE.md.

## Estrutura

```
claude-code-commands-reference/
├── SKILL.md                          # Entry point + roteamento
├── README.md                         # Este arquivo
├── references/
│   ├── slash-commands.md             # Todos os / built-in + custom
│   ├── cli-flags.md                  # Flags completas da CLI claude
│   ├── settings.md                   # settings.json + hierarquia
│   ├── hooks.md                      # 30 hook events, schemas, exit codes
│   ├── mcp.md                        # MCP transports, escopos
│   ├── subagents.md                  # frontmatter, isolation
│   ├── plugins.md                    # marketplace, LSPs, install
│   ├── headless-and-sdk.md           # -p, Agent SDK, CI/CD
│   ├── ide-integrations.md           # VS Code, Cursor, JetBrains
│   ├── keyboard-shortcuts.md         # Todos atalhos REPL + IDE
│   ├── memory-and-context.md         # CLAUDE.md, auto memory, imports
│   ├── troubleshooting.md            # /doctor, debug, problemas comuns
│   └── .snapshots/                   # HTML brutos das docs por data
├── scripts/
│   ├── fetch_docs.sh                 # Re-baixa docs e gera diff
│   ├── execute_command.sh            # Wrapper do modo executor
│   ├── telemetry.sh                  # Log JSONL de consultas
│   └── build_dashboard.py            # Gera HTML Cyberpunk Luxury Tech
└── .github/
    └── workflows/
        └── fetch-docs.yml            # Auto-sync semanal + PR via LLM
```

## Features avançadas

### 1. Auto-update semanal com sumário LLM

`.github/workflows/fetch-docs.yml` roda toda segunda 06h UTC, baixa as 12 páginas oficiais, faz diff contra snapshot anterior, e se houver mudança, chama `claude -p` em modo headless pra sumarizar em 3 bullets (novidades, depreciações, breaking changes) e abre PR com label `skill-update`.

**Setup**:
- Adicionar secret `ANTHROPIC_API_KEY` no repo
- Habilitar Actions

### 2. Modo executor

Quando o prompt for imperativo (rode, faça, execute…), a skill monta o comando, valida pré-condições e dispara via `scripts/execute_command.sh` retornando JSON com exit code + stdout truncado.

```bash
bash scripts/execute_command.sh --dry-run -- claude mcp list
bash scripts/execute_command.sh --cwd /opt/pauline -- npm test
```

### 3. Telemetria interna

Toda resposta da skill chama `scripts/telemetry.sh` que escreve JSONL local em `~/.unike/skill-telemetry/claude-code-commands.jsonl`. Privacidade preservada — só hash do prompt, nunca texto cru.

`scripts/build_dashboard.py` agrega e gera HTML standalone Cyberpunk Luxury Tech:

```bash
python scripts/build_dashboard.py --out dist/skill-stats.html --days 30
```

Deploy automatizado em `dataroom.unike.ai/skill-stats/claude-code-commands.html` via skill `unike-deploy-static`.

## Atualização local sem GH Action

```bash
bash scripts/fetch_docs.sh
# Diff salvo em references/.changes/AAAA-MM-DD.diff
```

## Versão

- 1.0.0
- Snapshot inicial: 2026-05-17
- Maintainer: Rafael Gandarela / Unike Automação

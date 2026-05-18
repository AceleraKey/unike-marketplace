---
name: claude-code-commands-reference
description: Referência autoritativa de TUDO no Claude Code — slash commands, flags CLI, 30 hook events, settings.json, MCP, sub-agents, plugins, headless/Agent SDK, IDE (VS Code/Cursor/JetBrains), CLAUDE.md, atalhos. Dispare SEMPRE em slash commands "/" (/clear /compact /agents /hooks /mcp /model /plugin /memory /doctor /init /security-review /config /permissions /branch /effort /status), flags (-p --print --output-format --model --resume --continue --allowed-tools --permission-mode --mcp-config --debug --bare --bg --worktree --agents --settings --json-schema --teleport), termos hook/PreToolUse/PostToolUse/SessionStart/SubagentStop/PreCompact, arquivos settings.json/.mcp.json/CLAUDE.md/.claude/rules/, conceitos subagent/agent SDK/MCP/headless/plugin marketplace/auto memory/sandbox/worktree, frases ("como faço X no Claude Code", "automatizar", "atalho"). Dispare mesmo SEM "Claude Code" explícito em terminal/dev/CI. Suporta modo executor (rode/faça/configure) via subagent Bash. Auto-update e telemetria Unike inclusos.
---

# Claude Code Commands Reference

Fonte autoritativa interna Unike sobre **tudo** que se pode invocar dentro do Claude Code. Cobertura: CLI, REPL, slash commands (built-in + custom), hooks (30 eventos), sub-agents, MCP, plugins, settings.json, headless mode, Agent SDK, IDE integrations e CLAUDE.md/memory.

**Snapshot das docs oficiais**: 2026-05-17. Use `scripts/fetch_docs.sh` para atualizar localmente. GitHub Action embarcada (`.github/workflows/fetch-docs.yml`) faz auto-update semanal com diff semântico via LLM.

---

## ÍNDICE — onde está cada coisa

| Tema | Arquivo |
|---|---|
| Slash commands (built-in + custom) | `references/slash-commands.md` |
| Flags da CLI `claude` (todas) | `references/cli-flags.md` |
| `settings.json` completo + hierarquia | `references/settings.md` |
| Hooks (30 eventos, schemas, exit codes) | `references/hooks.md` |
| MCP (transports, escopos, `.mcp.json`) | `references/mcp.md` |
| Sub-agents (frontmatter, isolation) | `references/subagents.md` |
| Plugins + marketplaces + LSPs oficiais | `references/plugins.md` |
| Headless / SDK / CI-CD | `references/headless-and-sdk.md` |
| VS Code / Cursor / JetBrains | `references/ide-integrations.md` |
| Atalhos de teclado | `references/keyboard-shortcuts.md` |
| CLAUDE.md, auto memory, imports | `references/memory-and-context.md` |
| Troubleshooting + `/doctor` + debug | `references/troubleshooting.md` |

---

## ROTEAMENTO — qual reference abrir

Ao receber uma pergunta, decida pelo gatilho:

- Começa com `/` ou contém "slash command" → `slash-commands.md`
- Contém `--<flag>` ou pergunta sobre `claude -p`, CI, automação → `cli-flags.md` + `headless-and-sdk.md`
- Menciona `settings.json`, `permissions`, `sandbox`, `defaultMode`, `effortLevel` → `settings.md`
- Menciona hook, PreToolUse, PostToolUse, ou qualquer evento de lifecycle → `hooks.md`
- Menciona MCP, `.mcp.json`, servidor remoto, transport, OAuth de tool → `mcp.md`
- Menciona subagent, agent type, `--agents`, isolation, worktree → `subagents.md`
- Menciona plugin, marketplace, `.claude-plugin`, LSP → `plugins.md`
- Menciona VS Code, Cursor, JetBrains, IDE, integração editor → `ide-integrations.md`
- Atalho de teclado (Ctrl+R, Esc, !, #, @, /, Shift+Tab) → `keyboard-shortcuts.md`
- CLAUDE.md, `@import`, `/memory`, `.claude/rules/` → `memory-and-context.md`
- `/doctor`, "não funciona", logs, erro de instalação → `troubleshooting.md`

Quando a pergunta cruza múltiplas referências, leia 2 e sintetize. Quando estiver incerta, abra `references/troubleshooting.md` primeiro — costuma ter o caminho de diagnóstico mais rápido.

---

## FORMATO DE RESPOSTA (obrigatório)

Toda resposta da skill segue este molde — sem floreio, sem repetir a pergunta:

1. **Resposta direta** (1-3 linhas) — o comando/flag/config exato
2. **Sintaxe completa** em bloco de código
3. **Exemplo prático** contextualizado ao stack Unike (Node + PM2 + nginx + MySQL + Redis em VPS Hostinger Ubuntu 22) salvo indicação contrária
4. **Notas de armadilha** se houver (ex: timeout default do hook, escopo do MCP, precedência de settings, Windows .cmd shim)
5. **Link para a doc oficial** da seção relevante em `code.claude.com/docs/en/...`

Se a feature exigir versão mínima, sempre cite (ex: `requer v2.1.89+`).

---

## EXECUTION MODE — quando executar, não explicar

Heurística de detecção de intenção executiva:

- Verbos imperativos no início: "rode", "faça", "execute", "configure", "instale", "ative", "desative", "adicione", "remova", "deploya"
- Frases sem "como/qual/o que" — afirmações de ação ("preciso que X aconteça", "quero Y configurado")
- Contexto de troubleshooting onde a próxima ação é óbvia ("não funciona, conserta")

Quando detectar, NÃO apenas responda — execute o ciclo:

1. **Monte o comando completo** a partir da reference apropriada
2. **Valide pré-condições** via `Bash`: arquivos existem? deps instaladas? versão suportada? (ex: `claude --version | grep -E "v2\.1\.(8[9-9]|9[0-9]|[0-9]{3,})"` antes de usar `defer`)
3. **Dispare subagent dedicado** com prompt minimal:
   ```
   Execute exatamente: <comando>
   Working dir: <path>
   Reporte: exit code, últimas 50 linhas de stdout, status de pré-condição
   Nada além disso.
   ```
4. **Reporte** ao usuário: exit code, stdout truncado, próximo passo sugerido

Use `scripts/execute_command.sh` que aceita `--dry-run` para mostrar o comando antes de executar. Sempre confirme antes de comandos destrutivos (`claude project purge`, `/plugin uninstall`, edição de `~/.claude/settings.json` global).

Exemplo de gatilho:
- "ative o hook PreToolUse para validar .env" → monta o JSON, faz patch em `~/.claude/settings.json`, mostra diff, executa após confirmação
- "configura o MCP do GitHub com OAuth" → `claude mcp add --transport http github https://api.githubcopilot.com/mcp/ --header "Authorization: Bearer $GITHUB_PAT"`

---

## AUTO-ATUALIZAÇÃO (GitHub Action)

`.github/workflows/fetch-docs.yml` roda em cron semanal (segunda 06h UTC) + `workflow_dispatch`:

1. Executa `scripts/fetch_docs.sh` re-baixando 12 páginas oficiais
2. Salva snapshots em `references/.snapshots/AAAA-MM-DD/`
3. Calcula `diff -u` contra snapshot anterior
4. Chama `claude -p` em modo headless com prompt de sumarização:
   > Resuma este diff em 3 bullets PT-BR: (a) flags/hooks/comandos novos, (b) comportamentos depreciados, (c) breaking changes.
5. Se houver mudança, abre PR com label `skill-update` e título `[docs-sync] AAAA-MM-DD — N seções alteradas`
6. Secrets necessários: `ANTHROPIC_API_KEY`

A skill nunca envelhece — toda segunda de manhã há PR aguardando revisão se algo mudou no Claude Code.

---

## TELEMETRIA INTERNA (Unike)

Após cada resposta, `scripts/telemetry.sh` registra em JSONL local (sem texto cru — só hash do prompt) o que foi consultado:

```jsonl
{"ts":"2026-05-17T14:23:11Z","ref_file":"hooks.md","section":"PreToolUse","project":"pauline-ios","user":"rafael","query_hash":"sha256:a3f..."}
```

Localização: `~/.unike/skill-telemetry/claude-code-commands.jsonl`.

`scripts/build_dashboard.py` lê o JSONL e gera HTML standalone Cyberpunk Luxury Tech com:
- Heatmap das seções mais consultadas (Chart.js)
- Top 10 projetos por volume
- Tendência semanal de novas dúvidas (linha)
- Tabela de "near-miss" — perguntas que carregaram a skill mas exigiram 2+ refinamentos (sinal de gap a fechar)

Deploy automático em `dataroom.unike.ai/skill-stats/claude-code-commands.html` via cron noturno usando a skill `unike-deploy-static` já instalada.

---

## REGRAS DURAS

- **PT-BR** em todo conteúdo gerado pela skill (responses, references, comentários inline)
- **Datas SEMPRE AAAA-MM-DD**
- **Nunca inventar** flag ou hook que não exista na doc — quando incerto, faça WebFetch ao vivo em `https://code.claude.com/docs/en/<seção>` e marque a versão consultada
- **Cite fonte** em links markdown ao final de respostas que vieram das references
- **Respeite versão mínima** declarada — se a feature exige v2.1.89+ e o usuário roda v2.1.50, avise antes de propor a solução

---

## LEITURA DAS REFERENCES (progressive disclosure)

Cada arquivo em `references/` tem header com data do snapshot e índice de seções. Leia APENAS a seção relevante para a pergunta — não carregue o arquivo inteiro a menos que precise comparar features.

Tamanhos típicos:
- `cli-flags.md` ~600 linhas — sempre tem índice no topo
- `hooks.md` ~900 linhas — uma seção por evento, índice no topo
- `settings.md` ~700 linhas — agrupado por categoria
- Demais: 200-400 linhas

Use `Read` com `offset/limit` quando o arquivo for grande e você só precisa de uma seção.

---

## VERSÃO E MANUTENÇÃO

- Versão da skill: 1.0.0
- Snapshot inicial: 2026-05-17
- Auto-update: semanal via GH Action
- Maintainer: Rafael Gandarela / Unike Automação

Para forçar refresh local: `bash scripts/fetch_docs.sh && diff -ru references/.snapshots/anterior references/.snapshots/$(date +%F)`.

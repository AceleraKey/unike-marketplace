# Troubleshooting + `/doctor` + debug

**Snapshot da doc oficial**: 2026-05-17

## Diagnóstico em ordem

1. `/doctor` — diagnóstico de saúde da instalação (versão, perms, network, auth)
2. `/status` — versão atual, modelo, conta, "Setting sources" mostra delivery channel managed em parens: `(remote)`, `(plist)`, `(HKLM)`, `(HKCU)`, `(file)`
3. `/cost` — custo da sessão, breakdown por modelo
4. `/insights` — análise da sessão
5. `claude --debug` — output detalhado de api/hooks/etc
6. `claude --debug-file /tmp/claude-debug.log` — debug em arquivo

## Filtro de debug

```bash
claude --debug "api,hooks"          # só essas categorias
claude --debug "!statsig,!file"     # exclui essas
```

## Logs de plugin

Tab **Errors** no `/plugin` mostra falhas de instalação, LSP binário faltando, etc.

## Problemas comuns

### Instalação

| Sintoma | Causa | Fix |
|---|---|---|
| `'&&' is not a valid statement separator` | Você está em PowerShell, não CMD | Use `;` ou execute o `.cmd` |
| `'irm' is not recognized` | Você está em CMD, não PowerShell | Abra PowerShell |
| Homebrew lag | `claude-code` cask atrasa ~1 semana | `brew install --cask claude-code@latest` |
| Native install não auto-update | Homebrew/WinGet não auto-update | `brew upgrade claude-code` ou `winget upgrade Anthropic.ClaudeCode` |
| Git Windows fallback | Sem Git for Windows | Instale Git for Windows OU use WSL |
| `Did you mean claude update?` | Typo num subcomando | Use o nome correto sugerido |

### Auth

| Sintoma | Fix |
|---|---|
| Extension VS Code pede sign-in apesar de `ANTHROPIC_API_KEY` | VS Code não herdou shell env. Lance via `code .` do terminal |
| OAuth org bloqueia | `forceLoginOrgUUID` lockou org diferente. `/login` + escolha SSO correto |
| `setup-token` falhou | Precisa Claude subscription ativa |
| Bedrock/Vertex auth | Configure `CLAUDE_CODE_USE_BEDROCK=1`/`VERTEX=1` + creds do provider |

### Hooks

| Sintoma | Fix |
|---|---|
| Hook não dispara | `/hooks` pra verificar se carregou; matcher pode estar errado |
| Hook bloqueando indevidamente | Exit code 1 ≠ block na maioria. Use exit 2 só onde quer bloquear |
| JSON output ignorado | Provavelmente exit code ≠ 0 — JSON só lido em exit 0 |
| stdout do hook quebra parse | Shell profile (~/.bashrc) emite texto. Use `bash --noprofile --norc` no command |
| `mcp__memory` matcher não funciona | Precisa do `.*`: `mcp__memory__.*` |
| `additionalContext` stale no resume | Só SessionStart re-roda no resume. PostToolUse/UserPromptSubmit replay valores antigos |
| Windows .cmd shim não executa | Exec form requer `.exe`. Invoque `node` + path do script |
| `terminalSequence` ignorado | Requer v2.1.141+ |
| WorktreeCreate fail mysterious | **Qualquer non-zero** exit falha. Verifique exit 0 explicitamente |

### MCP

| Sintoma | Fix |
|---|---|
| stdio server morto | Não auto-reconnect. Restart sessão |
| SSE warnings | SSE deprecated — migre pra HTTP |
| "not connected" em SessionStart hooks | Hooks rodam antes de MCP conectar. Espere PostToolUse ou use `mcp_tool` handler que valida connection |
| Headers com `$VAR` vazios | Pra interpolação em HTTP hooks, precisa de `allowedEnvVars` whitelistando a var. Em `.mcp.json` headers, a var deve estar no env do `claude` |
| OAuth falha repetidamente | `/mcp` → re-auth o server específico |

### Permissions

| Sintoma | Fix |
|---|---|
| `Bash(git diff*)` matchando coisas erradas | Adicione espaço antes do `*`: `Bash(git diff *)` |
| `--dangerously-skip-permissions` ignorado | `disableBypassPermissionsMode: "disable"` em settings |
| Setting `skipDangerousModePermissionPrompt` ignorado em project | É design — só funciona em user/managed |
| `--add-dir` não carrega CLAUDE.md | Set `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1` |

### Settings

| Sintoma | Fix |
|---|---|
| Schema warning em field novo | Schema publicado lag o CLI — false positive |
| `autoConnectIde` em settings.json dá erro | É global config — vai em `~/.claude.json` |
| Managed settings não aplicam | Verifica `/status` → "Setting sources". Confira plist/registry/file path |
| `policyHelper` sem efeito | Helper deve emitir envelope com key `managedSettings` |

### Memory / CLAUDE.md

| Sintoma | Fix |
|---|---|
| Claude ignora CLAUDE.md | `/memory` pra verificar loaded; specific > vague; usa hooks pra must-run |
| AGENTS.md não carregado | `@AGENTS.md` import dentro de CLAUDE.md, ou symlink |
| Nested CLAUDE.md sumiu após `/compact` | Re-injecta só quando Claude ler file do subdir de novo |
| Auto memory writing constante | `autoMemoryEnabled: false` ou `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` |

### IDE (VS Code/Cursor)

| Sintoma | Fix |
|---|---|
| Spark icon sumiu | Precisa VS Code 1.98+, file aberto, conflito com Cline/Continue |
| `Cmd+Esc` intercepted no macOS Tahoe+ | System Settings → Keyboard Shortcuts → Game Controllers → desmarque Game Overlay. Ou rebind |
| Restricted Mode bloqueia | Settings → Trust this workspace |
| Plugin skills não aparecem | `rm -rf ~/.claude/plugins/cache` + restart |

### Headless / CI

| Sintoma | Fix |
|---|---|
| `/commit` não funciona em -p | Skills user-invocable são interactive-only. Descreva em texto livre |
| Stream cuts off | Use `--include-partial-messages` + `--verbose` |
| Stdin > 10MB falha | Escreva em arquivo e referencie path |
| JSON sem schema validation | Adicione `--json-schema '<schema>'` |
| Bedrock token expira | Configure `awsAuthRefresh` script |

### Update / version

| Sintoma | Fix |
|---|---|
| `claude update` falha | Verifica `minimumVersion` em managed settings |
| Feature nova não funciona | Verifica versão mínima na doc (`requer v2.1.X+`) e atualize |
| Auto-update interrompe sessão crítica | Set `DISABLE_AUTOUPDATER=1` |

## Reset nuclear (último recurso)

```bash
# Limpa cache de plugins
rm -rf ~/.claude/plugins/cache

# Reseta state local de UM projeto
claude project purge /path/to/project --yes

# Reseta state local de TODOS os projetos
claude project purge --all --yes

# Deleta dados do VS Code extension
rm -rf ~/.vscode/globalStorage/anthropic.claude-code

# Recria settings do zero
mv ~/.claude/settings.json ~/.claude/settings.json.bak
```

**Cuidado**: `claude project purge` apaga transcripts, tasks, debug logs, file-edit history, prompt history. Use `--dry-run` primeiro.

## Coletar info pra bug report

```bash
claude --version > debug.txt
echo "---" >> debug.txt
claude /doctor >> debug.txt 2>&1
echo "---" >> debug.txt
claude /status >> debug.txt 2>&1
echo "---" >> debug.txt
cat ~/.claude/settings.json >> debug.txt 2>&1
# Removendo secrets antes de enviar
sed -i 's/Bearer [^"]*/Bearer REDACTED/g' debug.txt
```

Submita via `/bug` ou `/feedback`.

## Quando nada funciona — escalation Unike

1. Verifique `release-notes` recentes em `https://code.claude.com/release-notes`
2. Pesquise `github.com/anthropics/claude-code/issues` por sintoma
3. Pergunte na #ai-tooling do Slack interno Unike
4. Como último recurso, abra ticket via `/bug`

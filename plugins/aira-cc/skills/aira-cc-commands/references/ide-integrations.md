# IDE Integrations — VS Code, Cursor, JetBrains

**Snapshot da doc oficial**: 2026-05-17 · Fonte: https://code.claude.com/docs/en/vs-code

## VS Code / Cursor / Windsurf / Kiro

Extension nativa pra VS Code (recomendada). Cursor e outros forks de VS Code suportados pelo mesmo extension.

### Prerequisites
- VS Code 1.98.0+
- Conta Anthropic

### Install
- VS Code: `vscode:extension/anthropic.claude-code`
- Cursor: `cursor:extension/anthropic.claude-code`
- Ou `Cmd+Shift+X` / `Ctrl+Shift+X` → buscar "Claude Code"
- Windsurf/Kiro: install do Open VSX registry
- Fallback: `claude` no integrated terminal

### Opening Claude panel
- Spark icon no Editor Toolbar (canto superior direito; só com file aberto)
- Activity Bar Spark icon (sempre visível)
- Command Palette: `Cmd+Shift+P`/`Ctrl+Shift+P` → "Claude Code"
- Status Bar: clicar "✱ Claude Code"

### Sign-in pitfall
Se `ANTHROPIC_API_KEY` está no shell mas extension mostra sign-in, **VS Code não herdou env do shell** — lance via `code .` do terminal.

### @-mention insertion
`Option+K` (Mac) / `Alt+K` (Win/Linux) insere `@file.ts#5-10` com selection.

### Prompt box features

- **Permission modes** (indicator no bottom): normal, Plan (abre como markdown pra inline comments antes do Claude começar), auto-accept. Default via `claudeCode.initialPermissionMode`.
- **Command menu** (`/`): attach files, switch models, toggle extended thinking, `/usage`, `/remote-control`, Customize section (MCP, hooks, memory, permissions, plugins). Items com ícone de terminal abrem no integrated terminal.
- **Context indicator** mostra uso de contexto; `/compact` pra manual.
- **Extended thinking** — toggle via `/`. `Ctrl+O` expande/colapsa thinking blocks.
- **Multi-line**: `Shift+Enter`.

### @-mentions

```
> Explain the logic in @auth  (fuzzy: auth.js, AuthService.ts...)
> What's in @src/components/  (trailing slash pra folders)
```

Hold `Shift` + drag de files no prompt box → adiciona como attachments. Eye-slash icon esconde selection do Claude.

### Session history

Topo do panel. Search por keyword ou browse por time. Títulos AI-generated. Hover pra rename/remove.

### Remote sessions de Claude.ai

Session History → tab Remote. Requer Claude.ai Subscription (não Console). Só web sessions iniciadas com GitHub repo aparecem. **One-way**: não sincroniza de volta.

### Customize workflow

- **Panel positions**: Secondary sidebar (right), Primary sidebar (left), Editor area (tabs)
- **Multiple conversations**: `Open in New Tab` / `Open in New Window` do Command Palette. Tab status dots: 🔵 = permission pending, 🟠 = finished while hidden
- **Terminal mode**: `claudeCode.useTerminal` setting

### Plugins UI

`/plugins` abre **Manage plugins** com tabs Plugins + Marketplaces. Install scopes:
- Install for you (user)
- Install for this project (project)
- Install locally (local)

### Browser (`@browser`)

Requer Claude in Chrome extension v1.0.36+:
```
@browser go to localhost:3000 and check the console for errors
```

### Atalhos VS Code

| Comando | Shortcut | Descrição |
|---|---|---|
| Focus Input | `Cmd+Esc` / `Ctrl+Esc` | Toggle entre editor e Claude |
| Open in Side Bar | - | Left sidebar |
| Open in Terminal | - | Terminal mode |
| Open in New Tab | `Cmd+Shift+Esc` / `Ctrl+Shift+Esc` | Nova conversa como editor tab |
| Open in New Window | - | Janela separada |
| New Conversation | `Cmd+N` / `Ctrl+N` | Claude focused + `enableNewConversationShortcut` true |
| Reopen Closed Session | `Cmd+Shift+T` / `Ctrl+Shift+T` | Disable com `enableReopenClosedSessionShortcut` |
| Insert @-Mention | `Option+K` / `Alt+K` | Editor focused |
| Show Logs | - | Debug logs |
| Logout | - | Sign out |

### URI handler `vscode://anthropic.claude-code/open`

| Parâmetro | Descrição |
|---|---|
| `prompt` | URL-encoded text pré-preenchido (NÃO auto-submitted) |
| `session` | Session ID pra resumir (deve pertencer ao workspace atual; fallback pra nova conversa; foca tab existente se aberta) |

Abrir:
- macOS: `open "vscode://anthropic.claude-code/open"`
- Linux: `xdg-open "vscode://anthropic.claude-code/open"`
- Windows PowerShell: `Start-Process "vscode://anthropic.claude-code/open"`
- Windows cmd.exe: `start "" "vscode://anthropic.claude-code/open"` (note empty title)

Terminal deep link: `claude-cli://` handler (ver deep-links docs).

### Settings

- Extension: `Cmd+,` / `Ctrl+,` → Extensions → Claude Code
- Shared com CLI: `~/.claude/settings.json`

Adicione `"$schema": "https://json.schemastore.org/claude-code-settings.json"` pra autocomplete.

### Extension settings

| Setting | Default | Descrição |
|---|---|---|
| `useTerminal` | `false` | Terminal mode |
| `initialPermissionMode` | `default` | `default`/`plan`/`acceptEdits`/`bypassPermissions` |
| `preferredLocation` | `panel` | `sidebar` ou `panel` |
| `autosave` | `true` | Auto-save antes de Claude ler/escrever |
| `useCtrlEnterToSend` | `false` | Ctrl/Cmd+Enter em vez de Enter |
| `enableNewConversationShortcut` | `false` | Habilita Cmd/Ctrl+N |
| `enableReopenClosedSessionShortcut` | `true` | Cmd/Ctrl+Shift+T |
| `hideOnboarding` | `false` | — |
| `respectGitIgnore` | `true` | Exclui .gitignore de searches |
| `usePythonEnvironment` | `true` | Ativa workspace Python env (requer Python extension) |
| `environmentVariables` | `[]` | Env vars pro Claude process |
| `disableLoginPrompt` | `false` | Skip auth prompts (third-party) |
| `allowDangerouslySkipPermissions` | `false` | Adiciona Auto/Bypass modes |
| `claudeProcessWrapper` | - | Executable pra lançar Claude |

### Checkpoints

Hover message → rewind button:
- Fork conversation from here
- Rewind code to here
- Fork conversation and rewind code

### CLI vs Extension

| Feature | CLI | VS Code Extension |
|---|---|---|
| Commands e skills | Todos | Subset (type `/`) |
| MCP config | Sim | Partial (add via CLI; manage com `/mcp`) |
| Checkpoints | Sim | Sim |
| `!` bash shortcut | Sim | Não |
| Tab completion | Sim | Não |

### CLI no VS Code

Integrated terminal `` Ctrl+` `` / `` Cmd+` `` → `claude`. Auto-integra com IDE. External terminal: `/ide`. Share history: `claude --resume`.

**Terminal output reference**: `@terminal:name` (name = título do terminal).

### MCP add (exemplo)

```bash
claude mcp add --transport http github https://api.githubcopilot.com/mcp/ \
  --header "Authorization: Bearer YOUR_GITHUB_PAT"
```

Manage com `/mcp` no chat panel.

### Git worktrees

```bash
claude --worktree feature-auth   # ou -w
```

### Third-party providers

Habilite `claudeCode.disableLoginPrompt`, configure provider em `~/.claude/settings.json` (shared com CLI).

### Built-in IDE MCP server (`ide`)

- Bind 127.0.0.1 em random high port; auth token fresh por ativação
- Token em `~/.claude/ide/` com perms `0600` em dir `0700`
- Hidden do `/mcp`

Tools visíveis:

| Tool | Função | Escreve? |
|---|---|---|
| `mcp__ide__getDiagnostics` | Diagnostics do language server (errors/warnings no Problems panel), opcionalmente escopado a 1 file | Não |
| `mcp__ide__executeCode` | Roda Python no kernel ativo do Jupyter notebook | Sim |

**Jupyter execution**: sempre mostra native Quick Pick (Execute/Cancel). Recusa se não há notebook ativo, extension `ms-toolsai.jupyter` não instalado, ou kernel não-Python. Quick Pick **separado** dos PreToolUse hooks.

### Troubleshooting VS Code

- macOS Tahoe+ `Cmd+Esc` interceptado por Game Overlay → System Settings → Keyboard → Keyboard Shortcuts → Game Controllers → clear Game Overlay checkbox. Ou rebind via `Cmd+K Cmd+S` → "Claude Code: Focus input"
- Spark icon não visível: precisa file aberto + 1.98.0+; desabilite outros AI extensions (Cline, Continue)
- Restricted Mode bloqueia extension

### Uninstall data reset

```bash
rm -rf ~/.vscode/globalStorage/anthropic.claude-code
```

---

## JetBrains (IntelliJ, PyCharm, WebStorm, GoLand, etc.)

Página dedicada: https://code.claude.com/docs/en/jetbrains

Instalação via JetBrains Marketplace ou `~/.claude/jetbrains/`. Features paralelas ao VS Code extension. Confira a doc oficial pra changelog específico — historicamente fica algumas releases atrás do VS Code.

---

## Cursor

Cursor é fork de VS Code e usa o mesmo extension `cursor:extension/anthropic.claude-code`. Todas features do VS Code valem.

**Conflito típico**: o Cursor já tem AI nativa — desabilite ou converse com Claude Code pelo panel próprio, não pelo `Cmd+L` (que invoca o Cursor AI).

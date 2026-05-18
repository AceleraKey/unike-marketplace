# Settings — `settings.json` completo

**Snapshot da doc oficial**: 2026-05-17 · Fonte: https://code.claude.com/docs/en/settings

## Índice
- [Escopos e localização](#escopos-e-localização)
- [Precedência](#precedência)
- [Locais por feature](#locais-por-feature)
- [Managed settings (MDM/policy)](#managed-settings-mdmpolicy)
- [JSON Schema](#json-schema)
- [Settings disponíveis (alfabético)](#settings-disponíveis-alfabético)
- [Global config (`~/.claude.json`)](#global-config-claudejson)
- [Worktree](#worktree)
- [Permissions](#permissions)
- [Sandbox](#sandbox)
- [Attribution](#attribution)
- [File suggestion script](#file-suggestion-script)
- [Hooks-related keys](#hooks-related-keys)
- [policyHelper](#policyhelper)
- [Plugins (settings)](#plugins-settings)
- [Armadilhas](#armadilhas)

## Escopos e localização

| Escopo | Localização | Afeta | Compartilhável |
|---|---|---|---|
| Managed | Server-managed, plist/registry, `managed-settings.json` | Todos da máquina | Sim (deploy IT) |
| User | `~/.claude/` | Você, todos projetos | Não |
| Project | `.claude/` no repo | Time inteiro | Sim (commitar) |
| Local | `.claude/settings.local.json` | Você, neste repo | Não (gitignored) |

Windows: `~/.claude` = `%USERPROFILE%\.claude`.

## Precedência

Mais alta → mais baixa:

1. **Managed** (server-managed > MDM/OS-level > `managed-settings.d/*.json` + `managed-settings.json` > HKCU). **Uma única fonte managed é usada — não merge entre tiers**
2. **CLI args** (incl. `--settings <file-or-json>`)
3. Local project (`.claude/settings.local.json`)
4. Shared project (`.claude/settings.json`)
5. User (`~/.claude/settings.json`)

**Arrays** (ex `permissions.allow`, `sandbox.filesystem.allowWrite`) **merge por concat + dedup** entre escopos; **scalars override**.

## Locais por feature

| Feature | User | Project | Local |
|---|---|---|---|
| Settings | `~/.claude/settings.json` | `.claude/settings.json` | `.claude/settings.local.json` |
| Subagents | `~/.claude/agents/` | `.claude/agents/` | None |
| MCP servers | `~/.claude.json` | `.mcp.json` | `~/.claude.json` (per-project) |
| Plugins | `~/.claude/settings.json` | `.claude/settings.json` | `.claude/settings.local.json` |
| CLAUDE.md | `~/.claude/CLAUDE.md` | `CLAUDE.md` ou `.claude/CLAUDE.md` | `CLAUDE.local.md` |

## Managed settings (MDM/policy)

**Server-managed** via Claude.ai admin console.

**MDM/OS-level**:
- macOS: domínio `com.anthropic.claudecode` (managed prefs plist)
- Windows HKLM: `HKLM\SOFTWARE\Policies\ClaudeCode\Settings` (REG_SZ/REG_EXPAND_SZ com JSON)
- Windows HKCU: `HKCU\SOFTWARE\Policies\ClaudeCode` (menor prioridade policy)

**File-based**:
- macOS: `/Library/Application Support/ClaudeCode/`
- Linux/WSL: `/etc/claude-code/`
- Windows: `C:\Program Files\ClaudeCode\`

**Drop-in `managed-settings.d/`**: ordem alfabética; arrays concat+dedup; objects deep-merge; later overrides scalars; arquivos `.` ignorados. Legacy `C:\ProgramData\ClaudeCode\managed-settings.json` removido em v2.1.75.

Outras configs em `~/.claude.json` (OAuth, MCP user/local, per-project state, caches). Project MCP em `.mcp.json`. Backups timestamped, mantém os 5 mais recentes.

## JSON Schema

```
https://json.schemastore.org/claude-code-settings.json
```

Adicione no topo do `settings.json` pra autocomplete/validação em VS Code/Cursor:

```json
{
  "$schema": "https://json.schemastore.org/claude-code-settings.json",
  ...
}
```

## Settings disponíveis (alfabético)

| Setting | Descrição |
|---|---|
| `agent` | Roda main thread como subagent nomeado (aplica system prompt, tools, model dele) |
| `allowedChannelPlugins` (managed) | Allowlist de channel plugins; requer `channelsEnabled:true` |
| `allowedHttpHookUrls` | Allowlist de URLs pra HTTP hooks (`*` wildcard, undefined=sem restrição, array vazio=bloqueia tudo) |
| `allowedMcpServers` (managed) | MCP allowlist; denylist tem precedência |
| `allowManagedHooksOnly` (managed) | Só hooks managed/SDK/force-enabled-plugin carregam |
| `allowManagedMcpServersOnly` (managed) | Idem pra MCP |
| `allowManagedPermissionRulesOnly` (managed) | Idem pra permission rules |
| `alwaysThinkingEnabled` | Habilita extended thinking by default |
| `apiKeyHelper` | Script sh retornando token enviado como `X-Api-Key` e `Authorization: Bearer`. TTL via `CLAUDE_CODE_API_KEY_HELPER_TTL_MS` |
| `attribution` | `{commit, pr}` strings pra git attribution |
| `autoMemoryDirectory` | Path absoluto ou `~/`-prefixed. **Só policy/user/--settings flag — NÃO project/local** (segurança: cloned repo poderia redirecionar) |
| `autoMemoryEnabled` | Default `true`; toggle via `/memory`; env `CLAUDE_CODE_DISABLE_AUTO_MEMORY` |
| `autoMode` | `{environment, allow, soft_deny, hard_deny}` arrays com literal `"$defaults"` pra inherit built-in |
| `autoScrollEnabled` | Default `true`; `/config → Auto-scroll` |
| `autoUpdatesChannel` | `"stable"` ou `"latest"` (default) |
| `availableModels` | Ex `["sonnet","haiku"]` |
| `awaySummaryEnabled` | Recap 1-line; env `CLAUDE_CODE_ENABLE_AWAY_SUMMARY` |
| `awsAuthRefresh`, `awsCredentialExport`, `gcpAuthRefresh` | Provider auth refresh scripts |
| `blockedMarketplaces` (managed) | Marketplace blocklist |
| `channelsEnabled` (managed) | — |
| `claudeMd` (managed only) | Conteúdo inline de CLAUDE.md |
| `claudeMdExcludes` | Glob patterns/absolute paths de CLAUDE.md a pular |
| `cleanupPeriodDays` | Default 30, min 1; `0` rejeitado. Controla cleanup de worktrees órfãos |
| `companyAnnouncements` | Array de anúncios startup (cycled random) |
| `defaultShell` | `"bash"` (default) ou `"powershell"` (requer `CLAUDE_CODE_USE_POWERSHELL_TOOL=1`) |
| `deniedMcpServers` (managed) | — |
| `disableAgentView` | Equivale a `CLAUDE_CODE_DISABLE_AGENT_VIEW=1` |
| `disableAllHooks` | — |
| `disableAutoMode` | `"disable"` remove `auto` do ciclo `Shift+Tab` |
| `disableDeepLinkRegistration` | `"disable"` previne registro do handler `claude-cli://` |
| `disabledMcpjsonServers`, `enabledMcpjsonServers` | — |
| `disableRemoteControl` | Requer v2.1.128+ |
| `disableSkillShellExecution` | Bloqueia `` !`...` `` em skills user/project/plugin |
| `editorMode` | `"normal"` ou `"vim"` |
| `effortLevel` | `"low"\|"medium"\|"high"\|"xhigh"`; `--effort` e `CLAUDE_CODE_EFFORT_LEVEL` override |
| `enableAllProjectMcpServers` | Auto-approve MCPs do `.mcp.json` |
| `env` | Env vars aplicadas toda sessão |
| `fastModePerSessionOptIn` | Requer `/fast` per session |
| `feedbackSurveyRate` | 0–1 |
| `fileSuggestion` | `{type:"command", command:"..."}` (stdin `{query}`, stdout newline-separated ≤15) |
| `forceLoginMethod` | `claudeai` ou `console` |
| `forceLoginOrgUUID` | UUID string ou array; array vazio fail-closed |
| `forceRemoteSettingsRefresh` (managed) | Bloqueia startup até remote managed fresh-fetched |
| `hooks` | — |
| `httpHookAllowedEnvVars` | Interseção per-hook |
| `includeCoAuthoredBy` | **Deprecated** → `attribution` |
| `includeGitInstructions` | Default `true`; `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS` override |
| `language` | Ex `"japanese"` |
| `maxSkillDescriptionChars` | Default `1536`; v2.1.105+ |
| `minimumVersion` | Floor pra auto-update/`claude update` |
| `model` | `--model`/`ANTHROPIC_MODEL` override |
| `modelOverrides` | Map Anthropic IDs → provider IDs (ex Bedrock ARNs) |
| `otelHeadersHelper` | OTEL headers dinâmicos; debounce `CLAUDE_CODE_OTEL_HEADERS_HELPER_DEBOUNCE_MS` |
| `outputStyle` | — |
| `parentSettingsBehavior` (managed) | `"first-wins"` (default) ou `"merge"`; v2.1.133+ |
| `permissions` | Objeto (ver seção dedicada) |
| `plansDirectory` | Default `~/.claude/plans` |
| `pluginTrustMessage` (managed) | — |
| `policyHelper` (managed, MDM/file only) | `{path, timeoutMs, refreshIntervalMs}`; v2.1.136+ |
| `preferredNotifChannel` | `"auto"\|"terminal_bell"\|"iterm2"\|"iterm2_with_bell"\|"kitty"\|"ghostty"\|"notifications_disabled"` |
| `prefersReducedMotion` | — |
| `prUrlTemplate` | Substitui `{host}{owner}{repo}{number}{url}` |
| `respectGitignore` | Default `true` |
| `showClearContextOnPlanAccept` | Default `false` |
| `showThinkingSummaries` | Default `false` interactive; -p/SDK sempre recebem |
| `showTurnDuration` | Default `true` |
| `skillListingBudgetFraction` | Default `0.01`; v2.1.105+ |
| `skillOverrides` | `{<skillName>: "on"\|"name-only"\|"user-invocable-only"\|"off"}`; v2.1.129+; não plugin skills |
| `skipWebFetchPreflight` | Pula hostname check pro `api.anthropic.com` |
| `spinnerTipsEnabled`, `spinnerTipsOverride`, `spinnerVerbs` | — |
| `sshConfigs` | Lê só de managed e user |
| `statusLine` | — |
| `strictKnownMarketplaces` (managed only) | Allowlist (ver tipos abaixo) |
| `syntaxHighlightingDisabled` | — |
| `teammateMode` | `auto`\|`in-process`\|`tmux` |
| `terminalProgressBarEnabled` | Default `true`; ConEmu, Ghostty 1.2.0+, iTerm2 3.6.6+ |
| `tui` | `"fullscreen"` ou `"default"`; env `CLAUDE_CODE_NO_FLICKER` |
| `useAutoModeDuringPlan` | Default `true` |
| `viewMode` | `"default"\|"verbose"\|"focus"` |
| `voice` | `{enabled, mode:"hold"\|"tap", autoSubmit}` |
| `voiceEnabled` | Legacy alias |
| `wslInheritsWindowsSettings` (Windows managed) | — |

## Global config (`~/.claude.json`)

**Não vai em settings.json — schema error se tentar**:

| Key | Descrição |
|---|---|
| `autoConnectIde` | Default `false`; env `CLAUDE_CODE_AUTO_CONNECT_IDE` |
| `autoInstallIdeExtension` | Default `true`; env `CLAUDE_CODE_IDE_SKIP_AUTO_INSTALL` |
| `externalEditorContext` | Prepende response anterior como context `#`-commented com `Ctrl+G` |
| `teammateDefaultModel` | Ex `"sonnet"` ou `null` |

Pré-v2.1.119 também armazenava: `autoScrollEnabled`, `editorMode`, `showTurnDuration`, `teammateMode`, `terminalProgressBarEnabled` aqui.

## Worktree

- `worktree.baseRef`: `"fresh"` (default; branches de `origin/<default>`) ou `"head"`
- `worktree.symlinkDirectories`: ex `["node_modules",".cache"]`
- `worktree.sparsePaths`: dirs de sparse-checkout

Gitignored files copiados via `.worktreeinclude` (não é setting).

## Permissions

| Key | Descrição |
|---|---|
| `allow` | Array de regras allow |
| `ask` | Array de regras confirm |
| `deny` | Array de regras deny (avaliado primeiro) |
| `additionalDirectories` | Working dirs extras |
| `defaultMode` | `default`/`acceptEdits`/`plan`/`auto`/`dontAsk`/`bypassPermissions` |
| `disableBypassPermissionsMode` | `"disable"` bloqueia `--dangerously-skip-permissions` |
| `skipDangerousModePermissionPrompt` | Ignorado em project `.claude/settings.json` |

**Sintaxe**: `Tool` ou `Tool(specifier)`. Ordem: **deny → ask → allow; primeiro match vence**.

Exemplos:
- `Bash` matcha todo Bash
- `Bash(npm run *)` prefix match
- `Read(./.env)` exact path
- `WebFetch(domain:example.com)` domain match

## Sandbox

`sandbox.*`:
- `enabled` (default `false`) — macOS, Linux, WSL2
- `failIfUnavailable` — exit se sandbox não inicia
- `autoAllowBashIfSandboxed` (default `true`)
- `excludedCommands` — rodam fora do sandbox
- `allowUnsandboxedCommands` (default `true`); `false` desabilita escape `dangerouslyDisableSandbox`
- `filesystem.allowWrite`, `denyWrite`, `denyRead`, `allowRead` — merge entre escopos; também merge com `Edit(...)`/`Read(...)` permission rules
- `filesystem.allowManagedReadPathsOnly` (managed)
- `network.allowUnixSockets` (macOS), `allowAllUnixSockets`, `allowLocalBinding` (macOS), `allowMachLookup` (macOS, `*` trailing), `allowedDomains` (`*.example.com`), `deniedDomains` (precedência, sempre merge), `allowManagedDomainsOnly` (managed), `httpProxyPort`, `socksProxyPort`
- `enableWeakerNestedSandbox` (Linux/WSL2 unprivileged Docker — **reduz segurança**)
- `enableWeakerNetworkIsolation` (macOS, pra `gh`/`gcloud`/`terraform` TLS)
- `bwrapPath`, `socatPath` (managed, Linux/WSL2)

**Prefixos sandbox path**:

| Prefix | Significado |
|---|---|
| `/` | Absolute |
| `~/` | Home-relative |
| `./` ou sem prefixo | Project root (project settings) ou `~/.claude` (user settings) |

Older `//path` pra absoluto ainda funciona. **Diferente das permission rules** de Read/Edit onde `//path`=absolute, `/path`=project-relative.

## Attribution

Default commit:
```
🤖 Generated with [Claude Code](https://claude.com/claude-code)

   Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>
```

Default PR:
```
🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

Override via `attribution: {commit: "...", pr: "..."}`.

## File suggestion script

Protocolo:
- Recebe JSON via stdin: `{"query": "src/comp"}`
- Stdout: paths newline-separated (≤15)
- Mesmas env vars de hooks, incl. `CLAUDE_PROJECT_DIR`

## Hooks-related keys

| Key | Tipo | Comportamento |
|---|---|---|
| `allowManagedHooksOnly` | managed | Bloqueia hooks user/project/plugin |
| `allowedHttpHookUrls` | array | Merge entre fontes |
| `httpHookAllowedEnvVars` | array | Interseção per-hook |

## policyHelper

Schema:
```json
{
  "path": "/path/to/helper",
  "timeoutMs": 5000,
  "refreshIntervalMs": 60000
}
```

`refreshIntervalMs`: 0=disable, senão ≥60000.

Helper outputs envelope:
```json
{
  "managedSettings": {"permissions": {"deny": ["Read(//etc/secrets/**)"]}},
  "claudeMd": "# Organization context\n...",
  "appendSystemPrompt": "Always cite the internal style guide."
}
```

Non-zero exit no startup → CLI recusa iniciar.

## Plugins (settings)

```json
{
  "enabledPlugins": {
    "formatter@acme-tools": true,
    "deployer@acme-tools": true,
    "analyzer@security-plugins": false
  },
  "extraKnownMarketplaces": {
    "acme-tools": {
      "source": {"source": "github", "repo": "acme-corp/claude-plugins"}
    }
  }
}
```

Project `enabledPlugins` override user; opt-out via `.claude/settings.local.json`. Managed force-enabled NÃO pode ser desabilitado.

**Marketplace source types** (`extraKnownMarketplaces[*].source.source`):
- `github` (campo `repo`)
- `git` (campo `url`)
- `directory` (campo `path`, dev only)
- `hostPattern` (regex)
- `settings` (inline com `name` e `plugins`)

Cada entry aceita `autoUpdate` Boolean opcional (official Anthropic marketplaces default `true`, others `false`).

**`strictKnownMarketplaces` source types** (managed only, exact match):
1. `github` — `repo` (required), `ref`, `path`
2. `git` — `url` (required), `ref`, `path`
3. `url` — `url` (required), `headers`. Só baixa `marketplace.json`; plugins via external sources
4. `npm` — `package` (scoped ok)
5. `file` — `path` (absolute pro marketplace.json)
6. `directory` — `path` (absolute pro dir com `.claude-plugin/marketplace.json`)
7. `hostPattern` — regex; host extraction: `github`→`github.com`, `git`/`url`→URL host; `npm`/`file`/`directory` não suportados
8. `pathPattern` — regex contra `path` de `file`/`directory`

Array vazio = lockdown. Undefined = sem restrições. Enforced **antes** de ops de network/filesystem, no add e install/update/refresh/auto-update.

## Armadilhas

- Validation warnings em fields recém-documentados podem ser false positive (schema publicado lag o CLI)
- Global config em `~/.claude.json` — adicionar essas keys no `settings.json` triggera schema error
- `autoMemoryDirectory` deliberadamente NÃO honrado em project/local (vetor de ataque)
- `policyHelper` DEVE pôr settings sob key `managedSettings`; bare settings object não aplica nada
- Permission rule `Bash(git diff *)` precisa **espaço antes do `*`** — sem ele, `Bash(git diff*)` matcha `git diff-index` também
- Verifique com `/status` (tab Status → "Setting sources"); mostra delivery channel managed em parens: `(remote)`, `(plist)`, `(HKLM)`, `(HKCU)`, `(file)`
- `ignorePatterns` **deprecated**; use `permissions.deny`

# Plugins e Marketplaces

**Snapshot da doc oficial**: 2026-05-17 · Fonte: https://code.claude.com/docs/en/discover-plugins

## Modelo de 2 passos

1. **Add marketplace** (registra catálogo)
2. **Install plugins** individualmente

## Marketplace oficial

`claude-plugins-official` — auto-disponível. Browse via `/plugin` tab Discover ou `claude.com/plugins`.

```
/plugin install <name>@claude-plugins-official
```

Submissão:
- Claude.ai: `claude.ai/settings/plugins/submit`
- Console: `platform.claude.com/plugins/submit`

## Categorias do marketplace oficial

### Code intelligence (LSPs — binário precisa estar em `$PATH`)

| Linguagem | Plugin | Binário |
|---|---|---|
| C/C++ | `clangd-lsp` | `clangd` |
| C# | `csharp-lsp` | `csharp-ls` |
| Go | `gopls-lsp` | `gopls` |
| Java | `jdtls-lsp` | `jdtls` |
| Kotlin | `kotlin-lsp` | `kotlin-language-server` |
| Lua | `lua-lsp` | `lua-language-server` |
| PHP | `php-lsp` | `intelephense` |
| Python | `pyright-lsp` | `pyright-langserver` |
| Rust | `rust-analyzer-lsp` | `rust-analyzer` |
| Swift | `swift-lsp` | `sourcekit-lsp` |
| TypeScript | `typescript-lsp` | `typescript-language-server` |

`Executable not found in $PATH` no tab Errors → instale o binário. `Ctrl+O` mostra diagnostics inline.

### Integration plugins (com MCP servers bundled)

`github`, `gitlab`, `atlassian` (Jira/Confluence), `asana`, `linear`, `notion`, `figma`, `vercel`, `firebase`, `supabase`, `slack`, `sentry`.

### Dev workflows

`commit-commands`, `pr-review-toolkit`, `agent-sdk-dev`, `plugin-dev`.

### Output styles

`explanatory-output-style`, `learning-output-style`.

## Demo marketplace

```
/plugin marketplace add anthropics/claude-code
```

## UI `/plugin`

Tabs (`Tab` / `Shift+Tab` pra cycle): **Discover**, **Installed**, **Marketplaces**, **Errors**.

## Escopos de instalação

- **User** (default) — todos seus projetos
- **Project** — `.claude/settings.json`, time
- **Local** — `.claude/settings.local.json`, só você no repo
- **Managed** — admins via managed settings; não pode modificar

## CLI install

```bash
/plugin install commit-commands@anthropics-claude-code
/plugin install plugin-name@marketplace-name

# Via binário (com escopo)
claude plugin install formatter@your-org --scope project
claude plugin uninstall formatter@your-org --scope project
```

**Ativar sem restart**: `/reload-plugins` — mostra count de plugins, skills, agents, hooks, plugin MCP servers, plugin LSP servers.

## Marketplace add

```bash
# GitHub owner/repo
/plugin marketplace add anthropics/claude-code

# URL completa
/plugin marketplace add https://gitlab.com/company/plugins.git
/plugin marketplace add [email protected]:company/plugins.git

# Branch/tag
/plugin marketplace add https://gitlab.com/company/plugins.git#v1.0.0

# Local dir
/plugin marketplace add ./my-marketplace
/plugin marketplace add ./path/to/marketplace.json

# Remote marketplace.json
/plugin marketplace add https://example.com/marketplace.json
```

Atalho: `/plugin market`. Remove: `rm`.

## Management

```bash
/plugin disable plugin-name@marketplace-name
/plugin enable plugin-name@marketplace-name
/plugin uninstall plugin-name@marketplace-name

/plugin marketplace list
/plugin marketplace update marketplace-name
/plugin marketplace remove marketplace-name   # uninstalla todos plugins dele

/reload-plugins
```

## Auto-update

- **Official marketplaces**: default **ON**
- **Third-party/local**: default **OFF**

Toggle em `/plugin` → Marketplaces → Enable/Disable auto-update.

Env vars:
- `DISABLE_AUTOUPDATER=1` desabilita tudo
- `FORCE_AUTOUPDATE_PLUGINS=1` + `DISABLE_AUTOUPDATER=1` mantém só plugin updates:

```bash
export DISABLE_AUTOUPDATER=1
export FORCE_AUTOUPDATE_PLUGINS=1
```

## Team marketplaces (em `.claude/settings.json`)

```json
{
  "extraKnownMarketplaces": {
    "my-team-tools": {
      "source": {"source": "github", "repo": "your-org/claude-plugins"}
    }
  }
}
```

**Estrutura requerida**: repos GitHub precisam de `.claude-plugin/marketplace.json`.

## Troubleshooting

- `/plugin` não reconhecido → precisa v1.0.33+. Update via `brew upgrade claude-code`, `npm update -g @anthropic-ai/claude-code`, ou native installer. Restart terminal.
- Plugin skills não aparecem → `rm -rf ~/.claude/plugins/cache`, restart, reinstale.
- Files não encontrados após install: plugins são copiados pro cache; paths referenciando files fora do plugin dir **não funcionam**.
- Language server alta memória (rust-analyzer, pyright em projetos grandes) → `/plugin disable <plugin-name>`.

## Segurança

Plugins/marketplaces executam **código arbitrário** com privilégios do usuário. Anthropic não controla MCP servers/files dentro de plugins. Use `strictKnownMarketplaces` (managed settings) pra restringir em ambientes corp.

## Unike — install bundle padrão

```bash
# Plugins Anthropic oficiais que usamos
/plugin install commit-commands@claude-plugins-official
/plugin install pr-review-toolkit@claude-plugins-official
/plugin install typescript-lsp@claude-plugins-official
/plugin install python-lsp@claude-plugins-official

# Marketplace privado Unike (quando publicado)
/plugin marketplace add unike-tech/claude-plugins
/plugin install unike-deploy@unike-tech
/plugin install unike-aira@unike-tech
```

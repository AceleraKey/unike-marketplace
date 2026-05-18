# Memory e Context — CLAUDE.md, auto memory, imports

**Snapshot da doc oficial**: 2026-05-17 · Fonte: https://code.claude.com/docs/en/memory

## CLAUDE.md vs Auto memory

|  | CLAUDE.md | Auto memory |
|---|---|---|
| Writer | Você | Claude |
| Contents | Instruções/rules | Learnings/patterns |
| Scope | Project, user, ou org | Per repository, shared across worktrees |
| Loaded em | Toda sessão | Toda sessão (primeiras 200 linhas ou 25KB) |
| Use pra | Coding standards, workflows, architecture | Build commands, debug insights, preferences |

**Ambos** entregues como **user message após system prompt** — context, **não enforced config**. Pra enforce, use **hooks** ou **`--append-system-prompt`**.

## CLAUDE.md — localizações (load order broadest → most specific)

| Scope | Localização | Função |
|---|---|---|
| Managed policy | macOS: `/Library/Application Support/ClaudeCode/CLAUDE.md`; Linux/WSL: `/etc/claude-code/CLAUDE.md`; Windows: `C:\Program Files\ClaudeCode\CLAUDE.md` | Org-wide |
| User | `~/.claude/CLAUDE.md` | Pessoal entre projetos |
| Project | `./CLAUDE.md` ou `./.claude/CLAUDE.md` | Time via VCS |
| Local | `./CLAUDE.local.md` | Pessoal por projeto (add `.gitignore`) |

CLAUDE.md/CLAUDE.local.md em dirs **acima** do working dir carregam **fully no launch**. Subdirectory files carregam **on-demand** quando Claude lê arquivos nesses dirs.

## `/init` command

Gera CLAUDE.md inicial analisando codebase. Se existe, sugere melhorias.

`CLAUDE_CODE_NEW_INIT=1` ativa fluxo interativo multi-phase (CLAUDE.md + skills + hooks setup, subagent exploration, follow-up questions, proposal revisável).

## Writing guidance

- **Size**: target **<200 linhas** por arquivo. Maior reduz adesão.
- **Structure**: markdown headers + bullets.
- **Specificity**: "Use 2-space indentation" > "Format code properly"; "Run `npm test` before committing" > "Test your changes"; "API handlers live in `src/api/handlers/`" > "Keep files organized".
- **Consistency**: conflicting rules → Claude **escolhe uma arbitrariamente**.

## Imports (`@path/to/import`)

- Relative paths resolvem **ao file que contém o import** (NÃO working dir)
- Absolute paths permitidos
- Recursive imports permitidos, **max depth 5 hops**
- Imported files carregam **AT LAUNCH** no contexto (não salva tokens, só organiza)
- First-time external imports mostram approval dialog; decline → fica disabled, dialog não reaparece

```markdown
See @README for project overview and @package.json for available npm commands.

# Additional Instructions
- git workflow @docs/git-instructions.md
```

**Cross-worktree pessoal**:
```markdown
- @~/.claude/my-project-instructions.md
```

## AGENTS.md

Claude Code lê **CLAUDE.md, NÃO AGENTS.md**. Workaround:

```markdown
@AGENTS.md

## Claude Code

Use plan mode for changes under `src/billing/`.
```

Ou symlink (Windows precisa Admin/Developer Mode — use `@AGENTS.md` import lá):
```bash
ln -s AGENTS.md CLAUDE.md
```

`/init` lê `AGENTS.md`, `.cursorrules`, `.windsurfrules` existentes.

## Como CLAUDE.md files carregam

Walks up a árvore de diretórios do cwd. **Todos discovered são concatenados** (não overriding). Root → cwd; dentro de cada dir, `CLAUDE.local.md` **depois** de `CLAUDE.md`. Subdirectory files lazy-load.

**Block-level HTML comments** `<!-- maintainer notes -->` são **stripped** antes da injection (preservados dentro de code blocks e visíveis ao ler file via Read tool).

## Load de additional directories

`--add-dir` **não carrega** CLAUDE.md por default. Habilite:

```bash
CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1 claude --add-dir ../shared-config
```

Carrega `CLAUDE.md`, `.claude/CLAUDE.md`, `.claude/rules/*.md`, `CLAUDE.local.md` (último skipped se `local` excluído de `--setting-sources`).

## `.claude/rules/` directory

Instruções modulares. Todos `.md` discovered recursively. Rules **sem** `paths` frontmatter carregam no launch (priority igual a `.claude/CLAUDE.md`).

Estrutura:
```
your-project/
├── .claude/
│   ├── CLAUDE.md
│   └── rules/
│       ├── code-style.md
│       ├── testing.md
│       └── security.md
```

## Path-specific rules (YAML `paths`)

```markdown
---
paths:
  - "src/api/**/*.ts"
---

# API Development Rules

- All API endpoints must include input validation
- Use the standard error response format
- Include OpenAPI documentation comments
```

Glob patterns:

| Pattern | Matcha |
|---|---|
| `**/*.ts` | All TS files anywhere |
| `src/**/*` | All files under src/ |
| `*.md` | Markdown na project root |
| `src/components/*.tsx` | React components no dir |

Multiple patterns + brace expansion:
```yaml
paths:
  - "src/**/*.{ts,tsx}"
  - "lib/**/*.ts"
  - "tests/**/*.test.ts"
```

**Path-scoped rules** trigger quando Claude **lê arquivos matching** o pattern, não em todo tool use.

## Symlinks em `.claude/rules/`

Suportados e resolvidos. Circular symlinks tratados graciosamente.

```bash
ln -s ~/shared-claude-rules .claude/rules/shared
ln -s ~/company-standards/security.md .claude/rules/security.md
```

## User-level rules

`~/.claude/rules/` aplicam a TODO projeto; carregam ANTES de project rules (project = higher priority).

## Managed CLAUDE.md

Org-wide, **NÃO PODE ser excluído**. Localizações iguais ao managed policy table acima. Deploy via MDM, Group Policy, Ansible.

### `claudeMd` key em managed-settings.json (inline CLAUDE.md)

```json
{
  "claudeMd": "Always run `make lint` before committing.\nNever push directly to main."
}
```

**Honrado SÓ em managed/policy settings**. Carrega **antes** de user e project CLAUDE.md.

### Concern → Configure em

| Concern | Onde |
|---|---|
| Block tools/commands/paths | Managed `permissions.deny` |
| Sandbox isolation | Managed `sandbox.enabled` |
| Env vars & API provider | Managed `env` |
| Auth method & org lock | Managed `forceLoginMethod`, `forceLoginOrgUUID` |
| Code style guidelines | Managed CLAUDE.md |
| Compliance reminders | Managed CLAUDE.md |
| Behavioral instructions | Managed CLAUDE.md |

## `claudeMdExcludes`

Settings layer, glob/absolute patterns contra absolute paths. Arrays merge entre layers. **Managed policy CLAUDE.md NÃO pode ser excluído**.

```json
{
  "claudeMdExcludes": [
    "**/monorepo/CLAUDE.md",
    "/home/user/monorepo/other-team/.claude/rules/**"
  ]
}
```

## Auto memory

Requer **v2.1.59+**. Default **ON**. Toggle via `/memory` ou:

```json
{ "autoMemoryEnabled": false }
```

Env: `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`.

### Localização

`~/.claude/projects/<project>/memory/`. `<project>` derivado de git repo (worktrees compartilham). Fora git, project root.

Custom path:
```json
{ "autoMemoryDirectory": "~/my-custom-memory-dir" }
```

**Absoluto ou `~/`-prefixed**. Aceito SÓ de policy/user/`--settings` flag — **NÃO project/local** (segurança).

### Estrutura

```
~/.claude/projects/<project>/memory/
├── MEMORY.md          # Concise index, loaded into every session
├── debugging.md       # Detailed notes
├── api-conventions.md
└── ...
```

### Loading rule

**Primeiras 200 linhas ou 25KB** de MEMORY.md carregadas no start (o que vier primeiro). Além: não carregado no session start.

**CLAUDE.md files carregam fully** regardless of length.

**Topic files** lazy-loaded on demand.

Memory é **machine-local** — não shared entre máquinas/cloud envs.

### UI signals

"Writing memory" / "Recalled memory" indicators mostram active read/write.

### `/memory` command

Lista todos CLAUDE.md, CLAUDE.local.md, rules files loaded na sessão. Toggla auto memory. Abre auto memory folder.

## Troubleshooting

- Claude não seguindo CLAUDE.md → `/memory` pra verificar loaded; make specific; check conflicts. Pra must-run instructions, **use hooks**. Pra system-prompt-level, use `--append-system-prompt`
- **`InstructionsLoaded` hook**: loga exactly quais instruction files loaded, when, why
- Files >200 linhas reduzem adesão — use path-scoped rules ou trim
- **Após `/compact`**: project-root CLAUDE.md sobrevive (re-read do disco + re-injected). Nested subdirectory CLAUDE.md **NÃO re-injected** automaticamente — recarrega quando Claude lê file no subdir de novo. Conversation-only instructions **não sobrevivem** compaction

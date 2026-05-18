# Slash Commands — Referência completa

**Snapshot da doc oficial**: 2026-05-17 · Fonte: https://code.claude.com/docs/en/slash-commands

## Índice
- [Categorias](#categorias)
- [Built-in (canônicos)](#built-in-canônicos)
- [Bundled skills](#bundled-skills)
- [Custom commands e skills](#custom-commands-e-skills)
- [Frontmatter (skills/commands)](#frontmatter-skillscommands)
- [Argumentos dinâmicos](#argumentos-dinâmicos)
- [Contexto dinâmico (bash + file refs)](#contexto-dinâmico-bash--file-refs)
- [MCP prompts como slash](#mcp-prompts-como-slash)
- [Deprecations](#deprecations)

## Categorias

1. **Built-in** — codificados no CLI (~55+)
2. **Bundled skills** — distribuídos com o Claude Code, mesmo mecanismo das skills de usuário
3. **User skills/commands** — em `.claude/skills/<nome>/SKILL.md` ou `.claude/commands/<nome>.md`
4. **Plugin commands** — `/plugin-name:command-name` ou só `/command-name` se não conflitar
5. **MCP prompts** — `/mcp__<servidor>__<prompt>`

## Built-in (canônicos)

| Comando | Função |
|---|---|
| `/add-dir <path>` | Adicionar diretório de trabalho |
| `/agents` | Gerenciar configurações de agents |
| `/branch [name]` (alias `/fork`) | Bifurcar conversa em nova sessão (renomeado de `/fork` em v2.1.77) |
| `/btw <pergunta>` | Pergunta paralela sem entrar no histórico |
| `/chrome` | Configurar integração Chrome |
| `/clear` (aliases `/reset`, `/new`) | Limpar conversa |
| `/color [color\|default]` | Cor do prompt bar |
| `/compact [instruções]` | Compactar conversa com foco opcional |
| `/config` (alias `/settings`) | Abrir Settings |
| `/context` | Visualizar uso de contexto |
| `/copy [N]` | Copiar resposta da assistant pro clipboard; `w` escreve em arquivo |
| `/cost` | Estatísticas de tokens |
| `/desktop` (alias `/app`) | Continuar no app Desktop |
| `/diff` | Diff viewer interativo dos uncommitted |
| `/doctor` | Diagnóstico de saúde da instalação |
| `/effort [low\|medium\|high\|max\|auto]` | Set effort level (`max` requer Opus 4.6) |
| `/exit` (alias `/quit`) | Sair do REPL |
| `/export [filename]` | Exportar conversa pra arquivo/clipboard |
| `/extra-usage` | Configurar uso extra de rate limits |
| `/fast [on\|off]` | Toggle fast mode |
| `/feedback` (alias `/bug`) | Enviar feedback |
| `/help` | Ajuda |
| `/hooks` | Browser read-only dos hooks configurados |
| `/ide` | Gerenciar integrações IDE |
| `/init` | Inicializar CLAUDE.md. `CLAUDE_CODE_NEW_INIT=true` ativa fluxo interativo |
| `/insights` | Relatório de análise da sessão |
| `/install-github-app` | Setup GitHub Actions app |
| `/install-slack-app` | Instalar Slack app |
| `/keybindings` | Abrir config de keybindings |
| `/login` | Trocar contas Anthropic |
| `/logout` | Sair |
| `/mcp` | Gerenciar servidores MCP e OAuth |
| `/memory` | Editar CLAUDE.md, toggle auto-memory |
| `/mobile` (aliases `/ios`, `/android`) | QR code pro app mobile |
| `/model [model]` | Selecionar modelo (setas pra effort) |
| `/passes` | Compartilhar free week |
| `/permissions` (alias `/allowed-tools`) | Ver/atualizar permissões |
| `/plan [descrição]` | Entrar em plan mode |
| `/plugin` | Gerenciar plugins |
| `/pr-comments [PR]` | Buscar comments de PR do GitHub |
| `/privacy-settings` | Pro/Max apenas |
| `/release-notes` | Ver changelog |
| `/reload-plugins` | Recarregar plugins ativos |
| `/remote-control` (alias `/rc`) | Controle remoto via claude.ai |
| `/remote-env` | Configurar env remoto default |
| `/rename [nome]` | Renomear sessão |
| `/review` | **DEPRECATED** — instale plugin `code-review` |
| `/rewind` (alias `/checkpoint`) | Rewind de conversa e/ou código |
| `/sandbox` | Toggle sandbox mode |
| `/schedule [descrição]` | Criar/gerenciar tasks agendadas |
| `/security-review` | Analisar branch para vulnerabilidades |
| `/skills` | Listar skills disponíveis |
| `/stats` | Uso diário, sessões, streaks |
| `/status` | Versão, modelo, conta |
| `/statusline` | Configurar status line |
| `/tasks` | Tasks em background |
| `/terminal-setup` | Configurar keybindings do terminal |
| `/theme` | Trocar tema de cores |
| `/vim` | Toggle Vim/Normal modes |
| `/voice` | Push-to-talk voice dictation |

## Bundled skills

`/batch`, `/claude-api`, `/debug`, `/loop`, `/simplify`.

`/loop [intervalo] <prompt>` — roda o prompt repetidamente.

## Custom commands e skills

Hoje **skills é o padrão recomendado**. Commands é legacy mas funciona.

| Abordagem | Localização | Status |
|---|---|---|
| Skills (recomendado) | `.claude/skills/<nome>/SKILL.md` | Padrão atual |
| Commands legacy | `.claude/commands/<nome>.md` | Ainda funciona |

**Conflito de nome**: se uma skill e um command têm o mesmo nome, **skill vence**.

## Frontmatter (skills/commands)

| Campo | Função | Default |
|---|---|---|
| `name` | Nome do comando (vira `/name`) | Nome do diretório |
| `description` | Descrição breve (Claude usa pra autoinvocar) | Primeiro parágrafo |
| `argument-hint` | Hint de autocompletar | Nenhum |
| `allowed-tools` | Tools usáveis sem permissão | Herda |
| `model` | Modelo específico | Herda |
| `disable-model-invocation` | Se true, só usuário invoca | false |
| `user-invocable` | Se false, esconde do menu `/` | true |
| `context` | `fork` roda em subagent isolado | Nenhum |
| `agent` | Tipo de agent quando `context: fork` | `general-purpose` |
| `hooks` | Hooks PreToolUse/PostToolUse/Stop com escopo da skill | Nenhum |

## Argumentos dinâmicos

- **Todos**: `$ARGUMENTS` — ex `/fix-issue 123` → `$ARGUMENTS = "123"`
- **Indexados**: `$0`, `$1`, etc. — ex `/review-pr 456 high` → `$0="456"`, `$1="high"`
- Envolva valores multi-palavra em aspas pra passar como argumento único

## Contexto dinâmico (bash + file refs)

**Execução shell antes do prompt** (precisa do comando em `allowed-tools`):
```
!`git status`
```

**Referência de arquivo** (inlinea conteúdo):
```
@src/utils/helpers.js
```

### Exemplo completo — custom command com bash inline

```markdown
---
name: commit
description: Cria commit Git com contexto
allowed-tools: Bash(git *)
---

## Contexto
- Status: !`git status`
- Diff: !`git diff HEAD`
- Branch atual: !`git branch --show-current`
- Últimos commits: !`git log --oneline -5`

## Tarefa
Com base no que está acima, crie um único commit Git seguindo Conventional Commits.
```

## MCP prompts como slash

| Padrão de permissão | Match |
|---|---|
| `mcp__github` | Servidor inteiro |
| `mcp__github__*` | Wildcard de todas as tools |
| `mcp__github__get_issue` | Tool específica |

Invocação como slash: `/mcp__<servidor>__<prompt>`.

## Deprecations

- `/review` → substituído pelo plugin `code-review`
- `/output-style` → deprecated desde v2.1.73
- `/fork` → renomeado pra `/branch` (alias ainda funciona, v2.1.77)

# Keyboard Shortcuts

**Snapshot da doc oficial**: 2026-05-17
**Fontes**: https://code.claude.com/docs/en/overview, /vs-code

## REPL (terminal)

| Tecla | Ação |
|---|---|
| `Esc` | Interrompe geração atual / fecha menu |
| `Esc` `Esc` | Edita última mensagem do usuário |
| `Ctrl+R` | Verbose mode toggle |
| `Ctrl+L` | Limpa tela (mantém histórico de contexto) |
| `Ctrl+C` | Sai do REPL (com confirmação) |
| `Ctrl+D` | EOF / sai |
| `Shift+Enter` | Nova linha sem submeter |
| `Tab` | Autocompletar comando/arquivo |
| `Shift+Tab` | Cicla permission modes (default → acceptEdits → plan → auto → bypassPermissions [se habilitado]) |
| `↑` / `↓` | Navega histórico de prompts |
| `Ctrl+O` | Expande/colapsa thinking blocks (com extended thinking ativo) |
| `Ctrl+G` | Pré-popula prompt com response anterior como `#`-commented (precisa `externalEditorContext`) |

## Prefixos especiais no input

| Prefixo | Função |
|---|---|
| `/` | Slash command |
| `!` | Bash inline (executa antes de enviar ao Claude) |
| `#` | Comentário (não vai pro Claude) |
| `@` | Referência a arquivo/diretório (inlinea conteúdo) |

## VS Code Extension

| Comando | Shortcut | Quando |
|---|---|---|
| Focus Input | `Cmd+Esc` / `Ctrl+Esc` | Toggle editor ↔ Claude |
| Open in New Tab | `Cmd+Shift+Esc` / `Ctrl+Shift+Esc` | Nova conversa como tab |
| New Conversation | `Cmd+N` / `Ctrl+N` | Claude focused + setting habilitado |
| Reopen Closed Session | `Cmd+Shift+T` / `Ctrl+Shift+T` | — |
| Insert @-Mention | `Option+K` / `Alt+K` | Editor focused |

## Plan mode

| Tecla | Ação |
|---|---|
| `Shift+Tab` (após `/plan`) | Cicla pra próximo permission mode |
| `Esc` | Sai do plan mode |

## Vim mode (`/vim`)

Quando ativo:

| Modo | Como entrar |
|---|---|
| Normal | `Esc` |
| Insert | `i`, `a`, `o`, `O`, etc. |
| Visual | `v`, `V` |

Comandos Vim básicos (`h`/`j`/`k`/`l`, `w`/`b`, `dd`, `yy`, `p`, etc.) funcionam no input box.

## Voice (`/voice`)

| Modo | Comportamento |
|---|---|
| `hold` | Segura tecla pra gravar |
| `tap` | Tap pra começar, tap pra parar |

Tecla customizável via `voice.activationKey` (default plataform-specific).

## Anotações sistêmicas

- macOS Tahoe+ pode interceptar `Cmd+Esc` (Game Overlay). System Settings → Keyboard → Keyboard Shortcuts → Game Controllers → desmarque. Ou rebind no VS Code.
- `Cmd+G` no macOS conflita com "Find Next" do Finder em alguns contextos — use Karabiner pra rebind se for problema
- iTerm2 + Claude Code: `Cmd+K` em iTerm limpa o terminal antes do Claude processar — desabilite no iTerm Profiles → Keys

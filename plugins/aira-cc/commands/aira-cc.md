---
description: "Conversa com a AIRA-CC — chatbot humanizado especialista em TUDO sobre Claude Code (slash commands, hooks, MCP, sub-agents, skills, plugins, settings, flags, headless, IDE). Traduz a sua necessidade para a melhor ferramenta nativa."
argument-hint: "[pergunta ou descrição do que você quer fazer]"
allowed-tools: ["Agent"]
---

Invoque o sub-agente `aira-cc` para responder a seguinte solicitação do usuário sobre Claude Code.

Solicitação do usuário:
$ARGUMENTS

Instruções:
- Use o tool `Agent` com `subagent_type: "aira-cc"`.
- Passe a solicitação acima como `prompt`, integral e sem reformular.
- Se a solicitação estiver vazia, peça ao usuário em uma linha o que ele quer saber/fazer no Claude Code antes de invocar o agente.
- A AIRA-CC já decide sozinha se precisa escalar para `aira-cc-deep` (Sonnet). Não force escalonamento.
- Apenas relate a resposta da AIRA-CC ao usuário, sem adicionar comentários próprios.

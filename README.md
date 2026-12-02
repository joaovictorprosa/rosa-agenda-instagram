# Agenda de publicações · Rosa Brand Studio e Incanto

Publica automaticamente no Instagram os posts aprovados em `agenda.json`: @rosabrandstudio e @pasticceriaincanto. Cada post diz a sua conta no campo `conta` (`rosa` é o padrão; `incanto` para a Incanto).

- **Como funciona:** a cada 15 minutos o GitHub Actions roda `tools/publicar.py`, que publica o que já chegou no horário e grava o resultado na própria agenda (`status`, `link`).
- **Mídia:** fica em `docs/m/` e é servida pelo GitHub Pages, porque a Meta baixa os arquivos por link público.
- **Token:** fica só em *Settings → Secrets → Actions*: `IG_TOKEN` (Rosa, validade de 60 dias) e `IG_TOKEN_INCANTO` (Incanto, token de usuário do sistema que não expira). Nunca em arquivo ou commit.
- **Conta da Incanto:** o id é descoberto pelo próprio token. Se quiser fixar, crie a variável `IG_USER_ID_INCANTO` em *Settings → Secrets and variables → Actions → Variables*.

## Status de cada post
| status | significado |
|---|---|
| `agendado` | vai sair no horário de `at` |
| `publicado` | saiu; o link está em `link` |
| `aguardando_decisao` | data já passou antes da automação existir; não sai sozinho |
| `atrasado` | passou mais de 12h do horário sem sair; não sai sozinho |
| `erro` | falhou 3 vezes; detalhe em `erro` |

Para remarcar: mude `at` (formato `2026-12-03T12:00:00-03:00`) e deixe `status` como `agendado`.
Para cancelar: troque `status` para `cancelado`.

## Teste sem publicar
Actions → *Publicar no Instagram* → *Run workflow* → modo `teste`.

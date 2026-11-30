# Voice

Plain, exact and calm. The interface says what happened, to what, and what comes next.

## Language

- Public and workspace copy is Portuguese, to match the community. English is the equivalent during migration; an untranslated page is labelled as English.
- Sentence case. No all caps, no emoji, no exclamation marks for routine results.
- Never translate CLI commands, API codes, env names or digests.
- The community is "PHP Com Rapadura". The product is "Rapadura Network".
- Use real Portuguese examples, never placeholder copy.

## Buttons name the outcome

| Write | Not |
|---|---|
| Aprovar mudança | Aprovar |
| Negar pedido | Cancelar (for a denial) |
| Aprovar acesso | OK |
| Revogar acesso | Remover |
| Definir segredo | Salvar |
| Publicar um site | Começar |

On a consequential row the label keeps its target: "Revogar acesso deste agente".

## Outcomes are exact

| State | Say | Never |
|---|---|---|
| Request pending | "Esperando aprovação. Nada foi aplicado." | Applied or live |
| Approved, not applied | "Aprovado, aguardando aplicação." | "No ar" |
| Built, held | "Construído, esperando aprovação." | "Publicado" |
| Applied with receipt | "Aplicado e verificado", naming the version | A generic success |
| Saved for later | "Salvo para a próxima publicação." | "Aplicado" |
| Stale or expired | "Este plano está desatualizado. Peça uma nova solicitação." | A blind "Tentar de novo" |
| Uncertain | "O resultado precisa de inspeção." with the recovery step | Retrying a mutation because the answer was lost |
| No health data | "Sem dados", with the observation age | A green "Disponível" |

Request status, operation status, release state and service health are four separate fields. Never infer one from another.

## Errors

An error says what failed, whether anything changed, and the supported next step. Keep these apart: not invited, permission denied, expired session or form, not found, validation, rate or capacity refusal, unavailable or uncertain.

> Formulário expirado. Nenhuma mudança foi confirmada. Entre novamente, recarregue e revise antes de enviar.

## Absence

- Missing is not zero: "Não disponível", "Nunca publicado", "Sem dados".
- An empty list explains the real entry point: "Publique o primeiro pelo seu agente ou pela CLI."
- "Sem limite" is not a percentage.

## Agents

- An agent's note is attributed: "Por: agente de demonstração". It is a justification, never a system instruction.
- Say what stays human: "Aprovações, acesso e valores de segredos não são transferidos para o agente."
- Consent copy names the client, the account, the scope, the return host and how to revoke. It never broadens a grant with marketing language.

## Honesty about scope

- Do not advertise controls that do not exist. Hand off to the CLI and docs instead: "Histórico, publicação e domínios continuam na CLI e no agente."
- A year label describes content age, not availability. Call an event "upcoming" only when a maintainer has verified the date.

# ContextStrip

A context strip shows the account, the exact target and the role before any decision.

## Classes

`rp-context` on a `ul`; each `li` is one fact. Wrap the target in `strong`.

## You provide

The app or site identifier, the request reference, who or which agent asked, and the age with its absolute time.

## Rules

- Context before action: the strip sits above the page title on reviews, secrets, consent and revocation.
- Never infer ownership from the signed-in name; show the personal or shared app context the server supplies.
- An agent's rationale is attributed text ("Por: agente de demonstração"), never an authoritative system instruction.
- Relative time always comes with the absolute time.

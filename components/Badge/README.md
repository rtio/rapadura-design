# Badge

A badge is a short status word, with an optional symbol, that never relies on colour.

## Classes

| Class | Meaning |
|---|---|
| `rp-badge` | Neutral or unknown: registration state, "Sem dados". |
| `rp-badge--warning` | Attention or waiting: pending, approved but not applied, queued. |
| `rp-badge--success` | An applied result confirmed by a receipt. Nothing else. |
| `rp-badge--error` | Failed, denied, destructive. |
| `rp-badge--info` | Information: running, in progress. |
| `rp-badge__symbol` | The optional glyph, `aria-hidden="true"`: ✓ ◷ ! i ? |

## Rules

- The word carries the meaning; the tone and symbol support it.
- `pending`, `approved` and `queued` share the attention tone but keep their own labels. Never collapse them into "success".
- A category is not health. A site that is registered and active gets a neutral badge, not a green one.
- Unknown is never green: "Sem dados", "Sem verificação configurada".
- Sentence case, weight 500, 0.8rem. No all caps. Not interactive.

# Button

A button changes state; its label names the outcome with a plain verb.

## When to use

- One primary button per section. Everything else is `secondary` or `plain`.
- A button changes something. If it only navigates, use an anchor with the same classes (`<a class="rp-button">`) or a Link.
- `danger` is for destructive, immediate actions (revoke, remove). It sits after an explicit cancel.

## Classes

| Class | Use |
|---|---|
| `rp-button` | Primary: `rp-action-fill` with `rp-action-text`. |
| `rp-button--secondary` | Outline in `rp-border-control`, fills with `rp-surface-raised` on hover. |
| `rp-button--plain` | No fill or border until hovered. Cancel, dismiss. |
| `rp-button--danger` | `rp-error-text` on `rp-error-surface`; inverts on hover. |
| `rp-button--quiet` | Marketing ground only: cane text with an inset hairline. |
| `rp-button--inverse` | On `rp-surface-inverse` only: molasses fill, cane text. |
| `rp-button--compact` | 36px, for row actions in a compact data region and the copy action in a code bar. Inside `data-density="compact"` every button takes this size. |
| `rp-actions` | The row that holds buttons, 12px apart, wrapping. |
| `rp-actions--stack-phone` | Modifier on `rp-actions` that stacks landing hero buttons at full width at 40rem and below. |

## States

Default, hover, active, focus-visible, disabled (`disabled` or `aria-disabled="true"`), busy (`aria-busy="true"`).

## You provide

The label, the `type`, and for a disabled button the reason, in text next to it and linked with `aria-describedby`.

## Rules

- The label is the outcome: "Aprovar mudança", "Negar pedido", "Revogar acesso". Never a bare "Approve", "Remove" or "Retry" on a consequential row.
- Text on caramel is always `rp-action-text` (6.40:1). Never white (2.61:1).
- Show busy only while real work is in flight, and prevent a duplicate submission.
- 44px tall; 36px only as `rp-button--compact`, never for a page's primary action. Label weight 600 at 0.95rem; never below 0.875rem.

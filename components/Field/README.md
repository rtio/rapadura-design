# Field

A field ties a visible label, an optional hint and an optional error to one native control.

## Classes

| Class | Element |
|---|---|
| `rp-field` | The wrapper; max width 30rem, full width on narrow forms. |
| `rp-field__label` | The `label`, weight 500, always visible. |
| `rp-input` | A native `input`, `select` or `textarea`. `rp-input--mono` for keys and identifiers. |
| `rp-field__hint` | Help text, linked with `aria-describedby`. |
| `rp-field__error` | Error text, linked with `aria-describedby`; the control gets `aria-invalid="true"`. |

## States

Empty, filled, focus, invalid, read-only, disabled.

## You provide

The label text, the `id` and `for`, the hint and the error message, and the server-side validation. HTML constraints are a convenience, never the enforcement.

## Rules

- The outline is `rp-border-control` (at least 3:1). `rp-border-subtle` is never the only outline of an input.
- An invalid field gets a 2px `rp-error-text` outline and the error in words. Colour alone is not an error message.
- On a validation failure keep safe input (a key name) and clear any secret value.
- A placeholder is an example, never the label.
- 44px tall, so it lines up with the buttons beside it.

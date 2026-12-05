# Link

A link navigates; it is always underlined and names its destination.

## Classes

| Class | Use |
|---|---|
| `rp-link` | Inline link in `rp-link` on `rp-surface-page`; hover `rp-link-strong`. |
| `rp-link--strong` | On `rp-surface-raised`, where light `rp-link` is only 4.32:1. Weight 500. |
| `rp-link--standalone` | A link on its own line (including footer links): at least 44 by 44px target in both dimensions. |
| `rp-skip-link` | The skip-to-content link, first in the document, visible on focus. |

## Rules

- An anchor navigates, a button changes state. Do not style one as the other to hide which it is.
- Keep the underline. Colour alone never marks a link.
- An unavailable destination becomes explanatory text, not a disabled-looking link.
- On `rp-cane-100` or caramel, links take the ink text colour and keep the underline; `rp-link` is 3.89:1 on cane.
- A return host in a consent screen is a label, not a link.

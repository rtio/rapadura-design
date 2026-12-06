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
- On `rp-surface-inverse` (`rp-cane-100`), links use `rp-text-inverse` in default and hover states, keep the underline and use `rp-focus-inverse` for focus. The Cane publishing band stays inside the marketing theme; the inverse roles remain dark in every theme.
- On caramel, links take the dark text colour and keep the underline. Ordinary `rp-link` is 3.89:1 on Cane in the light theme and is not suitable there.
- A return host in a consent screen is a label, not a link.

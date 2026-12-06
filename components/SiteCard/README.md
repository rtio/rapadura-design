# SiteCard

A site card is one community project as a single link: name, description, optional edition label and domain.

## Classes

| Class | Use |
|---|---|
| `rp-wall` | The site wall: one column, two above 40rem (first card spans both), four above 56rem. Gap 12px. |
| `rp-site-card` | The `li`; its one `a` is the whole target. |
| `rp-site-card--cane` | Cane ground, ink text. The default treatment. |
| `rp-site-card--dark` | Molasses ground with an inset hairline, cane text. |
| `rp-site-card--caramel` | Caramel ground, molasses text. Sparingly, for editorial emphasis. |
| `rp-site-card--wide` | Spans two columns on the four-column wall. |
| `rp-site-card__edition`, `rp-site-card__name`, `rp-site-card__description`, `rp-site-card__domain` | The parts, in that order. |

## States

Default, hover (the name underlines), focus, active.

## You provide

The destination, the project name, one line of description, the domain as visible text and, for a past event, an edition label such as "Edição de 2025".

## Rules

- One card, one destination. No nested buttons or second links.
- The three colors are brand treatments, not categories, health or success states.
- A past edition is marked with text. A year label describes content age, never availability. Call a site "upcoming" only when a maintainer has verified the date.
- Heights are minimums (11rem, 9.5rem on phones), never clipping limits. Names and domains wrap.
- The domain is never the only link label.
- Focus is molasses on cane and caramel cards, cane on dark cards.
- Marketing theme only.

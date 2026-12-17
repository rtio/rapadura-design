# SiteCard

A site card is one community project as a single link: name, description, optional edition label and domain.

## Classes

| Class | Use |
|---|---|
| `rp-wall` | The site wall: one column, two above 45rem, three above 62.5rem. Gap 14px. |
| `rp-site-card` | The `li`; its one `a` is the whole target. |
| `rp-site-card--cane` | Cane ground, ink text. The default treatment. |
| `rp-site-card--dark` | Molasses ground with an inset hairline, cane text. |
| `rp-site-card--caramel` | Caramel ground, molasses text. Sparingly, for editorial emphasis. |
| `rp-site-card__marks` | Decorative project mark and outward arrow. |
| `rp-site-card__edition`, `rp-site-card__name`, `rp-site-card__description`, `rp-site-card__domain` | The parts, in that order. |

## States

Default, hover (the name underlines), focus, active.

## You provide

The destination, the project name, one line of description, the domain as visible text and, for a past event, an edition label such as "Edição de 2025".

## Rules

- One card, one destination. No nested buttons or second links.
- The three colors are brand treatments, not categories, health or success states.
- A past edition is marked with text. A year label describes content age, never availability. Call a site "upcoming" only when a maintainer has verified the date.
- Each row fits its longest entry. Names and domains wrap.
- The domain is never the only link label.
- A cane focus ring contrasts with the surrounding molasses page on every card.
- Marketing theme only.

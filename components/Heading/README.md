# Heading

Headings set the weight ladder: the larger the type, the lighter it is set.

## Classes

| Class | Style | Weight | Use |
|---|---|---|---|
| `rp-heading--display` | `text-display` | 500 | Landing h1 only, max 14ch. |
| `rp-heading--hero` | `text-hero-title` | 500 | Hero h1 on marketing bands, max 18ch. |
| `rp-heading--landing` | `text-landing-heading` | 500 | Publishing band heading in the left column. |
| `rp-heading--page` | `text-page-title` | 600 | The one h1 of a workspace or reading page. |
| `rp-heading--section` | `text-section-title` | 600 | Major sections. |
| `rp-heading--sub` | `text-subheading` | 600 | Cards, review details, grouped controls. |
| `rp-lead`, `rp-prose`, `rp-hint` | `text-lead`, `text-body`, `text-caption` | 400, 400, 400 | Supporting text (`rp-eyebrow` is deprecated; headings carry their own weight without a kicker above them, though `.rp-eyebrow` keeps `rp-link-strong` contrast if needed). |
| `rp-muted` | | | Sets any text in `rp-text-secondary`. |

Always combine with `rp-heading`, which removes the margin and balances the lines.

## Rules

- One h1 per page. Keep heading levels in order; the class sets the look, the element sets the level.
- Display styles belong to the landing and hero bands. Never use them in the workspace, and never let shared reading-heading defaults shrink a display heading or leave extra margin inside a spaced header row.
- Do not place kickers or eyebrows above headings; let the heading carry its own weight.
- No weight above 600 anywhere. No all caps.
- Sentence case. The community name is "PHP Com Rapadura".

# Typography

One typeface, Lexend, for everything people read; the system monospace for what machines read.

## Typeface

- **Lexend**, self-hosted as two variable WOFF2 files (Latin and Latin Extended), weights 300 to 800, under the SIL Open Font License 1.1. The license text is in `assets/fonts/OFL.txt` and travels with the fonts.
- Fallback: `system-ui, -apple-system, sans-serif`.
- **Monospace** is the system stack (`ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas`), so pages download one typeface.
- No second display face and no serif tier.

## Weight

Lexend is wide and open; at large sizes a heavy weight shouts. So weight falls as size rises.

| Weight | Where | Styles |
|---|---|---|
| 500 | Display type, 2.5rem and up | `text-display`, `text-hero-title`, `text-landing-heading` |
| 600 | Headings from 1.1 to 2rem, figures, brand wordmark and the button label | `text-page-title`, `text-section-title`, `text-card-title`, `text-subheading`, `text-figure`, `text-brand`, `text-action` |
| 500 | Interface labels | `text-nav`, `text-label`, `text-table-head`, `text-table-head-compact`, `text-badge` |
| 400 | Everything read as prose, lockup suffix or data | `text-lead`, `text-body`, `text-body-sm`, `text-brand-sub`, `text-metadata`, `text-caption`, `text-table-cell`, `text-table-cell-compact`, `text-code` |

- Nothing is set above 600. The 700 the old docs h1 used is retired.
- The current navigation item and a notice title rise to 600; that is the only emphasis by weight inside running interface text.
- Bold inside prose is 600 and rare.

## Scale

| Style | Size | Line height | Tracking |
|---|---|---|---|
| `text-display` | clamp(2.75rem, 5.25vw, 4.875rem) | 1.06 | -0.04em |
| `text-hero-title` | clamp(2rem, 4.4vw, 3.1rem) | 1.12 | -0.025em |
| `text-landing-heading` | clamp(2rem, 3.8vw, 3.5rem) | 1.06 | -0.04em |
| `text-page-title` | 2rem | 1.15 | -0.02em |
| `text-section-title` | 1.4rem | 1.3 | -0.015em |
| `text-figure` | 1.3rem | 1.2 | 0 |
| `text-lead` | clamp(1.1rem, 1.6vw, 1.3rem) | 1.5 | 0 |
| `text-card-title` | 1.2rem | 1.2 | 0 |
| `text-subheading` | 1.1rem | 1.35 | 0 |
| `text-brand` | 1.05rem | 1.2 | -0.01em |
| `text-body` | 1rem | 1.6 | 0 |
| `text-action` | 0.95rem | 1.35 | 0 |
| `text-body-sm`, `text-nav` | 0.9375rem | 1.55, 1.4 | 0 |
| `text-table-cell` | 0.92rem | 1.5 | 0 |
| `text-brand-sub` | 0.9rem | 1.4 | 0 |
| `text-label`, `text-table-cell-compact`, `text-code` | 0.875rem | 1.4, 1.4, 1.55 | 0 |
| `text-metadata` | 0.85rem | 1.5 | 0 |
| `text-table-head` | 0.84rem | 1.4 | 0 |
| `text-badge`, `text-caption`, `text-table-head-compact` | 0.8rem | 1.3, 1.4, 1.3 | 0 |

- Sizes come from this scale only. Tracking tightens with size (`-0.01em` for `text-brand`, `-0.015em` and tighter from `1.4rem` up) and is zero from 1.3rem down.
- 0.8rem is the floor. Interactive labels, including breadcrumb links and record rows, never go below 0.875rem.
- Tokens store the three fluid styles at their upper bound.

## Setting type

- One h1 per page; keep heading levels in order.
- Balance headings (`text-wrap: balance`) and apply `text-wrap: pretty` to lead and multi-column prose paragraphs. Display lines hold 18 to 22 characters (publishing headings up to 20ch); the lead 36rem; articles 46 to 48rem; section intros about 64ch.
- Let long names and domains wrap with `overflow-wrap: anywhere`. Never clip, and never shrink essential data on a phone to fit a desktop table.
- Figures in tables and summaries use tabular numerals.
- Monospace is for commands, digests, keys and fingerprints. It is never a decorative voice.

## Case

- Sentence case everywhere: headings, buttons, navigation, badges, table headers.
- No all caps, including status labels and eyebrows.
- Keep brand and code casing as written: GitHub, PHP Com Rapadura, `MAIL_PASSWORD`, `rapadura whoami`. Do not place eyebrows or kickers above headings.

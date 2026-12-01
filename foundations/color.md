# Colour

Warm browns and one caramel. Ten palette primitives never change; the semantic roles bound to them change with the theme. Components use roles only.

## Palette

| Token | Hex | Role |
|---|---|---|
| `rp-molasses-950` | #2b1a10 | Landing canvas; text on caramel |
| `rp-molasses-900` | #3b2416 | Raised marketing surfaces; dark selected surface |
| `rp-molasses-800` | #4a2e1c | Supporting text on caramel cards |
| `rp-caramel-500` | #e8884a | The brand colour: primary action, the mark |
| `rp-caramel-400` | #f0a26f | Action hover; links on the marketing ground |
| `rp-cane-100` | #f3e2c9 | Text on molasses; the inverse band |
| `rp-sand-300` | #c9b8a4 | Supporting text on raised dark cards |
| `rp-ink-950` | #221a13 | Light primary text |
| `rp-ink-700` | #4f4338 | Body copy on cane |
| `rp-ink-600` | #6f6357 | Light secondary text |

## Themes

| Theme | For | Ground |
|---|---|---|
| `light` | Workspace and reading | #fcfaf6 |
| `dark` | Workspace and reading, following the OS preference | #171310 |
| `marketing` | Landing, hero bands, the design site header | `rp-molasses-950` |

A persistent theme picker is optional product work. The marketing theme is a band treatment, not a user preference.

## Surfaces

Three steps, told apart by tint: `rp-surface-shell` (footer, one step down), `rp-surface-page`, `rp-surface-raised` (cards, notices, table headers, hover). `rp-surface-code` holds code. `rp-surface-inverse` is the cane band on the landing, with `rp-text-inverse` and `rp-text-inverse-secondary` on it. A raised surface also takes a 1px `rp-border-subtle`. Nothing is raised with a shadow.

## Text and lines

- `rp-text-primary` for copy and headings, `rp-text-secondary` for supporting text. Both hold 4.5:1 on page, raised and shell in every theme.
- `rp-border-subtle` separates. `rp-border-control` outlines inputs and secondary buttons and holds 3:1. A subtle border is never the only outline of an input or the only sign of selection.

## Caramel

- Caramel is a ground with molasses on top: `rp-action-fill` under `rp-action-text` is 6.40:1.
- White on caramel is 2.61:1. Never use it, on a button or anywhere else.
- On light surfaces caramel is never text or a thin mark. Links there are `rp-link` (#b5541c), a darker cut of the same hue.
- On dark and marketing grounds caramel is also the link and focus colour.
- One primary action per section. Caramel cards on the landing are sparing editorial emphasis.

## Links and focus

`rp-link` on the page only; `rp-link-strong` on hover and on raised, shell and code surfaces. `rp-focus` draws the outline on page, raised and shell; `rp-focus-inverse` draws it on cane and caramel, where `rp-focus` would vanish. On a raised dark site card the outline is `rp-cane-100`.

## Feedback

| Meaning | Text on surface | Symbol | Use for |
|---|---|---|---|
| Success | `rp-success-text` on `rp-success-surface` | ✓ | An applied result confirmed by a receipt |
| Attention | `rp-warning-text` on `rp-warning-surface` | ◷ or ! | Waiting on a person; pending, approved, queued |
| Error | `rp-error-text` on `rp-error-surface` | ! | Failed, refused, destructive |
| Information | `rp-info-text` on `rp-info-surface` | i | Neutral progress and notes |
| Unknown | `rp-text-secondary` on `rp-surface-raised` | ? or – | No data, not verified |

- The word always comes with the tone. A dot or a hue alone means nothing.
- Brand card colours are never health categories.
- Success and error differ in lightness as well as hue in every theme, and each carries its word and symbol.
- In the marketing theme the feedback pairs take the dark values, whatever the OS scheme.

## Measured pairs

| Pair | Contrast |
|---|---|
| `rp-cane-100` on `rp-molasses-950` | 13.14:1 |
| `rp-sand-300` on `rp-molasses-900` | 7.50:1 |
| `rp-molasses-950` on `rp-caramel-500` | 6.40:1 |
| `rp-molasses-800` on `rp-caramel-500` | 4.74:1 |
| `rp-ink-600` on `rp-cane-100` | 4.59:1 |
| `rp-link` (light) on `rp-surface-raised` | 4.32:1, use `rp-link-strong` |
| `rp-link` (light) on `rp-surface-shell` | 4.07:1, use `rp-link-strong` |
| `rp-link` (light) on `rp-cane-100` | 3.89:1, not for text |
| White on `rp-caramel-500` | 2.61:1, never |

Ratios come from flat sRGB values. Recheck anything placed over a gradient or an image.

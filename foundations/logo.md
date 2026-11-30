# Logo

The mark is a block of rapadura: a rounded caramel square holding a molasses trapezoid. It is the only drawn element of the identity.

## The mark

- Master: `assets/icons/favicon.svg`, drawn on a 64 unit square with a corner radius of 15.
- Two fixed inks: `rp-caramel-500` (#e8884a) for the tile and `rp-molasses-950` (#2b1a10) for the block. The file does not follow the theme, and it does not need to: it reads on every surface in the system.
- Raster cuts: `favicon-32.png` for browser tabs, `apple-touch-icon.png` (180px) for home screens.

## The lockup

The lockup is the mark followed by the wordmark "Rapadura Network" as live text. It is the Brand component.

| Part | Value |
|---|---|
| Mark | 28px (1.75rem) beside 1.05rem text |
| Gap | 0.7rem |
| Wordmark | Lexend 600, 1.05rem, tracking -0.01em, in `rp-text-primary` |
| Sub-site suffix | "/ design" in Lexend 400, 0.9rem, `rp-text-secondary` |

The wordmark is always two words, both capitalised. The community it belongs to is written "PHP Com Rapadura".

## Space and size

- Clear space: a quarter of the mark's width on every side. Nothing enters it.
- Minimum size: 16px for the mark alone; 24px in a lockup.
- Use the SVG wherever it can load. Use the PNG cuts only at their own sizes; never scale one up.

Clear space and minimum sizes are proposals, not yet tested on real surfaces.

## On each ground

| Ground | Use |
|---|---|
| `rp-surface-page`, `rp-surface-raised` (light and dark) | The mark as it is; wordmark in `rp-text-primary`. |
| `rp-molasses-950` (marketing) | The mark as it is; wordmark in `rp-cane-100`. |
| `rp-cane-100` (inverse band) | The mark as it is; wordmark in `rp-ink-950`. |
| `rp-caramel-500` | Do not place the mark on caramel: the tile disappears. Use the wordmark alone in `rp-molasses-950`. |

## Never

- Recolour, outline, tilt, stretch or add a shadow to the mark.
- Redraw it, or use the trapezoid without its tile as a logo.
- Typeset the wordmark in another face or in all caps.
- Give the mark an accessible name when the wordmark is beside it; there it is decorative.

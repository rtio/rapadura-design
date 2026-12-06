# Motion and layers

Motion is brief and never required to understand a state. Layers follow one short ladder.

## Motion

| Custom property | Value | Use |
|---|---|---|
| `--rp-duration-fast` | 150ms | Hover and focus responses: background, border and text color |
| `--rp-duration-base` | 180ms | The upper bound for a response transition |
| `--rp-duration-settle` | 700ms | The landing introduction only |
| `--rp-ease` | ease | The one curve |

These live in `components/components.css`; they are not in `tokens.json`.

- Name the properties that change. Never `transition: all`.
- Response transitions run 150 to 180ms. Nothing in the workspace or documentation animates on load.
- The 700ms settling animation belongs to the landing introduction. On the community landing page (`rapadura.net`), gentle 17s/29s background sunbeam drift and subtle card hover transforms (`translateY`) run only when `prefers-reduced-motion: no-preference` is satisfied and never add continuous drop-shadow hover painting or scroll-blocking reveals on workspace or reading surfaces. Do not carry landing ambient effects or staggers into workspace or documentation pages.
- No status depends on motion. A pending state is a word and a tone, not a pulse; no invented progress bars or completion percentages.
- No fabricated spinner on an initial document load. A busy label appears only while a real request is in flight.
- With `prefers-reduced-motion: reduce` there is no animation, no transition and no smooth scrolling.

## Layers

| Token | Value | Use |
|---|---|---|
| `rp-z-sticky` | 10 | Sticky table of contents and headers |
| `rp-z-skip-link` | 100 | The skip-to-content link |
| `rp-z-overlay` | 1000 | Scrim behind a modal confirmation |
| `rp-z-dialog` | 1100 | The modal confirmation |

- Sticky chrome must never cover a focused control, an anchored heading or a validation summary; give targets a `scroll-margin-top`.
- A native `dialog` opened with `showModal()` sits in the top layer and needs no z-index.
- There are no drawers, toasts or floating menus in the system. Important results stay on the page as notices.

Only the skip link's value is used by the site today. The rest of the ladder is a proposal for the application.

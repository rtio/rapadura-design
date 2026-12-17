# Motion and layers

Feedback is brief. No state depends on motion. Layers follow one short ladder.

## Motion

| Custom property | Value | Use |
|---|---|---|
| `--rp-duration-fast` | 150ms | Hover and focus responses: background, border and text color |
| `--rp-duration-base` | 180ms | The upper bound for a response transition |
| `--rp-duration-settle` | 700ms | Archived landing introduction |
| `--rp-ease` | ease | The one curve |

These live in `components/components.css`; they are not in `tokens.json`.

- Name the properties that change. Never `transition: all`.
- Response transitions run 150 to 180ms. Nothing in the workspace or documentation animates on load.
- The Jangada homepage allows gentle motion in the coastal illustration and a small lift on card hover when the reader allows motion. The sky moves independently. Hovering over the scene or scrolling on a touch screen stirs the boats and water. Keep the horizon fixed and provide a pause button. Stop animation offscreen and in hidden tabs. Use the [still scene](/assets/jangada.svg) when motion is reduced or scripts are unavailable. Keep these effects out of the workspace and documentation.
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

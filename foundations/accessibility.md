# Accessibility

These are the floors every screen and component meets. They are acceptance criteria, not a certification.

## Contrast

- Normal text 4.5:1; text of 24px and up, borders of controls, focus outlines and meaningful marks 3:1, in every theme and state.
- Every text token's note in `tokens.json` names the grounds it is checked on, and each such pair holds its floor in all three themes.
- Known limits: light `rp-link` is for `rp-surface-page` only (use `rp-link-strong` on raised, shell and code surfaces); nothing but `rp-action-text` and `rp-molasses-800` goes on caramel.
- Recheck anything placed over a gradient or an image.

## Colour is never alone

A state is a word, plus a tone, plus an optional symbol. Current navigation is a surface and weight 600. An invalid field is a thicker outline and an error in words. History intervals differ in shape. Links keep their underline.

## Keyboard and focus

- Everything works with the keyboard, in DOM order, which equals visual order.
- Focus is a 3px `rp-focus` outline with a 3px offset. Never remove the browser outline without this equivalent.
- A skip link is the first focusable element. Landmarks and sequential headings structure the page.
- A modal traps focus, closes on Escape and Cancel, and returns focus to its opener.
- Sticky chrome never covers the focused control.

## Targets

Prefer 44px (`rp-control-height`), and hold 44 by 44px in both dimensions on standalone and footer links so narrow labels (such as a single-letter social link) remain comfortable tap targets. The hard floor is 24 by 24px (`rp-target-min`), WCAG 2.2 AA with its spacing exceptions. A whole site card or choice row is one target.

## Forms

- A visible label for every control; hint and error linked with `aria-describedby`; `aria-invalid` on failure.
- Required and error states are text.
- Preserve safe input on failure; clear secrets.
- An expired session or form is never silently resubmitted.

## Status messages

- Non-blocking updates use a polite live region (`role="status"`).
- An error the person must act on may use `role="alert"` or a focused summary.
- Do not announce every row of a history as it loads. A full-page redirect needs a clear heading, not another live region.
- Clipboard success is announced only after the write resolves.

## Reflow and zoom

- At 320 CSS pixels the page reflows with no page-wide horizontal scroll. Long domains, fingerprints and plans wrap.
- Tables and code that need two dimensions scroll in a labelled, focusable local region and keep their headers.
- On phones use one semantic representation: a table or labelled records, never both exposed to assistive technology.
- Content survives 200% zoom, text enlargement and high-contrast modes. Nothing required lives only in a hover tooltip.

## Motion

Reduced-motion settings remove every animation and transition. No information depends on motion.

## Charts and status history

Give the same observations as text: period, units, totals and explicit gaps. Unknown intervals are never counted as success.

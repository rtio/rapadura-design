# LandingScreen

The landing screen composes the expressive layout: header, hero, site wall and the cane publishing band.

Built from Brand, Navigation, Heading, Button and SiteCard, in the marketing theme.

## Order

Header, hero, directory, publishing band, footer.

## Rules

- The directory is the central content; publishing is the one primary action.
- The invitation prerequisite sits beside the publishing action: "Publicação para membros com convite aprovado."
- 72rem container, 1.5rem gutters (1rem at 40rem and below).
- Hero actions use `rp-actions` with `rp-actions--stack-phone`, stacking at full width at 40rem and below.
- The directory heading carries zero bottom margin inside a spaced header row (`rp-heading` with `rp-heading--section`); site cards use 11rem minimums above 40rem and 9.5rem on phones.
- The publishing band is `rp-band`: `rp-surface-inverse` with `rp-text-inverse`, `rp-heading--landing` at weight 500, and `rp-button--inverse` for its action.
- Footer links take `rp-link--standalone` so every destination holds at least a 44 by 44px touch target in both dimensions.
- Script-free. No form, async task or disabled action: no fake loading, error or disabled states.
- The copy is the landing specimen's proposal; the site wall here shows three of the nine curated links.

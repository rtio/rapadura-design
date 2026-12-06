# Rapadura Design System (`design.rapadura.net`)

Canonical visual design system, design tokens, reference patterns, and interactive visual specimens for **Rapadura Network** (PHP Com Rapadura).

## Purpose

- **Token authority (`tokens.json`)**: single source of truth compiling to `/assets/tokens.css` for all first-party web properties (`rtio/rapadura`, `rtio/rapadura-docs`, `design.rapadura.net`).
- **Reference components (`components/`)**: plain HTML and CSS (`rp-*`) examples illustrating markup, accessibility attributes, semantic outcomes, and zero-JS fallbacks.
- **Foundations & screen contracts**: typography weight ladder (`<= 600`), three semantic themes (`light`, `dark`, `marketing`), operational status honesty (`Approved != Applied`, `"Sem dados" != healthy`), and browser security rules (write-only secrets, human-only approvals).

## Primary Audiences & Jobs

1. **Product engineers and AI agents** integrating tokens, spacing, contrast rules, and Catalyst/React or reference HTML contracts into `rtio/rapadura` and `rtio/rapadura-docs`.
2. **Design reviewers and maintainers** verifying theme parity, touch-target floors (`44px` preferred, `24px` minimum), reflow down to `320px`, and ConfigMap bundle size limits.

## Non-Goals

- Not a React/NPM package registry (production TSX/Catalyst primitives live in `rtio/rapadura/frontend/src/ui/`).
- Not a live API or backend showcase (zero network writes, synthetic fixtures only).
- Does not govern independently hosted tenant sites or community-built websites.

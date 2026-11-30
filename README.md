# Rapadura Design System

Visual design system specifications, token references, and standalone HTML visual
specimens for [Rapadura Network](https://rapadura.net/) (PHP Com Rapadura).

Published at **[design.rapadura.net](https://design.rapadura.net/)**.

## Contents

- [Application-wide specification](application.md): screen coverage, light/dark
  tokens, navigation, components, permissions, UI states, and responsive rules.
- [Application visual specimen](application-design-system.html): standalone HTML
  review artifact with synthetic account, site inventory, approval, secrets,
  documentation, consent, error, and status examples.
- [Landing foundations](landing.md): original palette measurements, type/layout
  rules, and landing-specific recommendations.
- [Landing visual specimen](landing-design-system.html): standalone HTML
  community directory specimen, retained for context.
- `assets/`: self-hosted Lexend fonts (`SIL OFL 1.1`, see `assets/fonts/OFL.txt`)
  and the Rapadura Network block mark favicons.
- `site/` and `scripts/build.py`: zero-dependency static site generator for
  `https://design.rapadura.net/`.

The root HTML specimens remain standalone review artifacts with embedded Lexend
and its license so they can be opened directly from disk without a server. The
built site in `dist/` shares the self-hosted WOFF2 fonts across all pages.

## Scope and boundaries

This repository owns Rapadura's visual design system specifications, design
tokens documentation, and public reference site.

- First-party browser UI components (`frontend/src/ui/`, including adapted
  Tailwind Plus Catalyst derivatives and `theme.css`) stay in the `rtio/rapadura`
  application repository.
- Independently hosted tenant apps and community sites keep their own designs.
- The CLI/MCP protocol and backend architecture are outside the visual
  specification.

## Building and verifying the site

Requires Python 3 (standard library only; no Node or external packages).

```sh
make build   # generates dist/ for https://design.rapadura.net/
make test    # verifies build determinism, internal links, metadata and ConfigMap budget
make serve   # serves dist/ locally on http://127.0.0.1:8080/
```

Deployment to `https://design.rapadura.net/` runs from the `rtio/rapadura`
repository (`infra/k8s/deploy-design.py`, `make deploy-design DESIGN_SRC=../rapadura-design/dist`).

## Licenses

- Lexend font files (`assets/fonts/`) are licensed under the SIL Open Font
  License, Version 1.1 (`assets/fonts/OFL.txt`).

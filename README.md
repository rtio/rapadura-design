# Rapadura Design System

Visual design system for [Rapadura Network](https://rapadura.net/) (PHP Com
Rapadura): tokens, foundations, reference components, specifications and
standalone HTML visual specimens.

Published at **[design.rapadura.net](https://design.rapadura.net/)**.

## Contents

- [`tokens.json`](tokens.json): the single source for every value. Colours in
  light, dark and marketing themes, text styles, spacing, radii, sizes, layers
  and breakpoints. The build compiles it to `/assets/tokens.css`.
- [`DESIGN.md`](DESIGN.md): a portable guide extracted from the current tokens,
  foundations and components for design-aware agents. Its companion
  [`.impeccable/design.json`](.impeccable/design.json) holds panel specimens and
  extension metadata. Regenerate both when their sources change; `tokens.json`
  remains the value authority.
- [`foundations/`](foundations/): logo, colour, typography, shape/space/layout,
  motion and layers, voice, and accessibility chapters.
- [`components/`](components/): reference components in plain HTML and CSS.
  `components.css` holds the `rp-` classes; each folder has a `README.md`
  (guidelines), an `example.html` shown live on the site, and an optional
  `example.js`. `index.json` lists them by group.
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
  `https://design.rapadura.net/`. `site/style.css` is the site's own chrome.

The root HTML specimens remain standalone review artifacts with embedded Lexend
and its license so they can be opened directly from disk without a server. The
built site in `dist/` shares the self-hosted WOFF2 fonts across all pages.

## Scope and boundaries

This repository owns Rapadura's visual design system: tokens, foundations,
reference HTML/CSS components, specifications, and the public reference site.

## Which source wins

When two files disagree, the higher one is right and the lower one is a bug:

1. `tokens.json` for every value.
2. `components/` for markup, classes and behaviour, and `foundations/` for rules.
3. `application.md` and `landing.md` for screens and contracts not yet built as
   components.
4. The two HTML specimens. They are review artifacts that predate the
   components; they follow the same floors (weights, focus, minimum sizes) but
   their class names and details are not a reference.

## Changing the system

- A value: edit `tokens.json`. Font sizes, line heights and weights are also
  written out in `components/components.css`; change both together.
- A component: edit its folder under `components/` and, for a new one, add it
  to `components/index.json`. Use only `rp-` classes defined in
  `components.css` and tokens defined in `tokens.json`; `make test` checks both.
- Type weights follow one ladder: 500 for display type of 2.5rem and up, 600
  for headings and actions, 500 for labels, 400 for reading, nothing above 600.

- First-party browser UI components (`frontend/src/ui/`, including adapted
  Tailwind Plus Catalyst derivatives and `theme.css`) stay in the `rtio/rapadura`
  application repository. The components here are a reference in plain HTML and
  CSS and contain no Catalyst source.
- Independently hosted tenant apps and community sites keep their own designs.
- The CLI/MCP protocol and backend architecture are outside the visual
  specification.

## Building and verifying the site

Requires Python 3 (standard library only; no Node or external packages).

```sh
make build   # generates dist/ for https://design.rapadura.net/
make test    # verifies build determinism, links, tokens, components, weights and ConfigMap budget
make serve   # serves dist/ locally on http://127.0.0.1:8080/
```

## Deployment

A push to `main` that passes the checks publishes the site as an image,
`ghcr.io/rtio/rapadura-design`, under two tags: the commit, and a release tag
`main-<commit time>-<commit>`. The cluster follows the release tags, deploys
the newest and pins it by digest
([rtio/rapadura-fleet](https://github.com/rtio/rapadura-fleet)). Nobody runs a
deploy command, and publishing needs no cluster credential.

`image/` holds the image's `Dockerfile` and `nginx.conf` (the routes of
`https://design.rapadura.net/`). `scripts/image.py` prepares the build context
and accepts only the files a design build is known to make: pages, section
pages one slug deep, and assets that are not scripts. A new kind of file needs
a change there and a route in `image/nginx.conf`; `scripts/test_image.py`
checks both, against the real image when `DESIGN_IMAGE` names one.

## Licenses

- Lexend font files (`assets/fonts/`) are licensed under the SIL Open Font
  License, Version 1.1 (`assets/fonts/OFL.txt`).

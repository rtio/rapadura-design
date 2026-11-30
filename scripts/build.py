#!/usr/bin/env python3
"""Build the static site for https://design.rapadura.net/ using stdlib only."""
import argparse
import html
from pathlib import Path
import re
import shutil
import sys

BASE_URL = "https://design.rapadura.net"
REPO_URL = "https://github.com/rtio/rapadura-design"
BRAND_SVG = (
    '<svg width="32" height="32" viewBox="0 0 64 64" aria-hidden="true">'
    '<rect width="64" height="64" rx="15" fill="#e8884a"/>'
    '<path d="M25 23h14l5 18H20z" fill="#2b1a10" stroke="#2b1a10" '
    'stroke-width="6" stroke-linejoin="round"/></svg>'
)

LINK_REWRITES = {
    "application.md": "/application/",
    "landing.md": "/landing/",
    "README.md": "/",
    "application-design-system.html": "/specimens/application.html",
    "landing-design-system.html": "/specimens/landing.html",
}

SHARED_FONT_CSS = (
    "@font-face{font-family:Lexend;font-style:normal;font-weight:300 800;font-display:swap;"
    "src:url('/assets/fonts/lexend-latin.woff2') format('woff2');}"
    "@font-face{font-family:Lexend;font-style:normal;font-weight:300 800;font-display:swap;"
    "src:url('/assets/fonts/lexend-latin-ext.woff2') format('woff2');"
    "unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,"
    "U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,"
    "U+2113,U+2C60-2C7F,U+A720-A7FF;}"
)

PRIMITIVES = [
    ("--rp-molasses-950", "#2b1a10", "#f3e2c9", "Landing canvas, primary button text on caramel"),
    ("--rp-molasses-900", "#3b2416", "#f3e2c9", "Raised marketing surfaces, dark selected surface"),
    ("--rp-caramel-500", "#e8884a", "#2b1a10", "Primary action fill, dark link and focus ring"),
    ("--rp-caramel-400", "#f0a26f", "#2b1a10", "Primary action hover"),
    ("--rp-cane-100", "#f3e2c9", "#221a13", "Marketing text, inverse surface, light selected surface"),
    ("--rp-sand-300", "#c9b8a4", "#221a13", "Marketing control border, secondary dark accent"),
    ("--rp-ink-950", "#221a13", "#fcfaf6", "Light primary text, text on cane"),
    ("--rp-ink-700", "#4f4338", "#fcfaf6", "Body copy on cane inverse surfaces"),
    ("--rp-ink-600", "#6f6357", "#fcfaf6", "Light secondary text"),
]

SEMANTIC_ROLES = [
    ("--rp-surface-page", "#fcfaf6", "#171310", "#2b1a10"),
    ("--rp-surface-raised", "#f5efe6", "#1d1814", "#3b2416"),
    ("--rp-surface-shell", "#f1e8da", "#0f0c0a", "#22140c"),
    ("--rp-surface-code", "#f3ece2", "#1b1613", "#3b2416"),
    ("--rp-text-primary", "#221a13", "#efe7db", "#f3e2c9"),
    ("--rp-text-secondary", "#6f6357", "#a69886", "rgb(243 226 201 / 72%)"),
    ("--rp-border-subtle", "#d8ccbb", "#3d322a", "rgb(243 226 201 / 18%)"),
    ("--rp-border-control", "#8c7b68", "#857461", "#c9b8a4"),
    ("--rp-link / --rp-focus", "#b5541c", "#e8884a", "#e8884a"),
    ("--rp-link-strong", "#914215", "#e8884a", "#e8884a"),
    ("--rp-action-fill", "#e8884a", "#e8884a", "#e8884a"),
    ("--rp-action-text", "#2b1a10", "#2b1a10", "#2b1a10"),
]


def slugify(text: str, seen: dict[str, int]) -> str:
    clean = re.sub(r"`([^`]+)`", r"\1", text)
    clean = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", clean)
    slug = re.sub(r"[^a-z0-9]+", "-", clean.lower()).strip("-") or "section"
    count = seen.get(slug, 0)
    seen[slug] = count + 1
    return slug if count == 0 else f"{slug}-{count + 1}"


def render_inline(text: str) -> str:
    tokens: list[str] = []

    def stash(fragment: str) -> str:
        idx = len(tokens)
        tokens.append(fragment)
        return f"\x00T{idx}\x00"

    def repl_code(match: re.Match[str]) -> str:
        return stash(f"<code>{html.escape(match.group(1))}</code>")

    text = re.sub(r"`([^`]+)`", repl_code, text)

    def repl_link(match: re.Match[str]) -> str:
        label = render_inline(match.group(1))
        href = match.group(2).strip()
        href = LINK_REWRITES.get(href, href)
        return stash(f'<a href="{html.escape(href, quote=True)}">{label}</a>')

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)

    for idx, fragment in enumerate(tokens):
        escaped = escaped.replace(f"\x00T{idx}\x00", fragment)
    return escaped


def parse_table_row(line: str) -> list[str]:
    trimmed = line.strip()
    if trimmed.startswith("|"):
        trimmed = trimmed[1:]
    if trimmed.endswith("|"):
        trimmed = trimmed[:-1]
    return [cell.strip() for cell in trimmed.split("|")]


def is_table_sep(line: str) -> bool:
    cells = parse_table_row(line)
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", c) for c in cells)


def render_markdown(md_text: str) -> tuple[str, str, str, list[tuple[int, str, str]]]:
    """Return (title, last_updated, body_html, toc_entries)."""
    lines = md_text.splitlines()
    last_updated = ""
    start = 0
    if lines and lines[0].startswith("Last updated:"):
        last_updated = lines[0].split(":", 1)[1].strip()
        start = 1
        while start < len(lines) and not lines[start].strip():
            start += 1

    title = "Specification"
    out: list[str] = []
    toc: list[tuple[int, str, str]] = []
    seen_slugs: dict[str, int] = {}
    i = start
    n = len(lines)
    table_count = 0

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1
            lang_attr = f' class="language-{html.escape(lang, quote=True)}"' if lang else ""
            out.append(f"<pre><code{lang_attr}>{html.escape(chr(10).join(code_lines))}</code></pre>")
            continue

        heading = re.match(r"^(#{1,4})\s+(.*)$", line)
        if heading:
            level = len(heading.group(1))
            raw_text = heading.group(2).strip()
            if level == 1 and title == "Specification":
                title = raw_text
                i += 1
                continue
            sid = slugify(raw_text, seen_slugs)
            if level in (2, 3):
                toc.append((level, sid, raw_text))
            out.append(f'<h{level} id="{sid}">{render_inline(raw_text)}</h{level}>')
            i += 1
            continue

        if "|" in line and i + 1 < n and is_table_sep(lines[i + 1]):
            headers = parse_table_row(line)
            i += 2
            rows: list[list[str]] = []
            while i < n and lines[i].strip() and "|" in lines[i]:
                rows.append(parse_table_row(lines[i]))
                i += 1
            table_count += 1
            th_html = "".join(f'<th scope="col">{render_inline(h)}</th>' for h in headers)
            body_rows = []
            for row in rows:
                padded = row + [""] * (len(headers) - len(row))
                tds = "".join(f"<td>{render_inline(c)}</td>" for c in padded[: len(headers)])
                body_rows.append(f"<tr>{tds}</tr>")
            out.append(
                f'<div class="table-wrap" tabindex="0" role="region" aria-label="Specification table {table_count}">'
                f"<table><thead><tr>{th_html}</tr></thead><tbody>{''.join(body_rows)}</tbody></table></div>"
            )
            continue

        if re.match(r"^[-*]\s+", stripped):
            items: list[str] = []
            while i < n:
                cur = lines[i]
                m = re.match(r"^[-*]\s+(.*)$", cur.strip())
                if m:
                    buf = [m.group(1).strip()]
                    i += 1
                    while i < n and lines[i].startswith("  ") and lines[i].strip() and not re.match(r"^[-*]\s+", lines[i].strip()):
                        buf.append(lines[i].strip())
                        i += 1
                    items.append(f"<li>{render_inline(' '.join(buf))}</li>")
                else:
                    break
            out.append(f"<ul>{''.join(items)}</ul>")
            continue

        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n:
                cur = lines[i]
                m = re.match(r"^\d+\.\s+(.*)$", cur.strip())
                if m:
                    buf = [m.group(1).strip()]
                    i += 1
                    while i < n and lines[i].startswith("  ") and lines[i].strip() and not re.match(r"^\d+\.\s+", lines[i].strip()):
                        buf.append(lines[i].strip())
                        i += 1
                    items.append(f"<li>{render_inline(' '.join(buf))}</li>")
                else:
                    break
            out.append(f"<ol>{''.join(items)}</ol>")
            continue

        if stripped.startswith(">"):
            quote_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                quote_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append(f"<blockquote><p>{render_inline(' '.join(quote_lines))}</p></blockquote>")
            continue

        para_lines: list[str] = []
        while i < n:
            cur = lines[i]
            cs = cur.strip()
            if (
                not cs
                or cs.startswith("```")
                or re.match(r"^#{1,4}\s+", cur)
                or re.match(r"^[-*]\s+", cs)
                or re.match(r"^\d+\.\s+", cs)
                or cs.startswith(">")
                or ("|" in cur and i + 1 < n and is_table_sep(lines[i + 1]))
            ):
                break
            para_lines.append(cs)
            i += 1
        out.append(f"<p>{render_inline(' '.join(para_lines))}</p>")

    return title, last_updated, "\n".join(out), toc


def page_head(title: str, description: str, canonical_path: str) -> str:
    canonical = BASE_URL + canonical_path
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{html.escape(canonical)}">
<link rel="icon" href="/assets/icons/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/icons/favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="/assets/icons/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/assets/icons/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/style.css">
</head>"""


def page_header(current: str, marketing: bool = False) -> str:
    def nav_link(href: str, label: str, key: str) -> str:
        cur = ' aria-current="page"' if current == key else ""
        return f'<a href="{href}"{cur}>{html.escape(label)}</a>'

    theme = ' data-rp-theme="marketing"' if marketing else ""
    return f"""<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header"{theme}>
  <div class="container header-inner">
    <a class="brand" href="/">{BRAND_SVG}<span>Rapadura Network <span class="brand-sub">/ design</span></span></a>
    <nav class="site-nav" aria-label="Design system">
      {nav_link('/', 'Overview', 'home')}
      {nav_link('/application/', 'Application', 'application')}
      {nav_link('/landing/', 'Landing', 'landing')}
      {nav_link('/specimens/application.html', 'App specimen', 'app-specimen')}
      {nav_link('/specimens/landing.html', 'Landing specimen', 'landing-specimen')}
    </nav>
  </div>
</header>"""


def page_footer() -> str:
    return f"""<footer class="site-footer">
  <div class="container footer-inner">
    <div>Rapadura Network visual design system · PHP Com Rapadura · Lexend under <a href="/assets/fonts/OFL.txt">SIL OFL 1.1</a>.</div>
    <ul class="footer-links">
      <li><a href="{REPO_URL}">GitHub repository</a></li>
      <li><a href="https://rapadura.net/">rapadura.net</a></li>
      <li><a href="https://agents.rapadura.net/docs/">Documentation</a></li>
      <li><a href="/llms.txt">llms.txt</a></li>
    </ul>
  </div>
</footer>"""


def color_cell(value: str) -> str:
    if value.startswith("#") or value.startswith("rgb("):
        return f'<span class="token-dot" style="background:{html.escape(value)}" aria-hidden="true"></span><code>{html.escape(value)}</code>'
    return html.escape(value)


def render_home() -> str:
    swatches = []
    for token, bg, fg, use in PRIMITIVES:
        swatches.append(
            f'<div class="swatch">'
            f'<div class="swatch-chip" style="background:{bg};color:{fg}"><span>{bg}</span></div>'
            f'<div class="swatch-meta"><code>{token}</code><span>{html.escape(use)}</span></div>'
            f'</div>'
        )

    role_rows = []
    for role, light, dark, marketing in SEMANTIC_ROLES:
        role_rows.append(
            f"<tr><td><code>{html.escape(role)}</code></td>"
            f"<td>{color_cell(light)}</td>"
            f"<td>{color_cell(dark)}</td>"
            f"<td>{color_cell(marketing)}</td></tr>"
        )

    return f"""{page_head(
        'Rapadura Design System — design.rapadura.net',
        'Visual design system specifications, tokens, typography, and interactive specimens for Rapadura Network.',
        '/',
    )}
<body>
{page_header('home', marketing=True)}
<main id="main">
  <section class="hero" data-rp-theme="marketing">
    <div class="container">
      <p class="hero-eyebrow">Rapadura Network · Visual Design System</p>
      <h1>One identity across expressive landing and calm workspace.</h1>
      <p class="hero-lead">Molasses, cane, caramel and self-hosted Lexend adapted for community discovery, readable documentation and high-trust operational surfaces.</p>
      <div class="actions">
        <a class="btn" href="/application/">Read application spec</a>
        <a class="btn secondary" href="/specimens/application.html">Open interactive specimen</a>
        <a class="btn secondary" href="{REPO_URL}">Source on GitHub</a>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="container">
      <div class="section-head">
        <h2>Start here</h2>
        <p>Specifications define tokens, screen contracts, state vocabulary and accessibility rules. Specimens show synthetic interactive layouts with zero backend requests.</p>
      </div>
      <div class="card-grid">
        <article class="card">
          <h3>Application-wide specification</h3>
          <p>Light and dark workspace roles, shell architecture, account inventory, approvals, write-only secrets, documentation, OAuth consent, errors and public status contracts.</p>
          <div class="card-links">
            <a href="/application/">Read specification</a>
            <a href="/specimens/application.html">View specimen</a>
          </div>
        </article>
        <article class="card">
          <h3>Landing foundations</h3>
          <p>Original Rapadura Network brand primitives, palette contrast measurements, expressive display type scale and community directory layout foundations.</p>
          <div class="card-links">
            <a href="/landing/">Read foundations</a>
            <a href="/specimens/landing.html">View specimen</a>
          </div>
        </article>
        <article class="card">
          <h3>Implementation boundary</h3>
          <p>This repository owns the visual specifications and reference site. First-party React and adapted Catalyst components stay in <code>rtio/rapadura</code> under <code>frontend/src/ui/</code>.</p>
          <div class="card-links">
            <a href="{REPO_URL}">rtio/rapadura-design</a>
            <a href="https://agents.rapadura.net/docs/">Member docs</a>
          </div>
        </article>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="container">
      <div class="section-head">
        <h2>Principles</h2>
        <p>Visual clarity serves operational honesty. Every screen names the target, the actor, the confirmed outcome and the next supported step.</p>
      </div>
      <ul class="principles">
        <li><strong>One identity, three layouts</strong><span>Expressive dark landing, quiet light/dark workspace, and readable documentation share tokens without collapsing into one layout.</span></li>
        <li><strong>Context before action</strong><span>Show the signed-in account, exact resource target and relevant role before a decision, secret write or revocation.</span></li>
        <li><strong>Evidence before success</strong><span>A held build is not live; approved is not applied; missing availability data is never presented as healthy.</span></li>
        <li><strong>Details remain available</strong><span>Summaries improve scanning while digests, plans, timestamps, recovery limits and refusal reasons stay accessible.</span></li>
        <li><strong>People decide consequential changes</strong><span>Agents request work within server-enforced grants; visual chrome never suggests an agent can decide approvals.</span></li>
        <li><strong>Native HTML first</strong><span>Use semantic links, buttons, forms, tables and disclosures; keep critical paths usable without client JavaScript.</span></li>
      </ul>
    </div>
  </section>

  <section class="section" id="palette">
    <div class="container">
      <div class="section-head">
        <h2>Palette primitives</h2>
        <p>Fixed brand shades prefixed with <code>--rp-</code>. A primitive never changes value with the theme; components consume semantic roles mapped from these shades.</p>
      </div>
      <div class="swatch-grid">
        {''.join(swatches)}
      </div>
    </div>
  </section>

  <section class="section" id="roles">
    <div class="container">
      <div class="section-head">
        <h2>Semantic roles and feedback</h2>
        <p>Workspace surfaces follow the visitor's OS light/dark preference. Marketing surfaces apply <code>data-rp-theme="marketing"</code>.</p>
      </div>
      <div class="table-wrap" tabindex="0" role="region" aria-label="Semantic color roles across themes">
        <table>
          <thead>
            <tr>
              <th scope="col">Role token</th>
              <th scope="col">Workspace light</th>
              <th scope="col">Workspace dark</th>
              <th scope="col">Marketing dark</th>
            </tr>
          </thead>
          <tbody>
            {''.join(role_rows)}
          </tbody>
        </table>
      </div>
      <div class="notice-grid" aria-label="Semantic feedback samples">
        <div class="notice success"><strong>✓ Success · applied &amp; verified</strong><p>Use only when an authoritative receipt confirms the change is live.</p></div>
        <div class="notice warning"><strong>◷ Attention · waiting</strong><p>Pending approvals, held builds and queued work keep distinct labels.</p></div>
        <div class="notice error"><strong>! Error · refused or expired</strong><p>State what failed, whether anything changed, and the supported next step.</p></div>
        <div class="notice info"><strong>i Information · context</strong><p>Neutral guidance and non-blocking operational facts.</p></div>
        <div class="notice neutral"><strong>? Unknown · no data</strong><p>Missing observations stay neutral and never count as healthy.</p></div>
      </div>
    </div>
  </section>

  <section class="section" id="typography">
    <div class="container">
      <div class="section-head">
        <h2>Typography</h2>
        <p>Self-hosted Lexend (weights 400–700) for all prose, navigation and UI controls; system monospace strictly for commands, digests, keys and code.</p>
      </div>
      <div class="type-list">
        <div class="type-row">
          <div class="type-label">Page title<br><code>1.8–2.2rem / 1.15 · 600–700</code></div>
          <div style="font-size:2rem;line-height:1.15;font-weight:700;letter-spacing:-0.02em">Rapadura Network workspace</div>
        </div>
        <div class="type-row">
          <div class="type-label">Section title<br><code>1.3–1.45rem / 1.3 · 600</code></div>
          <div style="font-size:1.4rem;line-height:1.3;font-weight:600">Sites, approvals and activity</div>
        </div>
        <div class="type-row">
          <div class="type-label">Body<br><code>1rem / 1.6 · 400</code></div>
          <div>Readable operational copy explains what changed, who acted and what happens next without turning workspace screens into marketing cards.</div>
        </div>
        <div class="type-row">
          <div class="type-label">Monospace<br><code>0.9rem / 1.5 · mono</code></div>
          <div><code>rapadura sites list --json</code> · <code>sha256:94acb41796a8</code></div>
        </div>
      </div>
    </div>
  </section>
</main>
{page_footer()}
</body>
</html>
"""


def render_spec_page(
    md_text: str,
    *,
    nav_key: str,
    canonical_path: str,
    crumb: str,
    description: str,
    specimen_href: str,
    specimen_label: str,
) -> str:
    title, last_updated, body_html, toc = render_markdown(md_text)
    toc_items = "\n".join(
        f'<li class="toc-h{level}"><a href="#{sid}">{html.escape(label)}</a></li>'
        for level, sid, label in toc
    )
    meta_html = (
        f'<p class="doc-meta">Last updated: {html.escape(last_updated)}</p>'
        if last_updated
        else ""
    )
    return f"""{page_head(f'{title} — Rapadura Design System', description, canonical_path)}
<body>
{page_header(nav_key)}
<main id="main" class="container doc-shell">
  <article class="doc-article">
    <nav class="breadcrumb" aria-label="Breadcrumb">
      <a href="/">Design System</a>
      <span aria-hidden="true">/</span>
      <span>{html.escape(crumb)}</span>
    </nav>
    <h1>{html.escape(title)}</h1>
    {meta_html}
    <div class="specimen-banner">
      <div>
        <strong>Interactive visual specimen</strong>
        <p>Inspect synthetic light, dark and marketing examples alongside this specification.</p>
      </div>
      <a class="btn" href="{specimen_href}">{html.escape(specimen_label)}</a>
    </div>
    {body_html}
  </article>
  <aside class="doc-toc" aria-label="On this page">
    <p class="doc-toc-title">On this page</p>
    <ul>
      {toc_items}
    </ul>
  </aside>
</main>
{page_footer()}
</body>
</html>
"""


def transform_specimen(
    raw_html: str,
    *,
    nav_key: str,
    canonical_path: str,
) -> str:
    """Adapt a standalone HTML specimen for serving from design.rapadura.net."""
    updated = re.sub(
        r'@font-face\{[^}]*data:font/woff2;base64,[^}]*\}',
        SHARED_FONT_CSS,
        raw_html,
        count=1,
    )

    def bar_link(href: str, label: str, key: str) -> str:
        cur = ' aria-current="page"' if nav_key == key else ""
        return f'<a href="{href}"{cur}>{html.escape(label)}</a>'

    head_inject = (
        f'\n<link rel="canonical" href="{BASE_URL}{canonical_path}">'
        '\n<link rel="icon" href="/assets/icons/favicon.svg" type="image/svg+xml">'
        '\n<link rel="icon" href="/assets/icons/favicon-32.png" sizes="32x32" type="image/png">'
        '\n<link rel="icon" href="/assets/icons/favicon.ico" sizes="any">'
        '\n<link rel="apple-touch-icon" href="/assets/icons/apple-touch-icon.png">'
        '\n<style>'
        ':root{--font-sans:Lexend,system-ui,-apple-system,sans-serif;'
        '--font-mono:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace;'
        '--foreground:#221a13;--muted-foreground:#6f6357;--border:#d8ccbb;'
        '--ring:#b5541c;--primary:#b5541c;--radius:14px;color-scheme:light;background:#fcfaf6}'
        '@media(prefers-color-scheme:dark){:root{color-scheme:dark;background:#171310;'
        '--foreground:#efe7db;--muted-foreground:#a69886;--border:#3d322a;'
        '--ring:#e8884a;--primary:#e8884a}}'
        'html,body{background:inherit}'
        'main{width:100%;max-width:72rem;margin:0 auto;padding:2rem 1.25rem 3.5rem}'
        '.rp-specimen-bar{background:#22140c;color:#f3e2c9;border-bottom:1px solid rgba(243,226,201,.18);'
        'font:500 .9rem/1.4 Lexend,system-ui,sans-serif}'
        '.rp-specimen-bar-inner{max-width:72rem;margin:0 auto;padding:.65rem 1.25rem;'
        'display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:.65rem 1.25rem}'
        '.rp-specimen-brand{display:inline-flex;align-items:center;gap:.6rem;min-height:44px;'
        'color:#f3e2c9;text-decoration:none;font-weight:600;font-size:.98rem}'
        '.rp-specimen-brand svg{width:28px;height:28px;flex:none}'
        '.rp-specimen-brand-sub{font-weight:400;color:rgba(243,226,201,.75);font-size:.88rem}'
        '.rp-specimen-bar nav{display:flex;flex-wrap:wrap;align-items:center;gap:.25rem}'
        '.rp-specimen-bar nav a{display:inline-flex;align-items:center;min-height:44px;padding:.35rem .75rem;'
        'border-radius:.5rem;color:#f3e2c9;text-decoration:none;font-size:.88rem;font-weight:500}'
        '.rp-specimen-bar nav a:hover{background:#3b2416}'
        '.rp-specimen-bar nav a[aria-current="page"]{background:#3b2416;color:#f0a26f;font-weight:600}'
        '.rp-specimen-bar :focus-visible{outline:3px solid #e8884a;outline-offset:2px}'
        '</style>'
    )
    updated = updated.replace("</head>", head_inject + "\n</head>", 1)
    bar = (
        '<div class="rp-specimen-bar" role="region" aria-label="Design system navigation">'
        '<div class="rp-specimen-bar-inner">'
        f'<a class="rp-specimen-brand" href="/">{BRAND_SVG}'
        '<span>Rapadura Network <span class="rp-specimen-brand-sub">/ design</span></span></a>'
        '<nav aria-label="Design system">'
        f'{bar_link("/", "Overview", "home")}'
        f'{bar_link("/application/", "Application", "application")}'
        f'{bar_link("/landing/", "Landing", "landing")}'
        f'{bar_link("/specimens/application.html", "App specimen", "app-specimen")}'
        f'{bar_link("/specimens/landing.html", "Landing specimen", "landing-specimen")}'
        '</nav></div></div>'
    )
    updated = re.sub(r"(<body[^>]*>)", r"\1\n" + bar, updated, count=1)
    return updated


def build(root: Path, out: Path) -> None:
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "application").mkdir()
    (out / "landing").mkdir()
    (out / "specimens").mkdir()
    shutil.copytree(root / "assets", out / "assets")
    shutil.copy2(root / "site" / "style.css", out / "assets" / "style.css")

    (out / "index.html").write_text(render_home(), encoding="utf-8")

    app_md = (root / "application.md").read_text(encoding="utf-8")
    (out / "application" / "index.html").write_text(
        render_spec_page(
            app_md,
            nav_key="application",
            canonical_path="/application/",
            crumb="Application specification",
            description="Application-wide visual design system specification for Rapadura Network first-party surfaces.",
            specimen_href="/specimens/application.html",
            specimen_label="Open application specimen",
        ),
        encoding="utf-8",
    )

    landing_md = (root / "landing.md").read_text(encoding="utf-8")
    (out / "landing" / "index.html").write_text(
        render_spec_page(
            landing_md,
            nav_key="landing",
            canonical_path="/landing/",
            crumb="Landing foundations",
            description="Visual foundations, palette measurements, and typography rules for the Rapadura Network landing page.",
            specimen_href="/specimens/landing.html",
            specimen_label="Open landing specimen",
        ),
        encoding="utf-8",
    )

    app_spec_html = (root / "application-design-system.html").read_text(encoding="utf-8")
    (out / "specimens" / "application.html").write_text(
        transform_specimen(
            app_spec_html,
            nav_key="app-specimen",
            canonical_path="/specimens/application.html",
        ),
        encoding="utf-8",
    )

    landing_spec_html = (root / "landing-design-system.html").read_text(encoding="utf-8")
    (out / "specimens" / "landing.html").write_text(
        transform_specimen(
            landing_spec_html,
            nav_key="landing-specimen",
            canonical_path="/specimens/landing.html",
        ),
        encoding="utf-8",
    )

    (out / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n",
        encoding="utf-8",
    )

    urls = [
        f"{BASE_URL}/",
        f"{BASE_URL}/application/",
        f"{BASE_URL}/landing/",
        f"{BASE_URL}/specimens/application.html",
        f"{BASE_URL}/specimens/landing.html",
    ]
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls)
        + "</urlset>\n"
    )
    (out / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    (out / "llms.txt").write_text(
        f"""# Rapadura Design System

> Visual design system specifications, brand tokens, typography, and interactive visual specimens for Rapadura Network (PHP Com Rapadura).

## Pages

- [Overview & tokens]({BASE_URL}/)
- [Application-wide specification]({BASE_URL}/application/)
- [Landing visual foundations]({BASE_URL}/landing/)
- [Application interactive specimen]({BASE_URL}/specimens/application.html)
- [Landing interactive specimen]({BASE_URL}/specimens/landing.html)

## Source repository

- [rtio/rapadura-design]({REPO_URL})
- [Application specification (Markdown)]({REPO_URL}/blob/main/application.md)
- [Landing foundations (Markdown)]({REPO_URL}/blob/main/landing.md)
""",
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent / "dist")
    args = parser.parse_args()
    build(args.root, args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())

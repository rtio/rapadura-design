#!/usr/bin/env python3
"""Build the static site for https://design.rapadura.net/ using stdlib only."""
import argparse
import html
import json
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

FOUNDATIONS = [
    ("logo", "Logo", "The block mark, the lockup, clear space and what never to do."),
    ("color", "Colour", "Palette, themes, surfaces, caramel rules, feedback pairs and measured contrast."),
    ("typography", "Typography", "Lexend, the weight ladder, the scale, setting type and case."),
    ("shape-space-layout", "Shape, space and layout", "Radii, hairlines instead of shadows, spacing, density, shells and breakpoints."),
    ("motion-layers", "Motion and layers", "Brief response transitions, reduced motion and the one layer ladder."),
    ("voice", "Voice", "Portuguese, sentence case, buttons that name the outcome and exact outcome vocabulary."),
    ("accessibility", "Accessibility", "Contrast, keyboard and focus, targets, forms, status messages, reflow and motion."),
]

HOME_TYPE_STYLES = [
    "text-hero-title",
    "text-page-title",
    "text-section-title",
    "text-body",
    "text-label",
    "text-code",
]

EXAMPLE_CSS = (
    "html,body{margin:0}"
    ".demo{padding:24px;background:var(--rp-surface-page);color:var(--rp-text-primary);font-family:var(--rp-font-sans)}"
    ".demo-rows{display:grid;gap:20px}"
    ".demo-row{display:flex;flex-wrap:wrap;align-items:center;gap:12px}"
    ".demo-cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:16px;align-items:start}"
    ".demo-label{margin:0 0 8px;font:400 0.8rem/1.4 var(--rp-font-sans);color:var(--rp-text-secondary)}"
    ".demo-raised{padding:16px;border-radius:var(--rp-radius-card);background:var(--rp-surface-raised)}"
)

EXAMPLE_RESIZE_JS = (
    "(function(){function fit(f){try{var b=f.contentDocument&&f.contentDocument.body;"
    "if(b){f.style.height=Math.ceil(b.getBoundingClientRect().height)+'px';}}catch(e){}}"
    "document.querySelectorAll('iframe.example').forEach(function(f){function watch(){fit(f);"
    "if('ResizeObserver' in window&&f.contentDocument&&f.contentDocument.body){"
    "new ResizeObserver(function(){fit(f);}).observe(f.contentDocument.body);}}"
    "f.addEventListener('load',watch);"
    "if(f.contentDocument&&f.contentDocument.readyState==='complete'){watch();}});})();"
)

TOKEN_FAMILIES = [
    ("spacing", "Spacing"),
    ("radius", "Radius"),
    ("size", "Sizes"),
    ("border", "Lines and focus"),
    ("shadow", "Inset hairlines"),
    ("zIndex", "Layers"),
    ("breakpoint", "Breakpoints"),
]


def load_tokens(root: Path) -> dict:
    return json.loads((root / "tokens.json").read_text(encoding="utf-8"))


def theme_ids(tokens: dict) -> list[str]:
    return [theme["id"] for theme in tokens["color"]["themes"]]


def token_value(token: dict, theme: str, first: str) -> str:
    value = token["value"]
    return value if isinstance(value, str) else value.get(theme, value[first])


def css_value(value: str) -> str:
    alias = re.fullmatch(r"\{([^}]+)\}", value)
    return f"var(--{alias.group(1)})" if alias else value


def resolve_color(tokens: dict, name: str, theme: str) -> str:
    """Follow aliases until a literal colour is reached."""
    first = theme_ids(tokens)[0]
    by_name = {token["name"]: token for token in tokens["color"]["tokens"]}
    value = token_value(by_name[name], theme, first)
    for _ in range(16):
        alias = re.fullmatch(r"\{([^}]+)\}", value)
        if not alias:
            return value
        value = token_value(by_name[alias.group(1)], theme, first)
    raise ValueError(f"alias chain too deep for {name}")


def text_styles(tokens: dict) -> dict[str, dict]:
    styles: dict[str, dict] = {}
    for group in tokens["type"]["groups"]:
        for style in group["styles"]:
            styles[style["name"]] = {**style, "family": style.get("family", group["family"])}
    return styles


def style_css(style: dict) -> str:
    css = (
        f"font-family:var(--rp-font-{style['family']});font-size:{style['fontSize']};"
        f"line-height:{style['lineHeight']};font-weight:{style['fontWeight']}"
    )
    if "letterSpacing" in style:
        css += f";letter-spacing:{style['letterSpacing']}"
    return css


def style_spec(style: dict) -> str:
    spec = f"{style['fontSize']} / {style['lineHeight']} · {style['fontWeight']}"
    if "letterSpacing" in style:
        spec += f" · {style['letterSpacing']}"
    return spec


def render_tokens_css(tokens: dict) -> str:
    """Compile tokens.json into the custom properties every page and component reads."""
    themes = theme_ids(tokens)
    first = themes[0]
    colors = tokens["color"]["tokens"]
    shadows = tokens.get("shadow", {}).get("tokens", [])
    lines: list[str] = ["/* Generated from tokens.json by scripts/build.py. Do not edit. */"]

    for font in tokens["type"]["fonts"]:
        face = (
            f"@font-face{{font-family:{font['family']};font-style:{font.get('style', 'normal')};"
            f"font-weight:{font['weight']};font-display:swap;"
            f"src:url('/{font['file']}') format('woff2');"
        )
        if "unicodeRange" in font:
            face += f"unicode-range:{font['unicodeRange'].replace(', ', ',')};"
        lines.append(face + "}")

    def declarations(theme: str, only_themed: bool) -> list[str]:
        decl = []
        for token in colors + shadows:
            if only_themed and isinstance(token["value"], str):
                continue
            decl.append(f"  --{token['name']}: {css_value(token_value(token, theme, first))};")
        return decl

    root = ["  color-scheme: light;"] + declarations(first, only_themed=False)
    for key, family in tokens.items():
        if key in ("color", "type", "shadow") or not isinstance(family, dict) or "tokens" not in family:
            continue
        root += [f"  --{token['name']}: {token['value']};" for token in family["tokens"]]
    root += [f"  --rp-font-{key}: {stack};" for key, stack in tokens["type"]["families"].items()]
    lines.append(":root {\n" + "\n".join(root) + "\n}")

    schemes = {"light": "light"}
    for theme in themes[1:]:
        schemes[theme] = "dark"
    if "dark" in themes:
        dark = "\n".join("  " + d for d in ["  color-scheme: dark;"] + declarations("dark", only_themed=True))
        lines.append("@media (prefers-color-scheme: dark) {\n  :root {\n" + dark + "\n  }\n}")
    for theme in themes:
        block = [f"  color-scheme: {schemes[theme]};"] + declarations(theme, only_themed=True)
        lines.append(f'[data-rp-theme="{theme}"] {{\n' + "\n".join(block) + "\n}")
    return "\n".join(lines) + "\n"


def contrast_ratio(foreground: str, background: str) -> float:
    """WCAG 2 contrast of two hex colours. An 8-digit foreground is composited over the background."""

    def channels(value: str) -> list[float]:
        value = value.lstrip("#")
        return [int(value[i : i + 2], 16) for i in (0, 2, 4)]

    fg, bg = channels(foreground), channels(background)
    if len(foreground.lstrip("#")) == 8:
        alpha = int(foreground.lstrip("#")[6:8], 16) / 255
        fg = [fg[i] * alpha + bg[i] * (1 - alpha) for i in range(3)]
    lum = [relative_luminance("#" + "".join(f"{round(c):02x}" for c in colour)) for colour in (fg, bg)]
    return (max(lum) + 0.05) / (min(lum) + 0.05)


def relative_luminance(hex_color: str) -> float:
    value = hex_color.lstrip("#")[:6]
    channels = []
    for i in (0, 2, 4):
        c = int(value[i : i + 2], 16) / 255
        channels.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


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
<link rel="stylesheet" href="/assets/tokens.css">
<link rel="stylesheet" href="/assets/header.css">
<link rel="stylesheet" href="/assets/style.css">
</head>"""


def page_header(current: str, marketing: bool = False) -> str:
    def nav_link(href: str, label: str, key: str) -> str:
        cur = ' aria-current="page"' if current == key else ""
        text = html.escape(label)
        return f'<a href="{href}"{cur} data-label="{text}">{text}</a>'

    theme = ' data-rp-theme="marketing"' if marketing else ""
    return f"""<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header"{theme}>
  <div class="container header-inner">
    <a class="brand" href="/">{BRAND_SVG}<span>Rapadura Network <span class="brand-sub">/ design</span></span></a>
    <button class="nav-toggle" type="button" hidden aria-expanded="false" aria-controls="design-nav">Menu</button>
    <nav class="site-nav" id="design-nav" aria-label="Design system">
      {nav_link('/', 'Overview', 'home')}
      {nav_link('/foundations/', 'Foundations', 'foundations')}
      {nav_link('/components/', 'Components', 'components')}
      {nav_link('/application/', 'Application', 'application')}
      {nav_link('/landing/', 'Landing', 'landing')}
      {nav_link('/specimens/application.html', 'App specimen', 'app-specimen')}
      {nav_link('/specimens/landing.html', 'Landing specimen', 'landing-specimen')}
    </nav>
  </div>
</header>
<script>
(() => {{
  const button = document.querySelector('.nav-toggle');
  button.hidden = false;
  button.addEventListener('click', () => {{
    button.setAttribute('aria-expanded', String(button.getAttribute('aria-expanded') === 'false'));
  }});
  const nav = document.getElementById('design-nav');
  nav.parentElement.addEventListener('keydown', event => {{
    if (event.key === 'Escape' && button.offsetWidth && button.getAttribute('aria-expanded') === 'true') {{
      button.setAttribute('aria-expanded', 'false');
      button.focus();
    }}
  }});
}})();
</script>"""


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


def color_swatches(tokens: dict, names: list[str]) -> str:
    swatches = []
    for token in tokens["color"]["tokens"]:
        if token["name"] not in names:
            continue
        bg = resolve_color(tokens, token["name"], theme_ids(tokens)[0])
        fg = "#221a13" if relative_luminance(bg) > 0.3 else "#f3e2c9"
        use = token["usage"].removeprefix("Palette. ")
        swatches.append(
            f'<div class="swatch">'
            f'<div class="swatch-chip" style="background:{bg};color:{fg}"><span>{bg}</span></div>'
            f'<div class="swatch-meta"><code>--{token["name"]}</code><span>{html.escape(use)}</span></div>'
            f'</div>'
        )
    return "".join(swatches)


def palette_names(tokens: dict) -> list[str]:
    return [t["name"] for t in tokens["color"]["tokens"] if t["usage"].startswith("Palette.")]


def role_table(tokens: dict, *, with_usage: bool) -> str:
    themes = tokens["color"]["themes"]
    palette = set(palette_names(tokens))
    rows = []
    for token in tokens["color"]["tokens"]:
        if token["name"] in palette:
            continue
        cells = "".join(f"<td>{color_cell(resolve_color(tokens, token['name'], t['id']))}</td>" for t in themes)
        usage = f"<td>{html.escape(token['usage'])}</td>" if with_usage else ""
        rows.append(f"<tr><td><code>--{html.escape(token['name'])}</code></td>{cells}{usage}</tr>")
    head = "".join(f'<th scope="col">{html.escape(t["name"])}</th>' for t in themes)
    usage_head = '<th scope="col">Use</th>' if with_usage else ""
    return (
        '<div class="table-wrap" tabindex="0" role="region" aria-label="Semantic color roles across themes">'
        f'<table><thead><tr><th scope="col">Role token</th>{head}{usage_head}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
    )


def type_rows(tokens: dict, names: list[str] | None = None) -> str:
    rows = []
    for name, style in text_styles(tokens).items():
        if names is not None and name not in names:
            continue
        sample = style.get("sample") or "Rapadura Network"
        rows.append(
            '<div class="type-row">'
            f'<div class="type-label">{html.escape(style["usage"].split(".")[0])}<br>'
            f'<code>{html.escape(name)} · {html.escape(style_spec(style))}</code></div>'
            f'<div class="type-sample" style="{style_css(style)}">{html.escape(sample)}</div>'
            '</div>'
        )
    return "".join(rows)


def render_home(tokens: dict) -> str:
    swatches = color_swatches(tokens, palette_names(tokens))
    roles = role_table(tokens, with_usage=False)
    home_type = type_rows(tokens, HOME_TYPE_STYLES)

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
        <a class="btn" href="/components/">Browse components</a>
        <a class="btn secondary" href="/foundations/">Read the foundations</a>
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
          <h3>Foundations</h3>
          <p>Logo, colour, typography, shape and space, motion and layers, voice and accessibility, plus every token rendered from <code>tokens.json</code>.</p>
          <div class="card-links">
            <a href="/foundations/">Read foundations</a>
            <a href="/foundations/tokens/">All tokens</a>
          </div>
        </article>
        <article class="card">
          <h3>Components</h3>
          <p>Reference HTML and CSS for buttons, status, forms, surfaces, data, navigation and code, each shown live with its guidelines, and two composed screens.</p>
          <div class="card-links">
            <a href="/components/">Browse components</a>
            <a href="/components/screens/">See the screens</a>
          </div>
        </article>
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
          <p>This repository owns the specifications, tokens, reference components and this site. First-party React and adapted Catalyst components stay in <code>rtio/rapadura</code> under <code>frontend/src/ui/</code>.</p>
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
        {swatches}
      </div>
    </div>
  </section>

  <section class="section" id="roles">
    <div class="container">
      <div class="section-head">
        <h2>Semantic roles and feedback</h2>
        <p>Workspace surfaces follow the visitor's OS light/dark preference. Marketing surfaces apply <code>data-rp-theme="marketing"</code>.</p>
      </div>
      {roles}
      <div class="notice-grid" role="group" aria-label="Semantic feedback samples">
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
        <p>Self-hosted Lexend for all prose, navigation and controls. The larger the type, the lighter it is set: 500 for display, 600 for headings and buttons, 500 for labels, 400 for reading. Nothing above 600. System monospace strictly for commands, digests, keys and code.</p>
      </div>
      <div class="type-list">
        {home_type}
      </div>
      <p class="section-more"><a href="/foundations/typography/">Typography rules</a> · <a href="/foundations/tokens/#type">All text styles</a></p>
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

    head_inject = (
        f'\n<link rel="canonical" href="{BASE_URL}{canonical_path}">'
        '\n<link rel="icon" href="/assets/icons/favicon.svg" type="image/svg+xml">'
        '\n<link rel="icon" href="/assets/icons/favicon-32.png" sizes="32x32" type="image/png">'
        '\n<link rel="icon" href="/assets/icons/favicon.ico" sizes="any">'
        '\n<link rel="apple-touch-icon" href="/assets/icons/apple-touch-icon.png">'
        '\n<link rel="stylesheet" href="/assets/tokens.css">'
        '\n<link rel="stylesheet" href="/assets/header.css">'
        '\n<style>'
        ':root{--font-sans:Lexend,system-ui,-apple-system,sans-serif;'
        '--font-mono:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace;'
        '--foreground:#221a13;--muted-foreground:#6f6357;--border:#d8ccbb;'
        '--ring:#b5541c;--primary:#b5541c;--radius:14px;color-scheme:light;background:#fcfaf6}'
        '@media(prefers-color-scheme:dark){:root{color-scheme:dark;background:#171310;'
        '--foreground:#efe7db;--muted-foreground:#a69886;--border:#3d322a;'
        '--ring:#e8884a;--primary:#e8884a}}'
        'html,body{background:inherit}'
        'main{width:100%;max-width:var(--rp-container-reading);margin:0 auto;padding:2rem 1.25rem 3.5rem}'
        '</style>'
    )
    updated = updated.replace("</head>", head_inject + "\n</head>", 1)
    # The same header as every other page, so nothing moves when navigating to a specimen.
    updated = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + page_header(nav_key), updated, count=1)
    updated = re.sub(r"<main(?![^>]*\bid=)", '<main id="main"', updated, count=1)
    return updated


def render_doc_page(
    *,
    title: str,
    body_html: str,
    toc: list[tuple[int, str, str]],
    nav_key: str,
    canonical_path: str,
    crumbs: list[tuple[str, str | None]],
    description: str,
    wide: bool = False,
    script: str = "",
) -> str:
    """A reading page: breadcrumb, one h1, body and an optional table of contents."""
    crumb_html = '<a href="/">Design System</a>'
    for label, href in crumbs:
        crumb_html += '\n      <span aria-hidden="true">/</span>\n      '
        crumb_html += (
            f'<a href="{href}">{html.escape(label)}</a>' if href else f"<span>{html.escape(label)}</span>"
        )
    toc_items = "\n".join(
        f'<li class="toc-h{level}"><a href="#{sid}">{html.escape(label)}</a></li>'
        for level, sid, label in toc
    )
    aside = (
        f"""
  <aside class="doc-toc" aria-label="On this page">
    <p class="doc-toc-title">On this page</p>
    <ul>
      {toc_items}
    </ul>
  </aside>"""
        if toc
        else ""
    )
    shell_class = "container doc-shell" + (" doc-shell-wide" if wide else "") + ("" if toc else " doc-shell-full")
    script_html = f"\n<script>{script}</script>" if script else ""
    return f"""{page_head(f'{title} — Rapadura Design System', description, canonical_path)}
<body>
{page_header(nav_key)}
<main id="main" class="{shell_class}">
  <article class="doc-article">
    <nav class="breadcrumb" aria-label="Breadcrumb">
      {crumb_html}
    </nav>
    <h1>{html.escape(title)}</h1>
    {body_html}
  </article>{aside}
</main>
{page_footer()}{script_html}
</body>
</html>
"""


def card(title: str, text: str, links: list[tuple[str, str]]) -> str:
    link_html = "".join(f'<a href="{href}">{html.escape(label)}</a>' for href, label in links)
    return (
        f'<article class="card"><h2>{html.escape(title)}</h2><p>{html.escape(text)}</p>'
        f'<div class="card-links">{link_html}</div></article>'
    )


def render_foundations_index() -> str:
    cards = [card(title, text, [(f"/foundations/{slug}/", f"Read {title.lower()}")]) for slug, title, text in FOUNDATIONS]
    cards.append(
        card(
            "Tokens",
            "Every colour, text style, space, radius, size, layer and breakpoint, rendered from tokens.json.",
            [("/foundations/tokens/", "See all tokens")],
        )
    )
    body = (
        '<p class="doc-lead">The rules behind every Rapadura surface: one identity, three layouts, '
        "set in Lexend on warm browns and one caramel.</p>"
        f'<div class="card-grid">{"".join(cards)}</div>'
    )
    return render_doc_page(
        title="Foundations",
        body_html=body,
        toc=[],
        nav_key="foundations",
        canonical_path="/foundations/",
        crumbs=[("Foundations", None)],
        description="Logo, colour, typography, shape, motion, voice and accessibility foundations of the Rapadura design system.",
        wide=True,
    )


def render_foundation_page(md_text: str, slug: str, description: str) -> str:
    title, _, body_html, toc = render_markdown(md_text)
    return render_doc_page(
        title=title,
        body_html=body_html,
        toc=toc,
        nav_key="foundations",
        canonical_path=f"/foundations/{slug}/",
        crumbs=[("Foundations", "/foundations/"), (title, None)],
        description=description,
    )


def token_table(family: dict, label: str, visual) -> str:
    rows = "".join(
        f"<tr><td><code>--{html.escape(t['name'])}</code></td><td>{visual(t)}<code>{html.escape(str(token_value(t, 'light', 'light')))}</code></td>"
        f"<td>{html.escape(t.get('usage', ''))}</td></tr>"
        for t in family["tokens"]
    )
    return (
        f'<div class="table-wrap" tabindex="0" role="region" aria-label="{html.escape(label)} tokens">'
        '<table><thead><tr><th scope="col">Token</th><th scope="col">Value</th><th scope="col">Use</th></tr></thead>'
        f"<tbody>{rows}</tbody></table></div>"
    )


def render_tokens_page(tokens: dict) -> str:
    toc = [(2, "palette", "Palette"), (2, "roles", "Semantic roles"), (2, "type", "Text styles")]
    parts = [
        '<p class="doc-lead">Generated from <code>tokens.json</code>, the single source for every value on this site. '
        "Components read these as <code>--rp-</code> custom properties from <code>/assets/tokens.css</code>.</p>",
        '<h2 id="palette">Palette</h2><p>Fixed shades. A primitive never changes with the theme; components consume the semantic roles.</p>'
        f'<div class="swatch-grid">{color_swatches(tokens, palette_names(tokens))}</div>',
        '<h2 id="roles">Semantic roles</h2><p>Values per theme. Set <code>data-rp-theme</code> to <code>light</code>, <code>dark</code> or <code>marketing</code> on any band; without it the page follows the OS preference.</p>'
        + role_table(tokens, with_usage=True),
        '<h2 id="type">Text styles</h2>',
    ]
    for group in tokens["type"]["groups"]:
        names = [style["name"] for style in group["styles"]]
        note = f"<p>{html.escape(group['note'])}</p>" if group.get("note") else ""
        parts.append(f'<h3 id="type-{slugify(group["name"], {})}">{html.escape(group["name"])}</h3>{note}')
        parts.append(f'<div class="type-list">{type_rows(tokens, names)}</div>')

    def visual_for(key: str):
        if key == "spacing":
            return lambda t: f'<span class="token-bar" style="width:{t["value"]}" aria-hidden="true"></span>'
        if key == "radius":
            return lambda t: f'<span class="token-box" style="border-radius:{t["value"]}" aria-hidden="true"></span>'
        return lambda t: ""

    for key, label in TOKEN_FAMILIES:
        family = tokens.get(key)
        if not family:
            continue
        toc.append((2, key.lower(), label))
        note = f"<p>{html.escape(family['note'])}</p>" if family.get("note") else ""
        parts.append(f'<h2 id="{key.lower()}">{html.escape(label)}</h2>{note}{token_table(family, label, visual_for(key))}')
    return render_doc_page(
        title="Tokens",
        body_html="\n".join(parts),
        toc=toc,
        nav_key="foundations",
        canonical_path="/foundations/tokens/",
        crumbs=[("Foundations", "/foundations/"), ("Tokens", None)],
        description="Every Rapadura design token: palette, semantic roles per theme, text styles, spacing, radius, sizes, layers and breakpoints.",
        wide=True,
    )


def load_components(root: Path) -> tuple[list[str], list[dict]]:
    registry = json.loads((root / "components" / "index.json").read_text(encoding="utf-8"))
    components = []
    for entry in registry["components"]:
        folder = root / "components" / entry["name"]
        script_path = folder / "example.js"
        components.append(
            {
                **entry,
                "readme": (folder / "README.md").read_text(encoding="utf-8"),
                "example": (folder / "example.html").read_text(encoding="utf-8"),
                "script": script_path.read_text(encoding="utf-8") if script_path.exists() else "",
            }
        )
    return registry["groups"], components


def example_frame(component: dict) -> str:
    script = f"<script>{component['script']}</script>" if component["script"] else ""
    document = (
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta name="color-scheme" content="light dark">'
        f"<title>{component['name']}</title>"
        '<link rel="stylesheet" href="/assets/tokens.css">'
        '<link rel="stylesheet" href="/assets/components.css">'
        f"<style>{EXAMPLE_CSS}</style></head><body>{component['example']}{script}</body></html>"
    )
    return (
        f'<iframe class="example" title="{html.escape(component["name"])} live example" loading="lazy" '
        f'height="{int(component["height"])}" srcdoc="{html.escape(document, quote=True)}"></iframe>'
    )


def component_section(component: dict) -> str:
    slug = component["name"].lower()
    text = re.sub(r"^# .*\n+", "", component["readme"], count=1)
    summary, _, rest = text.partition("\n## ")
    rest = ("## " + rest) if rest else ""
    rest = re.sub(r"^### ", "#### ", rest, flags=re.M)
    rest = re.sub(r"^## ", "### ", rest, flags=re.M)
    _, _, summary_html, _ = render_markdown(summary)
    _, _, rest_html, _ = render_markdown(rest)
    rest_html = re.sub(r'<h(\d) id="', rf'<h\1 id="{slug}-', rest_html)
    rest_html = rest_html.replace('aria-label="Specification table ', f'aria-label="{component["name"]} table ')
    source = component["example"].rstrip()
    if component["script"]:
        source += "\n<script>\n" + component["script"].rstrip() + "\n</script>"
    source_html = (
        '<details class="example-source"><summary>View HTML</summary>'
        '<div class="source-actions"><button type="button" data-copy-example hidden>Copy HTML</button>'
        '<button type="button" data-download-example hidden>Download full example</button>'
        '<span role="status"></span></div>'
        f'<pre tabindex="0" aria-label="{html.escape(component["name"])} HTML"><code>{html.escape(source, quote=False)}</code></pre>'
        '<p>Use the markup with the <a href="/components/#stylesheet-setup">component stylesheets</a>. '
        'The downloaded page includes the example layout and loads its stylesheets from design.rapadura.net.</p>'
        '</details>'
    )
    return (
        f'<section class="component" aria-labelledby="{slug}">'
        f'<h2 id="{slug}">{html.escape(component["name"])}</h2>'
        f"{summary_html}\n{example_frame(component)}\n{source_html}\n{rest_html}</section>"
    )


def component_summary(component: dict) -> str:
    text = re.sub(r"^# .*\n+", "", component["readme"], count=1)
    return text.split("\n", 1)[0].strip()


def component_jumps(label: str, destinations: list[tuple[str, str]]) -> str:
    links = "".join(f'<li><a href="#{slug}">{html.escape(name)}</a></li>' for slug, name in destinations)
    return (
        f'<nav class="component-jumps" aria-label="{label}">'
        f'<details><summary>{label}</summary><ul>{links}</ul></details></nav>'
    )


def render_components_index(groups: list[str], components: list[dict]) -> str:
    families = []
    for group in groups:
        slug = group.lower()
        items = "".join(
            f'<li><a href="/components/{slug}/#{c["name"].lower()}">{html.escape(c["name"])}</a>'
            f'<span>{render_inline(component_summary(c))}</span></li>'
            for c in components if c["group"] == group
        )
        families.append(
            f'<section class="component-group"><h2 id="{slug}" tabindex="-1">'
            f'<a href="/components/{slug}/">{html.escape(group)}</a></h2>'
            f'<ul class="component-list">{items}</ul></section>'
        )
    styles = ('<link rel="stylesheet" href="/assets/tokens.css">\n'
              '<link rel="stylesheet" href="/assets/components.css">')
    setup = (
        '<section class="component-setup"><h2 id="stylesheet-setup">Stylesheet setup</h2>'
        '<p>Save <a href="/assets/tokens.css" download>tokens.css</a> and '
        '<a href="/assets/components.css" download>components.css</a> in your site’s '
        '<code>/assets/</code> directory. Add these lines to your page head in order.</p>'
        f'<pre tabindex="0" aria-label="Stylesheet links"><code>{html.escape(styles, quote=False)}</code></pre>'
        '<p>For Lexend, put the <a href="/assets/fonts/lexend-latin.woff2" download>Latin</a> and '
        '<a href="/assets/fonts/lexend-latin-ext.woff2" download>extended Latin</a> fonts and '
        '<a href="/assets/fonts/OFL.txt" download>their license</a> in <code>/assets/fonts/</code>.</p>'
        '<p>Components use <code>rp-</code> classes. Interactive examples include their own script. '
        'The application’s React components live in <code>rtio/rapadura</code>.</p></section>'
    )
    body = (
        '<p class="doc-lead">Browse live HTML and CSS examples by component family. '
        '<a href="#stylesheet-setup">Set up the stylesheets</a>.</p>'
        + component_jumps("Jump to family", [(g.lower(), g) for g in groups])
        + '<div class="component-families">' + "".join(families) + '</div>' + setup
    )
    return render_doc_page(
        title="Components", body_html=body, toc=[], nav_key="components", canonical_path="/components/",
        crumbs=[("Components", None)],
        description="Live reference components of the Rapadura design system, grouped by family.",
        wide=True,
    )


def render_component_group(group: str, components: list[dict], example_tools: str) -> str:
    members = [c for c in components if c["group"] == group]
    destinations = [(c["name"].lower(), c["name"]) for c in members]
    body = component_jumps("Jump to component", destinations) if len(members) > 1 else ""
    body += "\n".join(component_section(c) for c in members)
    return render_doc_page(
        title=group,
        body_html=body,
        toc=[(2, slug, label) for slug, label in destinations] if len(members) > 1 and group != "Screens" else [],
        nav_key="components",
        canonical_path=f"/components/{group.lower()}/",
        crumbs=[("Components", f"/components/#{group.lower()}"), (group, None)],
        description=f"{group} components of the Rapadura design system, shown live with their guidelines: "
        + ", ".join(c["name"] for c in members) + ".",
        wide=True, script=EXAMPLE_RESIZE_JS + "\n" + example_tools,
    )


def build(root: Path, out: Path) -> None:
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "application").mkdir()
    (out / "landing").mkdir()
    (out / "specimens").mkdir()
    shutil.copytree(root / "assets", out / "assets")
    shutil.copy2(root / "site" / "style.css", out / "assets" / "style.css")
    shutil.copy2(root / "site" / "header.css", out / "assets" / "header.css")
    shutil.copy2(root / "components" / "components.css", out / "assets" / "components.css")

    tokens = load_tokens(root)
    (out / "assets" / "tokens.css").write_text(render_tokens_css(tokens), encoding="utf-8")

    (out / "index.html").write_text(render_home(tokens), encoding="utf-8")

    pages = ["/foundations/", "/foundations/tokens/", "/components/"]
    (out / "foundations").mkdir()
    (out / "foundations" / "index.html").write_text(render_foundations_index(), encoding="utf-8")
    (out / "foundations" / "tokens").mkdir()
    (out / "foundations" / "tokens" / "index.html").write_text(render_tokens_page(tokens), encoding="utf-8")
    for slug, _, description in FOUNDATIONS:
        md_text = (root / "foundations" / f"{slug}.md").read_text(encoding="utf-8")
        (out / "foundations" / slug).mkdir()
        (out / "foundations" / slug / "index.html").write_text(
            render_foundation_page(md_text, slug, description), encoding="utf-8"
        )
        pages.append(f"/foundations/{slug}/")

    groups, components = load_components(root)
    (out / "components").mkdir()
    (out / "components" / "index.html").write_text(render_components_index(groups, components), encoding="utf-8")
    example_tools = (root / "site" / "example-tools.js").read_text(encoding="utf-8")
    for group in groups:
        (out / "components" / group.lower()).mkdir()
        (out / "components" / group.lower() / "index.html").write_text(
            render_component_group(group, components, example_tools), encoding="utf-8"
        )
        pages.append(f"/components/{group.lower()}/")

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
        *(f"{BASE_URL}{path}" for path in pages),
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

- [Overview]({BASE_URL}/)
- [Foundations: logo, colour, typography, shape, motion, voice, accessibility]({BASE_URL}/foundations/)
- [All tokens]({BASE_URL}/foundations/tokens/)
- [Components, live with guidelines]({BASE_URL}/components/)
- [Application-wide specification]({BASE_URL}/application/)
- [Landing visual foundations]({BASE_URL}/landing/)
- [Application interactive specimen]({BASE_URL}/specimens/application.html)
- [Landing interactive specimen]({BASE_URL}/specimens/landing.html)

## Source repository

- [rtio/rapadura-design]({REPO_URL})
- [Tokens (JSON)]({REPO_URL}/blob/main/tokens.json)
- [Component styles (CSS)]({REPO_URL}/blob/main/components/components.css)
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

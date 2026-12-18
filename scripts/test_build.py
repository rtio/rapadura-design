#!/usr/bin/env python3
"""Verify the generated design.rapadura.net static site."""
import base64
import html
import hashlib
import json
from pathlib import Path
import re
import tempfile
import unittest

import build as builder

ROOT = Path(__file__).resolve().parent.parent
REQUIRED_FILES = {
    "index.html",
    "404.html",
    "application/index.html",
    "landing/index.html",
    "specimens/application.html",
    "specimens/landing.html",
    "robots.txt",
    "sitemap.xml",
    "llms.txt",
    "assets/style.css",
    "assets/tokens.css",
    "assets/header.css",
    "assets/components.css",
    "foundations/index.html",
    "foundations/tokens/index.html",
    "foundations/typography/index.html",
    "components/index.html",
    "components/actions/index.html",
    "components/screens/index.html",
    "assets/fonts/lexend-latin.woff2",
    "assets/fonts/lexend-latin-ext.woff2",
    "assets/fonts/OFL.txt",
    "assets/icons/favicon.svg",
    "assets/icons/favicon.ico",
    "assets/icons/favicon-32.png",
    "assets/icons/apple-touch-icon.png",
}


def snapshot(directory: Path) -> dict[str, bytes]:
    return {
        p.relative_to(directory).as_posix(): p.read_bytes()
        for p in sorted(directory.rglob("*"))
        if p.is_file()
    }


class DesignSiteBuildTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # All checks read the same site. Determinism still builds a second tree.
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.out = Path(cls.tmp.name) / "dist"
        builder.build(ROOT, cls.out)

    def test_required_files_and_determinism(self):
        files = snapshot(self.out)
        self.assertTrue(REQUIRED_FILES.issubset(files.keys()), REQUIRED_FILES - set(files.keys()))

        second = Path(self.tmp.name) / "dist2"
        builder.build(ROOT, second)
        self.assertEqual(files, snapshot(second))

    def test_internal_links_and_assets_resolve(self):
        html_files = [p for p in self.out.rglob("*.html") if p.is_file()]
        self.assertEqual(len(html_files), 26)

        for page in html_files:
            content = page.read_text(encoding="utf-8")
            self.assertNotIn("fonts.googleapis.com", content)
            self.assertNotIn("fonts.gstatic.com", content)
            self.assertIn("https://design.rapadura.net/", content)
            for attr, target in re.findall(r'\b(href|src)="([^"]+)"', content):
                if target.startswith(("http://", "https://", "mailto:", "#", "data:")):
                    continue
                path_only = target.split("#", 1)[0].split("?", 1)[0]
                if not path_only:
                    continue
                if path_only.startswith("/"):
                    resolved = self.out / path_only.lstrip("/")
                else:
                    resolved = (page.parent / path_only).resolve()
                if path_only.endswith("/"):
                    resolved = resolved / "index.html"
                self.assertTrue(
                    resolved.is_file(),
                    f"broken {attr}={target!r} in {page.relative_to(self.out)}",
                )

    def test_specimens_share_hosted_fonts_and_keep_standalone_sources(self):
        for rel in ("specimens/application.html", "specimens/landing.html"):
            built = (self.out / rel).read_text(encoding="utf-8")
            self.assertNotIn("data:font/woff2;base64,", built)
            self.assertIn("/assets/fonts/lexend-latin.woff2", built)
            self.assertIn('<header class="site-header"', built)
            self.assertIn('href="/assets/header.css"', built)
            self.assertNotIn("rp-specimen-bar", built)
            self.assertIn("max-width:var(--rp-container-reading);margin:0 auto;padding:2rem 1.25rem 3.5rem", built)
            self.assertIn('aria-current="page"', built)
            self.assertIn("prefers-color-scheme:dark", built)

        for rel in ("application-design-system.html", "landing-design-system.html"):
            source = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("data:font/woff2;base64,", source)

    def test_pages_have_semantic_landmarks_and_spec_anchors(self):
        for rel in (
            "index.html",
            "application/index.html",
            "landing/index.html",
            "foundations/index.html",
            "foundations/tokens/index.html",
            "foundations/color/index.html",
            "components/index.html",
            "components/data/index.html",
        ):
            text = (self.out / rel).read_text(encoding="utf-8")
            self.assertEqual(len(re.findall(r"<main\b", text)), 1, rel)
            self.assertEqual(len(re.findall(r"<h1\b", text)), 1, rel)
            self.assertIn('href="#main"', text, rel)
            self.assertIn('aria-current="page"', text, rel)

        app_page = (self.out / "application/index.html").read_text(encoding="utf-8")
        self.assertIn("Palette primitives", app_page)
        self.assertIn("Shared component contracts", app_page)
        self.assertNotIn("../README.md", app_page)

    def test_every_page_shares_one_header(self):
        """Specimens and generated pages must not drift apart: same markup, same stylesheet."""
        header_css = (self.out / "assets" / "header.css").read_text(encoding="utf-8")
        header_css = re.sub(r"/\*.*?\*/", "", header_css, flags=re.S)
        for selector in re.findall(r"^([^{}/@\n][^{}]*)\{", header_css, flags=re.M):
            for part in selector.split(","):
                part = part.strip()
                self.assertTrue(
                    part.startswith((".site-header", ".skip-link", "html")),
                    f"unscoped selector in header.css: {part!r}",
                )
        nav_shapes = set()
        for page in self.out.rglob("*.html"):
            text = page.read_text(encoding="utf-8")
            header = re.search(r'<header class="site-header"[^>]*>.*?</header>', text, flags=re.S)
            self.assertIsNotNone(header, page.relative_to(self.out))
            self.assertIn('href="/assets/tokens.css"', text)
            self.assertIn('href="/assets/header.css"', text)
            rel = page.relative_to(self.out).as_posix()
            expected_current = 0 if rel == "404.html" else 1
            self.assertEqual(len(re.findall(r'aria-current="page"', header.group(0))), expected_current, rel)
            shape = re.sub(r' aria-current="page"| data-rp-theme="marketing"', "", header.group(0))
            nav_shapes.add(shape)
        self.assertEqual(len(nav_shapes), 1, "header markup differs between pages")

    def test_tokens_compile_for_every_theme(self):
        tokens = json.loads((ROOT / "tokens.json").read_text(encoding="utf-8"))
        css = (self.out / "assets" / "tokens.css").read_text(encoding="utf-8")
        for key, family in tokens.items():
            if key == "type" or not isinstance(family, dict) or "tokens" not in family:
                continue
            for token in family["tokens"]:
                self.assertIn(f"--{token['name']}:", css, token["name"])
        for theme in tokens["color"]["themes"]:
            self.assertIn(f'[data-rp-theme="{theme["id"]}"]', css)
        self.assertIn("prefers-color-scheme: dark", css)
        self.assertNotIn("{rp-", css)

    def test_text_styles_follow_the_weight_ladder(self):
        tokens = json.loads((ROOT / "tokens.json").read_text(encoding="utf-8"))
        for group in tokens["type"]["groups"]:
            for style in group["styles"]:
                self.assertLessEqual(style["fontWeight"], 600, style["name"])
                size = float(style["fontSize"].removesuffix("rem"))
                if size >= 2.5:
                    self.assertEqual(style["fontWeight"], 500, style["name"])

    def test_components_use_defined_tokens_and_have_examples(self):
        defined = set(re.findall(r"--(rp-[a-z0-9-]+):", (self.out / "assets" / "tokens.css").read_text(encoding="utf-8")))
        component_css = (self.out / "assets" / "components.css").read_text(encoding="utf-8")
        defined |= set(re.findall(r"--(rp-[a-z0-9-]+):", component_css))
        used = set(re.findall(r"var\(--(rp-[a-z0-9-]+)\)", component_css))
        used |= set(re.findall(r"var\(--(rp-[a-z0-9-]+)\)", (self.out / "assets" / "style.css").read_text(encoding="utf-8")))
        self.assertFalse(used - defined, sorted(used - defined))

        groups, components = builder.load_components(ROOT)
        self.assertEqual({c["group"] for c in components}, set(groups))
        classes = set(re.findall(r"\.(rp-[a-z0-9_-]+)", component_css))
        for component in components:
            self.assertTrue(component["readme"].startswith(f"# {component['name']}\n"), component["name"])
            page = (self.out / "components" / component["group"].lower() / "index.html").read_text(encoding="utf-8")
            self.assertIn(f'id="{component["name"].lower()}"', page)
            for attr in re.findall(r'class="([^"]+)"', component["example"]):
                for name in attr.split():
                    if name.startswith("rp-"):
                        self.assertIn(name, classes, f"{component['name']} uses undefined class {name}")

    def test_catalog_jumps_and_reusable_source_match_registry(self):
        groups, components = builder.load_components(ROOT)
        index = (self.out / "components/index.html").read_text()
        for group in groups:
            slug = group.lower()
            self.assertIn(f'href="#{slug}"', index)
            self.assertIn(f'id="{slug}"', index)
            family = (self.out / "components" / slug / "index.html").read_text()
            members = [component for component in components if component["group"] == group]
            for component in members:
                name = component["name"].lower()
                self.assertIn(f'href="/components/{slug}/#{name}"', index)
                if len(members) > 1:
                    self.assertIn(f'href="#{name}"', family)
                source = component["example"].rstrip()
                if component["script"]:
                    source += "\n<script>\n" + component["script"].rstrip() + "\n</script>"
                self.assertIn(f'<code>{html.escape(source, quote=False)}</code>', family)

    # --- The system must obey its own rules. A wrong design system leads to wrong development.

    def _stylesheets(self):
        sheets = {
            "components.css": (ROOT / "components" / "components.css").read_text(encoding="utf-8"),
            "style.css": (ROOT / "site" / "style.css").read_text(encoding="utf-8"),
            "header.css": (ROOT / "site" / "header.css").read_text(encoding="utf-8"),
        }
        for name in ("application-design-system.html", "landing-design-system.html"):
            text = (ROOT / name).read_text(encoding="utf-8")
            css = text[text.index("<style") : text.index("</style>")]
            sheets[name] = re.sub(r"base64,[A-Za-z0-9+/=]+", "", css)
        return {name: re.sub(r"/\*.*?\*/", "", css, flags=re.S) for name, css in sheets.items()}

    def test_no_stylesheet_breaks_the_type_floors(self):
        for name, css in self._stylesheets().items():
            for weight in re.findall(r"font-weight:\s*(\d+|bold|bolder)", css) + re.findall(r"font:\s*(\d{3})\b", css):
                self.assertTrue(weight.isdigit() and int(weight) <= 600, f"{name}: font-weight {weight} is above 600")
            for size in re.findall(r"font-size:\s*(\.?[0-9.]+)rem", css):
                self.assertGreaterEqual(float("0" + size if size.startswith(".") else size), 0.8, f"{name}: font-size {size}rem is below 0.8rem")
            self.assertNotRegex(css, r"text-transform:\s*uppercase", f"{name}: no all caps")
            self.assertNotRegex(css, r"transition:\s*all", f"{name}: name the properties that change")

    def test_focus_is_three_pixels_and_never_removed(self):
        for name, css in self._stylesheets().items():
            self.assertNotRegex(css, r"outline:\s*(none|0)\b", f"{name}: outline removed")
            for width in re.findall(r"outline:\s*(\d+)px", css):
                self.assertEqual(width, "3", f"{name}: focus outline is {width}px, the system says 3px")

    def test_system_stylesheets_use_tokens_not_literals(self):
        for name in ("components.css", "style.css", "header.css"):
            css = self._stylesheets()[name]
            self.assertEqual(re.findall(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)", css), [], f"{name}: literal colour")
            for shadow in re.findall(r"box-shadow:\s*([^;}]+)", css):
                self.assertRegex(shadow.strip(), r"^(none|var\(--rp-ring-[a-z-]+\))$", f"{name}: there are no drop shadows")

    def test_text_colours_hold_contrast_on_the_grounds_their_notes_name(self):
        tokens = builder.load_tokens(ROOT)
        colours = {token["name"]: token for token in tokens["color"]["tokens"]}
        checked = 0
        for token in colours.values():
            name = token["name"]
            if not re.search(r"text|link|ink|focus|border-control", name):
                continue
            floor = 3.0 if re.search(r"focus|border-control", name) else 4.5
            for sentence in re.split(r"(?<=[.;:])\s+", token["usage"]):
                if " on " not in sentence or re.search(r"\b(never|only;|use rp-link-strong)\b", sentence, flags=re.I):
                    continue
                for ground in re.findall(r"rp-[a-z0-9-]+", sentence.split(" on ", 1)[1]):
                    if ground not in colours or ground == name:
                        continue
                    for theme in builder.theme_ids(tokens):
                        background = builder.resolve_color(tokens, ground, theme)
                        if len(background) != 7:
                            continue
                        ratio = builder.contrast_ratio(builder.resolve_color(tokens, name, theme), background)
                        checked += 1
                        self.assertGreaterEqual(round(ratio, 2), floor, f"{theme}: {name} on {ground} is {ratio:.2f}:1")
        self.assertGreater(checked, 60)

    def test_docs_only_name_tokens_styles_and_classes_that_exist(self):
        tokens = builder.load_tokens(ROOT)
        names = {t["name"] for f in tokens.values() if isinstance(f, dict) and "tokens" in f for t in f["tokens"]}
        styles = set(builder.text_styles(tokens))
        component_css = (ROOT / "components" / "components.css").read_text(encoding="utf-8")
        classes = set(re.findall(r"\.(rp-[a-z0-9_-]+)", component_css)) | set(re.findall(r"--(rp-[a-z0-9-]+)[:,)]", component_css))
        docs = sorted((ROOT / "foundations").glob("*.md")) + sorted((ROOT / "components").glob("*/README.md"))
        for doc in docs:
            text = doc.read_text(encoding="utf-8")
            for name in set(re.findall(r"`(?:--)?(rp-[a-z0-9_-]+)`", text)):
                known = name in names or name in classes or any(c.startswith(name) for c in classes if name.endswith("-"))
                self.assertTrue(known or name in ("rp-font-sans", "rp-font-mono"), f"{doc.relative_to(ROOT)} names `{name}`, which does not exist")
            for name in set(re.findall(r"`(text-[a-z-]+)`", text)) - {"text-wrap"}:
                self.assertIn(name, styles, f"{doc.relative_to(ROOT)} names text style `{name}`")

    def test_typography_chapter_matches_the_tokens(self):
        styles = builder.text_styles(builder.load_tokens(ROOT))
        text = (ROOT / "foundations" / "typography.md").read_text(encoding="utf-8")
        scale = text.split("## Scale")[1].split("## Setting")[0]
        listed = set()
        for names, size, heights, tracking in re.findall(r"^\| (`text-[^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$", scale, flags=re.M):
            names = re.findall(r"`(text-[a-z-]+)`", names)
            heights = [h.strip() for h in heights.split(",")]
            fluid = re.search(r"clamp\([^,]+, [^,]+, ([0-9.]+rem)\)", size)
            for index, name in enumerate(names):
                style = styles[name]
                listed.add(name)
                self.assertEqual(fluid.group(1) if fluid else size.strip(), style["fontSize"], name)
                self.assertEqual(float(heights[min(index, len(heights) - 1)]), float(style["lineHeight"]), name)
                self.assertEqual(tracking.strip(), style.get("letterSpacing", "0"), name)
        self.assertEqual(listed, set(styles), "the scale table and tokens.json list different text styles")
        weights = text.split("## Weight")[1].split("## Scale")[0]
        seen = set()
        for weight, names in re.findall(r"^\| (\d{3}) \|[^|]+\| ([^|]+) \|$", weights, flags=re.M):
            for name in re.findall(r"`(text-[a-z-]+)`", names):
                seen.add(name)
                self.assertEqual(styles[name]["fontWeight"], int(weight), name)
        self.assertEqual(seen, set(styles), "the weight table and tokens.json list different text styles")

    def test_component_type_values_come_from_the_text_styles(self):
        """Font sizes written in components.css must exist in tokens.json (plus the disclosure glyph)."""
        tokens = builder.load_tokens(ROOT)
        scale = {style["fontSize"] for style in builder.text_styles(tokens).values()}
        glyphs = {"1.25rem"}  # disclosure '+' glyph
        css = re.sub(r"clamp\([^)]*\)", "", (ROOT / "components" / "components.css").read_text(encoding="utf-8"))
        for size in set(re.findall(r"font-size:\s*([0-9.]+rem)", css)):
            self.assertIn(size, scale | glyphs, f"components.css uses {size}, which is not a text style size")

    def test_standalone_and_footer_links_hold_44px_in_both_dimensions(self):
        components_css = (ROOT / "components" / "components.css").read_text(encoding="utf-8")
        standalone = re.search(r"\.rp-link--standalone\s*\{([^}]+)\}", components_css)
        self.assertIsNotNone(standalone)
        self.assertIn("min-height: var(--rp-control-height)", standalone.group(1))
        self.assertIn("min-width: var(--rp-control-height)", standalone.group(1))

        site_css = (ROOT / "site" / "style.css").read_text(encoding="utf-8")
        footer = re.search(r"\.footer-links a\s*\{([^}]+)\}", site_css)
        self.assertIsNotNone(footer)
        self.assertIn("min-height: var(--rp-control-height)", footer.group(1))
        self.assertIn("min-width: var(--rp-control-height)", footer.group(1))
        self.assertIn("text-decoration: underline", footer.group(1))

        toggle_btn = re.search(r"\.theme-toggle button\s*\{([^}]+)\}", site_css)
        self.assertIsNotNone(toggle_btn)
        self.assertIn("min-height: var(--rp-control-height)", toggle_btn.group(1))
        crumb = re.search(r"\.breadcrumb a\s*\{([^}]+)\}", site_css)
        self.assertIsNotNone(crumb)
        self.assertIn("min-height: var(--rp-control-height)", crumb.group(1))

    def test_accessibility_and_markup_contracts(self):
        landing_doc = (self.out / "landing" / "index.html").read_text(encoding="utf-8")
        for pre in re.findall(r"<pre\b[^>]*>", landing_doc):
            self.assertIn('tabindex="0"', pre)
            self.assertIn('role="region"', pre)
        screens_doc = (self.out / "components" / "screens" / "index.html").read_text(encoding="utf-8")
        self.assertIn("On this page", screens_doc)
        ws = (ROOT / "components" / "WorkspaceScreen" / "example.html").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r'<div class="rp-table-wrap"[^>]*tabindex="0"[^>]*role="region"', ws)), 2)
        self.assertEqual(len(re.findall(r"<caption>", ws)), 2)
        home = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("hero-eyebrow", home)
        llms = (self.out / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("/foundations/tokens/", llms)
        self.assertIn("/components/screens/", llms)
        not_found = (self.out / "404.html").read_text(encoding="utf-8")
        self.assertIn("Page not found", not_found)
        self.assertNotIn('order: -1', (ROOT / "site" / "style.css").read_text(encoding="utf-8"))
        site_css = (ROOT / "site" / "style.css").read_text(encoding="utf-8")
        self.assertIn("minmax(min(19rem, 100%), 1fr)", site_css)
        self.assertIn("minmax(min(15rem, 100%), 1fr)", site_css)
        self.assertIn("minmax(min(14rem, 100%), 1fr)", site_css)
        self.assertIn("minmax(min(11rem, 100%), 1fr)", site_css)
        self.assertIn(".example-source { margin: 0 0 1.5rem; }", site_css)
        self.assertIn(".doc-shell:has(.mobile-toc, .component-jumps) .doc-toc { display: none; }", site_css)
        tools_js = (ROOT / "site" / "example-tools.js").read_text(encoding="utf-8")
        self.assertIn("navigator.clipboard?.writeText", tools_js)
        app_spec = (ROOT / "application-design-system.html").read_text(encoding="utf-8")
        self.assertIn('id="skin-auto"', app_spec)
        self.assertIn('autocomplete="new-password"', app_spec)
        self.assertIn(".plan>summary::after,.confirm>summary::after", app_spec)
        confirm = (ROOT / "components" / "Confirmation" / "example.html").read_text(encoding="utf-8")
        self.assertEqual(confirm.count("<div"), confirm.count("</div>"))
        heading_ex = (ROOT / "components" / "Heading" / "example.html").read_text(encoding="utf-8")
        self.assertLessEqual(len(re.findall(r"<h1\b", heading_ex)), 1)
        self.assertNotIn("rp-eyebrow", heading_ex)
        self.assertIn('<h2 class="rp-heading rp-heading--page">', heading_ex)
        self.assertIn('<h3 class="rp-heading rp-heading--section">', heading_ex)
        self.assertIn('<h4 class="rp-heading rp-heading--sub">', heading_ex)
        landing_ex = (ROOT / "components" / "LandingScreen" / "example.html").read_text(encoding="utf-8")
        self.assertIn('id="landing-example-main" tabindex="-1"', landing_ex)
        self.assertIn('href="https://rapadura.net/privacidade"', landing_ex)
        self.assertIn('href="https://rapadura.net/termos"', landing_ex)
        code_doc = (self.out / "components" / "code" / "index.html").read_text(encoding="utf-8")
        code_srcdocs = re.findall(r'srcdoc="([^"]*)"', code_doc)
        self.assertTrue(code_srcdocs)
        self.assertTrue(any("Liste os sites que posso gerenciar e as ações permitidas.\nNão altere nada" in s for s in code_srcdocs))
        screens_doc_full = (self.out / "components" / "screens" / "index.html").read_text(encoding="utf-8")
        for fragment_token in ("_rpFrag", "d.defaultView?.Element", "e.preventDefault()", "t.focus()", "t.scrollIntoView()"):
            self.assertIn(fragment_token, screens_doc_full)
            self.assertIn(fragment_token, code_doc)
        self.assertIn("minmax(min(15rem,100%),1fr)", builder.example_css('<div class="demo-cols"></div>'))
        self.assertNotIn(".demo-cols", builder.example_css('<div class="demo"></div>'))
        comp_index = (self.out / "components" / "index.html").read_text(encoding="utf-8")
        self.assertIn("navigator.clipboard?.writeText", comp_index)

    def test_jangada_landing_keeps_the_directory_and_artwork_accessible(self):
        page = (ROOT / "components/LandingScreen/example.html").read_text(encoding="utf-8")
        self.assertRegex(page, r'href="#sites">Ver sites<svg aria-hidden="true"[^>]*><path [^>]+></svg></a>')
        self.assertIn('id="sites"', page)
        self.assertIn('src="/assets/jangada.svg" alt=""', page)
        self.assertIn('comunidade, <span>para a comunidade.</span>', page)
        for src in re.findall(r'<img [^>]*src="([^"]+)"', page):
            self.assertTrue((self.out / src.lstrip("/")).is_file(), src)
        cards = re.findall(r'<li class="rp-site-card [^>]*>(.*?)</li>', page, re.S)
        self.assertEqual(len(cards), 3)
        for card in cards:
            self.assertEqual(card.count("<a "), 1)
            self.assertEqual(card.count('alt=""'), 2)
            self.assertIn("rp-site-card__domain", card)

    def test_wide_landing_hero_fallbacks(self):
        css = (self.out / "assets/components.css").read_text(encoding="utf-8")
        # Keep the build check dependency-free. check_landing_media.py exercises
        # the same fallback in Chrome, including the return to normal screen mode.
        self.assertIn(
            "@media (forced-colors:active),print{"
            ".rp-landing-hero{grid-template-columns:minmax(0,1fr)}"
            ".rp-landing-hero img{display:none}"
            ".rp-landing-hero h1,.rp-landing-hero .rp-lead{max-width:none}}",
            css,
        )

    def test_artifact_fits_kubernetes_configmap_budget(self):
        binary_data = {}
        for path in sorted(self.out.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(self.out).as_posix()
            key = hashlib.sha256(rel.encode()).hexdigest()
            binary_data[key] = base64.b64encode(path.read_bytes()).decode()
            self.assertLessEqual(path.stat().st_size, 675000, rel)
        payload = json.dumps({"binaryData": binary_data}).encode()
        self.assertLessEqual(len(payload), 900000, f"ConfigMap payload {len(payload)} bytes exceeds budget")


if __name__ == "__main__":
    unittest.main()

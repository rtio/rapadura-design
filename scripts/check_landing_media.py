"""Optional browser regression for the built site. With Chrome installed and make serve running:
uv run --with playwright scripts/check_landing_media.py
"""
import sys

from playwright.sync_api import sync_playwright


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1440, "height": 960})
    origin = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080"
    page.goto(f"{origin}/components/screens/#landingscreen")
    frame = page.locator('iframe[title="LandingScreen live example"]')
    frame.scroll_into_view_if_needed()
    hero = frame.content_frame.locator(".rp-landing-hero")
    assert hero.evaluate("() => matchMedia('(min-width: 45.01rem)').matches"), "Example too narrow"
    for media, colors, columns in [
        ("screen", "none", 2),
        ("screen", "active", 1),
        ("print", "none", 1),
        ("screen", "none", 2),
    ]:
        page.emulate_media(media=media, forced_colors=colors)
        tracks = hero.evaluate("el => getComputedStyle(el).gridTemplateColumns.split(' ').length")
        assert tracks == columns, (media, colors, tracks)
        assert hero.locator("img").is_visible() == (columns == 2), (media, colors)
        for selector in ("h1", ".rp-lead"):
            text = hero.locator(selector)
            if columns == 1:
                width = text.bounding_box()["width"]
                available = hero.bounding_box()["width"]
                assert width == available, (media, colors, selector, width, available)
            else:
                assert text.evaluate("el => getComputedStyle(el).maxWidth") != "none", selector

    # Keep the name beside its mark on phones, below it in a multi-column wall.
    for width in (1440, 390, 320):
        page.set_viewport_size({"width": width, "height": 960})
        for card in frame.content_frame.locator(".rp-site-card").all():
            mark = card.locator("img").first.bounding_box()
            name = card.locator(".rp-site-card__name").bounding_box()
            if width == 1440:
                assert name["y"] >= mark["y"] + mark["height"], (width, name, mark)
            else:
                assert name["x"] >= mark["x"] + mark["width"], (width, name, mark)
                assert name["y"] < mark["y"] + mark["height"], (width, name, mark)
            assert card.evaluate("el => el.scrollWidth <= el.clientWidth"), width
    browser.close()

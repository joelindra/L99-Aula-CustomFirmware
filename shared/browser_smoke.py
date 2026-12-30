"""Open the local catalog, then exercise every theme through its visible controls."""

from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
WIDTHS = (320, 360, 390, 740, 768, 1130)


def check_layout(page):
    for width in WIDTHS:
        page.set_viewport_size({"width": width, "height": 800})
        page.wait_for_function(
            "document.documentElement.scrollWidth <= innerWidth", timeout=1800
        )


def test_theme(page, slug):
    page.locator(f'a[href="{slug}/index.html"]').click()
    display = page.locator("#display")

    def view(name, timeout=2400):
        expect(display).to_have_attribute("data-view", name, timeout=timeout)

    def hit(x, y):
        box = display.bounding_box()
        page.mouse.click(
            box["x"] + box["width"] * x / 320, box["y"] + box["height"] * y / 480
        )

    view("home")
    expect(page.locator("html")).to_have_attribute("lang", "en")
    expect(page.locator("a.back")).to_contain_text("All themes")
    expect(page.locator("#toggle")).to_have_text("Fold")
    expect(page.locator("#status")).to_have_text("Home / EN / 10 seconds")
    check_layout(page)
    if page.locator("[data-lang]").count():
        hit(44, 107)
        view("menu")
        hit(45, 393)
        view("language")
        hit(175, 178)
        view("home")
        expect(page.locator("#status")).to_contain_text("ZH")
        page.locator('[data-lang="EN"]').click()
        expect(page.locator("#status")).to_contain_text("EN")
    hit(260, 367)
    view("timer")
    for i, seconds in enumerate((0, 5, 10, 15, 30, 60, 120, 300)):
        hit(76 + 148 * (i % 2), 150 + 62 * (i // 2))
        expect(page.locator(f'[data-sec="{seconds}"]')).to_have_attribute(
            "aria-pressed", "true"
        )
    expect(page.locator("#status")).to_have_text("Timer / EN / 300 seconds")
    hit(220, 150)
    hit(160, 445)
    view("home")
    hit(161, 366)
    view("folded")
    expect(page.locator("#toggle")).to_have_text("Expand")
    view("scene", 6900)
    hit(100, 270)
    view("folded")
    hit(123, 418)
    view("home")
    page.set_viewport_size({"width": 360, "height": 800})
    page.locator("#toggle").click()
    view("folded")
    page.locator("a.back").click()
    expect(page.locator(".grid")).to_be_visible()
    page.set_viewport_size({"width": 1130, "height": 800})
    print("PASS", slug, flush=True)


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("requestfailed", lambda request: errors.append(request.url))
        page.goto((ROOT / "index.html").as_uri())
        expect(page.locator("html")).to_have_attribute("lang", "en")
        expect(page.get_by_role("heading", level=1)).to_have_text("Theme gallery")
        check_layout(page)
        themes = sorted(p.name for p in ROOT.glob("l99-*") if p.is_dir())
        assert len(themes) == page.locator("a.card").count() > 0
        for key in themes:
            test_theme(page, key)
        assert not errors, errors
        browser.close()
    print("PASS local gallery, navigation, timers and responsive layouts")


if __name__ == "__main__":
    main()

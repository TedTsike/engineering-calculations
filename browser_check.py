"""Optional end-to-end checks. Requires Playwright and Chromium (see README)."""
import os
from threading import Thread
from wsgiref.simple_server import WSGIRequestHandler, make_server

from playwright.sync_api import expect, sync_playwright

from calculator_app import application
from calculator_catalog import CATALOG


class QuietHandler(WSGIRequestHandler):
    def log_message(self, *args):
        pass


def check_width(browser, base, width):
    page = browser.new_page(viewport={"width": width, "height": 850}, has_touch=width < 500)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.set_default_timeout(4000)

    def check_fit():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.url

    page.goto(base)
    check_fit()
    page.get_by_role("button", name="List view").click()
    expect(page.get_by_role("button", name="List view")).to_have_attribute("aria-pressed", "true")
    check_fit()
    page.get_by_role("button", name="Grid view").click()
    star = page.get_by_role("button", name="Favorite Circular pipe flow")
    star.click()
    page.reload()
    expect(star).to_have_attribute("aria-pressed", "true")
    page.locator(".saved summary").click()
    page.locator("#saved-links a").click()
    expect(page.locator("h1")).to_have_text("Circular pipe flow")
    star.click()
    page.goto(base)
    expect(star).to_have_attribute("aria-pressed", "false")
    page.locator(".guide summary").click()
    page.keyboard.press("Escape")
    expect(page.locator(".guide summary")).to_be_focused()
    page.keyboard.press("/")
    query = page.get_by_role("searchbox")
    expect(query).to_be_focused()
    query.fill("heat")
    entries = page.locator(".entry")
    expect(entries).to_have_count(3)
    expect(entries.first).to_contain_text("Sensible heat")
    query.press("ArrowDown")
    page.keyboard.press("ArrowDown")
    expect(entries.last).to_be_focused()
    page.keyboard.press("ArrowUp")
    page.keyboard.press("Enter")
    expect(page.locator("h1")).to_have_text("Sensible heat")
    page.locator(".back").click()
    expect(query).to_have_value("heat")
    query.press("Escape")
    expect(entries).to_have_count(len(CATALOG))
    page.get_by_label("Show formulas").check()
    expect(page.locator(".equation").first).to_be_visible()
    if width <= 1000:
        page.locator("#toggle").click()
    page.locator("nav a", has_text="Fluid mechanics").click()
    expect(entries).to_have_count(2)
    query.fill("stress")
    expect(page.locator(".empty")).to_be_visible()
    page.get_by_text("Search all disciplines").click()
    expect(entries).to_have_count(1)
    expect(entries.first).to_contain_text("Elastic axial deformation")
    query.fill("pump")
    query.press("Enter")
    expect(page.locator("h1")).to_have_text("Hydraulic power")
    # Preview changes without a navigation. Invalid input must remove old results.
    flow = page.locator("#flow")
    initial_y = flow.bounding_box()["y"]
    flow.fill("120")
    assert abs(flow.bounding_box()["y"] - initial_y) < 1
    expect(page.locator(".result dd").first).to_have_text("2 kW")
    expect(flow).to_be_focused()
    flow.fill("-1")
    expect(page.get_by_role("alert")).to_contain_text("flow")
    expect(page.locator(".result")).to_have_count(0)
    flow.fill("60")
    expect(page.locator(".result dd").first).to_have_text("1 kW")
    expect(page.get_by_role("alert")).to_be_hidden()
    flow.fill("")
    expect(page.locator("#stale")).to_contain_text("Complete")
    page.get_by_role("link", name="Reset example").click()
    page.locator("#efficiency").fill("2")
    page.get_by_role("button", name="Calculate").click()
    expect(page.get_by_role("alert")).to_be_focused()
    expect(page.locator("#efficiency")).to_have_value("2")
    page.get_by_role("link", name="Reset example").click()
    expect(page.locator("#efficiency")).to_have_value("0.8")
    page.locator(".back").click()
    expect(query).to_have_value("pump")
    check_fit()

    for c in CATALOG:
        page.goto(base)
        page.get_by_text(c.title, exact=True).click()
        check_fit()
        expect(page.locator(".formula")).to_have_text(c.formula)
        expect(page.locator(".notes")).to_contain_text(c.assumptions)
        for field in c.fields:
            expect(page.locator(f"#{field.key}")).to_have_value(str(field.example))
        page.get_by_role("button", name="Calculate").click()
        expect(page.locator(".results")).to_be_focused()
        check_fit()
        expected = c.calculate(c.example())
        expect(page.locator(".result")).to_have_count(len(expected))
        for i, result in enumerate(expected):
            value = result.value if isinstance(result.value, str) else format(result.value, ".8g")
            expect(page.locator("dt").nth(i)).to_have_text(result.label)
            expect(page.locator("dd").nth(i)).to_have_text(f"{value} {result.unit}".strip())
        page.locator("#inputs input").first.fill("11")
        expect(page.locator(".results dl")).to_be_hidden()
        expect(page.locator("#stale")).to_be_visible()
    assert not errors, errors
    page.close()
    print(f"{width}px: search, keyboard, filters, invalid input, reset and {len(CATALOG)} examples passed")


def check_fallback(browser, base):
    page = browser.new_page(java_script_enabled=False, viewport={"width": 375, "height": 800})
    page.goto(base)
    search = page.get_by_role("searchbox")
    search.fill("torque")
    search.press("Enter")
    expect(page.locator(".entry")).to_have_count(1)
    page.locator(".entry").click()
    page.locator("#torque").fill("20")
    page.get_by_role("button", name="Calculate").click()
    expect(page.locator("dd").last).to_have_text("1256.6371 W")
    page.close()
    print("Search and calculation without JavaScript passed")


if __name__ == "__main__":
    with make_server("127.0.0.1", 0, application, handler_class=QuietHandler) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
            for width in (1440, 390):
                check_width(browser, f"http://127.0.0.1:{server.server_port}/", width)
            check_fallback(browser, f"http://127.0.0.1:{server.server_port}/")
            browser.close()
        server.shutdown()

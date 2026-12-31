"""Run with Playwright for Python and Chrome against a local demo server."""
import os
from playwright.sync_api import sync_playwright

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome")
    page = browser.new_page()
    page.goto("http://127.0.0.1:" + os.environ.get("PORT", "3000"))
    page.locator(".row .equipment-visual.compact").first.wait_for()
    for width in (320, 390, 600, 768, 901, 1024, 1440):
        page.set_viewport_size({"width": width, "height": 900})
        assert "SIMULADA" in page.locator(".mode-banner").inner_text()
        assert "04 EQUIPOS" in page.locator(".page-head").inner_text().upper()
        errors = page.evaluate("""() => {
          const issues = [];
          const inside = (element, parent) => {
            const r = element.getBoundingClientRect(), box = parent.getBoundingClientRect();
            if (r.left < box.left - 1 || r.right > box.right + 1 ||
                element.scrollWidth > element.clientWidth + 1)
              issues.push(element.textContent.trim().slice(0, 40));
          };
          for (const visual of document.querySelectorAll('.row .equipment-visual.compact')) {
            const row = visual.parentElement;
            if (row.querySelector('.grow').clientWidth < 140) issues.push('modelo comprimido');
            for (const child of row.children) inside(child, row);
          }
          for (const el of document.querySelectorAll('.mode-banner, .page-head, .panel'))
            inside(el, document.documentElement);
          return issues;
        }""")
        assert not errors, (width, errors)
    browser.close()

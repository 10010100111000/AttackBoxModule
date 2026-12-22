#!/usr/bin/env python3
import os
from playwright.sync_api import sync_playwright

BASE = os.getenv("UPDOWN_BROWSER_BASE", "http://127.0.0.1:18080")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    response = page.goto(BASE + "/", wait_until="domcontentloaded")
    assert response and response.status == 200
    css_response = page.request.get(BASE + "/vendor/bootstrap.min.css")
    assert css_response.status == 200 and "Bootstrap v4.6.2" in css_response.text()
    assert page.get_by_role("heading", name="Is my Website up?").is_visible()
    page.get_by_label("Website URL").fill("http://127.0.0.1/")
    page.get_by_role("button", name="Check status").click()
    assert page.get_by_text("is up.", exact=False).is_visible()

    blocked = page.goto(BASE + "/dev/", wait_until="domcontentloaded")
    assert blocked and blocked.status == 403

    dev_context = browser.new_context(
        extra_http_headers={"Special-Dev": "only4dev"},
        viewport={"width": 1440, "height": 1000},
    )
    dev_page = dev_context.new_page()
    dev_response = dev_page.goto(BASE + "/dev/?page=checker", wait_until="domcontentloaded")
    assert dev_response and dev_response.status == 200
    assert dev_page.get_by_role("heading", name="Batch website checker").is_visible()
    dev_page.get_by_role("link", name="Open admin panel").click()
    assert dev_page.get_by_role("heading", name="Admin panel").is_visible()

    browser.close()

print("Desktop Chromium public checker, blocked dev access and authorized dev/admin paths: PASS")

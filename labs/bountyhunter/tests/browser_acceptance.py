#!/usr/bin/env python3
"""Desktop Chromium acceptance for the BountyHunter public pages and report form."""
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get("TARGET_URL", "http://127.0.0.1:18080").rstrip("/")
ARTIFACTS = Path("artifacts")
ARTIFACTS.mkdir(exist_ok=True)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1365, "height": 900})
    page_errors = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))

    try:
        require(page.viewport_size["width"] >= 1024, "This acceptance must use a desktop viewport")
        response = page.goto(BASE + "/", wait_until="networkidle", timeout=20000)
        require(response is not None and response.status == 200, "Homepage did not load")
        require(page.title() == "Bounty Hunters", "Unexpected homepage title")
        require(page.get_by_role("heading", name="Bounty Hunters", level=1).is_visible(), "Homepage heading missing")
        require(page.get_by_role("link", name="Open the report portal").get_attribute("href") == "/portal.php",
                "Primary portal link is not wired to the portal")

        page.screenshot(path=str(ARTIFACTS / "bountyhunter-home-desktop.png"), full_page=True)

        page.get_by_role("link", name="About", exact=True).click()
        require(page.url.endswith("#about"), "About navigation did not reach its section")
        require(page.get_by_role("heading", name="About", level=2).is_visible(), "About section missing")

        page.get_by_role("link", name="Contact", exact=True).click()
        require(page.url.endswith("#contact"), "Contact navigation did not reach its section")
        require(page.get_by_role("heading", name="Contact", level=2).is_visible(), "Contact section missing")
        require(page.get_by_role("link", name="beta portal").get_attribute("href") == "/portal.php",
                "Contact portal link is broken")

        page.get_by_role("link", name="Portal", exact=True).click()
        require(page.url.endswith("/portal.php"), "Portal navigation failed")
        require(page.get_by_role("heading", name="Portal under development.").is_visible(),
                "Portal status is missing")
        require(page.get_by_role("link", name="here", exact=True).get_attribute("href") == "/log_submit.php",
                "Portal does not link to the report form")
        page.screenshot(path=str(ARTIFACTS / "bountyhunter-portal-desktop.png"), full_page=True)

        page.get_by_role("link", name="here", exact=True).click()
        require(page.url.endswith("/log_submit.php"), "Report form navigation failed")
        require(page.get_by_role("heading", name="Bounty Report System").is_visible(),
                "Report form heading missing")

        title = "Desktop browser check <b>safe text</b> & café"
        page.get_by_label("Exploit title").fill(title)
        page.get_by_label("CWE").fill("CWE-611")
        page.get_by_label("CVSS score").fill("6.5")
        page.get_by_label("Bounty reward").fill("250")
        page.screenshot(path=str(ARTIFACTS / "bountyhunter-report-form-desktop.png"), full_page=True)

        with page.expect_response(
            lambda item: item.url.endswith("/tracker_diRbPr00f314.php")
            and item.request.method == "POST"
        ) as response_info:
            page.get_by_role("button", name="Submit report").click()

        tracker_response = response_info.value
        require(tracker_response.status == 200, f"Tracker returned HTTP {tracker_response.status}")
        receipt = page.locator("#return")
        receipt.get_by_text("If DB were ready, would have added:").wait_for(timeout=10000)
        receipt_text = receipt.inner_text()
        require(title in receipt_text, "Submitted title was not returned correctly")
        require("CWE-611" in receipt_text and "6.5" in receipt_text and "250" in receipt_text,
                "Submitted report fields were not returned")
        require(receipt.locator("script").count() == 0, "Report output unexpectedly created a script element")
        require(receipt.locator("b").count() == 0, "HTML in report text was not escaped")

        require(not page_errors, "Browser JavaScript errors: " + "; ".join(page_errors))
        print("PASS: desktop browser navigation, portal link, report form, UTF-8 XML submission and safe output")
    finally:
        browser.close()

#!/usr/bin/env python3
"""Desktop Chromium acceptance for Union's eligibility -> qualifier -> firewall flow."""
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get("TARGET_URL", "http://127.0.0.1:18080").rstrip("/")
EXPECTED_QUALIFIER = os.environ["EXPECTED_QUALIFIER"]
ARTIFACTS = Path("artifacts")
ARTIFACTS.mkdir(exist_ok=True)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    guest_context = browser.new_context(viewport={"width": 1440, "height": 900})
    guest_page = guest_context.new_page()
    try:
        response = guest_page.goto(BASE + "/firewall.php", wait_until="networkidle", timeout=20000)
        require(response is not None and response.status == 200, "Guest firewall request did not complete")
        require("Access Denied" in guest_page.locator("body").inner_text(),
                "Firewall page must deny a session without qualifier authentication")
    finally:
        guest_context.close()

    context = browser.new_context(viewport={"width": 1440, "height": 900})
    page = context.new_page()
    page_errors = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    try:
        response = page.goto(BASE + "/", wait_until="networkidle", timeout=20000)
        require(response is not None and response.status == 200, "Eligibility page did not load")
        require(page.title() == "UHC November Qualifiers | Eligibility", "Eligibility page title is missing")
        require(page.get_by_role("heading", name="Player Eligibility Check").is_visible(),
                "Eligibility heading is missing")
        css = page.request.get(BASE + "/css/bootstrap.min.css")
        require(css.status == 200 and len(css.body()) > 100000, "Local Bootstrap stylesheet did not load")
        js = page.request.get(BASE + "/site.js")
        require(js.status == 200 and "eligibility-form" in js.text(), "Eligibility JavaScript did not load")
        require(page.locator("#result").get_attribute("aria-live") == "polite",
                "Eligibility result region is not announced to assistive technology")
        page.screenshot(path=str(ARTIFACTS / "union-eligibility-desktop.png"), full_page=True)

        # Public tournament information supplies normal exploration before a qualifier.
        navigation = page.get_by_role("navigation", name="Tournament navigation")
        for label, heading, route in [
            ("Rules", "Tournament Rules", "rules"),
            ("Schedule", "Event Schedule", "schedule"),
            ("Updates", "Tournament Updates", "updates"),
        ]:
            navigation.get_by_role("link", name=label, exact=True).click()
            require(page.url.endswith("/tournament.php?page=" + route),
                    "Tournament navigation opened an unexpected page")
            require(page.get_by_role("heading", name=heading, exact=True).is_visible(),
                    "Tournament information content is missing")
            require(page.locator("main section").count() >= 3,
                    "Tournament information must have useful content")
            page.screenshot(path=str(ARTIFACTS / ("union-" + route + "-desktop.png")), full_page=True)
        page.get_by_role("link", name="Return to Eligibility", exact=True).click()
        require(page.get_by_label("Player").is_visible(), "Information pages must return to eligibility")
        for route in ["missing", "rules/../config.php"]:
            invalid_page = page.request.get(BASE + "/tournament.php?page=" + route)
            require(invalid_page.status == 404 and "Notice Not Found" in invalid_page.text(),
                    "Unknown information pages must return an explicit 404")
        require(page.request.get(BASE + "/tournament.php?page[]=rules").status == 404,
                "Invalid information parameters must not crash the server")

        # Existing qualifier: exercise the ordinary duplicate-player response.
        page.get_by_label("Player").fill("ippsec")
        page.get_by_role("button", name="Check").click()
        duplicate_result = page.locator("#result")
        duplicate_result.get_by_text("Sorry, ippsec you are not eligible due to already qualifying.").wait_for()
        require("not eligible" in duplicate_result.inner_text(), "Known player response is incorrect")

        # New player: the real AJAX response contains the link to the qualifier challenge.
        page.get_by_label("Player").fill("Desktop Browser Player")
        page.get_by_role("button", name="Check").click()
        result = page.locator("#result")
        result.get_by_role("link", name="here", exact=True).wait_for()
        require("you may compete in this tournament" in result.inner_text(),
                "New player eligibility response is missing")
        page.screenshot(path=str(ARTIFACTS / "union-eligibility-result-desktop.png"), full_page=True)

        result.get_by_role("link", name="here", exact=True).click()
        require(page.url.endswith("/challenge.php"), "Eligibility result link did not open the qualifier challenge")
        require(page.title() == "UHC November Qualifiers | Challenge", "Challenge page title is missing")
        require(page.get_by_role("heading", name="Qualifier Challenge").is_visible(),
                "Qualifier challenge heading is missing")
        page.screenshot(path=str(ARTIFACTS / "union-challenge-desktop.png"), full_page=True)

        # Invalid token must stay on the form and provide an explicit error.
        page.get_by_label("Flag").fill("not-a-qualifier")
        page.get_by_role("button", name="Submit").click()
        page.get_by_role("alert").get_by_text("That qualifier code was not accepted. Please try again.").wait_for()
        require(page.url.endswith("/challenge.php"), "Invalid qualifier unexpectedly granted firewall access")

        # The expected qualifier is supplied only to CI so the browser can verify
        # the normal session and firewall authorization flow through the real form.
        page.get_by_label("Flag").fill(EXPECTED_QUALIFIER)
        page.get_by_role("button", name="Submit").click()
        require(page.url.endswith("/firewall.php"), "Valid qualifier did not redirect to the firewall page")
        require(page.title() == "UHC November Qualifiers | Firewall Access", "Firewall page title is missing")
        require(page.get_by_role("heading", name="Welcome Back!").is_visible(),
                "Authenticated firewall page did not render")
        require(page.get_by_text("Your IP Address has now been granted SSH Access.").is_visible(),
                "Firewall authorization confirmation is missing")
        require(not page_errors, "Uncaught browser errors: " + "; ".join(page_errors))
        page.screenshot(path=str(ARTIFACTS / "union-firewall-desktop.png"), full_page=True)
        print("PASS: desktop eligibility AJAX, known/new player responses, challenge link, invalid token feedback, valid qualifier session and real firewall authorization")
    finally:
        browser.close()

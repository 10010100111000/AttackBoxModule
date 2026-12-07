#!/usr/bin/env python3
"""Desktop Chromium acceptance for Sau's native Request Baskets and Maltrail UI."""
import os
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = os.environ.get("SAU_BASE_URL", "http://sau-target:55555").rstrip("/")
BASKET = "frontend-review"
ARTIFACTS = Path("artifacts")
ARTIFACTS.mkdir(exist_ok=True)
CHECKS = []


def require(condition, message):
    if not condition:
        raise AssertionError(message)
    CHECKS.append(message)
    print("PASS:", message, flush=True)


def screenshot(page, name):
    page.screenshot(path=str(ARTIFACTS / name), full_page=True)


def check_layout(page, label):
    metrics = page.evaluate("() => ({viewport: document.documentElement.clientWidth, document: document.documentElement.scrollWidth, body: document.body.scrollWidth})")
    require(metrics["document"] <= metrics["viewport"] + 4 and metrics["body"] <= metrics["viewport"] + 4,
            label + " fits the 1440px desktop viewport")


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = context.new_page()
    page_errors = []
    dialogs = []
    stylesheet_responses = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    page.on("dialog", lambda dialog: (dialogs.append(dialog.message), dialog.accept()))
    page.on("response", lambda response: stylesheet_responses.append(response.url)
            if response.request.resource_type == "stylesheet" and response.status == 200 else None)

    try:
        # Request Baskets public home and its real form-based create workflow.
        response = page.goto(BASE + "/web", wait_until="domcontentloaded", timeout=30000)
        require(response is not None and response.status == 200, "Request Baskets home did not load")
        require(page.title() == "Request Baskets", "Request Baskets page title is incorrect")
        require(page.get_by_role("heading", name="New Basket", exact=True).is_visible(),
                "New Basket heading is missing")
        require(page.get_by_text("Create a basket to collect and inspect HTTP requests", exact=True).is_visible(),
                "Basket purpose copy is missing")
        form = page.locator("form#create_basket")
        require(form.count() == 1 and form.is_visible(), "Native create-basket form is missing")
        require(page.locator("#basket_name").is_visible(), "Basket name field is missing")
        check_layout(page, "Request Baskets homepage")
        screenshot(page, "sau-request-baskets-home-desktop.png")

        page.locator("#basket_name").fill(BASKET)
        with page.expect_response(
            lambda item: item.url.endswith("/api/baskets/" + BASKET)
            and item.request.method == "POST",
            timeout=15000,
        ) as created:
            form.get_by_role("button", name="Create", exact=True).click()
        require(created.value.status == 200, "Create Basket POST failed")
        page.locator("#created_message").wait_for(state="visible", timeout=10000)
        created_text = page.locator("#created_message_text").inner_text()
        require("successfully created" in created_text.lower(),
                "Create Basket modal did not show its success state")
        token = page.locator("#created_message_text mark").inner_text().strip()
        require(len(token) >= 20, "Created basket token was not shown")
        screenshot(page, "sau-request-baskets-created-desktop.png")

        page.locator("#basket_link").click()
        page.wait_for_url(re.compile(re.escape(BASE) + r"/web/basket\.html\?name=" + BASKET),
                          timeout=15000)
        require(BASKET in page.title(), "Basket detail title is incorrect")
        require(page.locator("#empty_basket").is_visible(), "New basket empty state is missing")
        require(page.locator("#config").is_visible(), "Basket settings action is missing")
        require(page.locator("#requests_count").inner_text().strip().startswith("0"),
                "New basket request count is not zero")
        check_layout(page, "Request Baskets empty basket")
        screenshot(page, "sau-request-basket-empty-desktop.png")

        # Configure the real forwarding behavior through the native Settings dialog.
        page.locator("#config").click()
        page.locator("#config_dialog").wait_for(state="visible", timeout=10000)
        page.locator("#basket_forward_url").fill("http://127.0.0.1:80")
        page.locator("#basket_expand_path").check()
        page.locator("#basket_capacity").fill("200")
        with page.expect_response(
            lambda item: item.url.endswith("/api/baskets/" + BASKET)
            and item.request.method == "PUT",
            timeout=15000,
        ) as configured:
            page.locator("#config_form").get_by_role("button", name="Apply", exact=True).click()
        require(configured.value.status == 200, "Basket configuration PUT failed")
        require(any("reconfigured" in message.lower() for message in dialogs),
                "Basket settings did not report the saved state")
        config_response = page.request.get(BASE + "/api/baskets/" + BASKET,
                                           headers={"Authorization": token}, timeout=10000)
        require(config_response.status == 200, "Saved basket configuration cannot be read")
        config = config_response.json()
        require(config.get("forward_url") == "http://127.0.0.1:80"
                and config.get("expand_path") is True
                and config.get("capacity") == 200,
                "Saved basket forwarding configuration is incorrect")
        check_layout(page, "Request Baskets configured basket")
        screenshot(page, "sau-request-basket-configured-desktop.png")

        # The native basket path must serve the real loopback-only Maltrail app.
        maltrail_url = BASE + "/" + BASKET + "/"
        response = page.goto(maltrail_url, wait_until="domcontentloaded", timeout=30000)
        require(response is not None and response.status == 200, "Maltrail page did not load through the basket")
        require("Maltrail" in page.title(), "Forwarded page is not Maltrail")
        require("Powered by" in page.locator("body").inner_text(),
                "Maltrail attribution footer is missing")
        require(page.locator("#login_link").count() == 1, "Maltrail native login control is missing")
        require(page.locator("#main_container").count() == 1, "Maltrail dashboard container is missing")
        page.wait_for_load_state("networkidle", timeout=20000)
        check_layout(page, "Maltrail login")
        page.screenshot(path=str(ARTIFACTS / "sau-maltrail-login-desktop.png"), full_page=True)

        # Maltrail 0.53 opens its native login dialog when the basket-forwarded
        # session is unauthenticated. Use the real form and its SHA-256/nonce JS.
        if page.locator("#login_dialog").count() == 0 or not page.locator("#login_dialog").is_visible():
            page.locator("#login_link").click()
        login_dialog = page.locator("#login_dialog")
        login_dialog.wait_for(state="visible", timeout=10000)
        login_dialog.locator("#username").fill("admin")
        login_dialog.locator("#password").fill("changeme!")
        with page.expect_response(
            lambda item: item.url.endswith("/" + BASKET + "/login")
            and item.request.method == "POST",
            timeout=15000,
        ) as login:
            page.get_by_role("button", name="Log In", exact=True).click()
        require(login.value.status == 200, "Native Maltrail login request failed")
        require("Login success" in login.value.text(), "Maltrail did not confirm a successful login")
        page.wait_for_load_state("domcontentloaded", timeout=15000)

        whoami = page.request.get(BASE + "/" + BASKET + "/whoami", timeout=10000)
        require(whoami.status == 200 and whoami.text().strip() == "admin",
                "Browser login did not establish the real Maltrail admin session")
        # The upstream UI's success redirect is normalized to a relative path
        # by the image build so the learner stays inside the Request Baskets prefix.
        require(page.url.startswith(maltrail_url),
                "Maltrail login navigated outside its basket-forwarded application path")
        page.locator("#login_link").get_by_text("Log Out (admin)", exact=True).wait_for(timeout=15000)
        require(page.locator("#main_container").is_visible(),
                "Authenticated Maltrail dashboard did not render")
        require(page.locator("#filter").is_visible(), "Maltrail dashboard search field is missing")
        require(any("/css/" in url for url in stylesheet_responses),
                "Maltrail local stylesheet assets did not load through the basket")
        check_layout(page, "Maltrail dashboard")
        screenshot(page, "sau-maltrail-dashboard-desktop.png")

        # Return to Request Baskets and verify that forwarded HTTP traffic is
        # visible in the native request-history UI, then clear it through the UI.
        page.goto(BASE + "/web/basket.html?name=" + BASKET, wait_until="domcontentloaded", timeout=30000)
        page.locator("#requests_count").wait_for(state="visible", timeout=10000)
        page.wait_for_function(
            "() => Number((document.querySelector('#requests_count')?.textContent || '0').split(' ')[0]) > 0",
            timeout=15000,
        )
        require(page.locator("#requests .panel").count() > 0,
                "Forwarded requests are not visible in basket history")
        require("[GET]" in page.locator("#requests").inner_text(),
                "Basket history is missing the forwarded Maltrail GET request")
        check_layout(page, "Request Baskets request history")
        screenshot(page, "sau-request-basket-history-desktop.png")

        with page.expect_response(
            lambda item: item.url.endswith("/api/baskets/" + BASKET + "/requests")
            and item.request.method == "DELETE",
            timeout=15000,
        ) as deleted:
            page.locator("#delete").click()
        require(deleted.value.status == 200, "Delete Requests UI action failed")
        page.wait_for_function(
            "() => (document.querySelector('#requests_count')?.textContent || '').trim().startsWith('0')",
            timeout=15000,
        )
        require(page.locator("#empty_basket").is_visible(),
                "Basket empty state did not return after deleting requests")
        check_layout(page, "Request Baskets cleared basket")
        screenshot(page, "sau-request-basket-cleared-desktop.png")

        require(not page_errors, "Uncaught browser errors: " + "; ".join(page_errors))
        report = ["Sau independent desktop Chromium review", "Viewport: 1440x1000", "Scope: Request Baskets create/configure/forward/history/delete and Maltrail native login/dashboard", "", *["PASS: " + item for item in CHECKS], "Total checks: " + str(len(CHECKS)), "Result: PASS"]
        (ARTIFACTS / "sau-desktop-review-report.txt").write_text("\\n".join(report) + "\\n", encoding="utf-8")
        print("SAU DESKTOP REVIEW PASS", len(CHECKS), "checks", flush=True)
    finally:
        browser.close()

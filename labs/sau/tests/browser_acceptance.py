#!/usr/bin/env python3
"""Desktop Chromium acceptance for Sau's native Request Baskets and Maltrail UI."""
import os
import re
from urllib.parse import urljoin, urlparse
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
    metrics = page.evaluate("() => ({viewport: document.documentElement.clientWidth, document: document.documentElement.scrollWidth, body: document.body.scrollWidth, inner: window.innerWidth})")
    print("LAYOUT", label, metrics, flush=True)
    require(metrics["document"] <= metrics["viewport"] + 4 and metrics["body"] <= metrics["viewport"] + 4,
            label + " fits the 1440px desktop viewport (metrics=" + str(metrics) + ")")


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = context.new_page()
    page_errors = []
    http_errors = []
    dialogs = []
    stylesheet_responses = []
    script_responses = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    page.on("console", lambda message: print("BROWSER_CONSOLE_ERROR", message.text, flush=True)
            if message.type == "error" else None)
    page.on("requestfailed", lambda request: print("BROWSER_REQUEST_FAILED", request.url, request.failure, flush=True))
    page.on("response", lambda response: (http_errors.append((response.status, response.url)), print("BROWSER_HTTP_ERROR", response.status, response.url, flush=True))
            if response.status >= 400 else None)
    page.on("dialog", lambda dialog: (dialogs.append(dialog.message), dialog.accept()))
    page.on("response", lambda response: stylesheet_responses.append(response.url)
            if response.request.resource_type == "stylesheet" and response.status == 200 else None)
    page.on("response", lambda response: script_responses.append(response.url)
            if response.request.resource_type == "script" and response.status == 200 else None)

    try:
        # Request Baskets public home and its real form-based create workflow.
        response = page.goto(BASE + "/web", wait_until="domcontentloaded", timeout=30000)
        require(response is not None and response.status == 200, "Request Baskets homepage returns HTTP 200")
        require(page.title() == "Request Baskets", "Request Baskets document title is correct")
        require(page.get_by_role("heading", name="New Basket", exact=True).is_visible(),
                "New Basket heading is visible")
        require(page.get_by_text("Create a basket to collect and inspect HTTP requests", exact=True).is_visible(),
                "Basket purpose copy is visible")
        form = page.locator("form#create_basket")
        require(form.count() == 1 and form.is_visible(), "Native create-basket form is present")
        require(page.locator("#basket_name").is_visible(), "Basket name field is visible")
        page.wait_for_load_state("networkidle", timeout=20000)
        require(any("bootstrap.min.css" in url for url in stylesheet_responses), "Request Baskets Bootstrap CSS loads")
        require(any("jquery" in url for url in script_responses), "Request Baskets jQuery loads")
        require(any("bootstrap.min.js" in url for url in script_responses), "Request Baskets Bootstrap JavaScript loads")
        screenshot(page, "sau-request-baskets-home-desktop.png")
        check_layout(page, "Request Baskets homepage")

        page.locator("#basket_name").fill(BASKET)
        with page.expect_response(
            lambda item: item.url.endswith("/api/baskets/" + BASKET)
            and item.request.method == "POST",
            timeout=15000,
        ) as created:
            form.get_by_role("button", name="Create", exact=True).click()
        require(created.value.status == 201, "Create Basket POST returns HTTP 201 Created")
        page.locator("#created_message").wait_for(state="visible", timeout=10000)
        created_text = page.locator("#created_message_text").inner_text()
        require("successfully created" in created_text.lower(),
                "Create Basket modal shows its success state")
        token = page.locator("#created_message_text mark").inner_text().strip()
        require(len(token) >= 20, "Created basket token is visible")
        page.locator("#created_message_text mark").evaluate("(el) => { el.textContent = '[redacted]'; }")
        screenshot(page, "sau-request-baskets-created-desktop.png")

        basket_href = page.locator("#basket_link").get_attribute("href") or ""
        basket_target = urljoin(BASE + "/", basket_href)
        basket_target_parts = urlparse(basket_target)
        base_parts = urlparse(BASE)
        require(
            basket_target_parts.netloc == base_parts.netloc
            and basket_target_parts.path == "/web/" + BASKET
            and not basket_target_parts.query,
            "Open Basket link points to the created basket (href=" + repr(basket_href) + ")",
        )
        with page.expect_navigation(wait_until="commit", timeout=15000):
            page.locator("#basket_link").click(force=True)
        current_url = urlparse(page.url)
        require(
            current_url.netloc == base_parts.netloc
            and current_url.path == "/web/" + BASKET,
            "Open Basket link navigates to the created basket",
        )
        page.wait_for_load_state("domcontentloaded", timeout=15000)
        page.wait_for_load_state("networkidle", timeout=20000)
        token_dialog = page.locator("#token_dialog")
        if token_dialog.is_visible():
            token_dialog.locator("#basket_token").fill(token)
            token_dialog.locator('button[type="submit"]').click()
            token_dialog.wait_for(state="hidden", timeout=10000)
        page.locator("#empty_basket").wait_for(state="visible", timeout=15000)
        stored_token = page.evaluate("(name) => localStorage.getItem('basket_' + name)", BASKET)
        require(stored_token == token, "Created basket token is retained in browser storage")
        require(BASKET in page.title(), "Basket detail title is correct")
        require(page.locator("#empty_basket").is_visible(), "New basket empty state is visible")
        require(page.locator("#config").is_visible(), "Basket settings action is visible")
        require(page.locator("#requests_count").inner_text().strip().startswith("0"),
                "New basket request count starts at zero")
        check_layout(page, "Request Baskets empty basket")
        screenshot(page, "sau-request-basket-empty-desktop.png")

        # Configure the real forwarding behavior through the native Settings dialog.
        page.locator("#config").click()
        page.locator("#config_dialog").wait_for(state="visible", timeout=10000)
        page.locator("#basket_forward_url").fill("http://127.0.0.1:80")
        page.locator("#basket_proxy_response").check()
        page.locator("#basket_expand_path").check()
        page.locator("#basket_capacity").fill("200")
        with page.expect_response(
            lambda item: item.url.endswith("/api/baskets/" + BASKET)
            and item.request.method == "PUT",
            timeout=15000,
        ) as configured:
            page.locator("#config_form").get_by_role("button", name="Apply", exact=True).click()
        require(configured.value.status == 204, "Basket configuration PUT returns HTTP 204 No Content")
        page.wait_for_timeout(250)
        require(any("reconfigured" in message.lower() for message in dialogs),
                "Basket settings report the saved state")
        config_response = page.request.get(BASE + "/api/baskets/" + BASKET,
                                           headers={"Authorization": token}, timeout=10000)
        require(config_response.status == 200, "Saved basket configuration is readable")
        config = config_response.json()
        require(config.get("forward_url") == "http://127.0.0.1:80"
                and config.get("proxy_response") is True
                and config.get("expand_path") is True
                and config.get("capacity") == 200,
                "Saved basket forwarding configuration matches the form")
        check_layout(page, "Request Baskets configured basket")
        screenshot(page, "sau-request-basket-configured-desktop.png")

        # The native basket path must serve the real loopback-only Maltrail app.
        maltrail_url = BASE + "/" + BASKET + "/"
        response = page.goto(maltrail_url, wait_until="domcontentloaded", timeout=30000)
        require(response is not None and response.status == 200, "Maltrail page loads through the basket")
        print("MALTRAIL_PAGE_TITLE", repr(page.title()), "URL", page.url, flush=True)
        page.screenshot(path=str(ARTIFACTS / "sau-maltrail-initial-desktop.png"), full_page=True)
        require("Maltrail" in page.title(), "Forwarded page title identifies Maltrail")
        require("Powered by" in page.locator("body").inner_text(),
                "Maltrail attribution footer is visible")
        require(page.locator("#login_link").count() == 1, "Maltrail native login control is present")
        require(page.locator("#main_container").count() == 1, "Maltrail dashboard container is present")
        page.wait_for_load_state("networkidle", timeout=20000)
        check_layout(page, "Maltrail login")
        page.screenshot(path=str(ARTIFACTS / "sau-maltrail-login-desktop.png"), full_page=True)

        # Maltrail 0.53 opens its native login dialog when the basket-forwarded
        # session is unauthenticated. Use the real form and its SHA-256/nonce JS.
        if page.locator("#login_dialog").count() == 0 or not page.locator("#login_dialog").is_visible():
            page.locator("#login_link").click(force=True)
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
        require(login.value.status == 200, "Native Maltrail login request returns HTTP 200")
        # The server-side /whoami check below is the authoritative login verification.
        page.wait_for_load_state("domcontentloaded", timeout=15000)

        whoami = page.request.get(BASE + "/" + BASKET + "/whoami", timeout=10000)
        require(whoami.status == 200 and whoami.text().strip() == "admin",
                "Browser login establishes the real Maltrail admin session")
        # The upstream UI leaves its loading overlay active after the AJAX
        # login response in headless Chromium. The server-side session is the
        # authority: reload the same forwarded page and verify native auth UI.
        require(page.url.startswith(maltrail_url),
                "Maltrail login stays inside its basket-forwarded application path")
        error_offset = len(http_errors)
        page.goto(maltrail_url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_load_state("networkidle", timeout=20000)
        page.wait_for_timeout(1000)
        page.locator("#login_link").get_by_text("Log Out (admin)", exact=True).wait_for(timeout=15000)
        state = page.evaluate("""() => ({
            title: document.title,
            scripts: Array.from(document.scripts).map(node => node.src),
            stylesheets: Array.from(document.querySelectorAll('link[rel="stylesheet"]')).map(node => node.href),
            elements: Array.from(document.querySelectorAll('[id]')).map(node => ({
                id: node.id,
                display: getComputedStyle(node).display,
                visibility: getComputedStyle(node).visibility,
                text: (node.innerText || '').slice(0, 80)
            })).filter(node => node.display !== 'none' || node.visibility !== 'hidden').slice(0, 50)
        })""")
        print("MALTRAIL_RELOAD_STATE", state, flush=True)
        print("MALTRAIL_PAGE_ERRORS", page_errors, flush=True)
        post_login_http_errors = http_errors[error_offset:]
        print("MALTRAIL_POST_LOGIN_HTTP_ERRORS", post_login_http_errors, flush=True)
        require(not post_login_http_errors,
                "Authenticated Maltrail APIs and assets load without HTTP errors")
        screenshot(page, "sau-maltrail-after-session-reload.png")
        require(page.locator("#main_container").is_visible(),
                "Authenticated Maltrail dashboard renders after session reload")
        require(page.locator("#details_filter input").is_visible(), "Maltrail dashboard search field is present")
        require(any("/css/" in url for url in stylesheet_responses),
                "Maltrail local stylesheet assets load through the basket")
        check_layout(page, "Maltrail dashboard")
        screenshot(page, "sau-maltrail-dashboard-desktop.png")

        # Return to Request Baskets and verify that forwarded HTTP traffic is
        # visible in the native request-history UI, then clear it through the UI.
        page.goto(BASE + "/web/" + BASKET, wait_until="domcontentloaded", timeout=30000)
        page.locator("#requests_count").wait_for(state="visible", timeout=10000)
        page.wait_for_function(
            "() => Number((document.querySelector('#requests_count')?.textContent || '0').split(' ')[0]) > 0",
            timeout=15000,
        )
        require(page.locator("#requests .panel").count() > 0,
                "Forwarded requests are visible in basket history")
        require("[GET]" in page.locator("#requests").inner_text(),
                "Basket history includes the forwarded Maltrail GET request")
        check_layout(page, "Request Baskets request history")
        screenshot(page, "sau-request-basket-history-desktop.png")

        with page.expect_response(
            lambda item: item.url.endswith("/api/baskets/" + BASKET + "/requests")
            and item.request.method == "DELETE",
            timeout=15000,
        ) as deleted:
            page.locator("#delete").click()
        print("DELETE_REQUESTS_STATUS", deleted.value.status, flush=True)
        require(deleted.value.status in (200, 204), "Delete Requests UI action succeeds")
        page.wait_for_function(
            "() => (document.querySelector('#requests_count')?.textContent || '').trim().startsWith('0')",
            timeout=15000,
        )
        require(page.locator("#empty_basket").is_visible(),
                "Basket empty state returns after deleting requests")
        check_layout(page, "Request Baskets cleared basket")
        screenshot(page, "sau-request-basket-cleared-desktop.png")

        require(not page_errors, "No uncaught browser JavaScript errors" + "; ".join(page_errors))
        report = ["Sau independent desktop Chromium review", "Viewport: 1440x1000", "Scope: Request Baskets create/configure/forward/history/delete and Maltrail native login/dashboard", "", *["PASS: " + item for item in CHECKS], "Total checks: " + str(len(CHECKS)), "Result: PASS"]
        (ARTIFACTS / "sau-desktop-review-report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
        print("SAU DESKTOP REVIEW PASS", len(CHECKS), "checks", flush=True)
    finally:
        browser.close()

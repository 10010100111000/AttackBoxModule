#!/usr/bin/env python3
"""Desktop Chromium acceptance for CodePartTwo's real player-facing Flask UI."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = os.environ.get("TARGET_URL", "http://codeparttwo:8000").rstrip("/")
ARTIFACTS = Path("artifacts")
ARTIFACTS.mkdir(exist_ok=True)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def wait_output(page, expected):
    page.wait_for_function(
        "(expected) => document.querySelector('#outputContainer')?.textContent.trim() === expected",
        arg=expected,
        timeout=10000,
    )


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1000}, accept_downloads=True)
    page = context.new_page()
    page_errors = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    page.on("dialog", lambda dialog: dialog.accept())

    try:
        response = page.goto(BASE + "/", wait_until="networkidle", timeout=30000)
        require(response is not None and response.status == 200, "Landing page did not load")
        require(page.title() == "Welcome to CodePartTwo", "Landing page title is incorrect")
        require(page.get_by_role("heading", name="Welcome to CodePartTwo").is_visible(),
                "Landing hero heading is missing")
        require(page.locator('a[href="#"]').count() == 0, "Landing page contains a dead placeholder link")
        require(page.get_by_role("link", name="Login", exact=True).count() == 1,
                "Primary Login action is missing")
        require(page.get_by_role("link", name="Create an Account", exact=True).count() == 1,
                "Registration action is missing")
        require(page.get_by_text("collaborating with a team", exact=False).count() == 0,
                "Landing copy promises an unsupported collaboration feature")
        css = page.request.get(BASE + "/static/css/styles.css")
        js = page.request.get(BASE + "/static/js/script.js")
        require(css.status == 200 and len(css.body()) > 5000, "Local page stylesheet did not load")
        require(js.status == 200 and len(js.body()) > 1000, "Local application script did not load")
        require(page.locator(".about-section").is_visible(), "About section is missing")
        require(page.locator(".feature-grid .feature-card").count() == 3,
                "Landing page does not explain the three real snippet workflows")
        page.screenshot(path=str(ARTIFACTS / "codeparttwo-home-desktop.png"), full_page=True)

        # The source archive remains reachable, but is a secondary page action.
        with page.expect_download() as download_info:
            page.get_by_role("link", name="Download App", exact=True).click()
        download = download_info.value
        require(download.suggested_filename == "app.zip", "Source archive download returned an unexpected file")
        page.screenshot(path=str(ARTIFACTS / "codeparttwo-source-download-desktop.png"), full_page=True)

        # Registration page, labels, cross-navigation and duplicate feedback.
        page.goto(BASE + "/register", wait_until="networkidle")
        require(page.title() == "Register", "Registration page did not load")
        require(page.get_by_label("Username").is_visible(), "Registration username label is missing")
        require(page.get_by_label("Password").is_visible(), "Registration password label is missing")
        require(page.get_by_role("link", name="Login", exact=True).count() == 1,
                "Register-to-login navigation is missing")
        require(page.get_by_role("link", name="Back to CodePartTwo").count() == 1,
                "Registration back navigation is missing")
        page.screenshot(path=str(ARTIFACTS / "codeparttwo-register-desktop.png"), full_page=True)

        username = "browser-review-ci"
        password = "BrowserReview!2026"
        page.locator("#username").fill(username)
        page.locator("#password").fill(password)
        page.get_by_role("button", name="Register", exact=True).click()
        require(page.url.endswith("/login"), "Successful registration did not navigate to Login")

        page.goto(BASE + "/register", wait_until="networkidle")
        page.locator("#username").fill(username)
        page.locator("#password").fill(password)
        page.get_by_role("button", name="Register", exact=True).click()
        require(page.locator(".form-error").is_visible(), "Duplicate registration did not show an error")
        require("already registered" in page.locator(".form-error").inner_text(),
                "Duplicate registration error is unclear")
        page.screenshot(path=str(ARTIFACTS / "codeparttwo-register-error-desktop.png"), full_page=True)

        # Login error and successful session establishment.
        page.get_by_role("link", name="Login", exact=True).click()
        require(page.url.endswith("/login"), "Login cross-navigation failed")
        require(page.get_by_label("Username").is_visible(), "Login username label is missing")
        require(page.get_by_label("Password").is_visible(), "Login password label is missing")
        page.locator("#username").fill(username)
        page.locator("#password").fill("incorrect-password")
        page.get_by_role("button", name="Login", exact=True).click()
        require(page.locator(".form-error").is_visible(), "Invalid login did not show an error")
        require("Invalid credentials" in page.locator(".form-error").inner_text(),
                "Invalid login error is unclear")
        page.screenshot(path=str(ARTIFACTS / "codeparttwo-login-error-desktop.png"), full_page=True)

        page.locator("#username").fill(username)
        page.locator("#password").fill(password)
        page.get_by_role("button", name="Login", exact=True).click()
        require(page.url.endswith("/dashboard"), "Valid login did not open the Dashboard")
        require(page.get_by_role("heading", name="Dashboard").is_visible(), "Dashboard heading is missing")
        require(page.get_by_text("You haven't saved any snippets yet.", exact=True).is_visible(),
                "Dashboard empty state is missing")
        require(page.locator("#codeEditor").is_visible(), "JavaScript editor is missing")
        require(page.locator("#runButton").is_visible() and page.locator("#saveButton").is_visible(),
                "Run/Save controls are missing")
        require(page.locator(".logout-link").get_attribute("href") == "/logout",
                "Logout navigation is incorrect")
        page.screenshot(path=str(ARTIFACTS / "codeparttwo-dashboard-empty-desktop.png"), full_page=True)

        # Exercise the actual JavaScript runner, including falsey and error results.
        page.locator("#codeEditor").fill("40 + 2;")
        page.locator("#runButton").click()
        wait_output(page, "42")
        page.locator("#codeEditor").fill("0;")
        page.locator("#runButton").click()
        wait_output(page, "0")
        page.locator("#codeEditor").fill("null;")
        page.locator("#runButton").click()
        wait_output(page, "null")
        page.locator("#codeEditor").fill('throw Error("browser review error");')
        page.locator("#runButton").click()
        page.wait_for_function(
            "() => document.querySelector('#outputContainer')?.textContent.includes('browser review error')",
            timeout=10000,
        )
        page.screenshot(path=str(ARTIFACTS / "codeparttwo-run-output-desktop.png"), full_page=True)

        # Save, reload into the editor through the real click handler, and delete.
        snippet = "var savedMarker = 2026; savedMarker;"
        page.locator("#codeEditor").fill(snippet)
        with page.expect_response(
            lambda item: item.url.endswith("/save_code") and item.request.method == "POST"
        ) as saved_response:
            page.locator("#saveButton").click()
        require(saved_response.value.status == 200, "Save Code request failed")
        page.wait_for_selector(".code-link", timeout=10000)
        require(page.locator(".empty-state").count() == 0, "Saved-code empty state did not clear")
        page.screenshot(path=str(ARTIFACTS / "codeparttwo-dashboard-saved-desktop.png"), full_page=True)

        page.locator(".code-link").first.click()
        require(page.locator("#codeEditor").input_value() == snippet,
                "Saved snippet did not load into the editor")
        require(page.url.endswith("/dashboard"), "Loading a snippet unexpectedly navigated away")
        page.screenshot(path=str(ARTIFACTS / "codeparttwo-dashboard-loaded-desktop.png"), full_page=True)

        with page.expect_response(
            lambda item: "/delete_code/" in item.url and item.request.method == "POST"
        ) as deleted_response:
            page.locator(".delete-code-btn").first.click()
        require(deleted_response.value.status == 200, "Delete Code request failed")
        page.wait_for_selector(".empty-state", timeout=10000)
        require(page.locator(".code-link").count() == 0, "Deleted snippet is still visible")
        page.screenshot(path=str(ARTIFACTS / "codeparttwo-dashboard-deleted-desktop.png"), full_page=True)

        page.goto(BASE + "/", wait_until="networkidle")
        require(page.get_by_role("link", name="Go to Dashboard", exact=True).is_visible(),
                "Authenticated landing page does not expose Dashboard")
        require(page.get_by_text("Reviews", exact=True).count() == 0,
                "Unsupported Reviews navigation is exposed")
        page.locator(".logout-link").count() == 0
        page.goto(BASE + "/logout", wait_until="networkidle")
        require(page.url == BASE + "/", "Logout did not return to the landing page")
        page.goto(BASE + "/dashboard", wait_until="networkidle")
        require(page.url.endswith("/login"), "Dashboard remained accessible after logout")

        require(not page_errors, "Uncaught browser errors: " + "; ".join(page_errors))
        print("PASS: desktop landing, source download, registration/login, Dashboard, JavaScript results, save/load/delete, logout and access control")
    finally:
        browser.close()

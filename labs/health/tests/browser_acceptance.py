#!/usr/bin/env python3
"""Desktop Chromium acceptance for Health's real HTTP Monitoring Tool."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = os.environ.get("HEALTH_BASE_URL", "http://127.0.0.1:18000").rstrip("/")
WEBHOOK_URL = os.environ.get("HEALTH_WEBHOOK_URL", "http://host.docker.internal:18080/webhook")
MONITORED_URL = os.environ.get("HEALTH_MONITORED_URL", "http://host.docker.internal:18080/monitored")
ARTIFACTS = Path("artifacts")
ARTIFACTS.mkdir(exist_ok=True)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(
        viewport={"width": 1440, "height": 1000},
        extra_http_headers={"Host": "health.test"},
    )
    page = context.new_page()
    page_errors = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))

    try:
        response = page.goto(BASE + "/", wait_until="networkidle", timeout=30000)
        require(response is not None and response.status == 200, "Health homepage did not load")
        require(page.title() == "HTTP Monitoring Tool", "Homepage title is incorrect")
        require(page.get_by_role("heading", name="Simple health checks for any URL").is_visible(),
                "Homepage hero heading is missing")
        require(page.get_by_role("heading", name="About").is_visible(), "About section is missing")
        require(page.get_by_role("heading", name="For Developers").is_visible(),
                "For Developers section is missing")
        require(page.get_by_role("link", name="health.test", exact=True).get_attribute("href") == "/",
                "Brand home navigation is incorrect")
        require(page.locator('a[href="#"]').count() == 0, "Homepage contains a dead placeholder link")

        stylesheets = page.locator('link[rel~="stylesheet"][href]').evaluate_all(
            "(nodes) => nodes.map(node => node.href)"
        )
        require(len(stylesheets) == 1, "Expected one local application stylesheet")
        css_response = page.request.get(stylesheets[0])
        require(css_response.status == 200 and "text/css" in css_response.headers.get("content-type", ""),
                "Local application stylesheet did not load")
        require(len(css_response.body()) > 3000, "Application stylesheet is unexpectedly empty")

        form = page.locator("form[action='/webhook']")
        require(form.count() == 1, "Webhook form is missing")
        for field in ("webhookUrl", "monitoredUrl", "frequency", "onlyError"):
            require(form.locator(f"#{field}").count() == 1, f"Webhook field is missing: {field}")
        require(form.locator('button[name="action"][value="Create"]').count() == 1,
                "Create action is missing")
        require(form.locator('button[name="action"][value="Test"]').count() == 1,
                "Test action is missing")
        require(form.locator("#onlyError option").count() == 2,
                "Notification mode does not expose both real options")
        page.screenshot(path=str(ARTIFACTS / "health-home-desktop.png"), full_page=True)

        # Test executes the actual monitored URL fetch and sends a real webhook
        # callback to the independent receiver used by the Lab's normal E2E.
        form.locator("#webhookUrl").fill(WEBHOOK_URL)
        form.locator("#monitoredUrl").fill(MONITORED_URL)
        form.locator("#frequency").fill("*/5 * * * *")
        form.locator("#onlyError").select_option("0")
        form.get_by_role("button", name="Test", exact=True).click()
        require(page.get_by_role("status").get_by_text("The host is healthy!", exact=True).is_visible(),
                "Test action did not show its real healthy success state")
        page.screenshot(path=str(ARTIFACTS / "health-test-success-desktop.png"), full_page=True)

        # Create persists a real MySQL task and redirects to its UUID detail page.
        form = page.locator("form[action='/webhook']")
        form.locator("#webhookUrl").fill(WEBHOOK_URL)
        form.locator("#monitoredUrl").fill(MONITORED_URL)
        form.locator("#frequency").fill("*/5 * * * *")
        form.locator("#onlyError").select_option("1")
        form.get_by_role("button", name="Create", exact=True).click()
        require(page.url.startswith(BASE + "/webhook/"), "Create did not open the saved task detail route")
        require(page.get_by_role("heading", name="Webhook Details").is_visible(),
                "Webhook detail heading is missing")
        require(page.get_by_text("Webhook is successfully created", exact=True).is_visible(),
                "Create success feedback is missing")
        require(page.get_by_text(WEBHOOK_URL, exact=True).is_visible(), "Saved Payload URL is missing")
        require(page.get_by_text(MONITORED_URL, exact=True).is_visible(), "Saved Monitored URL is missing")
        require(page.get_by_text("*/5 * * * *", exact=True).is_visible(), "Saved cron interval is missing")
        require(page.get_by_text("Only when unavailable", exact=True).is_visible(),
                "Saved notification mode is incorrect")
        task_id = page.locator("dd.mono").first.inner_text().strip()
        require(len(task_id) == 36, "Saved task UUID is missing or malformed")
        page.screenshot(path=str(ARTIFACTS / "health-webhook-details-desktop.png"), full_page=True)

        # Delete must remove the persisted task, return Home and show feedback.
        page.get_by_role("button", name="Delete Webhook", exact=True).click()
        require(page.url == BASE + "/", "Delete did not return to Home")
        require(page.get_by_role("status").get_by_text("The webhook was deleted!", exact=True).is_visible(),
                "Delete success feedback is missing")
        page.screenshot(path=str(ARTIFACTS / "health-delete-success-desktop.png"), full_page=True)

        # Direct loopback URLs are rejected by the real SafeUrlRule and the
        # validation message must be visible rather than a silent failure.
        form = page.locator("form[action='/webhook']")
        form.locator("#webhookUrl").fill(WEBHOOK_URL)
        form.locator("#monitoredUrl").fill("http://127.0.0.1:3000/api/v1/users/search?q=susanne")
        form.locator("#frequency").fill("*/5 * * * *")
        form.locator("#onlyError").select_option("0")
        form.get_by_role("button", name="Test", exact=True).click()
        error = page.get_by_role("alert")
        require(error.is_visible(), "Rejected loopback URL did not show a validation alert")
        require(error.get_by_text("not allowed", exact=False).count() == 1,
                "Loopback URL validation feedback is missing")
        page.screenshot(path=str(ARTIFACTS / "health-loopback-validation-desktop.png"), full_page=True)

        # Invalid cron syntax is rejected before a task can be saved.
        form = page.locator("form[action='/webhook']")
        form.locator("#webhookUrl").fill(WEBHOOK_URL)
        form.locator("#monitoredUrl").fill(MONITORED_URL)
        form.locator("#frequency").fill("not-a-cron")
        form.locator("#onlyError").select_option("0")
        form.get_by_role("button", name="Create", exact=True).click()
        error = page.get_by_role("alert")
        require(error.is_visible(), "Invalid cron expression did not show a validation alert")
        require(error.get_by_text("valid cron expression", exact=False).count() == 1,
                "Invalid cron validation message is missing")
        require(page.locator("form[action='/webhook']").count() == 1,
                "Invalid cron submission unexpectedly left the form")
        page.screenshot(path=str(ARTIFACTS / "health-cron-validation-desktop.png"), full_page=True)

        require(not page_errors, "Uncaught browser errors: " + "; ".join(page_errors))
        print("PASS: desktop homepage, local CSS, real Test callback, Create/detail/Delete persistence, loopback rejection and cron validation")
    finally:
        browser.close()

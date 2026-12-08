#!/usr/bin/env python3
"""Normal browser workflow regression for the OverGraph employee and admin UIs."""
import os
import secrets
import uuid

import requests
from playwright.sync_api import sync_playwright

API = "http://internal-api.graph.trytopwn.test"
SPA = "http://internal.graph.trytopwn.test"
PUBLIC = "http://graph.trytopwn.test"
ADMIN_TOKEN = os.environ.get("OVERGRAPH_TEST_ADMIN_TOKEN", "")


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    if len(ADMIN_TOKEN) != 48:
        raise AssertionError("UI regression requires the per-instance administrator token")

    email = "ui-" + uuid.uuid4().hex[:12] + "@graph.trytopwn.test"
    username = "ui" + uuid.uuid4().hex[:10]
    password = secrets.token_urlsafe(18)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True,
            executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE", "/usr/bin/chromium"),
            args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"]
        )
        page = browser.new_page()
        try:
            page.goto(SPA + "/register", wait_until="domcontentloaded")
            page.locator("#reg-email").fill(email)
            page.get_by_role("button", name="Send verification code").click()
            page.get_by_text("Code sent", exact=True).wait_for(timeout=10000)
            page.locator("#otp-code").fill("wrong-code")
            page.get_by_role("button", name="Verify email").click()
            page.get_by_text("Invalid Code", exact=True).wait_for(timeout=10000)

            bypass = requests.post(API + "/api/verify", json={
                "email": email,
                "code": {"$ne": "not-the-issued-code"}
            }, timeout=10).json()
            require(bypass.get("result") == "Email verified", "Registration UI smoke could not complete the isolated test account")
            registered = requests.post(API + "/api/register", json={
                "email": email,
                "username": username,
                "password": password,
                "confirmPassword": password
            }, timeout=10).json()
            require(registered.get("result") == "Registration complete", "Could not create the isolated UI test account")

            page.goto(API + "/graphql", wait_until="domcontentloaded")
            require(page.title() == "OneGraph API Explorer", "API Explorer did not load")
            page.locator("#run").click()
            page.wait_for_function(
                "() => document.querySelector('#response') && document.querySelector('#response').textContent.includes('queryType')",
                timeout=15000
            )

            page.goto(PUBLIC + "/", wait_until="domcontentloaded")
            require(page.title() == "Graph | OneGraph Solutions", "Public portal did not load")
            page.locator("a.primary").click()
            page.wait_for_url("**/login", timeout=15000)
            page.locator("#email").fill(email)
            page.locator("#password").fill(password)
            page.locator("#login-submit").click()
            page.wait_for_url("**/dashboard", timeout=20000)

            page.goto(SPA + "/profile", wait_until="domcontentloaded")
            page.locator("#firstname").wait_for(timeout=15000)
            page.locator("#firstname").fill("Ada")
            page.locator("#lastname").fill("Lovelace")
            page.get_by_role("button", name="Save changes").click()
            page.get_by_text("Profile updated", exact=True).wait_for(timeout=15000)
            page.reload(wait_until="domcontentloaded")
            page.wait_for_function(
                "() => document.querySelector('#firstname') && document.querySelector('#firstname').value === 'Ada' && document.querySelector('#lastname').value === 'Lovelace'",
                timeout=15000
            )

            page.goto(SPA + "/tasks", wait_until="domcontentloaded")
            page.get_by_text("No tasks are assigned to this account.", exact=True).wait_for(timeout=15000)
            page.goto(SPA + "/inbox", wait_until="domcontentloaded")
            page.get_by_text("Welcome Desk", exact=False).wait_for(timeout=15000)
            print("[PASS] registration request, API Explorer, public portal, employee login, Profile, Tasks and Inbox")

            page.goto(SPA + "/admin-signin", wait_until="domcontentloaded")
            page.locator("#admin-token").fill(ADMIN_TOKEN)
            page.locator("#admin-signin-submit").click()
            page.wait_for_url("**/admin", timeout=15000)

            page.get_by_role("link", name="Internal Notices").click()
            page.get_by_role("link", name="Create notice").click()
            page.locator("#notice-title").fill("E2E Normal Workflow")
            page.locator("#notice-body").fill("Temporary notice used to verify the management UI.")
            page.locator("#notice-visibility").select_option("private")
            page.locator("#notice-save").click()
            page.wait_for_url("**/admin/notices", timeout=15000)
            test_notice = page.locator('[data-notice-title="E2E Normal Workflow"]')
            test_notice.wait_for(timeout=10000)
            page.once("dialog", lambda dialog: dialog.accept())
            test_notice.get_by_role("button", name="Delete notice").click()
            test_notice.wait_for(state="detached", timeout=10000)

            page.goto(SPA + "/admin", wait_until="domcontentloaded")
            page.get_by_role("link", name="System Reports").click()
            page.get_by_text("Operational", exact=True).wait_for(timeout=10000)
            page.get_by_role("link", name="Uploads").click()
            page.locator("#video-file").wait_for(timeout=10000)
            page.get_by_role("button", name="Submit video").wait_for(timeout=10000)
            page.goto(SPA + "/admin/media", wait_until="domcontentloaded")
            page.locator("#media-file").wait_for(timeout=10000)
            page.locator("table.table").wait_for(timeout=10000)
            print("[PASS] Admin overview, notice create/delete, reports, uploads and media-management UI")
        finally:
            browser.close()


if __name__ == "__main__":
    main()

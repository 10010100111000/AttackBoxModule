#!/usr/bin/env python3
"""Desktop Chromium smoke tests for Principal's public and authenticated UI."""
from __future__ import annotations

import os
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get("TARGET", "http://127.0.0.1:8080").rstrip("/")
EXPECTED_FORBIDDEN_PATHS = {"/api/users", "/api/settings"}


def login(page, username, password):
    page.goto(BASE + "/login", wait_until="networkidle")
    page.get_by_label("Username").fill(username)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Sign in").click()
    page.wait_for_url("**/dashboard")
    page.wait_for_function(
        "document.querySelector('#welcome-role') && document.querySelector('#welcome-role').textContent.trim().length > 0"
    )


def main():
    errors = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))

        def check_response(response):
            if response.status < 400:
                return
            path = urlsplit(response.url).path
            expected_forbidden = (
                response.status == 403 and path in EXPECTED_FORBIDDEN_PATHS
            )
            if not expected_forbidden:
                errors.append(f"Unexpected HTTP {response.status} for {path}")

        page.on("response", check_response)

        def check_console(message):
            # Chromium emits this generic console line for HTTP failures.
            # Response status/path are checked separately above so expected
            # authorization denials do not become false JavaScript failures.
            if message.type == "error" and not message.text.startswith("Failed to load resource:"):
                errors.append(message.text)

        page.on("console", check_console)

        response = page.goto(BASE + "/", wait_until="networkidle")
        assert response and response.status == 200
        assert page.title() == "Principal Internal Platform"
        assert page.get_by_role("heading", name="One workspace for the people behind the platform.").is_visible()
        page.locator("#announcement-list article").nth(0).wait_for()
        assert page.locator("#announcement-list article").count() == 3

        page.get_by_role("link", name="About").first.click()
        assert page.title() == "About · Principal"
        assert page.get_by_role("heading", name="A shared view of internal operations.").is_visible()
        page.get_by_role("link", name="Help centre").first.click()
        assert page.title() == "Help centre · Principal"
        assert page.get_by_role("heading", name="How can we help?").is_visible()

        login(page, "analyst", "Analyst!2026")
        assert page.locator("#welcome-role").inner_text().strip() == "USER"
        assert page.locator("#metric-employees").inner_text().strip() == "8"
        assert page.locator("#directory-card").is_hidden()

        page.goto(BASE + "/profile", wait_until="networkidle")
        expect(page.get_by_label("Display name")).to_have_value("Alex Morgan")
        assert page.locator("#profile-username").inner_text().strip() == "analyst"
        page.get_by_label("Display name").fill("Browser QA Analyst")
        page.get_by_role("button", name="Save profile").click()
        expect(page.locator("#profile-notice")).to_have_text("Your profile has been updated.")
        page.reload(wait_until="networkidle")
        expect(page.get_by_label("Display name")).to_have_value("Browser QA Analyst")
        # Keep the value expected by the restart-persistence acceptance test.
        page.get_by_label("Display name").fill("Alex Morgan Jr")
        page.get_by_role("button", name="Save profile").click()
        expect(page.locator("#profile-notice")).to_have_text("Your profile has been updated.")

        page.goto(BASE + "/users", wait_until="networkidle")
        expect(page.locator("#users-notice")).to_contain_text("does not have directory access")
        page.goto(BASE + "/settings", wait_until="networkidle")
        expect(page.locator("#settings-notice")).to_contain_text("Administrator access is required")

        page.locator("[data-logout]").click()
        login(page, "manager", "Manager!2026")
        assert page.locator("#welcome-role").inner_text().strip() == "MANAGER"
        assert page.locator("#directory-card").is_visible()
        page.goto(BASE + "/users", wait_until="networkidle")
        rows = page.locator("#users-table tbody tr")
        rows.nth(1).wait_for()
        assert rows.count() == 2
        names = rows.all_inner_texts()
        assert any("analyst" in row for row in names)
        assert any("manager" in row for row in names)
        assert not any("sarah" in row.lower() or "svc-deploy" in row.lower() for row in names)
        page.get_by_label("Search by name, username or department").fill("Sarah")
        page.get_by_text("No employees match this search.").wait_for()

        assert not errors, "Browser errors: " + " | ".join(errors)
        print("PASS: desktop Chromium public pages, announcements and navigation")
        print("PASS: analyst login, dashboard, profile update and access boundaries")
        print("PASS: manager login and department-scoped directory search")
        print("PASS: no uncaught browser errors or unexpected HTTP responses")
        browser.close()


if __name__ == "__main__":
    main()

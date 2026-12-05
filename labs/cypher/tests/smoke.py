#!/usr/bin/env python3
"""Routine Graph ASM business smoke test; does not execute the vulnerability chain."""
from __future__ import annotations

import os
import sys

from playwright.sync_api import sync_playwright


BASE_URL = os.environ.get("CYPHER_BASE_URL", "http://127.0.0.1:18080")
WEB_FLAG = os.environ["EXPECTED_WEB_FLAG"]
DEMO_USERNAME = "analyst"
DEMO_PASSWORD = "gr4ph_4sm_d3m0_2025"


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    browser_errors: list[str] = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.on("pageerror", lambda error: browser_errors.append(str(error)))

        response = page.goto(BASE_URL + "/", wait_until="networkidle")
        check(response is not None and response.status == 200, "public landing page failed")
        check(page.title().startswith("Graph ASM"), "landing page title is wrong")
        check(page.locator('a[href="/about"]').count() > 0, "About navigation is missing")

        response = page.goto(BASE_URL + "/about", wait_until="networkidle")
        check(response is not None and response.status == 200, "About page failed")
        check(page.get_by_role("heading", name="Discovery").count() == 1,
              "About page content is incomplete")

        response = page.goto(BASE_URL + "/testing/", wait_until="networkidle")
        check(response is not None and response.status == 200, "testing directory is unavailable")
        check("custom-apoc-extension-1.0-SNAPSHOT.jar" in page.locator("body").inner_text(),
              "custom Neo4j extension JAR is missing")

        page.goto(BASE_URL + "/demo", wait_until="networkidle")
        check(page.url.endswith("/login"), "anonymous Dashboard visit did not redirect to Login")
        check(page.locator("#login-form").count() == 1, "normal login form is missing")

        page.locator("#username").fill("nobody")
        page.locator("#password").fill("not-the-password")
        page.locator("#login-submit").click()
        page.wait_for_function(
            "() => document.querySelector('#login-error').textContent.length > 0",
            timeout=10000,
        )
        check("Invalid username or password" in page.locator("#login-error").inner_text(),
              "invalid login did not show the expected feedback")

        page.goto(BASE_URL + "/login", wait_until="networkidle")
        page.locator("#username").fill(DEMO_USERNAME)
        page.locator("#password").fill(DEMO_PASSWORD)
        page.locator("#login-submit").click()
        page.wait_for_url("**/demo", timeout=15000)

        dashboard = page.locator("body").inner_text()
        check(WEB_FLAG in dashboard, "Web Flag is not rendered in the authenticated Dashboard")
        check("Workspace reference" in dashboard, "workspace reference field is missing")
        check("11 nodes" in dashboard and "9 relationships" in dashboard,
              "Neo4j-backed graph summary is missing")
        check(page.locator(".graph-node").count() == 11,
              "asset graph did not render the expected records")
        check(page.locator("#query-workspace").count() == 1,
              "query workspace section is missing")
        check(page.locator("#query-preset option").count() == 7,
              "one or more observed query presets are missing")

        for anchor in page.locator(".nav-item[href^='#']").all():
            href = anchor.get_attribute("href")
            check(page.locator(href).count() == 1,
                  "Dashboard navigation points to a missing section")

        page.locator("#logout-button").click()
        page.wait_for_url("**/login", timeout=10000)
        page.goto(BASE_URL + "/demo", wait_until="networkidle")
        check(page.url.endswith("/login"), "Dashboard remained accessible after logout")

        check(not browser_errors, "browser JavaScript errors: " + "; ".join(browser_errors))
        print("PASS: public landing, About, login page and extension directory")
        print("PASS: valid/invalid login, session gate, logout and visible Dashboard Web Flag")
        print("PASS: Neo4j-backed graph summary, nodes, Dashboard navigation and query preset UI")
        print("PASS: no browser JavaScript runtime errors")
        browser.close()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("FAIL: " + str(exc), file=sys.stderr)
        raise

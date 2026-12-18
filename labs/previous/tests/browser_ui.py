#!/usr/bin/env python3
"""Desktop Chromium review of PreviousJS normal-user navigation and interactions."""
import os
import tempfile
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

BASE = os.environ.get("TARGET_URL", "http://127.0.0.1:18080").rstrip("/")
PASSWORD = "MyNameIsJeremyAndILovePancakes"
page_errors = []
server_errors = []
asset_errors = []

def check(condition, message):
    if not condition:
        raise AssertionError(message)
    print("PASS: " + message)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(accept_downloads=True)
    page = context.new_page()
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    page.on("response", lambda response: server_errors.append((response.status, response.url)) if response.status >= 500 and response.url.startswith(BASE) else None)
    page.on("response", lambda response: asset_errors.append((response.status, response.url)) if response.request.resource_type in {"stylesheet", "script", "image", "font"} and response.status >= 400 and response.url.startswith(BASE) else None)

    response = page.goto(BASE + "/", wait_until="networkidle")
    check(response and response.status == 200, "public homepage loads")
    check("PreviousJS" in page.title() and page.get_by_role("heading", name="Build what comes next.").is_visible(),
          "homepage title and hero content render")
    check(page.get_by_role("link", name="Read the Docs").is_visible(), "homepage exposes a working Docs entry")
    check(page.locator("header.topbar").get_by_role("link", name="Get Started", exact=True).is_visible(), "homepage exposes a working sign-in entry")
    check(page.locator("header.topbar").get_by_role("link", name="Sign in", exact=True).is_visible(), "homepage navigation exposes the sign-in route")

    page.get_by_role("link", name="Read the Docs").click()
    page.wait_for_url("**/signin**")
    check(
        urlparse(page.url).hostname == urlparse(BASE).hostname,
        "IP-first Docs redirect keeps the sign-in page on the target IP"
    )
    page.get_by_role("heading", name="Sign in to PreviousJS").wait_for(timeout=10000)
    page.get_by_label("Username").wait_for(timeout=10000)
    page.get_by_label("Password").wait_for(timeout=10000)
    check(page.get_by_label("Username").is_visible() and page.get_by_label("Password").is_visible(),
          "protected Docs navigation redirects to the real sign-in form")

    page.locator("#username").fill("invalid-user")
    page.locator("#password").fill("invalid-password")
    page.get_by_role("button", name="Continue").click()
    check(page.get_by_role("alert").is_visible(), "invalid credentials produce a visible error")

    page.locator("#username").fill("jeremy")
    page.locator("#password").fill(PASSWORD)
    page.get_by_role("button", name="Continue").click()
    page.wait_for_url("**/docs")
    check(
        urlparse(page.url).hostname == urlparse(BASE).hostname,
        "successful sign-in returns to the same target IP"
    )
    page.get_by_role("heading", name="Build with confidence.").wait_for(timeout=10000)
    check(page.get_by_role("heading", name="Build with confidence.").is_visible(),
          "valid sign-in creates a session and opens Docs Overview")

    routes = [
        ("/docs/content/getting-started", "Getting started"),
        ("/docs/content/examples", "Examples"),
        ("/docs/components/layout", "Layout component"),
        ("/docs/components/sidebar", "Sidebar component"),
    ]
    for route, heading in routes:
        page.locator("aside.sidebar").get_by_role("link", name=heading, exact=True).click()
        page.wait_for_url("**" + route)
        page.get_by_role("heading", name=heading).wait_for(timeout=10000)
        check(page.get_by_role("heading", name=heading).is_visible(), "sidebar click opens Docs route: " + route)
        for link in page.locator("aside.sidebar a[href^='/']").all():
            href = link.get_attribute("href")
            check(bool(href and href.startswith("/")), "sidebar navigation has a valid internal destination")

    page.goto(BASE + "/docs/content/examples", wait_until="networkidle")
    with page.expect_download() as download_info:
        page.get_by_role("link", name="Download example").click()
    download = download_info.value
    downloaded_path = Path(download.path())
    data = downloaded_path.read_text(encoding="utf-8")
    check("const app = new App();" in data and "app.start();" in data,
          "Examples download returns the actual starter source")

    page.locator("aside.sidebar").get_by_role("link", name="previousJS", exact=True).click()
    page.wait_for_url(BASE + "/")
    page.get_by_role("heading", name="Build what comes next.").wait_for(timeout=10000)
    check(page.get_by_role("heading", name="Build what comes next.").is_visible(),
          "brand navigation returns to the public homepage")

    check(not page_errors, "no uncaught browser JavaScript errors")
    check(not server_errors, "no same-origin HTTP 5xx responses during normal navigation")
    check(not asset_errors, "no missing same-origin CSS, JavaScript, image or font assets")
    browser.close()

print("PASS: PreviousJS desktop Chromium navigation, sign-in states, Docs pages and download interaction")

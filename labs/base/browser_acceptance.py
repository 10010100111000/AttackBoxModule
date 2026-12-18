#!/usr/bin/env python3
from __future__ import annotations

import os
from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE_URL", "http://base-target").rstrip("/")
checks = 0

def ok(condition: bool, label: str) -> None:
    global checks
    if not condition:
        raise AssertionError(label)
    checks += 1
    print(f"PASS: {label}", flush=True)

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    page_errors = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))

    response = page.goto(BASE + "/", wait_until="domcontentloaded", timeout=30000)
    ok(response is not None and response.status == 200, "public BASE landing page returns HTTP 200")
    ok(page.title() == "BASE - File Hosting Service", "landing page title identifies the file hosting service")
    ok(page.get_by_role("heading", name="The World's Number One File Hosting Service").is_visible(),
       "public hero section is visible")

    for section in ("hero", "about", "services", "team", "pricing", "contact"):
        ok(page.locator(f"#{section}").count() == 1, f"navigation target #{section} exists")
        link = page.locator(f'a[href="#{section}"]').first
        ok(link.count() == 1, f"navigation link to #{section} exists")
        link.click()
        ok(page.evaluate("location.hash") == f"#{section}", f"navigation reaches #{section}")

    placeholders = page.locator('a[href="#"]:not(#scroll-top)')
    for index in range(placeholders.count()):
        link = placeholders.nth(index)
        ok(link.get_attribute("aria-disabled") == "true" and link.get_attribute("tabindex") == "-1",
           f"template placeholder link {index + 1} is explicitly disabled, not a dead active link")

    for asset in (
        "/assets/css/main.css",
        "/assets/css/base-pages.css",
        "/assets/js/main.js",
        "/assets/vendor/bootstrap/css/bootstrap.min.css",
        "/assets/img/hero-bg-abstract.jpg",
    ):
        asset_response = page.request.get(BASE + asset, timeout=15000)
        ok(asset_response.status == 200, f"local frontend asset {asset} is served")

    page.goto(BASE + "/login/login.php", wait_until="domcontentloaded")
    ok(page.title() == "Login - BASE", "login page loads with its own title")
    ok(page.locator('input[name="username"]').is_visible(), "login username field is usable")
    ok(page.locator('input[name="password"]').is_visible(), "login password field is usable")
    ok(page.get_by_role("button", name="Log In").is_visible(), "login submit control is visible")

    dialogs = []
    page.on("dialog", lambda dialog: (dialogs.append(dialog.message), dialog.accept()))
    page.locator('input[name="username"]').fill("ordinary-visitor")
    page.locator('input[name="password"]').fill("incorrect-password")
    page.get_by_role("button", name="Log In").click()
    page.wait_for_timeout(150)
    ok(any("Wrong Username or Password" in message for message in dialogs),
       "invalid login produces the original user-facing error")
    ok(page.locator('input[name="username"]').is_visible(), "failed login leaves the visitor on the login form")

    bypass = page.request.post(BASE + "/login/login.php", form={"username[]": "guest", "password[]": "guest"})
    ok(bypass.status in (200, 302), "the original PHP array-type login behavior creates an authenticated session")
    page.goto(BASE + "/upload.php", wait_until="domcontentloaded")
    ok(page.get_by_text("SELECT YOUR UPLOAD", exact=True).is_visible(), "authenticated upload page exposes the file picker control")
    with page.expect_navigation(wait_until="domcontentloaded"):
        page.locator("#upload-file").set_input_files({
            "name": "browser-check.txt",
            "mimeType": "text/plain",
            "buffer": b"Base browser acceptance upload",
        })
    ok("Your file has been uploaded successfully." in page.locator("body").inner_text(),
       "file picker submits a real upload and displays success feedback")
    uploaded_listing = page.request.get(BASE + "/_uploaded/", timeout=15000)
    ok(uploaded_listing.status == 200 and "browser-check.txt" in uploaded_listing.text(),
       "uploaded file appears in the browsable upload directory")
    page.get_by_role("link", name="LOG OUT").click()
    page.wait_for_url("**/login/login.php", timeout=10000)
    ok(page.locator("input[name=username]").is_visible(), "logout clears the session and returns to login")

    response = page.goto(BASE + "/upload.php", wait_until="domcontentloaded")
    ok(response is not None and response.status in (200, 302, 303),
       "unauthenticated upload request is handled")
    ok(page.url.endswith("/login/login.php"), "upload page redirects unauthenticated visitors to login")

    listing = page.request.get(BASE + "/login/", timeout=15000)
    listing_text = listing.text()
    ok(listing.status == 200 and "login.php.swp" in listing_text and "config.php" in listing_text,
       "login directory listing exposes the original source artifacts")
    swap = page.request.get(BASE + "/login/login.php.swp", timeout=15000)
    ok(swap.status == 200 and swap.body().startswith(b"b0VIM"),
       "downloaded login.php.swp has a real Vim swap-file header")

    uploaded_listing = page.request.get(BASE + "/_uploaded/", timeout=15000)
    ok(uploaded_listing.status == 200, "uploaded-files directory is browsable as in the original lab")

    page.goto(BASE + "/", wait_until="domcontentloaded")
    page.locator('input[name="name"]').fill("Business Visitor")
    page.locator('input[name="email"]').fill("visitor@example.invalid")
    page.locator('input[name="subject"]').fill("Storage inquiry")
    page.locator('textarea[name="message"]').fill("Please send details about file hosting.")
    page.get_by_role("button", name="Send Message").click()
    page.locator(".sent-message").wait_for(state="visible", timeout=15000)
    ok("Message received" in page.locator(".sent-message").inner_text(),
       "contact form submits asynchronously and shows the saved-message confirmation")
    ok(page.url.endswith("/") and page.locator("textarea[name=message]").input_value() == "",
       "contact form remains on the landing page and resets after a successful save")

    invalid = page.request.post(
        BASE + "/contact.php",
        data={"name": "Visitor", "email": "bad-address", "subject": "Test", "message": "Invalid"},
        headers={"Accept": "application/json"},
    )
    ok(invalid.status == 422 and invalid.json().get("success") is False,
       "contact endpoint rejects invalid email without storing a message")

    ok(not page_errors, "no uncaught browser JavaScript errors")
    print(f"BASE DESKTOP FRONTEND REVIEW PASS {checks} checks", flush=True)
    browser.close()

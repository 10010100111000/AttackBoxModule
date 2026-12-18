#!/usr/bin/env python3
from __future__ import annotations

import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.parse import urljoin, urlparse

BASE = os.environ.get("DOG_URL", "http://dog-target/").rstrip("/") + "/"
PASSWORD = os.environ["DOG_ADMIN_PASSWORD"]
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
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))

    response = page.goto(BASE, wait_until="domcontentloaded", timeout=30000)
    ok(response is not None and response.status == 200, "public Dog Blog homepage returns HTTP 200")
    ok("Dog Blog" in page.title(), "homepage title identifies the Backdrop dog blog")
    for name, path, marker in [
        ("About", "about", "About"),
        ("FAQ", "faq", "Frequently Asked Questions"),
        ("Community", "community", "Community"),
    ]:
        link = page.get_by_role("link", name=name, exact=False).first
        ok(link.count() > 0, f"public navigation exposes {name}")
        link.click()
        page.wait_for_load_state("domcontentloaded")
        ok(marker.lower() in page.locator("body").inner_text().lower(), f"{name} page renders its normal content")
        if name == "FAQ":
            ok(page.locator('a[href="/mail/"]').count() == 0, "FAQ does not expose the private password-reset inbox")

    page.goto(BASE + "search", wait_until="domcontentloaded")
    search = page.locator('input[name="keys"]')
    ok(search.count() == 1, "public search form is present")
    search.fill("harness")
    search.press("Enter")
    page.get_by_text("Choosing a comfortable harness", exact=False).wait_for(timeout=10000)
    ok("Choosing a comfortable harness" in page.locator("body").inner_text(),
       "search returns the matching dog-care article")

    page.goto(BASE + "user/login", wait_until="domcontentloaded")
    ok(page.locator("#user-login").count() == 1, "native Backdrop login form is reachable")
    page.locator('input[name="name"]').fill("tiffany")
    page.locator('input[name="pass"]').fill("incorrect-browser-password")
    page.locator('#user-login input[type="submit"]').click()
    feedback = page.locator(".messages.error, .messages--error, [role='alert']").first
    feedback.wait_for(timeout=10000)
    ok(bool(feedback.inner_text().strip()),
       "invalid login receives visible authentication feedback")

    page.goto(BASE + "user/login", wait_until="domcontentloaded")
    page.locator('input[name="name"]').fill("tiffany")
    page.locator('input[name="pass"]').fill(PASSWORD)
    page.locator('#user-login input[type="submit"]').click()
    page.get_by_role("link", name="Log out", exact=False).wait_for(timeout=10000)
    ok("Log out" in page.locator("body").inner_text(), "valid Git-discovered CMS account creates an authenticated session")

    page.goto(BASE + "admin/content", wait_until="domcontentloaded")
    page.get_by_text("A guide to daily dog walks", exact=False).wait_for(timeout=10000)
    ok("A guide to daily dog walks" in page.locator("body").inner_text(),
       "authenticated content management lists existing editorial content")

    article = page.locator("a[href]").filter(has_text="A guide to daily dog walks").first
    article.wait_for(state="visible", timeout=10000)
    article_url = article.get_attribute("href")
    article_target = urljoin(BASE, article_url or "")
    ok(article_url is not None and urlparse(article_target).netloc == urlparse(BASE).netloc,
       "editorial content links to a local Backdrop page")
    page.goto(article_target, wait_until="domcontentloaded")
    edit_link = page.get_by_role("link", name="Edit", exact=False).first
    edit_link.wait_for(state="visible", timeout=10000)
    edit_link.click()
    page.locator('input[name="title"]').wait_for(state="visible", timeout=10000)
    body_field = page.locator('textarea[name="body[und][0][value]"]')
    body_field.wait_for(state="attached", timeout=10000)
    editor = page.locator("iframe.cke_wysiwyg_frame, .cke, [contenteditable='true']").first
    editor.wait_for(state="visible", timeout=10000)
    ok(True, "native Backdrop edit form exposes the title field and visible rich-text editor")

    # Password recovery is an anonymous workflow; leave the authenticated
    # editorial session before checking its public form.
    page.goto(BASE + "user/logout", wait_until="domcontentloaded")
    page.goto(BASE + "user/password", wait_until="domcontentloaded")
    page.locator("#user-pass").wait_for(state="visible", timeout=10000)
    ok(page.locator('input[name="name"]').count() == 1,
       "native password recovery form is available to anonymous visitors")

    denied = page.goto(BASE + "admin/content", wait_until="domcontentloaded")
    denied_body = page.locator("body").inner_text().lower()
    ok(
        page.locator("#user-login").count() == 1
        or (denied is not None and denied.status in (401, 403))
        or "access denied" in denied_body
        or "not authorized to access this page" in denied_body,
        "restricted content management requires authentication after logout",
    )

    Path("/browser/artifacts").mkdir(parents=True, exist_ok=True)
    page.goto(BASE, wait_until="domcontentloaded")
    page.screenshot(path="/browser/artifacts/dog-homepage.png", full_page=True)
    ok(not errors, "no uncaught JavaScript errors across the public and authenticated UI")
    print(f"DOG DESKTOP CHROMIUM REVIEW PASS {checks} checks", flush=True)
    browser.close()

#!/usr/bin/env python3
import os
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = os.environ.get("TARGET_URL", "http://magic-target").rstrip("/")
ARTIFACTS = Path("/artifacts")
ARTIFACTS.mkdir(exist_ok=True)

def require(condition, message):
    if not condition:
        raise AssertionError(message)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    try:
        response = page.goto(BASE + "/", wait_until="networkidle", timeout=30000)
        require(response is not None and response.status == 200, "Gallery did not load")
        require(page.title() == "Magic — Image archive", "Unexpected gallery title")
        require(page.get_by_role("heading", name="Image archive").is_visible(), "Gallery heading missing")
        images = page.locator(".tiles article img")
        require(images.count() == 6, "Expected six seeded gallery photographs")
        for index in range(images.count()):
            image = images.nth(index)
            image.scroll_into_view_if_needed()
            image.evaluate("(node) => node.decode()")
            require(image.evaluate("(node) => node.naturalWidth > 0"), f"Gallery photo {index + 1} failed to load")
        require(page.evaluate("document.fonts.check('16px \"Source Sans 3\"')"), "Local Source Sans 3 font did not load")
        page.screenshot(path=str(ARTIFACTS / "magic-gallery-desktop.png"), full_page=True)

        page.get_by_role("link", name="Member login").click()
        require(page.url.endswith("/login.php"), "Login navigation failed")
        page.get_by_label("Username").fill("not-a-member")
        page.get_by_label("Password").fill("incorrect-password")
        page.get_by_role("button", name="Sign in").click()
        require(page.get_by_role("alert").is_visible(), "Invalid credentials should show a visible error")
        page.screenshot(path=str(ARTIFACTS / "magic-login-error.png"), full_page=True)

        page.get_by_label("Username").fill("admin")
        page.get_by_label("Password").fill("Th3s3usW4sK1ng")
        page.get_by_role("button", name="Sign in").click()
        page.wait_for_url("**/upload.php")
        require(page.get_by_role("heading", name="Add a photograph").is_visible(), "Authenticated upload page missing")
        page.screenshot(path=str(ARTIFACTS / "magic-upload-desktop.png"), full_page=True)

        with urllib.request.urlopen(BASE + "/assets/images/pic01.jpg", timeout=15) as response:
            image_bytes = response.read()
        page.locator('input[type="file"][name="image"]').set_input_files({
            "name": "acceptance-upload.jpg",
            "mimeType": "image/jpeg",
            "buffer": image_bytes,
        })
        page.get_by_role("button", name="Upload image").click()
        require(page.get_by_role("status").inner_text().find("Upload complete") >= 0, "Valid image upload failed")
        page.get_by_role("link", name="View gallery").click()
        require(page.url.endswith("/index.php"), "Return to gallery link failed")
        require(page.get_by_role("img", name="acceptance-upload.jpg").is_visible(), "Uploaded image did not appear in gallery")
        require(not errors, "Uncaught browser errors: " + "; ".join(errors))
        print("PASS: desktop gallery, local photographs/font, invalid login feedback, member login, image upload and gallery persistence")
    finally:
        browser.close()

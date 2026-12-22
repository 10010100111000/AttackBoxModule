#!/usr/bin/env python3
"""Desktop Chromium smoke and visual acceptance for the original Networked UI."""

import base64
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get("TARGET_URL", "http://networked-target").rstrip("/")
ARTIFACTS = Path("artifacts")
ARTIFACTS.mkdir(exist_ok=True)
GIF = base64.b64decode("R0lGODlhAQABAAD/ACwAAAAAAQABAAACADs=")


def require(condition, message):
    if not condition:
        raise AssertionError(message)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1365, "height": 900})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))

    response = page.goto(BASE + "/", wait_until="domcontentloaded", timeout=20000)
    require(response is not None and response.status == 200, "Homepage did not load")
    require(page.get_by_text("Hello mate, we're building the new FaceMash!", exact=False).is_visible(),
            "Original homepage content is missing")
    page.screenshot(path=str(ARTIFACTS / "networked-home.png"), full_page=True)

    upload_response = page.goto(BASE + "/upload.php", wait_until="domcontentloaded", timeout=20000)
    require(upload_response is not None and upload_response.status == 200, "Upload page did not load")
    file_input = page.locator('input[type="file"][name="myFile"]')
    require(file_input.count() == 1, "Original upload form is missing")
    file_input.set_input_files({"name": "community.gif", "mimeType": "image/gif", "buffer": GIF})
    page.locator('input[type="submit"][name="submit"]').click()
    require(page.get_by_text("file uploaded, refresh gallery", exact=False).is_visible(),
            "A normal image upload did not complete")
    page.screenshot(path=str(ARTIFACTS / "networked-upload.png"), full_page=True)

    gallery_response = page.goto(BASE + "/photos.php", wait_until="domcontentloaded", timeout=20000)
    require(gallery_response is not None and gallery_response.status == 200, "Gallery did not load")
    require(page.get_by_text("Welcome to our awesome gallery!", exact=False).is_visible(),
            "Original gallery content is missing")
    images = page.locator("img")
    require(images.count() == 1, "The uploaded community image is not shown in the gallery")
    images.first.evaluate("(node) => node.decode()")
    require(images.first.evaluate("(node) => node.naturalWidth > 0"), "Gallery image did not load")
    page.screenshot(path=str(ARTIFACTS / "networked-gallery.png"), full_page=True)

    require(not errors, "Uncaught browser errors: " + "; ".join(errors))
    print("PASS: original homepage, upload form, normal image upload and gallery rendering")
    browser.close()

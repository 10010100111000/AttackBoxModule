#!/usr/bin/env python3
"""Desktop Chromium acceptance for the Imagery image-gallery application."""
import os
import struct
import zlib
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = os.environ.get("TARGET_URL", "http://imagery-target:8000").rstrip("/")
TESTUSER_PASSWORD = os.environ.get("IMAGERY_TESTUSER_PASSWORD", "iambatman")
ARTIFACTS = Path("artifacts")
ARTIFACTS.mkdir(exist_ok=True)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def chunk(kind, data):
    crc = zlib.crc32(kind + data) & 0xffffffff
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", crc)


def tiny_png():
    return (
        bytes.fromhex("89504e470d0a1a0a")
        + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(bytes.fromhex("00000000ff")))
        + chunk(b"IEND", b"")
    )


def notice(page, expected):
    box = page.locator("#notice")
    try:
        box.filter(has_text=expected).wait_for(state="visible", timeout=10000)
    except Exception as error:
        raise AssertionError("Expected notice '" + expected + "', got '" + box.inner_text() + "'") from error


def upload(page, title, group):
    page.get_by_role("button", name="Upload", exact=True).click()
    page.locator("#uploadPage").wait_for(state="visible")
    page.locator("#uploadForm input[name='image']").set_input_files({
        "name": "review.png", "mimeType": "image/png", "buffer": tiny_png()
    })
    page.locator("#uploadForm input[name='title']").fill(title)
    page.locator("#uploadForm select[name='group']").select_option(label=group)
    page.locator("#uploadForm textarea[name='description']").fill("Desktop frontend review image.")
    with page.expect_response(
        lambda response: response.url.endswith("/upload_image") and response.request.method == "POST",
        timeout=15000,
    ) as upload_response:
        page.locator("#uploadForm button[type='submit']").click()
    response = upload_response.value
    if not response.ok:
        raise AssertionError("Image upload API returned " + str(response.status) + ": " + response.text())
    notice(page, "Image uploaded successfully.")
    require(page.locator("#uploadForm input[name='image']").evaluate("(node) => node.files.length === 0"),
            "Upload form file input did not reset after a successful upload")
    require(page.locator("#uploadForm input[name='title']").input_value() == "",
            "Upload form title did not reset after a successful upload")
    card = page.locator(".image-card").filter(has_text=title)
    card.wait_for(state="visible", timeout=15000)
    return card


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    try:
        response = page.goto(BASE + "/", wait_until="networkidle", timeout=30000)
        require(response is not None and response.status == 200, "Landing page failed")
        require(page.title() == "Image Gallery", "Wrong landing title")
        require(page.get_by_role("heading", name="A place for every picture.").is_visible(), "Hero is missing")
        for asset in ("app.css", "app.js"):
            result = page.request.get(BASE + "/static/" + asset)
            require(result.status == 200 and len(result.body()) > 500, "Missing local asset: " + asset)
        require(page.locator("#adminNav").is_hidden(), "Guest can see Admin")
        page.screenshot(path=str(ARTIFACTS / "imagery-home-desktop.png"), full_page=True)

        page.get_by_role("button", name="Gallery", exact=True).click()
        page.locator("#loginPage").wait_for(state="visible", timeout=10000)
        notice(page, "Please sign in to access your gallery.")

        member_email = "frontend-review@imagery.lab"
        member_password = "GalleryReview!2026"
        page.get_by_role("button", name="Create account", exact=True).click()
        page.locator("#registerForm input[name='username']").fill(member_email)
        page.locator("#registerForm input[name='password']").fill(member_password)
        page.locator("#registerForm button[type='submit']").click()
        page.locator("#loginPage").wait_for(state="visible", timeout=10000)
        notice(page, "Account created. You can now sign in.")
        page.screenshot(path=str(ARTIFACTS / "imagery-register-desktop.png"), full_page=True)

        page.get_by_role("button", name="Create account", exact=True).click()
        page.locator("#registerForm input[name='username']").fill(member_email)
        page.locator("#registerForm input[name='password']").fill(member_password)
        page.locator("#registerForm button[type='submit']").click()
        notice(page, "An account with that email already exists.")

        page.get_by_role("button", name="Sign in", exact=True).click()
        page.locator("#loginForm input[name='username']").fill(member_email)
        page.locator("#loginForm input[name='password']").fill("wrong-password")
        page.locator("#loginForm button[type='submit']").click()
        notice(page, "Invalid email or password.")
        page.locator("#loginForm input[name='password']").fill(member_password)
        page.locator("#loginForm button[type='submit']").click()
        page.locator("#galleryPage").wait_for(state="visible", timeout=15000)
        require(page.locator("#emptyGallery").is_visible(), "New member empty state is missing")
        require(page.locator("#reportNav").is_visible(), "Member Report Bug navigation is missing")
        require(page.locator("#adminNav").is_hidden(), "Member can see Admin navigation")
        require(page.request.get(BASE + "/admin/users").status == 403, "Member can access admin API")
        page.screenshot(path=str(ARTIFACTS / "imagery-gallery-empty-desktop.png"), full_page=True)

        card = upload(page, "Member review image", "My Images")
        require(card.get_by_role("button", name="Transform", exact=True).count() == 0,
                "Normal member sees test-only Transform control")
        page.get_by_role("button", name="My Images", exact=True).click()
        page.locator(".filter-chip.active").filter(has_text="My Images").wait_for(
            state="visible", timeout=10000
        )
        require(page.locator(".image-card").filter(has_text="Member review image").is_visible(),
                "Collection filter did not show uploaded image")
        page.screenshot(path=str(ARTIFACTS / "imagery-gallery-uploaded-desktop.png"), full_page=True)

        page.get_by_role("button", name="Report Bug", exact=True).click()
        page.locator("#bugForm input[name='name']").fill("Frontend review normal report")
        page.locator("#bugForm textarea[name='details']").fill("The image gallery upload and collection filter were tested.")
        page.locator("#bugForm button[type='submit']").click()
        notice(page, "Report submitted for review.")
        require(page.locator("#bugForm input[name='name']").input_value() == "",
                "Report title field did not reset after successful submission")
        require(page.locator("#bugForm textarea[name='details']").input_value() == "",
                "Report details field did not reset after successful submission")
        page.screenshot(path=str(ARTIFACTS / "imagery-report-submitted-desktop.png"), full_page=True)
        page.wait_for_timeout(14000)

        with page.expect_response(
            lambda response: response.url.endswith("/images") and response.request.method == "GET",
            timeout=15000,
        ):
            page.get_by_role("button", name="Gallery", exact=True).click()
        page.locator("#galleryPage").wait_for(state="visible", timeout=10000)
        card = page.locator(".image-card").filter(has_text="Member review image")
        card.wait_for(state="visible", timeout=10000)
        page.once("dialog", lambda dialog: dialog.accept())
        with page.expect_response(
            lambda response: response.url.endswith("/delete_image") and response.request.method == "POST",
            timeout=15000,
        ) as deleted, page.expect_response(
            lambda response: response.url.endswith("/images") and response.request.method == "GET",
            timeout=15000,
        ) as refreshed:
            card.get_by_role("button", name="Delete", exact=True).click()
        delete_response = deleted.value
        require(delete_response.status == 200, "Delete image request failed: " + delete_response.text())
        require(delete_response.json().get("success") is True, "Delete image did not return success")
        require(refreshed.value.status == 200, "Gallery did not refresh after deleting an image")
        page.locator("#emptyGallery").wait_for(state="visible", timeout=15000)
        page.get_by_role("button", name="Sign out", exact=True).click()
        page.locator("#homePage").wait_for(state="visible", timeout=10000)
        page.get_by_role("button", name="Sign in", exact=True).click()
        page.locator("#loginPage").wait_for(state="visible", timeout=10000)

        # The seeded test account exposes the real, safe ImageMagick rotate path.
        page.locator("#loginForm input[name='username']").fill("testuser@imagery.lab")
        page.locator("#loginForm input[name='password']").fill(TESTUSER_PASSWORD)
        page.locator("#loginForm button[type='submit']").click()
        page.locator("#galleryPage").wait_for(state="visible", timeout=15000)
        test_card = upload(page, "Transform review source", "My Images")
        test_card.get_by_role("button", name="Transform", exact=True).click()
        page.locator("#transformModal").wait_for(state="visible", timeout=10000)
        page.locator("#transformType").select_option("rotate")
        require(page.locator("#degreesField").is_visible(), "Rotate controls did not appear")
        require(page.locator("#cropFields").is_hidden(), "Crop controls remained visible for rotate")
        page.locator("#transformForm input[name='degrees']").fill("90")
        page.locator("#transformForm button[type='submit']").click()
        notice(page, "Image transformation completed.")
        page.get_by_role("button", name="Transformed", exact=True).click()
        transformed = page.locator(".image-card").filter(has_text="Transformed - Transform review source")
        transformed.wait_for(state="visible", timeout=15000)
        require(transformed.is_visible(), "Transformed collection filter failed")
        page.screenshot(path=str(ARTIFACTS / "imagery-testuser-transform-desktop.png"), full_page=True)

        page.once("dialog", lambda dialog: dialog.accept())
        transformed.get_by_role("button", name="Delete", exact=True).click()
        page.locator("#emptyGallery").wait_for(state="visible", timeout=15000)
        page.get_by_role("button", name="My Images", exact=True).click()
        original = page.locator(".image-card").filter(has_text="Transform review source")
        original.wait_for(state="visible", timeout=10000)
        page.once("dialog", lambda dialog: dialog.accept())
        original.get_by_role("button", name="Delete", exact=True).click()
        page.locator("#emptyGallery").wait_for(state="visible", timeout=15000)
        require(not errors, "Uncaught browser errors: " + "; ".join(errors))
        print("PASS: desktop landing, guest gating, registration/login, image upload, gallery/filter/delete, support report and safe ImageMagick rotation")
    finally:
        browser.close()

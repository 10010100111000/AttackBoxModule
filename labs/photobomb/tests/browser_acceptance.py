#!/usr/bin/env python3
"""Desktop Chromium acceptance for Photobomb's real franchise browsing and printer UI."""
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get("TARGET_URL", "http://127.0.0.1:18080").rstrip("/")
ARTIFACTS = Path("artifacts")
ARTIFACTS.mkdir(exist_ok=True)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def check_navigation(page):
    nav = page.get_by_role("navigation", name="Site navigation")
    expected = {
        "Home": "/",
        "Products & prices": "/catalog",
        "Photo gallery": "/gallery",
        "Help": "/help",
    }
    for label, href in expected.items():
        link = nav.get_by_role("link", name=label, exact=True)
        require(link.get_attribute("href") == href, f"{label} navigation points to the wrong route")
    require(nav.locator(".disabled-nav").count() == 1, "Unavailable order tracking should be inert text")
    require(nav.locator("a[href='#']").count() == 0, "A dead fragment link remains in navigation")


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    anonymous = playwright.request.new_context()
    try:
        unauthenticated = anonymous.get(BASE + "/printer", timeout=10000)
        require(unauthenticated.status == 401, "Printer must remain protected by real HTTP Basic Auth")
    finally:
        anonymous.dispose()

    context = browser.new_context(
        viewport={"width": 1440, "height": 1000},
        accept_downloads=True,
        http_credentials={"username": "pH0t0", "password": "b0Mb!"},
    )
    page = context.new_page()
    page_errors = []
    console_errors = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    page.on("console", lambda message: console_errors.append(message.text) if message.type == "error" else None)

    try:
        response = page.goto(BASE + "/", wait_until="networkidle", timeout=20000)
        require(response is not None and response.status == 200, "Homepage did not load")
        require(page.title() == "Photobomb", "Unexpected homepage title")
        require(page.get_by_role("heading", name="Welcome to your new Photobomb franchise!").is_visible(),
                "Homepage introduction is missing")
        check_navigation(page)
        require(page.locator("a.creds").get_attribute("href") == "/printer",
                "Primary printer link is not wired to the authenticated printer")
        page.screenshot(path=str(ARTIFACTS / "photobomb-home-desktop.png"), full_page=True)

        # Product catalogue -> real server-side quote calculator.
        page.get_by_role("link", name="Products & prices", exact=True).click()
        require(page.url.endswith("/catalog"), "Product catalogue navigation failed")
        require(page.get_by_role("heading", name="Products & prices").is_visible(), "Catalogue heading missing")
        check_navigation(page)
        require(page.locator(".home-grid .feature").count() == 6, "Expected six product cards")
        page.get_by_label("Product").select_option("300x200")
        page.get_by_label("Image format").select_option("png")
        page.get_by_label("Quantity").fill("2")
        page.screenshot(path=str(ARTIFACTS / "photobomb-catalog-desktop.png"), full_page=True)
        page.get_by_role("button", name="Calculate estimate").click()
        require(page.get_by_role("heading", name="Estimate prepared").is_visible(),
                "The price estimate did not render")
        require(page.get_by_text("£10.00", exact=True).is_visible(), "The quote total is incorrect")
        require(page.get_by_text("No order has been placed; this is a print preparation estimate.").is_visible(),
                "The estimate must not claim an order was placed")
        page.screenshot(path=str(ARTIFACTS / "photobomb-estimate-desktop.png"), full_page=True)
        page.get_by_role("link", name="Change selections").click()
        require(page.url.endswith("/catalog"), "Change selections link is broken")

        # Gallery -> all twelve local images -> direct full-size preview.
        page.get_by_role("link", name="Photo gallery", exact=True).click()
        require(page.url.endswith("/gallery"), "Photo gallery navigation failed")
        require(page.get_by_role("heading", name="Photo gallery").is_visible(), "Gallery heading missing")
        check_navigation(page)
        images = page.locator(".photo-card img")
        require(images.count() == 12, "The gallery must contain all twelve photos")
        for index in range(images.count()):
            image = images.nth(index)
            image.scroll_into_view_if_needed()
            image.evaluate("(node) => node.decode()")
            require(image.evaluate("(node) => node.naturalWidth > 0"),
                    f"Gallery image {index + 1} did not load")
        page.screenshot(path=str(ARTIFACTS / "photobomb-gallery-desktop.png"), full_page=True)
        with page.expect_response(lambda item: item.url.endswith(".jpg")) as preview_info:
            page.locator(".photo-card").first.get_by_role("link", name="View full image").click()
        preview = preview_info.value
        require(preview.status == 200, "Full-size photo preview failed")
        require(preview.headers.get("content-type", "").startswith("image/jpeg"),
                "Full-size preview is not a JPEG")
        page.go_back(wait_until="networkidle")
        require(page.url.endswith("/gallery"), "Browser did not return to the gallery after preview")

        # Help page links must lead to implemented business pages.
        page.get_by_role("link", name="Help", exact=True).click()
        require(page.url.endswith("/help"), "Help page navigation failed")
        require(page.get_by_role("heading", name="Printing help").is_visible(), "Printing guide missing")
        check_navigation(page)
        require(page.locator('a[href="/catalog"]').count() >= 1, "Help page has no catalogue link")
        require(page.locator('a[href="/gallery"]').count() >= 1, "Help page has no gallery link")
        require(page.locator('a[href="/printer"]').count() >= 1, "Help page has no printer link")
        page.screenshot(path=str(ARTIFACTS / "photobomb-help-desktop.png"), full_page=True)

        # The homepage's primary CTA reaches the real, authenticated printer.
        page.get_by_role("link", name="Home", exact=True).click()
        page.locator("a.creds").click()
        require(page.url.endswith("/printer"), "Homepage printer CTA did not reach the printer")
        require(page.get_by_role("heading", name="Select an image").is_visible(),
                "Authenticated printer page did not load")
        check_navigation(page)
        photo_inputs = page.locator('input[name="photo"]')
        require(photo_inputs.count() == 12, "Printer must expose twelve photo choices")
        for index in range(12):
            require(photo_inputs.nth(index).get_attribute("aria-label") == f"Photo {index + 1}",
                    f"Photo choice {index + 1} has no accessible name")
        page.screenshot(path=str(ARTIFACTS / "photobomb-printer-desktop.png"), full_page=True)

        # Submit a normal print request through the browser. 30x20 is intentionally
        # distinct from all dimensions used by the independent attack-chain test.
        page.locator("#image-wrapper label").first.click()
        require(photo_inputs.first.is_checked(), "Photo selection did not update")
        page.get_by_label("File type").select_option("png")
        page.locator('input[name="dimensions"][value="30x20"]').check()
        with page.expect_download() as download_info:
            page.get_by_role("button", name="download photo to print").click()
        download = download_info.value
        require(download.suggested_filename.endswith("_30x20.png"),
                "Printer returned an unexpected download filename")
        downloaded = Path(download.path()).read_bytes()
        require(downloaded.startswith(b"\x89PNG\r\n\x1a\n"),
                "Printer did not return a genuine PNG conversion")

        require(not page_errors, "Uncaught browser errors: " + "; ".join(page_errors))
        require(not console_errors, "Browser console errors: " + "; ".join(console_errors))
        print("PASS: desktop navigation, six products, validated quote, twelve loaded photos, full-size preview, help links, Basic Auth and real PNG print download")
    finally:
        browser.close()

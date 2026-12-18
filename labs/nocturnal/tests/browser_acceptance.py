#!/usr/bin/env python3
"""Desktop Chromium acceptance for Nocturnal's real PHP document workspace."""
import os
import socket
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from playwright.sync_api import sync_playwright

TARGET_URL = os.environ.get("TARGET_URL", "http://nocturnal.htb").rstrip("/")
parsed_target = urlsplit(TARGET_URL)
TARGET_IP = socket.gethostbyname(parsed_target.hostname)
BASE = f"{parsed_target.scheme}://{TARGET_IP}" if parsed_target.port in (None, 80) else f"{parsed_target.scheme}://{TARGET_IP}:{parsed_target.port}"
ADMIN_PASSWORD = os.environ["NOCTURNAL_ADMIN_PASSWORD"]
ARTIFACTS = Path("artifacts")
ARTIFACTS.mkdir(exist_ok=True)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def screenshot(page, name):
    page.screenshot(path=str(ARTIFACTS / name), full_page=True)


with sync_playwright() as playwright:
    print(f"INFO: desktop browser public entry uses literal target IP {TARGET_IP}:{parsed_target.port or 80}", flush=True)
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = context.new_page()
    page_errors = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))

    try:
        response = page.goto(BASE + "/", wait_until="networkidle", timeout=30000)
        require(response is not None and response.status == 200, "Public homepage did not load")
        require("Nocturnal" in page.title(), "Homepage title is incorrect")
        require(page.get_by_role("heading", name="Documents, available when you need them.").is_visible(),
                "Homepage hero is missing")
        nav = page.locator("nav[aria-label='Site navigation']")
        for label in ("Home", "About", "Sign in", "Create account"):
            require(nav.get_by_role("link", name=label, exact=True).count() == 1,
                    "Guest navigation is missing: " + label)
        css = page.request.get(BASE + "/assets/site.css")
        require(css.status == 200 and "text/css" in css.headers.get("content-type", "").lower(),
                "Local Nocturnal stylesheet did not load")
        require(page.locator(".features .feature").count() == 3,
                "Homepage feature section is incomplete")
        screenshot(page, "nocturnal-home-desktop.png")

        page.get_by_role("link", name="About", exact=True).click()
        require(page.url.endswith("/about.php"), "About navigation did not open About")
        require(page.get_by_role("heading", name="About Nocturnal").is_visible(),
                "About page heading is missing")
        require(page.get_by_role("link", name="Get started").get_attribute("href") == "/register.php",
                "About registration link is incorrect")
        screenshot(page, "nocturnal-about-desktop.png")

        # A guest must not be able to enter the member file manager.
        page.goto(BASE + "/upload.php", wait_until="networkidle")
        require(page.url.endswith("/login.php"), "Guest access to My files was not redirected to Sign in")
        require(page.get_by_role("heading", name="Sign in to Nocturnal").is_visible(),
                "Guest upload gate did not show the login form")

        # Registration is a real server-rendered workflow, not a mock UI.
        username = "frontend-review"
        password = "NocturnalBrowser!2026"
        page.get_by_role("link", name="Create an account", exact=True).click()
        require(page.url.endswith("/register.php"), "Registration navigation failed")
        require(page.get_by_label("Username").is_visible(), "Registration username field is missing")
        require(page.get_by_label("Password").is_visible(), "Registration password field is missing")
        page.locator("#username").fill(username)
        page.locator("#password").fill(password)
        page.get_by_role("button", name="Create account", exact=True).click()
        page.wait_for_url(BASE + "/upload.php", timeout=15000)
        require(page.get_by_role("heading", name="Document library").is_visible(),
                "Successful registration did not open the document library")
        require(page.get_by_text("No documents uploaded yet.", exact=False).is_visible(),
                "New account empty state is missing")
        require(page.locator("nav").get_by_role("link", name="My files", exact=True).is_visible(),
                "Authenticated My files navigation is missing")
        require(page.locator("nav").get_by_role("link", name="Administration", exact=True).count() == 0,
                "Normal member can see Administration")
        screenshot(page, "nocturnal-register-and-empty-library-desktop.png")

        # The same username must produce visible duplicate-account feedback.
        page.goto(BASE + "/logout.php", wait_until="networkidle")
        page.goto(BASE + "/register.php", wait_until="networkidle")
        page.locator("#username").fill(username)
        page.locator("#password").fill(password)
        page.get_by_role("button", name="Create account", exact=True).click()
        require(page.get_by_role("alert").get_by_text("That username is already registered.", exact=True).is_visible(),
                "Duplicate registration did not show an error")
        screenshot(page, "nocturnal-duplicate-registration-desktop.png")

        # Login error and success paths.
        page.goto(BASE + "/login.php", wait_until="networkidle")
        page.locator("#username").fill(username)
        page.locator("#password").fill("incorrect-password")
        page.get_by_role("button", name="Sign in", exact=True).click()
        require(page.get_by_role("alert").get_by_text("Username or password incorrect.", exact=True).is_visible(),
                "Invalid login did not show an error")
        screenshot(page, "nocturnal-login-error-desktop.png")
        # PHP re-renders the form after a failed POST; browser form values are
        # intentionally not repopulated, so fill both fields for the retry.
        page.locator("#username").fill(username)
        page.locator("#password").fill(password)
        page.get_by_role("button", name="Sign in", exact=True).click()
        page.wait_for_url(BASE + "/", timeout=15000)
        require(page.locator("nav").get_by_role("link", name="Sign out", exact=True).is_visible(),
                "Successful login did not establish the member session")

        page.get_by_role("link", name="My files", exact=True).click()
        require(page.url.endswith("/upload.php"), "My files navigation failed")
        require(page.get_by_role("heading", name="Document library").is_visible(),
                "Document library heading is missing")
        require(page.locator("#document").is_visible(), "Document upload input is missing")
        require(page.get_by_text("24 MB", exact=False).is_visible(),
                "Published upload size limit is missing")
        admin_denial = page.goto(BASE + "/admin.php", wait_until="networkidle")
        require(admin_denial is not None and admin_denial.status == 403,
                "Normal member can access the Administration page")
        page.goto(BASE + "/upload.php", wait_until="networkidle")
        screenshot(page, "nocturnal-library-empty-desktop.png")

        # Upload a real PDF, open it via the public file-view route, and check
        # the metadata shown by the server-rendered document manager.
        first_bytes = b"%PDF-1.4\nNocturnal browser review original\n"
        with page.expect_response(
            lambda item: item.url.endswith("/upload.php") and item.request.method == "POST",
            timeout=15000,
        ) as uploaded:
            page.locator("#document").set_input_files({
                "name": "project-report.pdf",
                "mimeType": "application/pdf",
                "buffer": first_bytes,
            })
            page.get_by_role("button", name="Upload document", exact=True).click()
        require(uploaded.value.status == 200, "Document upload request failed")
        require(page.get_by_role("status").get_by_text("Upload complete.", exact=True).is_visible(),
                "Successful upload notice is missing")
        row = page.locator(".document-row").filter(has_text="project-report.pdf")
        require(row.count() == 1 and row.is_visible(), "Uploaded document row is missing")
        require(row.locator("td").count() == 4, "Document metadata columns are incomplete")
        require(row.locator("td").nth(1).inner_text().strip().endswith("KB"),
                "Document size is not shown")
        require(row.locator("td").nth(2).inner_text().strip() != "",
                "Document upload date is not shown")
        view_link = row.get_by_role("link", name="Open", exact=True)
        file_url = urljoin(BASE + "/", view_link.get_attribute("href"))
        opened = page.request.get(file_url, timeout=15000)
        require(opened.status == 200 and first_bytes in opened.body(),
                "Open action did not return the uploaded document")
        screenshot(page, "nocturnal-library-uploaded-desktop.png")

        # The client-side filename filter must hide and restore matching rows.
        page.locator("#file-search").fill("no-such-document")
        require(row.is_hidden(), "Document search did not hide a non-matching row")
        require(page.get_by_text("0 matching documents", exact=True).is_visible(),
                "Document search result count is missing")
        page.locator("#file-search").fill("project-report")
        require(row.is_visible(), "Document search did not restore the matching row")

        # Re-uploading the same name replaces the existing file and record.
        second_bytes = b"%PDF-1.4\nNocturnal browser review replacement\n"
        with page.expect_response(
            lambda item: item.url.endswith("/upload.php") and item.request.method == "POST",
            timeout=15000,
        ) as replaced:
            page.locator("#document").set_input_files({
                "name": "project-report.pdf",
                "mimeType": "application/pdf",
                "buffer": second_bytes,
            })
            page.get_by_role("button", name="Upload document", exact=True).click()
        require(replaced.value.status == 200, "Document replacement request failed")
        require(page.get_by_role("status").get_by_text("Upload complete. Existing document replaced.", exact=True).is_visible(),
                "Same-name upload did not show replacement feedback")
        row = page.locator(".document-row").filter(has_text="project-report.pdf")
        require(row.count() == 1, "Replacing a document created duplicate rows")
        updated_url = urljoin(BASE + "/", row.get_by_role("link", name="Open", exact=True).get_attribute("href"))
        updated_file = page.request.get(updated_url, timeout=15000)
        require(updated_file.status == 200 and second_bytes in updated_file.body(),
                "Replacement did not update the bytes returned by the Open action")
        screenshot(page, "nocturnal-library-replaced-desktop.png")

        # Delete uses the real owner-scoped POST and per-session CSRF token.
        page.once("dialog", lambda dialog: dialog.accept())
        with page.expect_navigation(wait_until="networkidle", timeout=15000):
            row.get_by_role("button", name="Delete", exact=True).click()
        require(page.url.endswith("/upload.php?deleted=1"), "Delete did not return to the document library")
        require(page.get_by_role("status").get_by_text("Document removed from your workspace.", exact=True).is_visible(),
                "Successful delete notice is missing")
        require(page.get_by_text("No documents uploaded yet.", exact=False).is_visible(),
                "Document library did not return to its empty state")
        screenshot(page, "nocturnal-library-deleted-desktop.png")

        # Administrator navigation and source-viewing workflow.
        page.get_by_role("link", name="Sign out", exact=True).click()
        page.wait_for_url(BASE + "/", timeout=15000)
        page.goto(BASE + "/login.php", wait_until="networkidle")
        page.locator("#username").fill("amanda")
        page.locator("#password").fill(ADMIN_PASSWORD)
        page.get_by_role("button", name="Sign in", exact=True).click()
        page.wait_for_url(BASE + "/admin.php", timeout=15000)
        require(page.get_by_role("heading", name="Administration").is_visible(),
                "Administrator login did not open the admin page")
        require(page.get_by_label("Backup password").is_visible(),
                "Administrator backup password field is missing")
        require(page.get_by_role("button", name="Create backup", exact=True).is_visible(),
                "Administrator backup action is missing")
        require(page.get_by_role("link", name="View application source").is_visible(),
                "Administrator source viewer link is missing")
        screenshot(page, "nocturnal-admin-desktop.png")

        page.get_by_role("link", name="View application source").click()
        require(page.url.endswith("/admin.php?source=1"), "Source viewer navigation failed")
        require(page.get_by_text("cleanEntry", exact=False).count() > 0,
                "Administrator source viewer did not display the real PHP source")
        screenshot(page, "nocturnal-admin-source-desktop.png")

        page.goto(BASE + "/logout.php", wait_until="networkidle")
        page.goto(BASE + "/admin.php", wait_until="networkidle")
        require(page.url.endswith("/login.php"), "Guest access to Administration was not redirected")
        require(not page_errors, "Uncaught browser errors: " + "; ".join(page_errors))
        print("PASS: desktop public pages, guest gates, registration/login, document upload/list/open/search/replace/delete, member/admin access and source viewer")
    finally:
        browser.close()

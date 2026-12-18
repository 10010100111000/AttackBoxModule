#!/usr/bin/env python3
"""Normal desktop-browser UI review for OneGraph public, workspace and admin navigation."""
import os
import socket
import uuid
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

API = os.environ.get("OVERGRAPH_API_URL", "http://internal-api.graph.ttp").rstrip("/")
SPA = os.environ.get("OVERGRAPH_SPA_URL", "http://internal.graph.ttp").rstrip("/")
PUBLIC = os.environ.get("OVERGRAPH_PUBLIC_URL", "http://graph.ttp").rstrip("/")
ADMIN_TOKEN = os.environ["OVERGRAPH_TEST_ADMIN_TOKEN"]
ADMIN_EMAIL = os.environ.get("OVERGRAPH_TEST_ADMIN_EMAIL", "larry@graph.ttp")
ADMIN_PASSWORD = os.environ["OVERGRAPH_TEST_ADMIN_PASSWORD"]
ACCOUNT_IP = "http://" + socket.gethostbyname("graph.ttp")
OUT = Path(os.environ.get("ARTIFACT_DIR", "artifacts"))
OUT.mkdir(parents=True, exist_ok=True)

checks = []
errors = []


def passed(condition, description):
    if not condition:
        raise AssertionError(description)
    checks.append(description)


def capture(page, name):
    layout = page.evaluate("""() => ({
        viewport: window.innerWidth,
        documentWidth: document.documentElement.scrollWidth,
        bodyWidth: document.body.scrollWidth
    })""")
    passed(
        layout["documentWidth"] <= layout["viewport"] + 2
        and layout["bodyWidth"] <= layout["viewport"] + 2,
        name + " has no desktop horizontal overflow: " + str(layout),
    )
    # Operational notices can contain a stage Flag. Keep the real page and
    # normal CRUD assertions, but exclude notice bodies from review artifacts.
    page.screenshot(
        path=str(OUT / (name + ".png")),
        full_page=True,
        mask=[page.locator(".notice-body")],
    )


def main():
    if len(ADMIN_TOKEN) != 48 or len(ADMIN_PASSWORD) < 24:
        raise SystemExit("The seeded OverGraph administrator credentials are missing or malformed")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True,
            executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE", "/usr/bin/chromium"),
            args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"],
        )
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.on("pageerror", lambda error: errors.append("pageerror: " + str(error)))
        page.on(
            "requestfailed",
            lambda request: errors.append("requestfailed: " + request.url)
            if "graph.ttp" in request.url
            else None,
        )
        page.on(
            "response",
            lambda response: errors.append("HTTP " + str(response.status) + " " + response.url)
            if response.status >= 500 and "graph.ttp" in response.url
            else None,
        )

        response = page.goto(PUBLIC + "/", wait_until="networkidle")
        passed(bool(response and response.status == 200), "Public portal returns HTTP 200")
        expect(page.get_by_role("heading", name="Make your data work together.", exact=True)).to_be_visible()
        public_hrefs = set(page.locator("header nav a").evaluate_all(
            "(items) => items.map(item => item.getAttribute('href'))"
        ))
        assert {"#services", "#company", "mailto:hello@graph.ttp"}.issubset(public_hrefs), (
            "Public portal navigation must expose Services, Company and Contact"
        )
        portal_link = page.locator("a.primary")
        assert portal_link.get_attribute("href") == SPA + "/", "Management portal CTA must target the SPA"
        assert page.locator("#services").count() == 1 and page.locator("#company").count() == 1
        page.locator('header nav a[href="#services"]').click()
        expect(page.locator("#services")).to_be_visible()
        page.locator('header nav a[href="#company"]').click()
        expect(page.locator("#company")).to_be_visible()
        capture(page, "public-home")

        response = page.goto(API + "/graphql", wait_until="domcontentloaded")
        passed(bool(response and response.status == 200), "GraphQL explorer returns HTTP 200")
        page.locator("#run").click()
        page.wait_for_function("document.body.innerText.includes('queryType')", timeout=15000)
        capture(page, "api-explorer")

        # Exercise the registration UI's normal request and invalid-code states.
        # Account creation and the verified-email state are not bypassed in this UI review.
        page.goto(ACCOUNT_IP + "/register", wait_until="networkidle")
        email = "desktop-review-" + uuid.uuid4().hex[:10] + "@graph.ttp"
        page.locator("#reg-email").fill(email)
        with page.expect_response(lambda response: response.url == ACCOUNT_IP + "/api/code" and response.request.method == "POST"):
            page.get_by_role("button", name="Send verification code").click()
        expect(page.get_by_text("Code sent", exact=True)).to_be_visible()
        capture(page, "registration-code-requested")
        page.locator("#otp-code").fill("wrong-code")
        page.get_by_role("button", name="Verify email").click()
        expect(page.get_by_text("Invalid Code", exact=True)).to_be_visible()
        capture(page, "registration-invalid-code")

        # Authenticate through the ordinary workspace login form using the seeded
        # administrator account; no API-level verification or registration shortcut.
        page.goto(PUBLIC + "/", wait_until="networkidle")
        page.locator("a.primary").click()
        page.wait_for_url("**/login", timeout=15000)
        page.locator("#email").fill(ADMIN_EMAIL)
        page.locator("#password").fill(ADMIN_PASSWORD)
        page.locator("#login-submit").click()
        page.wait_for_url("**/dashboard", timeout=20000)
        expect(page.get_by_role("heading", name="Dashboard", exact=True)).to_be_visible()
        capture(page, "workspace-dashboard")
        sidebar_hrefs = set(page.locator(".sidebar a[href]").evaluate_all(
            "(items) => items.map(item => item.getAttribute('href'))"
        ))
        assert {"/dashboard", "/inbox", "/profile", "/tasks"}.issubset(sidebar_hrefs), (
            "Workspace sidebar must expose Dashboard, Inbox, Profile and Tasks"
        )
        for route, heading in [("/inbox", "Inbox"), ("/profile", "Profile"), ("/tasks", "Tasks & Events")]:
            link = page.locator(f'.sidebar a[href="{route}"]')
            link.click()
            page.wait_for_url("**" + route, timeout=10000)
            expect(page.get_by_role("heading", name=heading, exact=True)).to_be_visible()
            passed(page.locator("[ng-view]").is_visible(), f"Workspace navigation reaches {route}")
        if "/uploads" in sidebar_hrefs:
            page.locator('.sidebar a[href="/uploads"]').click()
            page.wait_for_url("**/uploads", timeout=10000)
            expect(page.locator("#video-file")).to_be_visible()
            passed(page.locator("#video-file").is_visible(), "Workspace navigation reaches Uploads")
        page.goto(SPA + "/dashboard", wait_until="networkidle")

        page.goto(SPA + "/profile", wait_until="networkidle")
        page.locator("#firstname").wait_for(timeout=15000)
        original_first = page.locator("#firstname").input_value()
        original_last = page.locator("#lastname").input_value()
        page.locator("#firstname").fill("Ada")
        page.locator("#lastname").fill("Lovelace")
        page.get_by_role("button", name="Save changes").click()
        expect(page.get_by_text("Profile updated", exact=True)).to_be_visible()
        page.reload(wait_until="networkidle")
        expect(page.locator("#firstname")).to_have_value("Ada")
        expect(page.locator("#lastname")).to_have_value("Lovelace")
        capture(page, "workspace-profile-updated")

        # Restore the seeded profile after testing persistence.
        page.locator("#firstname").fill(original_first)
        page.locator("#lastname").fill(original_last)
        page.get_by_role("button", name="Save changes").click()
        expect(page.get_by_text("Profile updated", exact=True)).to_be_visible()
        page.reload(wait_until="networkidle")
        expect(page.locator("#firstname")).to_have_value(original_first)
        expect(page.locator("#lastname")).to_have_value(original_last)
        capture(page, "workspace-profile-restored")

        page.goto(SPA + "/tasks", wait_until="networkidle")
        expect(page.get_by_text("Review the quarterly graph-service roadmap", exact=True)).to_be_visible()
        expect(page.get_by_text("Approve the media processing backlog", exact=True)).to_be_visible()
        capture(page, "workspace-tasks")

        page.goto(SPA + "/inbox", wait_until="networkidle")
        expect(page.get_by_text("Your inbox is clear.", exact=True)).to_be_visible()
        capture(page, "workspace-inbox")
        passed(True, "Normal login, profile persistence, assigned tasks and empty inbox render")

        # The separate Admin Console uses its documented admin-token sign-in flow.
        admin_signin = page.locator('.topbar a[href="/admin-signin"]')
        passed(admin_signin.count() == 1 and admin_signin.is_visible(), "Workspace header exposes Admin Sign-in")
        admin_signin.click()
        page.wait_for_url("**/admin-signin", timeout=10000)
        page.locator("#admin-token").fill(ADMIN_TOKEN)
        page.locator("#admin-signin-submit").click()
        page.wait_for_url("**/admin", timeout=15000)
        expect(page.get_by_role("heading", name="Admin Console", exact=True)).to_be_visible()
        capture(page, "admin-overview")

        page.get_by_role("link", name="Internal Notices").click()
        page.wait_for_url("**/admin/notices", timeout=15000)
        expect(page.get_by_role("heading", name="Internal Notices", exact=True)).to_be_visible()
        # The seeded operations record also proves the list request has finished.
        expect(page.get_by_role("heading", name="Operations Review", exact=True)).to_be_visible()
        initial_notice_count = page.locator(".notice-card").count()
        capture(page, "admin-notices")
        page.get_by_role("link", name="Create notice").click()
        notice_title = "Desktop Review " + uuid.uuid4().hex[:8]
        page.locator("#notice-title").fill(notice_title)
        page.locator("#notice-body").fill("A routine desktop review notice created through the normal admin form.")
        page.locator("#notice-visibility").select_option("private")
        page.locator("#notice-save").click()
        page.wait_for_url("**/admin/notices", timeout=15000)
        test_notice = page.locator('[data-notice-title="' + notice_title + '"]')
        test_notice.wait_for(timeout=10000)
        expect(page.locator(".notice-card")).to_have_count(initial_notice_count + 1)
        capture(page, "admin-notice-created")
        page.once("dialog", lambda dialog: dialog.accept())
        test_notice.get_by_role("button", name="Delete notice").click()
        test_notice.wait_for(state="detached", timeout=10000)
        expect(page.locator(".notice-card")).to_have_count(initial_notice_count)
        expect(page.get_by_role("heading", name="Operations Review", exact=True)).to_be_visible()
        capture(page, "admin-notice-deleted")

        page.goto(SPA + "/admin", wait_until="networkidle")
        page.get_by_role("link", name="System Reports").click()
        expect(page.get_by_text("Operational", exact=True)).to_be_visible()
        capture(page, "admin-reports")

        page.goto(SPA + "/uploads", wait_until="networkidle")
        expect(page.locator("#video-file")).to_be_visible()
        expect(page.get_by_role("button", name="Submit video")).to_be_visible()
        capture(page, "workspace-uploads")

        page.goto(SPA + "/admin/media", wait_until="networkidle")
        expect(page.locator("#media-file")).to_be_visible()
        expect(page.locator("table.table")).to_be_visible()
        capture(page, "admin-media")

        passed(not errors, "No unexpected first-party browser/network errors: " + " | ".join(errors))
        report = [
            "OverGraph desktop Chromium review",
            "Viewport: 1440x1000",
            "Registration: normal request-code and invalid-code states; no verification bypass",
            "Workspace authentication: seeded administrator through the normal login form",
            "Profile: original seeded values restored after persistence test",
            *["PASS: " + item for item in checks],
            "Result: PASS",
        ]
        (OUT / "overgraph-desktop-review-report.txt").write_text(
            "\n".join(report) + "\n", encoding="utf-8"
        )
        print("OVERGRAPH DESKTOP REVIEW PASS", len(checks), "checks")
        browser.close()


if __name__ == "__main__":
    main()

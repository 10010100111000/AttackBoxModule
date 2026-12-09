#!/usr/bin/env python3
"""Desktop Chromium review of Guardian's public landing and safe student workflows."""
from __future__ import annotations

import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

DOMAIN = os.environ.get("GUARDIAN_DOMAIN", "trytopwn.test")
LANDING = "http://guardian." + DOMAIN
PORTAL = "http://portal.guardian." + DOMAIN
GITEA = "http://gitea.guardian." + DOMAIN
OUT = Path(os.environ.get("ARTIFACT_DIR", "/tmp/guardian-desktop-review"))
OUT.mkdir(parents=True, exist_ok=True)

checks: list[str] = []
errors: list[str] = []


def passed(condition: bool, label: str) -> None:
    if not condition:
        raise AssertionError(label)
    checks.append(label)


def capture(page, name: str) -> None:
    layout = page.evaluate("""() => ({
        viewport: window.innerWidth,
        documentWidth: document.documentElement.scrollWidth,
        bodyWidth: document.body.scrollWidth
    })""")
    passed(
        layout["documentWidth"] <= layout["viewport"] + 2
        and layout["bodyWidth"] <= layout["viewport"] + 2,
        name + " has no desktop horizontal overflow",
    )
    page.screenshot(path=str(OUT / (name + ".png")), full_page=True)


def goto(page, url: str, label: str):
    response = page.goto(url, wait_until="networkidle", timeout=20000)
    passed(bool(response and response.status == 200), label + " returns HTTP 200")
    return response


def main() -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"],
        )
        page = browser.new_page(
            viewport={"width": 1440, "height": 1000},
            accept_downloads=True,
        )
        page.on("pageerror", lambda error: errors.append("pageerror: " + str(error)))
        page.on(
            "requestfailed",
            lambda request: errors.append("requestfailed: " + request.url)
            if "guardian.trytopwn.test" in request.url
            else None,
        )
        page.on(
            "response",
            lambda response: errors.append("HTTP " + str(response.status) + " " + response.url)
            if response.status >= 500 and "guardian.trytopwn.test" in response.url
            else None,
        )

        # Public university landing page and every visible in-page navigation item.
        goto(page, LANDING + "/", "Public university landing")
        expect(page).to_have_title("Guardian University")
        expect(page.get_by_role("heading", name="Build your future at Guardian University")).to_be_visible()
        nav_hrefs = set(page.locator("header nav a").evaluate_all(
            "(items) => items.map(item => item.getAttribute('href'))"
        ))
        required = {"#about", "#programs", "#testimonials", "#contact"}
        passed(required.issubset(nav_hrefs), "Landing navigation exposes all four public sections")
        for href in sorted(required):
            page.locator(f'header nav a[href="{href}"]').click()
            expect(page.locator(href)).to_be_visible()
            passed(page.url.endswith(href), "Landing navigation reaches " + href)
        styles = page.locator('link[rel="stylesheet"]').evaluate_all(
            "(items) => items.map(item => !!item.sheet)"
        )
        passed(bool(styles) and all(styles), "Landing first-party stylesheet loads")
        capture(page, "landing")

        # Portal entry, help and password-assistance pages.
        with page.expect_navigation(wait_until="networkidle"):
            page.locator("header nav a.portal").click()
        passed(page.url.endswith("/login.php"), "Student Portal CTA opens the portal login page")
        expect(page).to_have_title("Student Portal Login - Guardian University")
        expect(page.get_by_role("heading", name="Student Portal")).to_be_visible()
        capture(page, "portal-login")

        with page.expect_navigation(wait_until="networkidle"):
            page.get_by_role("link", name="Student guide").click()
        expect(page.get_by_role("heading", name="Guardian University Portal Guide")).to_be_visible()
        passed(page.url.endswith("/help.php"), "Student guide link opens the help page")
        capture(page, "portal-help")

        with page.expect_navigation(wait_until="networkidle"):
            page.get_by_role("link", name="Return to portal login").click()
        with page.expect_navigation(wait_until="networkidle"):
            page.get_by_role("link", name="Forgot password?").click()
        expect(page.get_by_role("heading", name="Password Assistance")).to_be_visible()
        expect(page.get_by_text("Automated password reset is not available in this training environment.")).to_be_visible()
        passed(page.url.endswith("/forgot.php"), "Password assistance link opens its explanatory page")
        capture(page, "password-assistance")

        with page.expect_navigation(wait_until="networkidle"):
            page.get_by_role("link", name="Return to sign in").click()

        # Exercise a visible invalid-login state, then a normal seeded student login.
        page.get_by_label("University ID or username").fill("guardian-browser-review-invalid")
        page.get_by_label("Password").fill("InvalidPassword!2026")
        page.get_by_role("button", name="Sign in").click()
        expect(page.locator(".notice.error")).to_contain_text("could not be verified")
        passed(True, "Invalid student login displays clear validation feedback")
        capture(page, "portal-login-error")

        page.get_by_label("University ID or username").fill("GU0142023")
        page.get_by_label("Password").fill("GU1234")
        page.get_by_role("button", name="Sign in").click()
        page.wait_for_url("**/student/home.php", timeout=15000)
        expect(page.get_by_role("heading", name="Welcome,")).to_be_visible()
        expect(page.get_by_role("heading", name="My Courses")).to_be_visible()
        expect(page.get_by_role("heading", name="Recent Grades")).to_be_visible()
        capture(page, "student-dashboard")

        # Header navigation must lead to the real assignments and messages routes.
        student_nav = set(page.locator("header.topbar nav a").evaluate_all(
            "(items) => items.map(item => item.getAttribute('href'))"
        ))
        required_student_nav = {
            "/student/home.php",
            "/student/assignments.php",
            "/student/chat.php",
            "/logout.php",
        }
        passed(required_student_nav.issubset(student_nav), "Student navigation exposes Dashboard, Assignments, Messages and Sign out")

        with page.expect_navigation(wait_until="networkidle"):
            page.locator('header.topbar nav a[href="/student/assignments.php"]').click()
        expect(page.get_by_role("heading", name="Assignments")).to_be_visible()
        rows = page.locator("table tbody tr")
        passed(rows.count() > 0, "Student assignments page lists enrolled coursework")
        capture(page, "student-assignments")

        detail = page.locator('a[href^="/student/submission.php?id="]').first
        passed(detail.count() == 1, "Assignment list exposes a View details link")
        with page.expect_navigation(wait_until="networkidle"):
            detail.click()
        expect(page.locator("form input[type=file]")).to_be_visible()
        expect(page.get_by_role("button", name="Submit assignment")).to_be_visible()
        passed(page.locator("form[enctype='multipart/form-data']").count() == 1, "Assignment detail page exposes the real document-upload form")
        capture(page, "student-submission-form")

        with page.expect_navigation(wait_until="networkidle"):
            page.locator('header.topbar nav a[href="/student/chat.php"]').click()
        expect(page.get_by_role("heading", name="Messages")).to_be_visible()
        expect(page.get_by_role("heading", name="Conversation")).to_be_visible()
        expect(page.get_by_role("heading", name="Directory")).to_be_visible()
        passed(page.locator(".directory li").count() > 0, "Messages page displays the student contact directory")
        passed(page.locator(".message").count() == 0, "Default Messages view does not open a conversation")
        capture(page, "student-messages")

        page.goto(PORTAL + "/student/home.php", wait_until="networkidle")
        with page.expect_navigation(wait_until="networkidle"):
            page.locator('a[href="/student/profile.php"]').click()
        expect(page.get_by_role("heading", name="My Profile")).to_be_visible()
        passed(page.locator(".details dt").count() >= 4, "Student profile displays the account details")
        capture(page, "student-profile")

        # A signed-in student must not enter either staff workspace.
        for route in ("/lecturer/index.php", "/admin/index.php"):
            denied = page.request.get(PORTAL + route, max_redirects=0)
            passed(denied.status == 403, route + " denies the student role with HTTP 403")

        # Leave the account clean and confirm role-protected pages redirect to login.
        with page.expect_navigation(wait_until="networkidle"):
            page.locator('header.topbar nav a[href="/logout.php"]').click()
        passed(page.url.endswith("/login.php"), "Sign out returns the user to the portal login page")
        for route in ("/lecturer/index.php", "/admin/index.php"):
            redirect = page.request.get(PORTAL + route, max_redirects=0)
            passed(
                redirect.status == 302 and redirect.headers.get("location") == "/login.php",
                route + " redirects anonymous visitors to login",
            )
            response = page.goto(PORTAL + route, wait_until="networkidle")
            passed(
                bool(response and response.status == 200) and page.url == PORTAL + "/login.php",
                route + " finishes at the normal login page",
            )
            expect(page.locator('form input[type="password"]')).to_be_visible()

        # Authenticate the lecturer without following the redirect to the
        # lecturer dashboard, which intentionally contains a stage Flag.
        page.goto(PORTAL + "/login.php", wait_until="networkidle")
        lecturer_login = page.request.post(
            PORTAL + "/login.php",
            form={
                "username": os.environ.get("GUARDIAN_LECTURER_USERNAME", "sammy.treat"),
                "password": os.environ.get("GUARDIAN_LECTURER_PASSWORD", "SammyLecturer2026!"),
            },
            max_redirects=0,
        )
        passed(
            lecturer_login.status == 302
            and lecturer_login.headers.get("location", "").endswith("/lecturer/index.php"),
            "Lecturer login establishes a session without opening the Flag-bearing dashboard",
        )
        goto(page, PORTAL + "/lecturer/submissions.php", "Lecturer submissions queue")
        expect(page.get_by_role("heading", name="Assignment Submissions")).to_be_visible()
        passed(page.locator("table tbody tr").count() > 0, "Lecturer submissions queue lists the normal student upload")
        lecturer_nav = set(page.locator("header.topbar nav a").evaluate_all(
            "(items) => items.map(item => item.getAttribute('href'))"
        ))
        passed(
            {"/lecturer/index.php", "/lecturer/submissions.php", "/lecturer/notices/create.php", "/logout.php"}.issubset(lecturer_nav),
            "Lecturer navigation exposes Home, Submissions, Notices and Sign out",
        )
        capture(page, "lecturer-submissions")

        with page.expect_navigation(wait_until="networkidle"):
            page.locator('header.topbar nav a[href="/lecturer/notices/create.php"]').click()
        expect(page.get_by_role("heading", name="Create Notice")).to_be_visible()
        for label in ("Title", "Content", "Reference link"):
            passed(page.get_by_label(label).count() == 1, "Create Notice form exposes " + label)
        capture(page, "lecturer-create-notice")
        with page.expect_navigation(wait_until="networkidle"):
            page.locator('header.topbar nav a[href="/logout.php"]').click()
        passed(page.url.endswith("/login.php"), "Lecturer sign out returns to portal login")

        # The public Gitea landing-source repository is a real player-facing
        # service. The private portal-source repository must remain undiscoverable.
        goto(page, GITEA + "/explore/repos", "Gitea public repository explorer")
        repo_listing = page.locator("body").inner_text()
        passed("guardian.trytopwn.test" in repo_listing, "Public university landing-source repository appears in Gitea")
        passed("portal.guardian.trytopwn.test" not in repo_listing, "Private portal-source repository is not listed anonymously")
        capture(page, "gitea-public-repositories")
        public_repo_link = page.locator('a[href="/Guardian/guardian.trytopwn.test"]').first
        passed(public_repo_link.count() == 1, "Gitea exposes a clickable link to the public landing-source repository")
        with page.expect_navigation(wait_until="networkidle"):
            public_repo_link.click()
        passed(page.url.endswith("/Guardian/guardian.trytopwn.test"), "Public Gitea repository link opens the repository")
        passed("index.html" in page.locator("body").inner_text(), "Public repository displays its landing-page source files")
        capture(page, "gitea-public-landing-repository")

        # Review safe administrator pages through the normal login form. The system
        # report is intentionally not opened because it contains an administrator Flag.
        page.goto(PORTAL + "/login.php", wait_until="networkidle")
        page.get_by_label("University ID or username").fill(
            os.environ.get("GUARDIAN_ADMIN_USERNAME", "admin")
        )
        page.get_by_label("Password").fill(
            os.environ.get("GUARDIAN_ADMIN_PASSWORD", "Admin2026!")
        )
        page.get_by_role("button", name="Sign in").click()
        page.wait_for_url("**/admin/index.php", timeout=15000)
        expect(page.get_by_role("heading", name="Administration")).to_be_visible()
        admin_nav = set(page.locator("header.topbar nav a").evaluate_all(
            "(items) => items.map(item => item.getAttribute('href'))"
        ))
        required_admin_nav = {
            "/admin/index.php",
            "/admin/users.php",
            "/admin/notices.php",
            "/admin/reports.php",
            "/logout.php",
        }
        passed(required_admin_nav.issubset(admin_nav), "Administrator navigation exposes Accounts, Notice Review and Reports")
        capture(page, "administrator-dashboard")

        with page.expect_navigation(wait_until="networkidle"):
            page.locator('header.topbar nav a[href="/admin/users.php"]').click()
        expect(page.get_by_role("heading", name="University Accounts")).to_be_visible()
        passed(page.locator("table tbody tr").count() > 0, "Administrator user directory displays provisioned accounts")
        capture(page, "administrator-users")

        with page.expect_navigation(wait_until="networkidle"):
            page.get_by_role("link", name="Create a user").click()
        expect(page.get_by_role("heading", name="Create User")).to_be_visible()
        for label in ("Username", "Password", "Full name", "Email", "Role"):
            passed(page.get_by_label(label).count() == 1, "Create User form exposes " + label)
        capture(page, "administrator-create-user")

        with page.expect_navigation(wait_until="networkidle"):
            page.locator('header.topbar nav a[href="/admin/notices.php"]').click()
        expect(page.get_by_role("heading", name="Notice Review")).to_be_visible()
        for status in ("pending", "approved", "rejected"):
            passed(
                page.locator(f'a[href="/admin/notices.php?status={status}"]').count() == 1,
                "Notice Review exposes the " + status + " filter",
            )
        capture(page, "administrator-notice-review")

        with page.expect_navigation(wait_until="networkidle"):
            page.locator('a[href="/admin/notices.php?status=approved"]').click()
        passed("status=approved" in page.url, "Notice Review status filter opens the approved queue")
        capture(page, "administrator-approved-notices")

        with page.expect_navigation(wait_until="networkidle"):
            page.locator('header.topbar nav a[href="/logout.php"]').click()
        passed(page.url.endswith("/login.php"), "Administrator sign out returns to portal login")

        passed(not errors, "No unexpected first-party browser, HTTP or JavaScript errors: " + " | ".join(errors))
        report = [
            "Guardian desktop Chromium frontend review",
            "Viewport: 1440x1000",
            "Scope: public landing, portal login/help, student dashboard, assignments, submission form, messages, profile, safe lecturer submissions/notices pages, public Gitea repository and safe administrator pages.",
            "Excluded: lecturer workspace and administrator system report because they contain stage Flags; no vulnerability payloads were submitted.",
            *["PASS: " + item for item in checks],
            "Result: PASS",
        ]
        (OUT / "guardian-desktop-review-report.txt").write_text(
            "\n".join(report) + "\n", encoding="utf-8"
        )
        print("GUARDIAN DESKTOP FRONTEND REVIEW PASS", len(checks), "checks", flush=True)
        browser.close()


if __name__ == "__main__":
    main()

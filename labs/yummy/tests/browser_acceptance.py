#!/usr/bin/env python3
"""Independent desktop Chromium review for Yummy's business workflows, visible navigation and link reachability."""
import os
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get("YUMMY_BASE_URL", "http://yummy.trytopwn.test").rstrip("/")
OUT = Path(os.environ.get("ARTIFACT_DIR", "artifacts"))
OUT.mkdir(parents=True, exist_ok=True)
checks = []
errors = []
expected_download_paths = set()
expected_download_prefixes = set()


def passed(condition, description):
    if not condition:
        raise AssertionError(description)
    checks.append(description)


def screenshot(page, name):
    page.screenshot(path=str(OUT / name), full_page=True)


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        context = browser.new_context(
            viewport={"width": 1440, "height": 1000},
            accept_downloads=True,
        )
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append("pageerror: " + str(error)))
        def record_request_failure(request):
            if not request.url.startswith(BASE):
                return
            path = urlsplit(request.url).path
            if path in expected_download_paths or any(path.startswith(prefix) for prefix in expected_download_prefixes):
                return
            errors.append("requestfailed: " + request.url)

        page.on("requestfailed", record_request_failure)

        def check_response(response):
            if not response.url.startswith(BASE) or response.status < 400:
                return
            path = urlsplit(response.url).path
            expected_form_error = (
                response.request.method == "POST"
                and (
                    (path == "/register" and response.status == 400)
                    or (path == "/login" and response.status == 401)
                    or (path == "/book" and response.status == 400)
                )
            )
            if path == "/favicon.ico" or expected_form_error:
                return
            errors.append(f"HTTP {response.status} {path}")

        page.on("response", check_response)

        routes = [
            ("/", "Book A Table"),
            ("/about", "About Our Restaurant"),
            ("/menu", "Our Menu"),
            ("/reservation", "Book a Table"),
            ("/blog", "Our Blog"),
            ("/blog/story", "Our Blog"),
            ("/contact", "Contact Us"),
        ]
        for route, expected_heading in routes:
            response = page.goto(BASE + route, wait_until="networkidle")
            passed(bool(response and response.status == 200), route + " returns HTTP 200")
            body_text = page.locator("body").inner_text()
            placeholders = [
                "Lorem ipsum", "Some quick example", "DinePro", "PrettyCodes",
                "The Spice Circuit", "Gastronome Reviews", "The Flavor Map",
                "John Doe", "Andrew Russel", "Assistant Chef", "Dec 22, 2030",
                "123 Gourmet Avenue",
            ]
            passed(
                not any(marker.lower() in body_text.lower() for marker in placeholders),
                route + " contains no inherited template/demo copy",
            )
            headings = page.locator("h1, h2, h3").all_inner_texts()
            passed(
                any(expected_heading.lower() in heading.lower() for heading in headings),
                route + " renders its expected page heading",
            )
            layout = page.evaluate("""() => {
                const viewport = document.documentElement.clientWidth;
                const offenders = Array.from(document.querySelectorAll("body *")).map((element) => {
                    const rect = element.getBoundingClientRect();
                    const style = getComputedStyle(element);
                    return {
                        tag: element.tagName.toLowerCase(),
                        id: element.id || "",
                        className: typeof element.className === "string" ? element.className : "",
                        left: Math.round(rect.left * 100) / 100,
                        right: Math.round(rect.right * 100) / 100,
                        width: Math.round(rect.width * 100) / 100,
                        scrollWidth: element.scrollWidth,
                        clientWidth: element.clientWidth,
                        position: style.position
                    };
                }).filter((item) =>
                    item.right > viewport + 2 ||
                    item.left < -2 ||
                    (item.clientWidth > 0 && item.scrollWidth > item.clientWidth + 2)
                ).slice(0, 25);
                return {
                    viewport: window.innerWidth,
                    documentWidth: document.documentElement.scrollWidth,
                    bodyWidth: document.body.scrollWidth,
                    offenders
                };
            }""")
            passed(
                layout["documentWidth"] <= layout["viewport"] + 2
                and layout["bodyWidth"] <= layout["viewport"] + 2,
                route + " has no desktop horizontal overflow: " + str(layout),
            )
            screenshot(page, (route.strip("/").replace("/", "-") or "home") + ".png")

        page.goto(BASE + "/", wait_until="networkidle")
        nav_selector = ".custom-navbar .navbar-nav a.nav-link"
        nav_hrefs = set(page.locator(nav_selector).evaluate_all(
            "(items) => items.map(item => item.getAttribute('href'))"
        ))
        required_nav = {"/", "/about", "/menu", "/reservation", "/blog", "/contact"}
        passed(required_nav.issubset(nav_hrefs), "Marketing navigation exposes every public section")
        for label, href in [
            ("Our Story", "/about"),
            ("Menu", "/menu"),
            ("Reservations", "/reservation"),
            ("Journal", "/blog"),
            ("Contact", "/contact"),
        ]:
            with page.expect_navigation(wait_until="networkidle") as navigation:
                page.locator(f'{nav_selector}[href="{href}"]').click()
            response = navigation.value
            passed(bool(response and response.status == 200), f"{label} navigation reaches {href}")
            page.goto(BASE + "/", wait_until="networkidle")

        stylesheets = page.locator('link[rel="stylesheet"]').evaluate_all(
            "(items) => items.filter(item => item.href.includes(location.host)).map(item => ({href:item.href, loaded:!!item.sheet}))"
        )
        passed(
            bool(stylesheets) and all(item["loaded"] for item in stylesheets),
            "All first-party stylesheets load",
        )
        broken_images = page.locator("img").evaluate_all(
            "(items) => items.filter(item => item.complete && item.naturalWidth === 0).map(item => item.src)"
        )
        passed(not broken_images, "All eagerly loaded home-page images render")

        email = "desktop-review-" + str(os.getpid()) + "@example.test"
        password = "DesktopReview!2026"

        page.goto(BASE + "/register", wait_until="networkidle")
        page.get_by_label("Email address").fill(email)
        page.get_by_label("Password").fill(password)
        page.get_by_role("button", name="Create account").click()
        page.wait_for_url("**/login?registered=1")
        passed(True, "Customer registration completes and redirects to sign-in")
        screenshot(page, "registration-success.png")

        page.goto(BASE + "/register", wait_until="networkidle")
        page.get_by_label("Email address").fill(email)
        page.get_by_label("Password").fill(password)
        page.get_by_role("button", name="Create account").click()
        expect(page.locator("#feedback")).to_contain_text("Email already exists")
        passed(True, "Duplicate registration returns visible validation feedback")

        page.goto(BASE + "/login", wait_until="networkidle")
        page.get_by_label("Email address").fill(email)
        page.get_by_label("Password").fill("IncorrectPassword!2026")
        page.get_by_role("button", name="Sign in").click()
        expect(page.locator("#feedback")).to_contain_text("Invalid email or password")
        passed(True, "Invalid login returns visible authentication feedback")

        page.get_by_label("Password").fill(password)
        page.get_by_role("button", name="Sign in").click()
        page.wait_for_url("**/dashboard")
        expect(page.get_by_role("heading", name="My reservations")).to_be_visible()
        passed(True, "Customer login opens the authenticated dashboard")
        screenshot(page, "customer-dashboard.png")

        page.goto(BASE + "/reservation", wait_until="networkidle")
        form = page.locator("form").first
        fields = [
            ('input[placeholder="Name"]', "Browser Guest"),
            ('input[placeholder="Phone"]', "555-0144"),
            ('input[placeholder="Email"]', email),
            ('input[placeholder="Date"]', "2026-12-20"),
            ('input[placeholder="Time"]', "18:30"),
            ('input[placeholder="Party Size"]', "2"),
        ]
        for selector, value in fields:
            form.locator(selector).fill(value)
        form.locator("textarea").fill("Desktop review booking")
        form.locator('button[type="submit"]').click()
        page.wait_for_url("**/#book-a-table")
        passed(True, "Reservation submission returns to the booking section")
        page.goto(BASE + "/dashboard", wait_until="networkidle")
        app_nav_hrefs = set(page.locator(".app-navbar .navbar-nav a.nav-link").evaluate_all(
            "(items) => items.map(item => item.getAttribute('href'))"
        ))
        passed(
            {"/", "/menu", "/reservation", "/contact"}.issubset(app_nav_hrefs),
            "Authenticated navigation keeps Home, Menu, Reservations and Contact reachable",
        )
        expect(page.locator("tbody").get_by_text("Browser Guest")).to_be_visible()
        passed(True, "Reservation is persisted and visible to its owner")

        reminder = page.locator('a[href^="/reminder/"]').first
        reminder_path = urlsplit(reminder.get_attribute("href")).path
        expected_download_paths.add(reminder_path)
        # Chromium reports the final attachment navigation as requestfailed after
        # handing it to the download manager. HTTP 4xx/5xx remain checked below,
        # and expect_download plus the file-content assertion prove the download.
        expected_download_prefixes.add("/export/")
        with page.expect_download() as download_info:
            reminder.click()
        download = download_info.value
        expected_download_paths.discard(reminder_path)
        calendar = Path(download.path()).read_text(encoding="utf-8")
        passed(
            download.suggested_filename.endswith(".ics")
            and "BEGIN:VCALENDAR" in calendar
            and "END:VCALENDAR" in calendar,
            "Calendar reminder downloads a valid ICS file",
        )

        page.goto(BASE + "/blog/story", wait_until="networkidle")
        comment_form = page.locator('form[action="/blog/comment"]')
        comment_form.locator('[name="name"]').fill("Browser Reviewer")
        comment_form.locator('[name="email"]').fill("reviewer@example.test")
        comment_form.locator('[name="message"]').fill("Desktop browser review comment")
        comment_form.locator('button[type="submit"]').click()
        expect(page.get_by_text("Desktop browser review comment")).to_be_visible()
        passed(True, "Journal comment persists and appears on the story page")

        page.goto(BASE + "/contact", wait_until="networkidle")
        contact_form = page.locator('form[action="/contact"]')
        contact_form.locator('[name="name"]').fill("Browser Reviewer")
        contact_form.locator('[name="email"]').fill("reviewer@example.test")
        contact_form.locator('[name="phone"]').fill("555-0145")
        contact_form.locator('[name="message"]').fill("Desktop browser review contact")
        contact_form.locator('button[type="submit"]').click()
        expect(page.get_by_text("Thank you. Your message has been recorded.")).to_be_visible()
        passed(True, "Contact form persists and displays success feedback")

        page.goto(BASE + "/dashboard", wait_until="networkidle")
        logout = page.locator('.app-navbar a[href="/logout"]')
        passed(logout.count() == 1 and logout.is_visible(), "Authenticated navigation exposes Sign out")
        logout.click()
        page.wait_for_url("**/login")
        passed(True, "Sign out returns the customer to the login page")

        page.goto(BASE + "/admindashboard", wait_until="networkidle")
        passed(page.url.endswith("/login"), "Customer cannot access the staff dashboard")
        screenshot(page, "staff-access-denied.png")

        passed(not errors, "No unexpected first-party HTTP or browser errors: " + " | ".join(errors))
        report = [
            "Yummy desktop Chromium review",
            "Viewport: 1440x1000",
            *["PASS: " + item for item in checks],
            "Result: PASS",
        ]
        (OUT / "yummy-desktop-review-report.txt").write_text(
            "\n".join(report) + "\n", encoding="utf-8"
        )
        print("YUMMY DESKTOP REVIEW PASS", len(checks), "checks")
        browser.close()


if __name__ == "__main__":
    main()

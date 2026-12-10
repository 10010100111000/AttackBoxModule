#!/usr/bin/env python3
"""Desktop Chromium review of IronPulse public pages, normal forms and clickable navigation."""
import os
import uuid
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get("CROSSFIT_BASE_URL", "http://gym.trytopwn.test:8080").rstrip("/")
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
    page.screenshot(path=str(OUT / (name + ".png")), full_page=True)


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(
            viewport={"width": 1440, "height": 1000},
            accept_downloads=True,
        )
        page.on("pageerror", lambda error: errors.append("pageerror: " + str(error)))
        page.on(
            "requestfailed",
            lambda request: errors.append("requestfailed: " + request.url)
            if request.url.startswith(BASE)
            else None,
        )
        page.on(
            "response",
            lambda response: errors.append("HTTP " + str(response.status) + " " + response.url)
            if response.status >= 500 and response.url.startswith(BASE)
            else None,
        )

        routes = [
            ("/", "Train with intent | IronPulse", "Make every rep count."),
            ("/about.php", "About the club | IronPulse", "Training is a practice."),
            ("/classes.php", "Classes | IronPulse", "Train for the long run."),
            ("/schedule.php", "Weekly schedule | IronPulse", "Consistency beats intensity."),
            ("/trainers.php", "Trainers | IronPulse", "Good people. Clear coaching."),
            ("/gallery.php", "Gallery | IronPulse", "A room to do the work."),
            ("/blog.php", "Journal | IronPulse", "Notes from the floor."),
            ("/blog-single.php", "Why a repeatable warm-up matters | IronPulse", "Why a repeatable warm-up matters."),
            ("/contact.php", "Contact the club | IronPulse", "Come by and say hello."),
            ("/jointheclub.php", "Join the club | IronPulse", "Make room for progress."),
        ]
        for route, title, heading in routes:
            response = page.goto(BASE + route, wait_until="networkidle")
            passed(bool(response and response.status == 200), route + " returns HTTP 200")
            passed(page.title() == title, route + " has the expected document title")
            rendered_heading = " ".join(page.locator("h1").inner_text().split())
            passed(
                heading in rendered_heading,
                route + " renders the expected page heading: " + rendered_heading,
            )
            capture(page, route.strip("/").replace(".php", "") or "home")

        page.goto(BASE + "/", wait_until="networkidle")
        nav_hrefs = page.locator(".main-nav a").evaluate_all(
            "(items) => items.map(item => item.getAttribute('href'))"
        )
        required_nav = {
            "/about.php", "/classes.php", "/schedule.php", "/trainers.php",
            "/gallery.php", "/blog.php", "/contact.php",
        }
        passed(required_nav.issubset(set(nav_hrefs)), "Primary navigation exposes all public sections")
        passed("/index.php" in nav_hrefs, "Primary navigation exposes the Home page")
        for href in nav_hrefs:
            link = page.locator(f'.main-nav a[href="{href}"]')
            with page.expect_navigation(wait_until="networkidle") as navigation:
                link.click()
            response = navigation.value
            passed(bool(response and response.status == 200), f"Primary navigation link {href} returns HTTP 200")
            page.goto(BASE + "/", wait_until="networkidle")

        join_link = page.locator(".nav-cta")
        with page.expect_navigation(wait_until="networkidle") as join_navigation:
            join_link.click()
        join_response = join_navigation.value
        passed(bool(join_response and join_response.status == 200), "Join the club CTA opens the membership enquiry page")

        page.goto(BASE + "/contact.php", wait_until="networkidle")
        contact = page.locator("form.form-card")
        contact.locator('[name="name"]').fill("Desktop Reviewer")
        contact.locator('[name="email"]').fill("desktop-review@example.test")
        contact.locator('[name="subject"]').fill("First visit")
        contact.locator('[name="message"]').fill("I would like to ask about an introductory session.")
        contact.get_by_role("button", name="Send message").click()
        expect(page.get_by_role("status")).to_contain_text("Your message has been saved")
        capture(page, "contact-submitted")

        page.goto(BASE + "/jointheclub.php", wait_until="networkidle")
        page.locator("form.form-card").locator('[name="email"]').fill(
            "desktop-review-" + uuid.uuid4().hex[:10] + "@example.test"
        )
        page.get_by_role("button", name="Join the list").click()
        expect(page.get_by_role("status")).to_contain_text("You are on the club update list")
        capture(page, "membership-enquiry-submitted")

        page.goto(BASE + "/blog-single.php", wait_until="networkidle")
        comment = page.locator('form[action="/blog-single.php"]')
        comment.locator('[name="name"]').fill("Desktop Reviewer")
        comment.locator('[name="email"]').fill("desktop-review@example.test")
        comment.locator('[name="phone"]').fill("")
        comment.locator('[name="message"]').fill("The warm-up notes were clear and useful.")
        comment.get_by_role("button", name="Submit comment").click()
        expect(page.get_by_role("status")).to_contain_text("comment has been added for review")
        expect(page.locator(".comment-list")).to_contain_text("The warm-up notes were clear and useful.")
        capture(page, "journal-comment-submitted")

        ftp_url = BASE.replace("gym.trytopwn.test", "ftp.trytopwn.test") + "/accounts/"
        development_url = BASE.replace("gym.trytopwn.test", "development-test.trytopwn.test") + "/"
        ftp_response = page.request.get(ftp_url)
        development_response = page.request.get(development_url)
        passed(ftp_response.status == 403, "Internal FTP account portal denies external desktop access")
        passed(development_response.status == 403, "Development test vhost denies external desktop access")

        passed(not errors, "No unexpected public-site browser or server errors: " + " | ".join(errors))
        report = [
            "CrossFit desktop Chromium review",
            "Viewport: 1440x1000",
            "Scope: public gym website and normal business forms only",
            "Security boundary: internal FTP and development vhosts return HTTP 403 externally",
            *["PASS: " + item for item in checks],
            "Result: PASS",
        ]
        (OUT / "crossfit-desktop-review-report.txt").write_text(
            "\n".join(report) + "\n", encoding="utf-8"
        )
        print("CROSSFIT DESKTOP REVIEW PASS", len(checks), "checks")
        browser.close()


if __name__ == "__main__":
    main()

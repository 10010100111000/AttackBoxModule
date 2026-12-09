#!/usr/bin/env python3
"""Desktop Chromium acceptance for Titanic booking, clickable navigation and public Gitea routes."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = os.environ.get("TITANIC_BASE_URL", "http://titanic.trytopwn.test").rstrip("/")
GITEA = os.environ.get("GITEA_BASE_URL", "http://dev.titanic.trytopwn.test").rstrip("/")
OUT = Path(os.environ.get("ARTIFACT_DIR", "artifacts"))
OUT.mkdir(parents=True, exist_ok=True)
expected_download_paths = set()


def main():
    checks = []
    errors = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(
            viewport={"width": 1440, "height": 1000},
            accept_downloads=True,
        )
        page.on("pageerror", lambda error: errors.append(str(error)))
        def record_request_failure(request):
            if not (request.url.startswith(BASE) or request.url.startswith(GITEA)):
                return
            if request.url.startswith(BASE) and request.url.split("?", 1)[0].endswith("/download"):
                if "/download" in expected_download_paths:
                    return
            errors.append(request.url + " " + str(request.failure))

        page.on("requestfailed", record_request_failure)

        response = page.goto(BASE + "/", wait_until="networkidle")
        assert response and response.status == 200
        assert page.title() == "Titanic Ocean Lines | Book Your Voyage"
        hero = page.locator(".hero h1").inner_text()
        assert "The journey" in hero and "destination." in hero
        checks.append("Public cruise home renders the expected title and hero")

        nav_links = page.locator(".site-header nav a")
        nav_hrefs = set(nav_links.evaluate_all("(items) => items.map(item => item.getAttribute('href'))"))
        required_anchors = {"#journeys", "#experience", "#booking"}
        assert required_anchors.issubset(nav_hrefs), "Header navigation must expose every landing-page section"
        for href, target in [
            ("#journeys", "#journeys"),
            ("#experience", "#experience"),
            ("#booking", "#booking"),
        ]:
            page.locator(f'.site-header nav a[href="{href}"]').click()
            assert page.locator(target).is_visible(), f"Header link {href} did not reach its section"
            assert page.url.endswith(href), f"Header link {href} did not update the page fragment"
            checks.append(f"Header navigation reaches {href}")

        page.get_by_role("link", name="Explore available voyages").click()
        assert page.locator("#journeys").is_visible()
        checks.append("Primary call-to-action reaches the journeys section")

        assert page.locator(".destination").count() == 3
        checks.append("All three destination cards render")

        styles = page.locator('link[rel="stylesheet"]').evaluate_all(
            "(items) => items.filter(item => item.href.includes(location.host)).map(item => !!item.sheet)"
        )
        assert styles and all(styles), "Local stylesheet failed to load"
        checks.append("Local stylesheet loads")

        page.screenshot(path=str(OUT / "titanic-home-desktop.png"), full_page=True)

        form = page.locator("form.booking-form")
        form.locator('[name="name"]').fill("Desktop QA Passenger")
        form.locator('[name="email"]').fill("titanic-review@example.test")
        form.locator('[name="phone"]').fill("+1 555 010 2020")
        form.locator('[name="date"]').fill("2026-12-20")
        form.locator('[name="cabin"]').select_option(label="Ocean View")
        expected_download_paths.add("/download")
        with page.expect_download() as download_info:
            form.locator('button[type="submit"]').click()
        download = download_info.value
        expected_download_paths.discard("/download")
        ticket = Path(download.path()).read_text(encoding="utf-8")
        assert download.suggested_filename.endswith(".json")
        assert "Desktop QA Passenger" in ticket and "Ocean View" in ticket
        checks.append("Booking persists passenger details and downloads the JSON ticket")

        page.goto(BASE + "/", wait_until="networkidle")
        form = page.locator("form.booking-form")
        form.locator('[name="name"]').fill("Invalid Passenger")
        form.locator('[name="email"]').fill("titanic-review@example.test")
        form.locator('[name="phone"]').fill("not-a-phone")
        form.locator('[name="date"]').fill("2026-12-20")
        form.locator('[name="cabin"]').select_option(label="Standard")
        with page.expect_response(
            lambda item: item.url.endswith("/book")
            and item.request.method == "POST"
        ) as response_info:
            form.locator('button[type="submit"]').click()
        assert response_info.value.status == 400
        assert page.get_by_role("alert").is_visible()
        checks.append("Invalid booking receives server-side validation feedback")

        response = page.goto(GITEA + "/explore/repos", wait_until="networkidle")
        assert response and response.status == 200
        repo_listing = page.locator("body").inner_text()
        assert "flask-app" in repo_listing and "docker-config" in repo_listing
        assert "ops-runbook" not in repo_listing
        checks.append("Anonymous Gitea exploration shows the two public repositories, not the private runbook")

        response = page.goto(GITEA + "/developer/flask-app", wait_until="networkidle")
        assert response and response.status == 200
        assert "Titanic Flask Application" in page.locator("body").inner_text()
        page.screenshot(path=str(OUT / "titanic-gitea-public-flask-repo.png"), full_page=True)
        checks.append("Public Flask source repository is browsable")

        response = page.goto(GITEA + "/developer/docker-config", wait_until="networkidle")
        assert response and response.status == 200
        assert "Titanic Development Services" in page.locator("body").inner_text()
        page.screenshot(path=str(OUT / "titanic-gitea-public-config-repo.png"), full_page=True)
        checks.append("Public deployment configuration repository is browsable")

        assert not errors, "Browser errors: " + " | ".join(errors)
        report = [
            "Titanic desktop Chromium review",
            "Viewport: 1440x1000",
            *["PASS: " + item for item in checks],
            "Result: PASS",
        ]
        (OUT / "titanic-desktop-review-report.txt").write_text(
            "\n".join(report) + "\n", encoding="utf-8"
        )
        print("TITANIC DESKTOP REVIEW PASS", len(checks), "checks")
        browser.close()


if __name__ == "__main__":
    main()

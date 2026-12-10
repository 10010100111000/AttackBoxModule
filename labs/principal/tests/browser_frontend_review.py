#!/usr/bin/env python3
"""Expanded desktop browser review for Principal's public/authenticated surfaces and navigation reachability."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get("TARGET", "http://127.0.0.1:8080").rstrip("/")
OUT = Path(os.environ.get("ARTIFACT_DIR", "artifacts"))
OUT.mkdir(parents=True, exist_ok=True)


def main():
    checks = []
    errors = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.on("pageerror", lambda error: errors.append("pageerror: " + str(error)))
        page.on(
            "requestfailed",
            lambda request: errors.append("requestfailed: " + request.url)
            if request.url.startswith(BASE)
            else None,
        )

        public_routes = [
            ("/", "Principal Internal Platform"),
            ("/about", "About · Principal"),
            ("/help", "Help centre · Principal"),
            ("/login", "Sign in · Principal"),
        ]
        for route, expected_title in public_routes:
            response = page.goto(BASE + route, wait_until="networkidle")
            assert response and response.status == 200, f"{route} returned an unexpected status"
            assert page.title() == expected_title, f"{route} title mismatch"
            assert page.locator("body").evaluate(
                "(element) => element.scrollWidth <= window.innerWidth + 2"
            ), f"{route} has horizontal overflow"
            page.screenshot(
                path=str(OUT / ((route.strip("/") or "home") + ".png")),
                full_page=True,
            )
            checks.append(route + " renders with expected title and no horizontal overflow")

        page.goto(BASE + "/", wait_until="networkidle")
        nav_hrefs = set(page.locator(".topbar .nav a").evaluate_all(
            "(items) => items.map(item => item.getAttribute('href'))"
        ))
        assert {"/about", "/help", "/login"}.issubset(nav_hrefs), (
            "Public navigation must expose About, Help centre and Sign in; the brand logo links Home"
        )
        for label, href in [("About", "/about"), ("Help centre", "/help"), ("Sign in", "/login")]:
            with page.expect_navigation(wait_until="networkidle") as navigation:
                page.locator(f'.topbar .nav a[href="{href}"]').click()
            response = navigation.value
            assert response and response.status == 200, f"{label} navigation returned an unexpected status"
            page.goto(BASE + "/", wait_until="networkidle")
        checks.append("Every public navigation link reaches its page")

        announcements = page.locator("#announcement-list article")
        announcements.nth(0).wait_for(timeout=30000)
        assert announcements.count() == 3, "Expected three public announcements"
        checks.append("All three public announcements load")

        page.goto(BASE + "/login", wait_until="networkidle")
        page.get_by_label("Username").fill("analyst")
        page.get_by_label("Password").fill("Analyst!2026")
        page.get_by_role("button", name="Sign in").click()
        page.wait_for_url("**/dashboard")
        assert page.locator("#welcome-role").inner_text().strip() == "USER"
        checks.append("Analyst login and dashboard role render")
        page.screenshot(path=str(OUT / "analyst-dashboard.png"), full_page=True)

        page.goto(BASE + "/profile", wait_until="networkidle")
        display_name = page.get_by_label("Display name")
        initial_name = display_name.input_value()
        display_name.fill("Desktop QA Analyst")
        page.get_by_role("button", name="Save profile").click()
        expect(page.locator("#profile-notice")).to_have_text("Your profile has been updated.")
        page.reload(wait_until="networkidle")
        expect(page.get_by_label("Display name")).to_have_value("Desktop QA Analyst")
        page.get_by_label("Display name").fill(initial_name)
        page.get_by_role("button", name="Save profile").click()
        expect(page.locator("#profile-notice")).to_have_text("Your profile has been updated.")
        checks.append("Profile changes persist after reload and original test value is restored")
        page.screenshot(path=str(OUT / "analyst-profile.png"), full_page=True)

        page.goto(BASE + "/users", wait_until="networkidle")
        expect(page.locator("#users-notice")).to_contain_text(
            "does not have directory access"
        )
        page.goto(BASE + "/settings", wait_until="networkidle")
        expect(page.locator("#settings-notice")).to_contain_text(
            "Administrator access is required"
        )
        checks.append("Analyst is denied manager directory and administrator settings")

        page.locator("[data-logout]").click()
        page.wait_for_url("**/login")
        page.get_by_label("Username").fill("manager")
        page.get_by_label("Password").fill("Manager!2026")
        page.get_by_role("button", name="Sign in").click()
        page.wait_for_url("**/dashboard")
        assert page.locator("#welcome-role").inner_text().strip() == "MANAGER"
        checks.append("Manager login renders the manager role")
        page.screenshot(path=str(OUT / "manager-dashboard.png"), full_page=True)

        page.goto(BASE + "/users", wait_until="networkidle")
        rows = page.locator("#users-table tbody tr")
        rows.nth(1).wait_for()
        assert rows.count() == 2, "Manager should only see the two Operations records"
        row_text = rows.all_inner_texts()
        assert all("Operations" in row for row in row_text)
        assert not any("svc-deploy" in row.lower() for row in row_text)
        search = page.get_by_label("Search by name, username or department")
        search.fill("Sarah")
        page.get_by_text("No employees match this search.").wait_for()
        search.fill("")
        rows.nth(1).wait_for()
        assert rows.count() == 2
        assert all("Operations" in row for row in rows.all_inner_texts())
        checks.append("Manager directory is department-scoped and search feedback works")
        page.screenshot(path=str(OUT / "manager-directory.png"), full_page=True)

        assert not errors, "Browser errors: " + " | ".join(errors)
        report = [
            "Principal desktop Chromium review",
            "Viewport: 1440x1000",
            *["PASS: " + item for item in checks],
            "Result: PASS",
        ]
        (OUT / "principal-desktop-review-report.txt").write_text(
            "\n".join(report) + "\n", encoding="utf-8"
        )
        print("PRINCIPAL DESKTOP REVIEW PASS", len(checks), "checks")
        browser.close()


if __name__ == "__main__":
    main()

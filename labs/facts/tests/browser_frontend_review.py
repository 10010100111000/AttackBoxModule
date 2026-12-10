#!/usr/bin/env python3
"""Normal-business desktop Chromium review for Facts, including internal-link and anchor reachability."""
import os
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from playwright.sync_api import sync_playwright

BASE = os.environ.get("FACTS_BASE_URL", "http://facts.trytopwn.test").rstrip("/")
OUT = Path(os.environ.get("ARTIFACT_DIR", "artifacts"))
OUT.mkdir(parents=True, exist_ok=True)


def assert_no_horizontal_overflow(page, label):
    layout = page.evaluate("""() => ({
        viewport: window.innerWidth,
        documentWidth: document.documentElement.scrollWidth,
        bodyWidth: document.body.scrollWidth
    })""")
    assert layout["documentWidth"] <= layout["viewport"] + 2
    assert layout["bodyWidth"] <= layout["viewport"] + 2
    return label + " has no desktop horizontal overflow"


def check_internal_links(page, errors, checks, label, skip_prefixes=()):
    base_host = urlsplit(BASE).netloc
    current_path = urlsplit(page.url).path
    hrefs = page.locator("a[href]").evaluate_all(
        "(items) => items.map(item => item.getAttribute('href')).filter(Boolean)"
    )
    checked = set()
    for href in hrefs:
        if href.startswith(("mailto:", "tel:", "javascript:")):
            continue
        target = urljoin(page.url, href)
        parsed = urlsplit(target)
        if parsed.netloc and parsed.netloc != base_host:
            continue
        path = parsed.path or "/"
        if any(path.startswith(prefix) for prefix in skip_prefixes):
            continue
        if parsed.fragment and (not parsed.path or path == current_path):
            exists = page.evaluate("(id) => Boolean(document.getElementById(id))", parsed.fragment)
            if not exists:
                errors.append(f"{label}: missing anchor #{parsed.fragment}")
            continue
        target = parsed._replace(fragment="").geturl()
        if target in checked:
            continue
        checked.add(target)
        response = page.request.get(target, timeout=10000)
        if response.status >= 400:
            errors.append(f"{label}: link {href} returned HTTP {response.status}")
    checks.append(f"{label}: {len(checked)} internal links checked")


def main():
    checks = []
    errors = []
    settings_responses = []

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

        def check_response(response):
            if not response.url.startswith(BASE):
                return
            if "/admin/settings/site" in response.url:
                settings_responses.append(response.status)
                return
            if response.status >= 400 and not (
                response.status == 403 and "/randomfacts/" in response.url
            ) and not response.url.endswith("/favicon.ico"):
                errors.append(f"HTTP {response.status} {response.url}")

        page.on("response", check_response)

        response = page.goto(BASE + "/", wait_until="networkidle")
        assert response and response.status == 200
        home_text = page.locator("body").inner_text()
        assert "Curiosity, one fact at a time" in home_text
        assert "Contributor login" in home_text and "Create an account" in home_text
        assert "MY BUNKER" not in home_text
        assert "Madrid, Spain" not in home_text
        assert "Dribbble" not in home_text and "About Theme" not in home_text
        assert "How We Verify a Claim" in home_text and "Sample Post" not in home_text
        page.screenshot(path=str(OUT / "facts-public-home.png"), full_page=True)
        checks.append(assert_no_horizontal_overflow(page, "Public home"))
        image_urls = page.locator("img").evaluate_all("(items) => items.map(item => item.src)")
        assert image_urls and not any("bootstrapwp.com" in url.lower() or "stanleywp" in url.lower() for url in image_urls)
        checks.append("Article thumbnails use local Facts editorial assets, not the upstream theme fallback")
        checks.append("Public Facts home uses the real Camaleon theme with Facts editorial footer and non-demo content")
        check_internal_links(
            page, errors, checks, "Public home links",
            skip_prefixes=("/admin/settings/site", "/logout", "/delete"),
        )

        styles = page.locator('link[rel="stylesheet"]').evaluate_all(
            "(items) => items.filter(item => item.href.includes(location.host)).map(item => !!item.sheet)"
        )
        assert styles and all(styles), "A first-party CMS stylesheet did not load"
        checks.append("First-party CMS stylesheets load")

        media = page.request.get(BASE + "/randomfacts/logo.svg")
        assert media.status == 200 and "<svg" in media.text()
        checks.append("Public media asset is served through the Nginx-to-MinIO route")
        for asset in ("research-notes.svg", "claim-verification.svg"):
            response = page.request.get(BASE + "/randomfacts/" + asset)
            assert response.status == 200 and "<svg" in response.text()
        checks.append("Both editorial thumbnails are served through the Nginx-to-MinIO route")

        username = "ttp" + str(os.getpid())
        email = username + "@facts.trytopwn.test"
        password = "FactsDesktopPass123!"

        response = page.goto(BASE + "/admin/register", wait_until="networkidle")
        assert response and response.status == 200
        register = page.locator("form#login_user")
        assert register.count() == 1
        register.locator('input[name="user[first_name]"]').fill("Desktop")
        register.locator('input[name="user[last_name]"]').fill("Reviewer")
        register.locator('input[name="user[email]"]').fill(email)
        register.locator('input[name="user[username]"]').fill(username)
        register.locator('input[name="user[password]"]').fill(password)
        register.locator('input[name="user[password_confirmation]"]').fill(password)
        register.locator("button.btn-primary").click()
        page.wait_for_url("**/admin/login")
        checks.append("Normal CMS account registration succeeds")
        page.screenshot(path=str(OUT / "facts-registration.png"), full_page=True)
        checks.append(assert_no_horizontal_overflow(page, "Registration"))

        login = page.locator("form#login_user")
        login.locator('input[name="user[username]"]').fill(username)
        login.locator('input[name="user[password]"]').fill(password)
        login.locator('button[type="submit"]').click()
        page.wait_for_url("**/admin/dashboard")
        assert page.locator("body").inner_text().strip()
        page.screenshot(path=str(OUT / "facts-user-dashboard.png"), full_page=True)
        checks.append(assert_no_horizontal_overflow(page, "User dashboard"))
        checks.append("Newly registered user can authenticate and open the CMS dashboard")

        response = page.goto(BASE + "/admin/profile/edit", wait_until="networkidle")
        assert response and response.status == 200
        profile = page.locator("form#user_form")
        assert profile.count() == 1
        assert profile.locator('input[name="user[first_name]"]').input_value() == "Desktop"
        role = profile.locator('select[name="user[role]"]')
        assert role.count() == 1 and role.is_disabled()
        page.screenshot(path=str(OUT / "facts-user-profile.png"), full_page=True)
        checks.append(assert_no_horizontal_overflow(page, "User profile"))
        checks.append("Ordinary user can view their profile while the role selector remains disabled")

        page.goto(BASE + "/admin/settings/site?tab=filesystem", wait_until="networkidle")
        assert any(status in (302, 303, 401, 403) for status in settings_responses), (
            "Ordinary user was not denied the protected filesystem settings route"
        )
        checks.append("Ordinary CMS user is denied protected site filesystem settings")

        assert not errors, "Unexpected first-party browser/network errors: " + " | ".join(errors)
        report = [
            "Facts desktop Chromium review",
            "Viewport: 1440x1000",
            *["PASS: " + item for item in checks],
            "Result: PASS",
        ]
        (OUT / "facts-desktop-review-report.txt").write_text(
            "\n".join(report) + "\n", encoding="utf-8"
        )
        print("FACTS DESKTOP REVIEW PASS", len(checks), "checks")
        browser.close()


if __name__ == "__main__":
    main()

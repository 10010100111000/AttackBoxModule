#!/usr/bin/env python3
"""Browser-level acceptance for the normal VariaType user workflows."""

import os
import re
import subprocess
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_URL = os.environ.get("VARIATYPE_PUBLIC_URL", "http://variatype.test:18080")
PORTAL_URL = os.environ.get("VARIATYPE_PORTAL_URL", "http://portal.variatype.test:18080")
SCREENSHOT_DIR = Path(os.environ.get("VARIATYPE_SCREENSHOT_DIR", "/tmp/variatype-browser-screenshots"))
PYTHON = os.environ.get("PYTHON", "python3")


def discover_portal_password():
    with tempfile.TemporaryDirectory(prefix="variatype-browser-git-") as tmp:
        repo = Path(tmp) / "portal-source"
        result = subprocess.run(
            ["git", "clone", f"{PORTAL_URL}/.git", str(repo)],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=45,
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
        )
        if result.returncode != 0:
            raise RuntimeError(f"could not clone the exposed portal Git repository: {result.stdout}")
        history = subprocess.check_output(
            ["git", "-C", str(repo), "log", "--all", "-p", "--", "auth.php"],
            text=True,
            stderr=subprocess.STDOUT,
            timeout=20,
        )
        match = re.search(r"['\"]gitbot['\"]\s*=>\s*['\"]([^'\"]+)['\"]", history)
        if not match:
            raise RuntimeError("historical portal credential was not found")
        password = match.group(1)
        current_auth = subprocess.check_output(
            ["git", "-C", str(repo), "show", "HEAD:auth.php"],
            text=True,
            stderr=subprocess.STDOUT,
        )
        if password in current_auth:
            raise RuntimeError("current portal source still exposes the historical password")
        return password


def make_fixtures(directory):
    directory.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "FONT_FIXTURE_DIR": str(directory)}
    subprocess.run(
        [PYTHON, str(ROOT / "tests/generate_font_fixtures.py")],
        check=True,
        timeout=30,
        env=env,
    )


def capture(page, name):
    page.screenshot(path=str(SCREENSHOT_DIR / name), full_page=True)


def main():
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    password = discover_portal_password()

    with tempfile.TemporaryDirectory(prefix="variatype-browser-") as tmp:
        fixture_dir = Path(tmp) / "fixtures"
        make_fixtures(fixture_dir)
        downloaded_font = Path(tmp) / "generator-download.ttf"
        portal_download = Path(tmp) / "portal-delivery.ttf"

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            context = browser.new_context(accept_downloads=True)
            page = context.new_page()
            page.set_viewport_size({"width": 1440, "height": 1000})

            page.goto(PUBLIC_URL, wait_until="networkidle")
            hero = page.locator("h1").inner_text()
            assert "Variable type." in hero and "Without limits." in hero
            assert page.get_by_role("link", name="Services").is_visible()
            assert page.get_by_role("link", name="Tools").is_visible()
            capture(page, "01-public-home.png")

            page.get_by_role("link", name="Services").click()
            page.get_by_role("heading", name="Type services").wait_for()
            capture(page, "02-public-services.png")

            page.get_by_role("link", name="Tools").click()
            page.get_by_role("heading", name="Variable font generator").wait_for()
            page.locator('input[name="designspace"]').set_input_files(
                str(fixture_dir / "config.designspace")
            )
            page.locator('input[name="masters"]').set_input_files([
                str(fixture_dir / "master-light.ttf"),
                str(fixture_dir / "master-bold.ttf"),
            ])
            capture(page, "03-generator-ready.png")
            page.get_by_role("button", name="Generate variable font").click()
            page.get_by_role("heading", name="Your font is ready.").wait_for(timeout=90000)
            capture(page, "04-generator-success.png")
            download_href = page.get_by_role("link", name="Download font").get_attribute("href")
            assert download_href and download_href.startswith("/download/")
            download_id = download_href.rsplit("/", 1)[-1]
            generated_name = f"variabype_{download_id}.ttf"
            with page.expect_download() as download_info:
                page.get_by_role("link", name="Download font").click()
            download_info.value.save_as(str(downloaded_font))
            assert downloaded_font.stat().st_size > 500

            page.goto(PORTAL_URL, wait_until="networkidle")
            page.get_by_role("heading", name="Internal Validation Portal").wait_for()
            capture(page, "05-portal-login.png")
            page.get_by_label("Username").fill("gitbot")
            page.get_by_label("Password").fill(password)
            page.get_by_role("button", name="Sign in").click()
            page.get_by_role("heading", name="Welcome, gitbot").wait_for()
            assert page.get_by_text("Available deliveries").is_visible()
            assert page.get_by_text("Pending validation").is_visible()
            capture(page, "06-portal-dashboard.png")

            page.get_by_role("link", name="Files", exact=True).click()
            page.get_by_role("heading", name="Project deliveries").wait_for()
            rows = page.locator("tbody tr")
            assert rows.count() >= 2, "a generated font created before the scheduled worker did not remain in the Portal"
            row = rows.filter(has_text=generated_name)
            assert row.count() == 1, f"generated delivery missing from portal: {generated_name}"
            capture(page, "07-portal-files.png")
            row.get_by_role("link", name="View").click()
            page.get_by_role("heading", name=generated_name).wait_for()
            capture(page, "08-portal-file-review.png")
            with page.expect_download() as delivery_info:
                page.get_by_role("link", name="Download delivery").click()
            delivery_info.value.save_as(str(portal_download))
            assert portal_download.stat().st_size > 500

            page.get_by_role("link", name="Sign out").click()
            page.get_by_role("heading", name="Internal Validation Portal").wait_for()
            browser.close()

    print(f"VariaType browser acceptance: PASS; screenshots={SCREENSHOT_DIR}")


if __name__ == "__main__":
    main()

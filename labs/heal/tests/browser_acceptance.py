import os
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get("HEAL_BASE_URL", "http://heal.ttp")


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(accept_downloads=True)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))

        page.goto(BASE, wait_until="domcontentloaded", timeout=60000)
        page.get_by_role("button", name="New here? Create an account").click()
        page.get_by_label("Username").fill("browser-check")
        page.get_by_label("Email address").fill("browser-check@example.test")
        page.get_by_label("Password").fill("BrowserCheck-2026!")
        page.get_by_role("button", name="Create account").click()
        page.get_by_role("heading", name="Build your resume").wait_for(timeout=30000)

        page.get_by_label("Full name").fill("Browser Acceptance")
        page.get_by_label("Email").fill("browser-check@example.test")
        page.get_by_label("Phone").fill("+1 555 0100")
        page.get_by_label("School name").fill("Test University")
        page.get_by_label("Degree").fill("Computer Science")
        page.get_by_label("Company").fill("Example Corp")
        page.get_by_label("Job title").fill("Engineer")

        with page.expect_download(timeout=60000) as download_info:
            page.get_by_role("button", name="Export PDF").click()
        target = Path("/tmp/heal-browser-acceptance.pdf")
        download_info.value.save_as(target)
        if not target.exists() or target.read_bytes()[:4] != b"%PDF":
            raise AssertionError("Resume export did not produce a valid PDF")

        survey_url = page.locator("a.survey-link").get_attribute("href")
        if not survey_url or "take-survey.heal.ttp" not in survey_url:
            raise AssertionError("Survey navigation did not reveal its expected hostname")
        page.goto(survey_url, wait_until="domcontentloaded", timeout=60000)
        body = page.locator("body").inner_text(timeout=30000)
        if "Heal Feedback Survey" not in body:
            raise AssertionError("The LimeSurvey feedback survey did not load")
        if errors:
            raise AssertionError("Browser errors: " + "; ".join(errors))
        browser.close()
    print("PASS: account registration, resume PDF export, and LimeSurvey navigation.")


if __name__ == "__main__":
    main()

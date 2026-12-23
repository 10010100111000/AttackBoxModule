import os
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get("HEAL_BASE_URL", "http://heal.ttp")


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        context = browser.new_context(accept_downloads=True)
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))

        page.goto(BASE, wait_until="domcontentloaded", timeout=60000)
        page.get_by_role("button", name="New here? Create an account").click()
        page.get_by_label("Full name").fill("Browser Acceptance")
        page.get_by_label("Username").fill("browser-check")
        page.get_by_label("Email address").fill("browser-check@example.test")
        page.get_by_label("Password").fill("BrowserCheck-2026!")
        page.get_by_role("button", name="Create account").click()
        page.get_by_role("heading", name="Build your resume").wait_for(timeout=30000)

        page.get_by_role("link", name="Profile").click()
        page.get_by_text("Admin", exact=True).wait_for(timeout=30000)
        if page.locator("dd").nth(3).inner_text().strip() != "No":
            raise AssertionError("A newly registered account was incorrectly marked as an administrator")

        page.get_by_role("link", name="Resume", exact=True).click()
        page.get_by_role("heading", name="Build your resume").wait_for(timeout=30000)
        page.get_by_label("Full name").fill("Browser Acceptance")
        page.get_by_label("Email").fill("browser-check@example.test")
        page.get_by_label("Phone").fill("+1 555 0100")
        page.get_by_label("School name").fill("Test University")
        page.get_by_label("Degree").fill("Computer Science")
        page.get_by_label("Company").fill("Example Corp")
        page.get_by_label("Job title").fill("Engineer")
        page.get_by_label("Projects").fill("Resume builder project")
        page.get_by_label("Skills").fill("Python, Linux, Web Security")
        page.get_by_label("Languages").fill("English, Chinese")

        with page.expect_download(timeout=60000) as download_info:
            page.get_by_role("button", name="Export PDF").click()
        target = Path("/tmp/heal-browser-acceptance.pdf")
        download_info.value.save_as(target)
        if not target.exists() or target.read_bytes()[:4] != b"%PDF":
            raise AssertionError("Resume export did not produce a valid PDF")

        png_downloads = []
        page.on("download", lambda download: png_downloads.append(download))
        page.get_by_role("button", name="Export PNG").click()
        page.wait_for_function(
            """() => {
                const status = document.querySelector(".status")?.textContent?.trim() || "";
                return status !== "" && status !== "Preparing your document...";
            }""",
            timeout=60000,
        )
        png_status = page.locator(".status").inner_text().strip()
        if png_status != "Your PNG is ready.":
            raise AssertionError("PNG export failed before browser download: " + png_status)
        if not png_downloads:
            raise AssertionError("PNG export succeeded but the browser emitted no download event")
        png_target = Path("/tmp/heal-browser-acceptance.png")
        png_downloads[-1].save_as(png_target)
        if not png_target.exists() or png_target.read_bytes()[:8] != bytes.fromhex("89504e470d0a1a0a"):
            raise AssertionError("Resume export did not produce a valid PNG")

        survey_url = "http://take-survey.heal.ttp/index.php/552933?lang=en"
        survey_page = context.new_page()
        survey_page.goto(BASE, wait_until="domcontentloaded", timeout=60000)
        survey_page.get_by_role("link", name="Survey").click()
        survey_page.wait_for_url(survey_url, timeout=30000)
        survey_body = survey_page.locator("body").inner_text(timeout=30000)
        if "Make PDF & PNG export better?" not in survey_body:
            raise AssertionError("The original Heal survey route did not redirect to the expected survey")
        survey_page.close()

        token_before_logout = page.evaluate("localStorage.getItem('token')")
        page.get_by_role("button", name="Sign out").click()
        page.get_by_role("heading", name="Sign in").wait_for(timeout=30000)
        if page.evaluate("localStorage.getItem('token')") is not None:
            raise AssertionError("Sign out did not clear the local session token")
        invalidated = page.request.get(
            "http://api.heal.ttp/profile",
            headers={"Authorization": "Bearer " + token_before_logout},
        )
        if invalidated.status != 401:
            raise AssertionError("The logout endpoint did not invalidate the previous bearer token")

        page.goto(survey_url, wait_until="domcontentloaded", timeout=60000)
        body = page.locator("body").inner_text(timeout=30000)
        if "Make PDF & PNG export better?" not in body:
            raise AssertionError("The original Heal feedback survey did not load")
        if errors:
            raise AssertionError("Browser errors: " + "; ".join(errors))
        browser.close()
    print("PASS: registration, profile, resume load/export, logout, and original-ID LimeSurvey navigation.")


if __name__ == "__main__":
    main()

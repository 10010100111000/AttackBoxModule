#!/usr/bin/env python3
"""Browser acceptance for the real Grav Admin page creation and editing workflow."""
import os
import re
import sys
from playwright.sync_api import sync_playwright

BASE = os.environ.get("RACE_BASE_URL", "http://127.0.0.1:18081/racers").rstrip("/")
TOKEN = os.environ["RACE_RESET_TOKEN"]
PASSWORD = os.environ["RACE_UI_TEST_SECRET"]
SLUG = "race-ci-admin-ui"
CREATED = "Created through the real Grav Admin page editor."
EDITED = "Edited and saved through the real Grav Admin page editor."

def set_editor_value(page, value):
    editor = page.locator('textarea[name="data[content]"]')
    editor.wait_for(state="attached", timeout=15000)
    editor.evaluate(
        """(el, text) => {
            if (el.CodeMirror) {
                el.CodeMirror.setValue(text);
            } else {
                el.value = text;
                el.dispatchEvent(new Event('input', {bubbles: true}));
                el.dispatchEvent(new Event('change', {bubbles: true}));
            }
        }""",
        value,
    )

def save_page(page):
    page.locator('button[name="task"][value="save"][form="blueprints"]').click()
    page.wait_for_timeout(1000)

def main():
    browser = None
    page = None
    errors = []
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            context = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = context.new_page()
            page.on("pageerror", lambda error: errors.append(str(error)))

            # Reset Patrick's password using the native Login plugin reset form.
            reset_url = f"{BASE}/reset_password/task:login.reset/token:{TOKEN}/user:patrick"
            response = page.goto(reset_url, wait_until="domcontentloaded")
            assert response and response.status == 200, "native password-reset form did not load"
            assert page.locator('input[name="username"]').input_value() == "patrick"
            assert page.locator('input[name="token"]').input_value() == TOKEN
            page.locator('input[name="password"]').fill(PASSWORD)
            page.locator('button[name="task"][value="login.reset"]').click()
            page.wait_for_url(re.compile(r"/racers/login(?:[/?#]|$)"), wait_until="domcontentloaded", timeout=20000)
            reset_feedback = page.locator("body").inner_text()
            if "password has been reset" not in reset_feedback.lower() and "password reset" not in reset_feedback.lower():
                raise AssertionError("native reset form did not confirm password change: " + reset_feedback[:1200])

            # Authenticate as Patrick, whose real account ACL permits page management.
            login_response = page.goto(f"{BASE}/admin/login", wait_until="domcontentloaded")
            assert login_response and login_response.status == 200, "Grav Admin login page did not load"
            username_field = page.locator('input[name="data[username]"]')
            password_field = page.locator('input[name="data[password]"]')
            assert username_field.count() == 1 and password_field.count() == 1, "native Admin login fields missing"
            username_field.fill("patrick")
            password_field.fill(PASSWORD)
            page.locator('button[name="task"][value="login"]').click()
            page.wait_for_load_state("domcontentloaded")
            if page.locator("#admin-sidebar").count() != 1:
                print("DEBUG Admin login URL: " + page.url, file=sys.stderr)
                print("DEBUG Admin login page: " + page.locator("body").inner_text()[:2500], file=sys.stderr)
                raise AssertionError("Patrick did not obtain an authenticated Grav Admin session")
            page.goto(f"{BASE}/admin/pages", wait_until="domcontentloaded")
            if page.locator("#admin-sidebar").count() != 1:
                print("DEBUG Admin URL: " + page.url, file=sys.stderr)
                print("DEBUG Admin page: " + page.locator("body").inner_text()[:2500], file=sys.stderr)
                raise AssertionError("Grav Admin Pages view did not load")

            # Create a page through Add -> Add Page in the actual Admin UI.
            page.locator(".button-group button.dropdown-toggle").first.click()
            page.locator('a[data-remodal-target="modal"]').filter(has_text="Add Page").click()
            modal = page.locator('[data-remodal-id="modal"]')
            modal.wait_for(state="visible", timeout=10000)
            modal.locator('input[name="data[title]"]').fill("Race CI Admin UI")
            modal.locator('input[name="data[folder]"]').fill(SLUG)
            parent = modal.locator('input[name="data[route]"]')
            if parent.count() == 1 and parent.input_value() != "/":
                parent.evaluate("""el => {
                    el.value = "/";
                    el.dispatchEvent(new Event("input", {bubbles: true}));
                    el.dispatchEvent(new Event("change", {bubbles: true}));
                }""")
            page_file = modal.locator('select[name="data[name]"]')
            if page_file.count() == 1:
                page_file.select_option("default")
            modal.locator('button[type="submit"].success').click()
            page.wait_for_url(re.compile(rf"/racers/admin/pages/{SLUG}(?:[/?#]|$)"), timeout=20000)

            # Save page content through the real editor.
            set_editor_value(page, CREATED)
            save_page(page)
            response = page.goto(f"{BASE}/{SLUG}", wait_until="domcontentloaded")
            assert response and response.status == 200, "new page did not render publicly"
            assert CREATED in page.locator("body").inner_text(), "created content is missing from public page"

            # Edit the same page in Admin and verify the changed public content.
            page.goto(f"{BASE}/admin/pages/{SLUG}", wait_until="domcontentloaded")
            set_editor_value(page, EDITED)
            save_page(page)
            response = page.goto(f"{BASE}/{SLUG}", wait_until="domcontentloaded")
            assert response and response.status == 200, "edited page did not render publicly"
            body = page.locator("body").inner_text()
            assert EDITED in body and CREATED not in body, "edited content did not replace original content"
            assert not errors, f"browser JavaScript errors: {errors}"
            print("PASS: native password reset, Patrick Admin login, UI page creation, content edit and public rendering")
            context.close()
            browser.close()
    except Exception:
        if page:
            try:
                page.screenshot(path="/tmp/race-admin-ui-failure.png", full_page=True)
                print("DEBUG screenshot: /tmp/race-admin-ui-failure.png", file=sys.stderr)
                print("DEBUG URL: " + page.url, file=sys.stderr)
                print("DEBUG page: " + page.locator("body").inner_text()[:2500], file=sys.stderr)
            except Exception:
                pass
        raise

if __name__ == "__main__":
    main()

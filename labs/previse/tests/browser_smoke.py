#!/usr/bin/env python3
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:18080"
USERNAME = "ttpwebtest"
PASSWORD = "webtest123"
PROOF_CONTENT = b"<?php echo 'UPLOAD_EXECUTED'; ?>"


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(accept_downloads=True)
        try:
            response = page.goto(BASE + "/login.php", wait_until="networkidle", timeout=15000)
            assert response and response.status == 200
            assert page.get_by_role("heading", name="Previse File Storage").is_visible()

            page.get_by_label("Username").fill(USERNAME)
            page.get_by_label("Password").fill(PASSWORD)
            page.get_by_role("button", name="LOG IN").click()
            page.wait_for_url("**/index.php", timeout=10000)
            assert page.get_by_role("heading", name="Previse File Hosting").is_visible()

            page.get_by_role("link", name="FILES").click()
            page.wait_for_url("**/files.php")
            assert page.get_by_role("link", name="siteBackup.zip").is_visible()
            assert page.get_by_role("link", name="proof.php").is_visible()

            with page.expect_download(timeout=10000) as download_info:
                page.get_by_role("link", name="proof.php").click()
            downloaded = download_info.value
            assert Path(downloaded.path()).read_bytes() == PROOF_CONTENT

            page.locator('input[name="userData"]').set_input_files(
                {
                    "name": "browser-proof.txt",
                    "mimeType": "text/plain",
                    "buffer": b"browser-upload-and-delete-check",
                }
            )
            page.get_by_role("button", name="UPLOAD").click()
            page.get_by_text("File successfully uploaded").wait_for(timeout=10000)
            row = page.locator("tr").filter(has_text="browser-proof.txt")
            assert row.count() == 1
            row.get_by_role("button", name="Delete").click()
            page.get_by_text("Success! File was deleted!").wait_for(timeout=10000)
            assert "browser-proof.txt" not in page.locator("table").inner_text()

            page.get_by_role("link", name="MANAGEMENT MENU").click()
            page.wait_for_url("**/status.php")
            assert page.get_by_role("heading", name="Website Status").is_visible()

            page.get_by_role("link", name="LOG DATA").click()
            page.wait_for_url("**/file_logs.php")
            page.locator('select[name="delim"]').select_option("tab")
            with page.expect_download(timeout=10000) as export_info:
                page.get_by_role("button", name="SUBMIT").click()
            export = export_info.value
            export_data = Path(export.path()).read_bytes()
            assert b"ttpwebtest" in export_data
            assert b"\\t" in export_data

            page.get_by_role("link", name="LOG OUT").click()
            page.wait_for_url("**/login.php", timeout=10000)
            assert page.get_by_role("heading", name="Login").is_visible()
        except Exception:
            page.screenshot(path="/tmp/previse-browser-failure.png", full_page=True)
            raise
        finally:
            browser.close()

    print("Previse desktop browser smoke passed: login, navigation, file download/upload/delete, status, log export and logout.")


if __name__ == "__main__":
    main()

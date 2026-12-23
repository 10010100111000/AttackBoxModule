#!/usr/bin/env python3
from __future__ import annotations

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


def main() -> None:
    options = Options()
    options.binary_location = "/usr/bin/chromium"
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--host-resolver-rules=MAP qreader.ttp 127.0.0.1")

    browser = webdriver.Chrome(
        service=Service("/usr/bin/chromedriver"),
        options=options,
    )
    try:
        browser.set_page_load_timeout(15)
        browser.get("http://qreader.ttp/")
        assert "QReader" in browser.title, browser.title

        checks = (
            ("check-version", "Version 0.0.2"),
            ("check-update", "latest version installed"),
        )
        for button_id, expected in checks:
            browser.find_element(By.ID, button_id).click()
            WebDriverWait(browser, 12).until(
                lambda current: expected.lower()
                in current.find_element(By.ID, "version-result").text.lower()
            )
            print(f"PASS: {button_id} triggered the live WebSocket response")
    finally:
        browser.quit()


if __name__ == "__main__":
    main()

import os
from playwright.sync_api import sync_playwright

BASE_URL = os.environ.get("HEADERLAB_URL", "http://headerlab.test")
ATTACKER_URL = os.environ.get("HEADERLAB_ATTACKER_URL", "http://attacker.headerlab.test")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context()
    page = context.new_page()
    page.goto(f"{BASE_URL}/login", wait_until="domcontentloaded")
    page.locator('input[name="username"]').fill("alex")
    page.locator('input[name="password"]').fill("Alex-Employee-26!")
    page.locator('button[type="submit"]').click()
    page.wait_for_url("**/dashboard")
    page.goto(ATTACKER_URL, wait_until="domcontentloaded")
    page.locator("#result").wait_for()
    page.wait_for_function("document.querySelector('#result').innerText.includes('TTP{headerlab_cors_origin_0_1_0}')", timeout=10000)
    observed = page.locator("#result").inner_text()
    assert "TTP{headerlab_cors_origin_0_1_0}" in observed
    print("HeaderLab browser CORS acceptance passed (Flag value redacted).")
    browser.close()

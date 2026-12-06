#!/usr/bin/env python3
"""Desktop Chromium acceptance for Validation's public registration and account flow."""
import hashlib
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get("TARGET_URL", "http://127.0.0.1:18080").rstrip("/")
ARTIFACTS = Path("artifacts")
ARTIFACTS.mkdir(exist_ok=True)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    guest_context = browser.new_context(viewport={"width": 1440, "height": 900})
    guest_page = guest_context.new_page()
    try:
        response = guest_page.goto(BASE + "/account.php", wait_until="networkidle", timeout=20000)
        require(response is not None and response.status == 200, "Guest redirect did not complete")
        require(guest_page.url.rstrip("/") == BASE, "Unauthenticated account request did not return to registration")
        require(guest_page.get_by_role("heading", name="Join the UHC Qualifiers").is_visible(),
                "Registration page did not render after guest redirect")
    finally:
        guest_context.close()

    context = browser.new_context(viewport={"width": 1440, "height": 900})
    page = context.new_page()
    page_errors = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    try:
        response = page.goto(BASE + "/", wait_until="networkidle", timeout=20000)
        require(response is not None and response.status == 200, "Registration page did not load")
        require(page.title() == "UHC September Qualifiers | Registration", "Registration page title is missing")
        require(page.get_by_role("heading", name="Join the UHC Qualifiers").is_visible(),
                "Registration heading is missing")
        require(page.locator('a[href="#"]').count() == 0, "A dead fragment link exists on the registration page")
        require(page.get_by_label("Username").is_visible(), "Username field is not labelled")
        require(page.get_by_label("Country").is_visible(), "Country field is not labelled")
        require(page.locator("#country option").count() == 8, "Expected eight country choices")
        require(page.locator("#username").get_attribute("maxlength") == "90",
                "Username browser limit does not match the server limit")
        page.screenshot(path=str(ARTIFACTS / "validation-registration-desktop.png"), full_page=True)

        username = "Desktop <Learner> & Test"
        page.get_by_label("Username").fill(username)
        page.get_by_label("Country").select_option("Canada")
        page.get_by_role("button", name="Join Now").click()

        require(page.url.endswith("/account.php"), "Successful registration did not redirect to account.php")
        require(page.title() == "UHC September Qualifiers | Account", "Account page title is missing")
        welcome = page.get_by_role("heading", name=f"Welcome {username}", level=1)
        require(welcome.is_visible(), "Account page did not display the registered username safely")
        require(page.get_by_role("heading", name="Other Players In Canada", level=3).is_visible(),
                "Country-specific player heading is missing")
        players = page.locator("ul li")
        require(players.count() >= 1, "Account page did not render the player list")
        require(players.filter(has_text=username).count() == 1,
                "New registration is missing from the country player list")
        require(not page_errors, "Uncaught browser errors: " + "; ".join(page_errors))

        cookies = context.cookies(BASE)
        user_cookie = next((cookie for cookie in cookies if cookie["name"] == "user"), None)
        require(user_cookie is not None, "Registration did not set the user cookie")
        require(user_cookie["value"] == hashlib.md5(username.encode()).hexdigest(),
                "User cookie does not match the registered username hash")
        require(user_cookie["httpOnly"] is True, "User cookie must be HttpOnly")
        require(user_cookie["sameSite"] == "Lax", "User cookie SameSite policy is incorrect")
        require(user_cookie["path"] == "/", "User cookie path is incorrect")

        page.screenshot(path=str(ARTIFACTS / "validation-account-desktop.png"), full_page=True)
        print("PASS: desktop registration form, country selection, POST -> account redirect, escaped username, player list, HttpOnly MD5 cookie and guest redirect")
    finally:
        browser.close()

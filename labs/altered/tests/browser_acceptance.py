#!/usr/bin/env python3
import os
import secrets
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get("TARGET_URL", "http://127.0.0.1:8080").rstrip("/")
PIN = os.environ.get("ALTERED_BROWSER_PIN", "0042")
OUT = Path("/artifacts")
OUT.mkdir(parents=True, exist_ok=True)

CHECKS = []
PAGE_ERRORS = []
HTTP_ERRORS = []


def ok(condition, label):
    assert condition, label
    CHECKS.append(label)
    print("[PASS] " + label, flush=True)


def shot(page, name, full_page=False):
    page.screenshot(path=str(OUT / name), full_page=full_page)


def desktop_layout(page, label):
    metrics = page.evaluate("""() => ({
        viewport: document.documentElement.clientWidth,
        document: document.documentElement.scrollWidth,
        body: document.body.scrollWidth
    })""")
    ok(
        metrics["document"] <= metrics["viewport"] + 2
        and metrics["body"] <= metrics["viewport"] + 2,
        label + " has no horizontal overflow at desktop width",
    )


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(
        viewport={"width": 580, "height": 486},
        device_scale_factor=1,
    )
    page = context.new_page()
    page.on("pageerror", lambda error: PAGE_ERRORS.append(str(error)))
    page.on(
        "response",
        lambda response: HTTP_ERRORS.append((response.status, response.url))
        if response.status >= 400 and "127.0.0.1" in response.url
        else None,
    )

    print("[1/5] Public login and username-enumeration UI", flush=True)
    response = page.goto(BASE + "/", wait_until="networkidle", timeout=30000)
    ok(response is not None and response.status == 200, "Root redirects to the login page")
    ok(page.url.endswith("/login"), "Public landing route resolves to /login")
    ok(page.title() == "UHC March Finals", "Original UHC document title")
    ok(page.locator(".page-title").inner_text() == "UHC Player Dashboard", "Original shared page heading")
    ok(
        page.locator(".page-title").evaluate("(node) => getComputedStyle(node).textAlign") == "center",
        "Authentication page heading is centered",
    )
    panel = page.locator(".login-panel")
    geometry = panel.evaluate("""node => {
        const rect = node.getBoundingClientRect();
        const style = getComputedStyle(node);
        return {
            width: rect.width,
            top: rect.top,
            height: rect.height,
            radius: style.borderTopLeftRadius,
            background: style.backgroundColor
        };
    }""")
    print("[INFO] Login panel geometry: " + str(geometry), flush=True)
    shot(page, "altered-login.png")
    ok(534 <= geometry["width"] <= 538, "Login panel matches the 536px reference width")
    ok(61 <= geometry["top"] <= 63, "Login panel begins immediately below the page heading")
    ok(400 <= geometry["height"] <= 450, "Login panel height remains within the desktop reference tolerance")
    ok(geometry["radius"] == "14px", "Login panel uses the rounded original panel shape")
    ok(geometry["background"] == "rgb(38, 38, 38)", "Login panel uses the original dark surface")
    ok(page.locator("input[name='name']").get_attribute("placeholder") == "name", "Login username placeholder matches reference")
    ok(page.locator("input[name='password']").get_attribute("placeholder") == "password", "Login password placeholder matches reference")
    ok(not page.get_by_text("Forgot Password?").count(), "Forgot Password is hidden before a failed login")
    desktop_layout(page, "Login page")
    shot(page, "altered-login.png")

    page.locator("input[name='name']").fill("no-such-uhc-user")
    page.locator("input[name='password']").fill("wrong-password")
    page.get_by_role("button", name="Login").click()
    ok(page.get_by_role("alert").inner_text().strip() == "Invalid Username", "Unknown usernames produce the original distinct error")
    ok(page.get_by_role("link", name="Forgot Password?").is_visible(), "Failed login reveals the Forgot Password link")
    shot(page, "altered-login-invalid-username.png")

    page.locator("input[name='name']").fill("admin")
    page.locator("input[name='password']").fill("wrong-password")
    page.get_by_role("button", name="Login").click()
    ok(page.get_by_role("alert").inner_text().strip() == "Invalid Password", "Known usernames produce a different password error")
    shot(page, "altered-login-invalid-password.png")

    print("[2/5] Password-reset pages and single-field password change", flush=True)
    page.get_by_role("link", name="Forgot Password?").click()
    page.wait_for_url("**/reset")
    ok(page.locator(".reset-panel h1").inner_text() == "FORGOT PASSWORD", "Reset page uses the original heading")
    reset_geometry = page.locator(".reset-panel").evaluate("""node => {
        const rect = node.getBoundingClientRect();
        return {width: rect.width, top: rect.top, height: rect.height};
    }""")
    print("[INFO] Reset panel geometry: " + str(reset_geometry), flush=True)
    shot(page, "altered-reset-lookup.png")
    ok(534 <= reset_geometry["width"] <= 538, "Reset panel matches the 536px reference width")
    ok(62 <= reset_geometry["top"] <= 64, "Reset panel begins at the original vertical position")
    ok(290 <= reset_geometry["height"] <= 330, "Reset panel height remains within the desktop reference tolerance")
    ok(page.locator("input[name='name']").get_attribute("placeholder") == "username", "Reset form uses the original username placeholder")
    ok(page.get_by_role("button", name="Submit").is_visible(), "Reset form exposes the original Submit action")
    desktop_layout(page, "Reset lookup page")
    shot(page, "altered-reset-lookup.png")

    page.locator("input[name='name']").fill("admin")
    page.get_by_role("button", name="Submit").click()
    page.locator("input[name='pin']").wait_for(state="visible", timeout=10000)
    ok(page.locator("input[name='pin']").is_visible(), "Valid account opens the PIN step in the same browser")
    ok("four-digit PIN" in page.locator("[role='status']").inner_text(), "Reset request shows the expected email notice")
    ok(page.locator("input[name='pin']").get_attribute("placeholder") == "1234", "PIN form shows the four-digit placeholder")
    shot(page, "altered-reset-pin.png")

    page.locator("input[name='pin']").fill("0000")
    page.get_by_role("button", name="Submit").click()
    page.locator("#pin-error").wait_for(state="visible", timeout=10000)
    ok(page.locator("#pin-error").is_visible(), "Invalid PIN is shown inline without a page navigation")
    ok("Invalid Pincode" in page.locator("#pin-error").inner_text(), "Invalid PIN preserves the same-browser explanation")

    page.locator("input[name='pin']").fill(PIN)
    page.get_by_role("button", name="Submit").click()
    page.wait_for_function(
        "() => location.pathname.endsWith('/reset') && !!document.querySelector('input[name=\"password\"]')",
        timeout=10000,
    )
    ok(page.locator(".reset-panel h1").inner_text() == "CHANGE PASSWORD", "Valid PIN opens the password-change page")
    ok(page.locator("input[name='password']").get_attribute("placeholder") == "new password", "Password-change form uses a single new-password input")
    ok(page.locator("input[name='password_confirmation']").count() == 0, "No extra password-confirmation field is added")
    shot(page, "altered-reset-password.png")

    new_password = "Altered-Browser-" + secrets.token_hex(8) + "!"
    page.locator("input[name='password']").fill(new_password)
    page.get_by_role("button", name="Submit").click()
    page.wait_for_url("**/login")
    ok(page.get_by_role("status").inner_text().startswith("Password changed"), "Password update returns to the normal login page")
    print("[3/5] Normal login and authenticated dashboard", flush=True)

    page.set_viewport_size({"width": 704, "height": 584})
    page.locator("input[name='name']").fill("admin")
    page.locator("input[name='password']").fill(new_password)
    page.get_by_role("button", name="Login").click()
    page.wait_for_url("**/dashboard")
    ok(page.locator(".page-title").evaluate("(node) => getComputedStyle(node).textAlign") == "left", "Dashboard heading returns to the original left alignment")
    ok(page.locator(".dashboard-panel h1").inner_text() == "UHC Player List", "Authenticated page displays the UHC Player List")
    dashboard_geometry = page.evaluate("""() => {
        const heading = document.querySelector(".dashboard-panel h1").getBoundingClientRect();
        const table = document.querySelector(".player-table").getBoundingClientRect();
        const row = document.querySelector(".player-table tbody tr").getBoundingClientRect();
        return {headingTop: heading.top, tableTop: table.top, rowHeight: row.height};
    }""")
    print("[INFO] Dashboard geometry: " + str(dashboard_geometry), flush=True)
    ok(74 <= dashboard_geometry["headingTop"] <= 78, "Dashboard heading matches the original vertical position")
    ok(178 <= dashboard_geometry["tableTop"] <= 190, "Player table begins at the original vertical position")
    ok(39 <= dashboard_geometry["rowHeight"] <= 43, "Player row height matches the original desktop table")
    expected_rows = [
        ("big0us", "Brazil"),
        ("celesian", "Brazil"),
        ("luska", "Brazil"),
        ("tinyb0y", "India"),
        ("o-tafe", "England"),
        ("watchdog", "England"),
        ("mydonut", "Canada"),
        ("bee", "Brazil"),
    ]
    rows = page.locator(".player-table tbody tr")
    ok(rows.count() == 8, "Dashboard contains the eight original public UHC player rows")
    actual_rows = [
        (rows.nth(index).locator("td").nth(1).inner_text(), rows.nth(index).locator("td").nth(2).inner_text())
        for index in range(rows.count())
    ]
    ok(actual_rows == expected_rows, "Dashboard player names, countries and order match the public reference")
    ok(page.locator(".player-table a").count() == 8, "Every player row has a View action")
    desktop_layout(page, "Dashboard page")
    shot(page, "altered-dashboard.png")

    print("[4/5] AJAX profile interactions", flush=True)
    dashboard_url = page.url
    with page.expect_response(lambda item: "/api/getprofile" in item.url and "id=1" in item.url) as first_response:
        page.locator(".player-table a").nth(0).click()
    response = first_response.value
    ok(response.status == 200, "First View action returns HTTP 200 through the profile API")
    alert = page.locator("#alert")
    ok(alert.is_visible(), "AJAX profile response reveals the purple profile panel")
    first_bio = alert.inner_text()
    ok("Big0us is a man of mystery" in first_bio, "First player bio is rendered in the profile panel")
    ok(alert.locator("a").get_attribute("href") == "https://bigous.me", "Profile bio preserves its original external blog link")
    ok(page.url == dashboard_url, "AJAX profile interaction does not navigate away from the dashboard")
    ok(rows.count() == 8, "Player table remains available after opening a profile")
    page.evaluate("window.scrollTo(0, 65)")
    shot(page, "altered-profile-big0us.png")

    with page.expect_response(lambda item: "/api/getprofile" in item.url and "id=2" in item.url) as second_response:
        page.locator(".player-table a").nth(1).click()
    ok(second_response.value.status == 200, "Second View action returns HTTP 200 through the profile API")
    second_bio = alert.inner_text()
    ok("Celesian is a Brazilian pentester" in second_bio, "Selecting another player replaces the profile content")
    ok(second_bio != first_bio, "Each player View action returns distinct profile content")
    ok(page.url == dashboard_url, "Second AJAX interaction also preserves the dashboard URL")
    shot(page, "altered-profile-celesian.png")

    page.locator(".logout-form button").click()
    page.wait_for_url("**/login")
    ok(page.locator(".login-panel").is_visible(), "Logout returns the browser to the public login page")

    print("[5/5] Browser diagnostics and review artifacts", flush=True)
    ok(not PAGE_ERRORS, "No uncaught browser JavaScript errors")
    ok(not HTTP_ERRORS, "No same-origin browser request returned an HTTP error")
    report = [
        "Altered desktop Chromium G3.5 review",
        "Viewports: 580x486 auth and 704x584 dashboard (original desktop screenshot dimensions; no mobile layout)",
        "Reference: public HTB Altered UHC login, reset and dashboard screenshots/writeups",
        "Scope: authentication UI, reset flow, dashboard rows, AJAX profile interaction, logout",
        "",
        *["PASS: " + item for item in CHECKS],
        "",
        "Checks: " + str(len(CHECKS)),
        "Page errors: " + str(len(PAGE_ERRORS)),
        "HTTP errors: " + str(len(HTTP_ERRORS)),
        "Result: PASS",
    ]
    (OUT / "altered-browser-review.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("ALTERED_DESKTOP_CHROMIUM_G35=PASS checks=" + str(len(CHECKS)), flush=True)

    context.close()
    browser.close()

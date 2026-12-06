#!/usr/bin/env python3
"""Desktop Chromium acceptance for Delivery's landing, osTicket and Mattermost UI."""
import os
import re
from pathlib import Path
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright

LANDING = os.environ.get("DELIVERY_LANDING_URL", "http://delivery.trytopwn.test").rstrip("/")
HELPDESK = os.environ.get("DELIVERY_HELPDESK_URL", "http://helpdesk.delivery.trytopwn.test").rstrip("/")
MATTERMOST = os.environ.get("DELIVERY_MATTERMOST_URL", "http://delivery.trytopwn.test:8065").rstrip("/")
TICKET_NUMBER = os.environ["DELIVERY_TICKET_NUMBER"]
TICKET_EMAIL = os.environ["DELIVERY_TICKET_EMAIL"]
MATTERMOST_USERNAME = os.environ["DELIVERY_MATTERMOST_USERNAME"]
MATTERMOST_PASSWORD = os.environ.get("DELIVERY_MATTERMOST_PASSWORD", "E2E-Player-Password-2026!")
WEB_FLAG = os.environ["DELIVERY_WEB_FLAG"]
ARTIFACTS = Path("artifacts")
ARTIFACTS.mkdir(exist_ok=True)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def check_stylesheets(page, base, minimum=1):
    links = page.locator('link[rel~="stylesheet"][href]').evaluate_all(
        "(nodes) => nodes.map(node => node.href)"
    )
    require(len(links) >= minimum, "Page does not reference its expected stylesheets")
    checked = 0
    for url in links:
        if not url.startswith(base):
            continue
        response = page.request.get(url, timeout=20000)
        if response.status == 200 and "text/css" in response.headers.get("content-type", "").lower():
            checked += 1
    require(checked >= minimum, "Local stylesheet assets did not load as CSS")


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = context.new_page()
    page_errors = []
    browser_console_errors = []
    failed_requests = []
    css_responses = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    page.on("console", lambda message: browser_console_errors.append(message.text)
            if message.type == "error" else None)
    page.on("requestfailed", lambda request: failed_requests.append(
        request.url + " :: " + (request.failure or "unknown failure")))
    page.on("response", lambda response: css_responses.append(response.url)
            if response.request.resource_type == "stylesheet" and response.status == 200 else None)

    try:
        # Public landing and real navigation destinations.
        response = page.goto(LANDING + "/", wait_until="domcontentloaded", timeout=30000)
        require(response is not None and response.status == 200, "Delivery landing page did not load")
        require(page.title() == "Delivery | Logistics and Support", "Landing page title is incorrect")
        require(page.get_by_role("heading", name="Moving your business forward.").is_visible(),
                "Landing page heading is missing")
        require(page.get_by_role("link", name="Visit HelpDesk").get_attribute("href") ==
                "http://helpdesk.delivery.trytopwn.test/", "HelpDesk navigation is incorrect")
        require(page.get_by_role("link", name="Open Team Workspace").get_attribute("href") ==
                "http://delivery.trytopwn.test:8065/", "Mattermost navigation is incorrect")
        require(page.get_by_role("link", name="Check Ticket Status").get_attribute("href") ==
                "http://helpdesk.delivery.trytopwn.test/view.php", "Ticket status navigation is incorrect")
        require(page.locator('a[href="#"]').count() == 0, "Landing page contains a dead placeholder link")
        page.screenshot(path=str(ARTIFACTS / "delivery-landing-desktop.png"), full_page=True)

        # Genuine osTicket guest form, local styles and ticket-status workflow.
        page.get_by_role("link", name="Visit HelpDesk").click()
        require(page.url.startswith(HELPDESK), "HelpDesk link did not open the HelpDesk host")
        page.goto(HELPDESK + "/open.php", wait_until="domcontentloaded", timeout=30000)
        require(page.locator("form#ticketForm").count() == 1, "Guest ticket form is missing")
        require(page.locator("form#ticketForm input, form#ticketForm textarea, form#ticketForm select").count() >= 5,
                "Guest ticket form fields are incomplete")
        check_stylesheets(page, HELPDESK, minimum=1)
        page.screenshot(path=str(ARTIFACTS / "delivery-helpdesk-guest-form-desktop.png"), full_page=True)

        # Keep the separate native account sign-in and registration surfaces
        # covered without inventing a mailbox confirmation flow for this Lab.
        page.goto(HELPDESK + "/login.php", wait_until="domcontentloaded", timeout=30000)
        require(page.locator("form#clientLogin").count() == 1,
                "osTicket account login form is missing")
        require(page.locator("#username").count() == 1 and page.locator("#passwd").count() == 1,
                "osTicket account login fields are missing")
        page.screenshot(path=str(ARTIFACTS / "delivery-helpdesk-login-desktop.png"), full_page=True)
        page.get_by_role("link", name=re.compile("create an account", re.I)).click()
        page.wait_for_url(re.compile(r".*/account\.php.*"), timeout=15000)
        registration = page.locator('form:has(input[type="password"])')
        require(registration.count() == 1, "osTicket account registration form is missing")
        require(registration.locator('input[type="password"]').count() == 2,
                "osTicket registration password confirmation fields are missing")
        require(registration.locator('input[type="email"], input[name*="email"], input[id*="email"]').count() >= 1,
                "osTicket registration email field is missing")
        page.screenshot(path=str(ARTIFACTS / "delivery-helpdesk-registration-desktop.png"), full_page=True)

        # The landing page's Check Ticket Status CTA must enter osTicket's
        # public guest access form, not the authenticated tickets.php route.
        page.goto(LANDING + "/", wait_until="domcontentloaded", timeout=30000)
        page.get_by_role("link", name="Check Ticket Status", exact=True).click()
        require(page.url == HELPDESK + "/view.php", "Landing Check Ticket Status CTA did not open the guest access form")
        status_form = page.locator("form#clientLogin")
        require(status_form.count() == 1, "osTicket Check Ticket Status form is missing")
        require(status_form.locator("#email, input[name='lemail']").count() == 1,
                "Ticket email field is missing")
        require(status_form.locator("#ticketno, input[name='lticket']").count() == 1,
                "Ticket number field is missing")
        page.screenshot(path=str(ARTIFACTS / "delivery-helpdesk-ticket-status-desktop.png"), full_page=True)

        status_form.locator("#email, input[name='lemail']").fill(TICKET_EMAIL)
        status_form.locator("#ticketno, input[name='lticket']").fill(TICKET_NUMBER)
        status_form.locator('input[type="submit"], button[type="submit"]').first.click()
        page.wait_for_url(re.compile(r".*/tickets\.php.*"), timeout=20000)
        page.locator("#ticketInfo h1 b").get_by_text("Delivery E2E support request", exact=True).wait_for(timeout=20000)
        page.get_by_text("Please confirm the delivery status for reference E2E-2026.", exact=False).wait_for(timeout=15000)
        require("do_verify_email" in page.content(),
                "The real Mattermost verification email is not visible in the ticket thread")
        page.screenshot(path=str(ARTIFACTS / "delivery-helpdesk-ticket-thread-desktop.png"), full_page=True)

        # A different contact email must not be able to open the same ticket.
        wrong_context = browser.new_context(viewport={"width": 1440, "height": 1000})
        wrong_page = wrong_context.new_page()
        wrong_page.goto(HELPDESK + "/view.php", wait_until="domcontentloaded", timeout=30000)
        wrong_form = wrong_page.locator("form#clientLogin")
        wrong_form.locator("#email, input[name='lemail']").fill("not-the-ticket-owner@example.net")
        wrong_form.locator("#ticketno, input[name='lticket']").fill(TICKET_NUMBER)
        wrong_form.locator('input[type="submit"], button[type="submit"]').first.click()
        wrong_page.wait_for_load_state("domcontentloaded")
        wrong_body = wrong_page.locator("body").inner_text()
        require("Delivery E2E support request" not in wrong_body and
                "do_verify_email" not in wrong_page.content(),
                "osTicket exposed the ticket thread to the wrong contact email")
        wrong_page.close()
        wrong_context.close()

        # Sign in through Mattermost's genuine web login and inspect the
        # actual Delivery/Internal channel, not only its REST API.
        # Mattermost 5.30 serves its web app at the site root and at /login.
        # Prefer the root route, then try the explicit login route if needed.
        response = page.goto(MATTERMOST + "/", wait_until="networkidle", timeout=45000)
        require(response is not None and response.status == 200, "Mattermost web app did not load")
        page.screenshot(path=str(ARTIFACTS / "delivery-mattermost-root-desktop.png"), full_page=True)
        # Mattermost 5.30.0 uses the original #loginId/#loginPassword
        # selectors (the newer input_loginId IDs belong to later releases).
        login_id = page.locator("#loginId, #input_loginId, input[name='login_id']")
        password = page.locator("#loginPassword, #input_password-input, #input_password, input[name='password']")
        if login_id.count() == 0 or not login_id.is_visible():
            response = page.goto(MATTERMOST + "/login", wait_until="networkidle", timeout=45000)
            require(response is not None and response.status == 200, "Mattermost login route did not load")
        page.screenshot(path=str(ARTIFACTS / "delivery-mattermost-login-desktop.png"), full_page=True)
        try:
            login_id.wait_for(state="visible", timeout=20000)
            password.wait_for(state="visible", timeout=20000)
        except Exception:
            debug = (
                "URL: " + page.url + "\\nTITLE: " + page.title() + "\\nBODY:\\n" +
                page.locator("body").inner_text()[:5000] +
                "\\nCONSOLE ERRORS:\\n" + "\\n".join(browser_console_errors[-30:]) +
                "\\nFAILED REQUESTS:\\n" + "\\n".join(failed_requests[-30:])
            )
            (ARTIFACTS / "mattermost-login-debug.txt").write_text(debug, encoding="utf-8")
            raise
        login_id.fill(MATTERMOST_USERNAME)
        password.fill(MATTERMOST_PASSWORD)
        page.get_by_role("button", name=re.compile("^sign in$", re.I)).click()
        # Mattermost 5.30 may send a newly signed-in user to /select_team
        # before they open their team. Both are authenticated post-login states.
        # Use a URL wait rather than page.evaluate so the target's CSP remains intact.
        page.wait_for_url(re.compile(r".*/(select_team|channels/.*)"), timeout=30000)
        if page.url.endswith("/select_team"):
            page.screenshot(path=str(ARTIFACTS / "delivery-mattermost-select-team-desktop.png"),
                            full_page=True)
            require(page.get_by_text("Back", exact=True).count() > 0 or
                    page.get_by_text("Teams you can join", exact=False).count() > 0,
                    "Mattermost post-login team selection page is incomplete")

        response = page.goto(MATTERMOST + "/delivery/channels/internal",
                             wait_until="domcontentloaded", timeout=30000)
        require(response is not None and response.status == 200, "Mattermost Internal channel route did not load")
        # A first-time Mattermost session opens its native onboarding tour.
        # Dismiss it through the real Skip Tutorial control before inspecting posts.
        page.get_by_text("Skip Tutorial", exact=True).wait_for(timeout=30000)
        page.screenshot(path=str(ARTIFACTS / "delivery-mattermost-onboarding-desktop.png"),
                        full_page=True)
        page.get_by_text("Skip Tutorial", exact=True).click()
        try:
            page.get_by_text(WEB_FLAG, exact=False).wait_for(timeout=30000)
        except Exception:
            debug = (
                "URL: " + page.url + "\\nTITLE: " + page.title() + "\\nBODY:\\n" +
                page.locator("body").inner_text()[:5000]
            )
            (ARTIFACTS / "mattermost-channel-debug.txt").write_text(debug, encoding="utf-8")
            raise
        body = page.locator("body").inner_text()
        require("Internal" in body, "Mattermost channel heading is missing")
        require("Password hygiene reminder:" in body, "Mattermost channel business message is missing")
        require(css_responses, "Mattermost did not load any successful stylesheet assets")
        page.screenshot(path=str(ARTIFACTS / "delivery-mattermost-internal-desktop.png"), full_page=True)

        require(not page_errors, "Uncaught browser errors: " + "; ".join(page_errors))
        print("PASS: desktop landing navigation, osTicket guest/status/thread UI, ticket-email access control, Mattermost web login, Internal channel and local stylesheet delivery")
    finally:
        browser.close()

#!/usr/bin/env python3
"""Desktop Chromium acceptance for BoardLight's public site and authentic Dolibarr CRM."""
import os
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

PUBLIC = os.environ.get("BOARDLIGHT_BASE_PUBLIC", "http://127.0.0.1:18080").rstrip("/")
CRM = None
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin")
ARTIFACTS = Path("artifacts")
ARTIFACTS.mkdir(exist_ok=True)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = context.new_page()
    page_errors = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))

    try:
        # Public company site: real routes, nav, CTA links and contact persistence.
        response = page.goto(PUBLIC + "/index.php", wait_until="networkidle", timeout=30000)
        require(response is not None and response.status == 200, "Public homepage did not load")
        require(page.title() == "Cybersecurity Solutions | BoardLight", "Homepage title is missing")
        require(page.get_by_role("heading", name="Defending what matters to your business.").is_visible(),
                "Homepage hero heading is missing")
        require(page.locator('link[rel="stylesheet"][href="/assets/style.css"]').count() == 1,
                "Local public stylesheet is not linked")
        css = page.request.get(PUBLIC + "/assets/style.css")
        require(css.status == 200 and len(css.body()) > 1000, "Local public stylesheet did not load")

        nav = page.get_by_role("navigation", name="Main menu")
        expected_nav = {
            "Home": "/index.php",
            "About Us": "/about.php",
            "What We Do": "/do.php",
            "Contact": "/contact.php",
        }
        for label, href in expected_nav.items():
            require(nav.get_by_role("link", name=label, exact=True).get_attribute("href") == href,
                    f"Public navigation link is incorrect: {label}")
        require(page.locator('a[href="#"]').count() == 0, "Public site contains a dead placeholder link")
        page.screenshot(path=str(ARTIFACTS / "boardlight-home-desktop.png"), full_page=True)

        page.get_by_role("link", name="About Us", exact=True).click()
        require(page.url.endswith("/about.php"), "About navigation failed")
        require(page.title() == "About | BoardLight", "About page title is missing")
        require(page.get_by_role("heading", name="Focused on the long game.").is_visible(),
                "About page content is missing")
        page.screenshot(path=str(ARTIFACTS / "boardlight-about-desktop.png"), full_page=True)

        page.get_by_role("link", name="What We Do", exact=True).click()
        require(page.url.endswith("/do.php"), "Services navigation failed")
        require(page.title() == "Services | BoardLight", "Services page title is missing")
        for anchor in ("assessments", "managed", "advisory"):
            section = page.locator("#" + anchor)
            require(section.count() == 1, f"Service section #{anchor} is missing")
            require(section.get_by_role("heading").count() == 1, f"Service heading #{anchor} is missing")
        # The "Learn more" service cards live on the homepage; follow the
        # real homepage CTA into the matching section on the services page.
        page.goto(PUBLIC + "/index.php", wait_until="networkidle", timeout=30000)
        page.get_by_role("link", name="Learn more").first.click()
        require(page.url.endswith("/do.php#assessments"), "Service card anchor is broken")
        require(page.locator("#assessments").is_visible(), "Service card anchor did not scroll to its section")
        page.screenshot(path=str(ARTIFACTS / "boardlight-services-desktop.png"), full_page=True)

        page.get_by_role("link", name="Contact", exact=True).click()
        require(page.url.endswith("/contact.php"), "Contact navigation failed")
        require(page.title() == "Contact | BoardLight", "Contact page title is missing")
        contact_details = page.locator(".contact-note").inner_text()
        domain_match = re.search(r"info@([a-z0-9.-]+)", contact_details, re.I)
        require(domain_match is not None, "Public contact page did not disclose the company domain")
        crm_host = "crm." + domain_match.group(1).lower()
        require(page.locator('a[href*="crm."]').count() == 0,
                "Public navigation should not directly disclose the CRM vhost")
        CRM = "http://" + crm_host
        form = page.locator('form[action="/contact.php"]')
        require(form.count() == 1, "Contact form is missing")
        for field in ("name", "email", "message"):
            require(form.locator("#" + field).count() == 1, f"Contact field {field} is missing")

        # Exercise server-side validation, not only browser-native required fields.
        form.evaluate("(node) => { node.noValidate = true; }")
        page.locator("#name").fill("Browser Review")
        page.locator("#email").fill("review@example.test")
        page.locator("#message").fill("too short")
        with page.expect_response(
            lambda item: item.url.endswith("/contact.php") and item.request.method == "POST"
        ) as invalid_response:
            form.locator('button[type="submit"]').click()
        require(invalid_response.value.status == 422, "Invalid contact form did not return HTTP 422")
        require(page.get_by_role("alert").is_visible(), "Invalid contact form feedback is missing")
        require("between 10 and 2000 characters" in page.get_by_role("alert").inner_text(),
                "Invalid contact message feedback is unclear")

        page.locator("#name").fill("Desktop Browser Review")
        page.locator("#email").fill("browser-review@example.test")
        page.locator("#message").fill("Please contact us about a security assessment.")
        with page.expect_response(
            lambda item: item.url.endswith("/contact.php") and item.request.method == "POST"
        ) as valid_response:
            form.locator('button[type="submit"]').click()
        require(valid_response.value.status == 200, "Valid contact inquiry did not complete")
        require(page.get_by_role("status").get_by_text("Your inquiry has been saved for review.").is_visible(),
                "Contact success message is missing")
        require("External email delivery is not configured." in page.locator(".fine-print").inner_text(),
                "Contact page must not imply that email was sent")
        page.screenshot(path=str(ARTIFACTS / "boardlight-contact-desktop.png"), full_page=True)

        # Hidden CRM is a separate host, not a broken or fake public-nav link.
        response = page.goto(CRM + "/", wait_until="networkidle", timeout=30000)
        require(response is not None and response.status == 200, "CRM login page did not load")
        login = page.locator("form#login")
        require(login.count() == 1, "Authentic Dolibarr login form is missing")
        require(page.locator("#username").is_visible() and page.locator("#password").is_visible(),
                "Dolibarr username/password fields are missing")
        page.screenshot(path=str(ARTIFACTS / "boardlight-crm-login-desktop.png"), full_page=True)

        page.locator("#username").fill("admin")
        page.locator("#password").fill(ADMIN_PASSWORD)
        with page.expect_response(
            lambda item: item.request.method == "POST" and "index.php" in item.url
        ) as login_response:
            login.locator('input[type="submit"]').click()
        require(login_response.value.status in (200, 302, 303), "Dolibarr login POST did not complete")
        page.wait_for_load_state("networkidle")
        require(page.locator("form#login").count() == 0, "Dolibarr login did not establish a session")
        require("Login" not in page.title(), "Dolibarr login page is still displayed")
        require(page.locator("body").inner_text().strip(), "Dolibarr dashboard is blank")
        page.screenshot(path=str(ARTIFACTS / "boardlight-crm-dashboard-desktop.png"), full_page=True)

        crm_routes = [
            ("/societe/list.php", "Northwind Fabrication", "Customers"),
            ("/product/list.php", "BL-100", "Products"),
            ("/commande/list.php", "Northwind Fabrication", "Orders"),
            ("/compta/facture/list.php", "Northwind Fabrication", "Invoices"),
        ]
        for route, expected, label in crm_routes:
            response = page.goto(CRM + route, wait_until="networkidle", timeout=30000)
            require(response is not None and response.status == 200, f"Dolibarr {label} page did not load")
            require(page.locator("form#login").count() == 0, f"Dolibarr session was lost on {label}")
            require(expected in page.locator("body").inner_text(), f"Seeded {label} fixture is not visible")
            require(page.locator("body").inner_text().strip(), f"Dolibarr {label} page is blank")
            page.screenshot(path=str(ARTIFACTS / f"boardlight-crm-{label.lower()}-desktop.png"), full_page=True)

        # The native upstream Website module is the real CVE learning surface.
        response = page.goto(CRM + "/website/index.php", wait_until="networkidle", timeout=30000)
        require(response is not None and response.status == 200, "Native Dolibarr Website module did not load")
        require("Website" in page.locator("body").inner_text(), "Native Website editor page is blank")
        require(page.locator("form#login").count() == 0, "Website module lost the authenticated session")
        page.screenshot(path=str(ARTIFACTS / "boardlight-crm-website-desktop.png"), full_page=True)

        require(not page_errors, "Uncaught browser errors: " + "; ".join(page_errors))
        print("PASS: public navigation, services anchors, server-side contact validation/persistence, separate Dolibarr login, CRM business lists and native Website module")
    finally:
        browser.close()

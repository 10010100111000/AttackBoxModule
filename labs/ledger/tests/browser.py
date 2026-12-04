#!/usr/bin/env python3
"""Small desktop-browser smoke test for the real upstream Ledger pages.

This is a functional page-load check, not a product UI or responsive-design audit.
Chromium runs only in CI and is never part of the target image.
"""
import os
from playwright.sync_api import sync_playwright

BASE = os.environ.get("LEDGER_URL", "http://127.0.0.1:18000").rstrip("/")
page_errors = []
first_party_errors = []


def wait_ready(page):
    page.locator("body.page-loaded").wait_for(state="attached", timeout=5000)


def watch(page):
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    page.on(
        "response",
        lambda response: first_party_errors.append(
            f"{response.status} {response.url}"
        ) if response.url.startswith(BASE) and response.status >= 400 else None,
    )


def open_page(page, path, heading):
    response = page.goto(BASE + path, wait_until="domcontentloaded")
    assert response and response.status == 200, f"{path}: page did not load"
    wait_ready(page)
    assert page.get_by_role("heading", name=heading).is_visible(), (
        f"{path}: expected page heading {heading!r}"
    )


def login(page, email, password, destination):
    open_page(page, "/login", "Welcome Back")
    page.locator('input[name="email"]').fill(email)
    page.locator('input[name="password"]').fill(password)
    page.get_by_role("button", name="Sign In").click()
    page.wait_for_url(f"**{destination}", timeout=8000)
    wait_ready(page)


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)

        seller_context = browser.new_context(viewport={"width": 1365, "height": 900})
        seller = seller_context.new_page()
        watch(seller)

        open_page(seller, "/login", "Welcome Back")
        css = seller.locator(
            'link[rel="stylesheet"][href*="/static/css/style.css"]'
        )
        js = seller.locator('script[src*="/static/js/main.js"]')
        assert css.count() == 1 and js.count() == 1, "upstream CSS/JS references missing"
        assert seller.request.get(BASE + css.get_attribute("href")).status == 200
        assert seller.request.get(BASE + js.get_attribute("src")).status == 200
        print("Login page and upstream CSS/JS: PASS")

        login(seller, "alex@ledger.local", "ledger2026", "/seller")
        assert seller.get_by_text("Welcome back, Alex Morgan").is_visible()
        print("Seller dashboard: PASS")

        for path, heading in (
            ("/seller/products", "Product Management"),
            ("/seller/customers", "Customer Management"),
            ("/seller/invoices", "Invoice Management"),
        ):
            open_page(seller, path, heading)
            print(f"{path}: PASS")

        seller.locator('.header-nav a[href="/seller/invoices"]').click()
        seller.wait_for_url("**/seller/invoices")
        wait_ready(seller)
        seller.locator(".section-actions a").click()
        seller.wait_for_url("**/seller/invoices/create")
        wait_ready(seller)
        assert seller.get_by_role("heading", name="Create New Invoice").is_visible()
        seller.locator('button[onclick="addItem()"]').click()
        seller.locator('select[name="product_1_id"]').select_option("P001")
        assert seller.locator("#total").inner_text().strip() != "₹0.00"
        seller.locator('button[onclick="showNewCustomerForm()"]').click()
        assert seller.locator("#new-customer-form").is_visible()
        print("Invoice form controls and client-side total calculation: PASS")

        open_page(seller, "/invoice/1", "Invoice 1")
        assert seller.get_by_text("Website Maintenance").is_visible()
        assert seller.get_by_role("link", name="Download PDF").is_visible()
        print("Invoice detail and PDF download action: PASS")

        admin_context = browser.new_context(viewport={"width": 1365, "height": 900})
        admin = admin_context.new_page()
        watch(admin)
        login(admin, "admin@admin.com", "admin", "/admin")
        assert admin.get_by_role("heading", name="Admin Dashboard").is_visible()
        open_page(admin, "/admin/sellers", "Manage Sellers")
        assert admin.get_by_text("Alex Morgan").is_visible()
        open_page(admin, "/admin/sellers/S002/edit", "Edit Seller")
        print("Admin dashboard, seller list and edit page: PASS")

        seller_context.close()
        admin_context.close()
        browser.close()

    assert not page_errors, "JavaScript errors: " + "; ".join(page_errors)
    assert not first_party_errors, "First-party HTTP errors: " + "; ".join(first_party_errors)
    print("LEDGER_DESKTOP_BROWSER_SMOKE=PASS")


if __name__ == "__main__":
    main()

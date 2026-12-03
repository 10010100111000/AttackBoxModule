#!/usr/bin/env python3
"""Render and exercise the real Ledger UI in a disposable CI browser."""
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = os.environ.get("LEDGER_URL", "http://127.0.0.1:18000").rstrip("/")
OUT = Path(os.environ.get("BROWSER_ARTIFACT_DIR", "artifacts/ledger-browser"))
OUT.mkdir(parents=True, exist_ok=True)
issues, page_errors, http_errors, samples, shots = [], [], [], [], []

def wait_ready(page):
    page.locator("body.page-loaded").wait_for(state="attached", timeout=5000)
    page.wait_for_timeout(100)

def watch(page):
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    page.on("response", lambda r: http_errors.append(f"{r.status} {r.url}")
            if r.url.startswith(BASE) and r.status >= 400 else None)

def check_layout(page, name):
    m = page.evaluate("""() => {
      const n = document.querySelector('.header-nav');
      return {viewport: innerWidth, document: document.documentElement.scrollWidth,
        body: document.body.scrollWidth, navClient: n ? n.clientWidth : null,
        navScroll: n ? n.scrollWidth : null,
        backLogoOverlap: (() => {
          const back = document.querySelector('.header .back-btn');
          const logo = document.querySelector('.header .logo');
          if (!back || !logo) return false;
          const a = back.getBoundingClientRect(), b = logo.getBoundingClientRect();
          return a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top;
        })()};
    }""")
    samples.append({"page": name, **m})
    if m["document"] > m["viewport"] + 2:
        issues.append(f"{name}: document width {m['document']} exceeds viewport {m['viewport']}")
    if m["navClient"] is not None and m["navScroll"] > m["navClient"] + 4:
        issues.append(f"{name}: navigation is clipped ({m['navScroll']} > {m['navClient']})")
    if m["backLogoOverlap"]:
        issues.append(f"{name}: back button overlaps the brand logo")

def snap(page, name):
    path = OUT / f"{name}.png"
    page.screenshot(path=str(path), full_page=True, animations="disabled")
    shots.append(path.name)

def open_page(page, path, heading=None):
    response = page.goto(BASE + path, wait_until="domcontentloaded")
    assert response and response.status == 200, f"{path}: HTTP response missing or unsuccessful"
    wait_ready(page)
    if heading:
        assert page.get_by_role("heading", name=heading).is_visible(), f"{path}: missing {heading}"

def sign_in(page, email, password, destination):
    open_page(page, "/login", "Welcome Back")
    page.locator('input[name="email"]').fill(email)
    page.locator('input[name="password"]').fill(password)
    page.get_by_role("button", name="Sign In").click()
    page.wait_for_url(f"**{destination}", timeout=8000)
    wait_ready(page)

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        desktop_ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
        page = desktop_ctx.new_page()
        watch(page)
        open_page(page, "/login", "Welcome Back")
        css = page.locator('link[rel="stylesheet"][href*="/static/css/style.css"]')
        js = page.locator('script[src*="/static/js/main.js"]')
        assert css.count() == 1 and js.count() == 1
        assert page.request.get(BASE + css.get_attribute("href")).status == 200
        assert page.request.get(BASE + js.get_attribute("src")).status == 200
        snap(page, "01-login-desktop")
        sign_in(page, "alex@ledger.local", "ledger2026", "/seller")
        assert page.get_by_text("Welcome back, Alex Morgan").is_visible()
        assert page.locator(".dashboard-stats .stat-card").count() >= 6
        check_layout(page, "desktop-dashboard")
        snap(page, "02-seller-dashboard-desktop")

        page.locator('.header-nav a[href="/seller/products"]').click()
        page.wait_for_url("**/seller/products"); wait_ready(page)
        assert page.get_by_text("Website Maintenance").is_visible()
        check_layout(page, "desktop-products"); snap(page, "03-products-desktop")

        page.locator('.header-nav a[href="/seller/customers"]').click()
        page.wait_for_url("**/seller/customers"); wait_ready(page)
        assert page.get_by_text("Northwind Workshop").is_visible()
        snap(page, "04-customers-desktop")
        page.locator(".section-header button").click()
        assert page.locator("#add-customer-form").is_visible()
        page.locator("#add-customer-form").get_by_role("button", name="Cancel").click()

        page.locator('.header-nav a[href="/seller/invoices"]').click()
        page.wait_for_url("**/seller/invoices"); wait_ready(page)
        assert page.get_by_role("heading", name="Invoice Management").is_visible()
        check_layout(page, "desktop-invoices"); snap(page, "05-invoices-desktop")
        page.locator(".section-actions a").click()
        page.wait_for_url("**/seller/invoices/create"); wait_ready(page)
        assert page.get_by_role("heading", name="Create New Invoice").is_visible()
        page.locator('button[onclick="addItem()"]').click()
        page.locator('select[name="product_1_id"]').select_option("P001")
        assert page.locator("#total").inner_text().strip() != "₹0.00"
        page.locator('button[onclick="showNewCustomerForm()"]').click()
        assert page.locator("#new-customer-form").is_visible()
        check_layout(page, "desktop-invoice-create"); snap(page, "06-invoice-create-desktop")
        open_page(page, "/invoice/1", "Invoice 1")
        assert page.get_by_text("Website Maintenance").is_visible()
        snap(page, "07-invoice-detail-desktop")

        admin_ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
        admin = admin_ctx.new_page(); watch(admin)
        sign_in(admin, "admin@admin.com", "admin", "/admin")
        assert admin.get_by_role("heading", name="Admin Dashboard").is_visible()
        snap(admin, "08-admin-dashboard-desktop")
        admin.locator('.header-nav a[href="/admin/sellers"]').click()
        admin.wait_for_url("**/admin/sellers"); wait_ready(admin)
        assert admin.get_by_role("heading", name="Manage Sellers").is_visible()
        snap(admin, "09-admin-sellers-desktop")
        admin.locator('a[href="/admin/sellers/S002/edit"]').click()
        admin.wait_for_url("**/admin/sellers/S002/edit"); wait_ready(admin)
        assert admin.get_by_role("heading", name="Edit Seller").is_visible()
        snap(admin, "10-admin-edit-seller-desktop")

        mobile_ctx = browser.new_context(
            viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True
        )
        mobile = mobile_ctx.new_page(); watch(mobile)
        sign_in(mobile, "alex@ledger.local", "ledger2026", "/seller")
        check_layout(mobile, "mobile-dashboard"); snap(mobile, "11-dashboard-mobile")
        for path, heading, name in [
            ("/seller/products", "Product Management", "12-products-mobile"),
            ("/seller/customers", "Customer Management", "13-customers-mobile"),
            ("/seller/invoices", "Invoice Management", "14-invoices-mobile"),
        ]:
            open_page(mobile, path, heading); check_layout(mobile, name); snap(mobile, name)
        open_page(mobile, "/seller/invoices/create", "Create New Invoice")
        mobile.locator('button[onclick="addItem()"]').click()
        mobile.locator('select[name="product_1_id"]').select_option("P001")
        assert mobile.locator("#total").inner_text().strip() != "₹0.00"
        check_layout(mobile, "mobile-invoice-create"); snap(mobile, "15-invoice-create-mobile")

        desktop_ctx.close(); admin_ctx.close(); mobile_ctx.close(); browser.close()

    report = {"screenshots": shots, "layout_samples": samples,
              "page_errors": page_errors, "first_party_http_errors": http_errors,
              "layout_issues": issues}
    (OUT / "browser-report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    failures = []
    if page_errors: failures.append("JavaScript errors: " + "; ".join(page_errors))
    if http_errors: failures.append("First-party HTTP errors: " + "; ".join(http_errors))
    if issues: failures.append("Responsive layout issues: " + "; ".join(issues))
    if failures: raise SystemExit("\n".join(failures))
    print("LEDGER_BROWSER_RENDERING=PASS")

if __name__ == "__main__":
    main()

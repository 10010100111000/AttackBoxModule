#!/usr/bin/env python3
"""Real HTTP journey against one target; no docker exec or target filesystem access."""
import http.cookiejar
import os
import urllib.parse
import urllib.request

BASE = os.environ.get("LEDGER_URL", "http://127.0.0.1:18000")
flags = {key: os.environ[key] for key in ("FLAG_INVOICE", "FLAG_INVENTORY", "FLAG_OFFICE")}


class Client:
    def __init__(self):
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.jar)
        )

    def request(self, path, data=None):
        body = urllib.parse.urlencode(data).encode() if data is not None else None
        req = urllib.request.Request(BASE + path, data=body)
        return self.opener.open(req, timeout=8).read().decode("utf-8", "replace")


seller = Client()
dashboard = seller.request(
    "/login", {"email": "alex@ledger.local", "password": "ledger2026"}
)
assert "Welcome back, Alex Morgan" in dashboard
print("Normal login/dashboard: PASS")

products = seller.request("/seller/products")
assert "Website Maintenance" in products and "Restricted transfer" not in products
customers = seller.request("/seller/customers")
assert "Northwind Workshop" in customers and "Quarterly reconciliation" not in customers
invoices = seller.request("/seller/invoices")
assert "Invoice Management" in invoices
assert "send_invoice_email" not in invoices and "Send Invoice via Email" not in invoices
print("Normal tenant-scoped product/customer/invoice lists: PASS")

# Stage 1: authenticated horizontal access to another seller's invoice.
invoice = seller.request("/invoice/2")
assert flags["FLAG_INVOICE"] in invoice, "cross-seller invoice detail did not render the private customer record"
assert "Quarterly reconciliation" in invoice
print("Stage invoice: PASS (authenticated cross-seller invoice read)")

# The normal invoice form only renders the current seller's own product catalogue.
form = seller.request("/seller/invoices/create")
assert "Create New Invoice" in form and "customer_id" in form
assert "Website Maintenance" in form
assert "Restricted transfer" not in form, "foreign product leaked into the seller's normal product list"

# Create a legitimate invoice first, proving the ordinary workflow works.
seller.request("/seller/invoices/create", {
    "customer_id": "C001",
    "due_date": "2030-01-01",
    "product_1_id": "P001",
    "quantity_1": "1",
    "discount_1": "0",
})
own_invoice = seller.request("/invoice/3")
assert "Website Maintenance" in own_invoice
assert "Northwind Workshop" in own_invoice
with seller.opener.open(BASE + "/invoice/3/pdf", timeout=8) as response:
    pdf = response.read()
    assert response.headers.get_content_type() == "application/pdf"
assert pdf.startswith(b"%PDF-")
print("Normal invoice creation and owner-scoped PDF download: PASS")

# Stage 2: tamper with the product reference in that same business workflow.
seller.request("/seller/invoices/create", {
    "customer_id": "C001",
    "due_date": "2030-01-01",
    "product_1_id": "P003",
    "quantity_1": "1",
    "discount_1": "0",
})
foreign_invoice = seller.request("/invoice/4")
assert flags["FLAG_INVENTORY"] in foreign_invoice, "foreign product reference did not render the restricted product record"
print("Stage inventory: PASS (invoice accepted a foreign seller product ID)")

# Stage 3: an authenticated seller reaches an administrator-only directory.
office = seller.request("/admin/sellers")
assert "Manage Sellers" in office
assert flags["FLAG_OFFICE"] in office, "seller directory did not render the confidential office record"
print("Stage office: PASS (seller role accessed the authenticated admin directory)")

# The admin edit endpoint still enforces the role boundary.
blocked_edit = seller.request("/admin/sellers/S002/edit")
assert "Welcome Back" in blocked_edit or "Sign In" in blocked_edit
admin = Client()
admin_dashboard = admin.request(
    "/login", {"email": "admin@admin.com", "password": "admin"}
)
assert "Admin Dashboard" in admin_dashboard
assert "Edit Seller" in admin.request("/admin/sellers/S002/edit")
print("Admin authorization controls: PASS (seller blocked; admin allowed)")

# The SMTP-free registration adaptation keeps new seller onboarding usable.
new_seller = Client()
register_page = new_seller.request("/register")
assert "Create Seller Account" in register_page
registered = new_seller.request("/register", {
    "name": "E2E Seller",
    "email": "ledger-e2e@example.test",
    "phone": "555010204",
    "address": "E2E Test Address",
    "password": "e2e-local-password",
    "role": "seller",
})
assert "Welcome back, E2E Seller" in registered
print("Normal seller registration: PASS")
print("LEDGER_STAGED_E2E=PASS")

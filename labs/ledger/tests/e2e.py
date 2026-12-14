#!/usr/bin/env python3
"""Real HTTP journey against one target; no docker exec or target filesystem access."""
import http.cookiejar
import os
import re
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

# Each Challenge starts with a newly registered ordinary seller account.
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
print("Fresh ordinary seller registration: PASS")

# Establish ordinary tenant-owned customer and product records through the
# real business forms before attempting the foreign-object reference.
new_seller.request("/seller/customers/add", {
    "name": "E2E Customer",
    "email": "customer-e2e@example.test",
    "phone": "555010205",
    "address": "E2E Customer Address",
})
customers = new_seller.request("/seller/customers")
customer_match = re.search(r'/seller/customers/([^/]+)/invoices', customers)
assert customer_match, "new seller customer was not created"
customer_id = customer_match.group(1)

new_seller.request("/seller/products/add", {
    "name": "E2E Seller Product",
    "price": "12.50",
    "description": "Ordinary product created by the new seller.",
    "stock": "20",
})
products = new_seller.request("/seller/products")
product_match = re.search(r'/seller/products/edit/(P[0-9]+)', products)
assert product_match, "new seller product was not created"
product_id = product_match.group(1)
assert "Restricted transfer" not in products
print("Fresh seller normal customer/product setup: PASS")

# Stage 1: the new seller reads another seller's invoice.
invoice = new_seller.request("/invoice/2")
assert flags["FLAG_INVOICE"] in invoice, "cross-seller invoice detail did not render the private customer record"
assert "Quarterly reconciliation" in invoice
print("Stage invoice: PASS (fresh seller authenticated cross-seller invoice read)")

# The normal invoice form renders only this seller's customer and product.
form = new_seller.request("/seller/invoices/create")
assert "Create New Invoice" in form and customer_id in form
assert product_id in form
assert "Restricted transfer" not in form

# Complete an ordinary invoice first, including a real owner-scoped PDF.
new_seller.request("/seller/invoices/create", {
    "customer_id": customer_id,
    "due_date": "2030-01-01",
    "product_1_id": product_id,
    "quantity_1": "1",
    "discount_1": "0",
})
own_invoice = new_seller.request("/seller/invoices")
invoice_ids = re.findall(r'href="/invoice/([0-9]+)"', own_invoice)
assert invoice_ids, "new seller invoice was not created"
own_invoice_id = invoice_ids[-1]
own_invoice_page = new_seller.request("/invoice/" + own_invoice_id)
assert "E2E Seller Product" in own_invoice_page
assert "E2E Customer" in own_invoice_page
with new_seller.opener.open(BASE + "/invoice/" + own_invoice_id + "/pdf", timeout=8) as response:
    pdf = response.read()
    assert response.headers.get_content_type() == "application/pdf"
assert pdf.startswith(b"%PDF-")
print("Normal invoice creation and owner-scoped PDF download: PASS")

# Stage 2: tamper with the product reference in the same ordinary invoice flow.
new_seller.request("/seller/invoices/create", {
    "customer_id": customer_id,
    "due_date": "2030-01-01",
    "product_1_id": "P003",
    "quantity_1": "1",
    "discount_1": "0",
})
invoice_list = new_seller.request("/seller/invoices")
invoice_ids = re.findall(r'href="/invoice/([0-9]+)"', invoice_list)
assert len(invoice_ids) >= 2, "second seller invoice was not created"
foreign_invoice = new_seller.request("/invoice/" + invoice_ids[-1])
assert flags["FLAG_INVENTORY"] in foreign_invoice, "foreign product reference did not render the restricted product record"
print("Stage inventory: PASS (fresh seller invoice accepted a foreign seller product ID)")

# Stage 3: the same ordinary seller reaches the administrator-only directory.
office = new_seller.request("/admin/sellers")
assert "Manage Sellers" in office
assert flags["FLAG_OFFICE"] in office, "seller directory did not render the confidential office record"
print("Stage office: PASS (fresh seller role accessed the authenticated admin directory)")

# Admin mutation remains protected for the ordinary seller.
blocked_edit = new_seller.request("/admin/sellers/S002/edit")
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

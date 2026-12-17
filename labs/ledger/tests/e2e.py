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

def register_seller(name, email):
    client = Client()
    page = client.request("/register")
    assert "Create Seller Account" in page
    response = client.request("/register", {
        "name": name,
        "email": email,
        "phone": "555010204",
        "address": "E2E Test Address",
        "password": "e2e-local-password",
        "role": "seller",
    })
    assert "Welcome back, " + name in response
    return client


# Stage 1: a brand-new seller reads another seller's invoice.
invoice_seller = register_seller(
    "Archive E2E Seller", "ledger-archive-e2e@example.test"
)
invoice = invoice_seller.request("/invoice/2")
assert flags["FLAG_INVOICE"] in invoice, "cross-seller invoice detail did not render the private customer record"
assert "Quarterly reconciliation" in invoice
print("Stage invoice: PASS (fresh seller account, authenticated cross-seller invoice read)")

# Stage 2: a different brand-new seller performs normal setup and tampers with
# the product reference in the ordinary invoice workflow.
inventory_seller = register_seller(
    "Inventory E2E Seller", "ledger-inventory-e2e@example.test"
)
invoice = inventory_seller.request("/invoice/2")
assert flags["FLAG_INVOICE"] in invoice, "Stock Transfer seller could not retrieve the historical invoice Flag"
inventory_seller.request("/seller/customers/add", {
    "name": "Inventory E2E Customer",
    "email": "ledger-customer-e2e@example.test",
    "phone": "555010205",
    "address": "E2E Customer Address",
})
customers = inventory_seller.request("/seller/customers")
customer_match = re.search(r'/seller/customers/([^/]+)/invoices', customers)
assert customer_match, "new seller customer was not created"
customer_id = customer_match.group(1)

inventory_seller.request("/seller/products/add", {
    "name": "Inventory E2E Product",
    "price": "12.50",
    "description": "Ordinary product created by the new seller.",
    "stock": "20",
})
products = inventory_seller.request("/seller/products")
product_match = re.search(r'/seller/products/edit/(P[0-9]+)', products)
assert product_match, "new seller product was not created"
product_id = product_match.group(1)
assert "Restricted transfer" not in products

form = inventory_seller.request("/seller/invoices/create")
assert "Create New Invoice" in form and customer_id in form and product_id in form
assert "Restricted transfer" not in form

inventory_seller.request("/seller/invoices/create", {
    "customer_id": customer_id,
    "due_date": "2030-01-01",
    "product_1_id": product_id,
    "quantity_1": "1",
    "discount_1": "0",
})
own_invoices = inventory_seller.request("/seller/invoices")
invoice_ids = re.findall(r'href="/invoice/([0-9]+)"', own_invoices)
assert invoice_ids, "new seller's ordinary invoice was not created"
own_invoice_id = invoice_ids[-1]
own_invoice_page = inventory_seller.request("/invoice/" + invoice_ids[-1])
assert "Inventory E2E Product" in own_invoice_page
assert "Inventory E2E Customer" in own_invoice_page
with inventory_seller.opener.open(BASE + "/invoice/" + own_invoice_id + "/pdf", timeout=8) as response:
    pdf = response.read()
    assert response.headers.get_content_type() == "application/pdf"
assert pdf.startswith(b"%PDF-")
print("Normal invoice creation and owner-scoped PDF download: PASS")

inventory_seller.request("/seller/invoices/create", {
    "customer_id": customer_id,
    "due_date": "2030-01-01",
    "product_1_id": "P003",
    "quantity_1": "1",
    "discount_1": "0",
})
foreign_invoices = inventory_seller.request("/seller/invoices")
invoice_ids = re.findall(r'href="/invoice/([0-9]+)"', foreign_invoices)
assert len(invoice_ids) >= 2, "second seller invoice was not created"
foreign_invoice_id = max(invoice_ids, key=int)
assert foreign_invoice_id != own_invoice_id, "foreign product invoice was not created"
foreign_invoice = inventory_seller.request("/invoice/" + foreign_invoice_id)
assert flags["FLAG_INVENTORY"] in foreign_invoice, "foreign product reference did not render the restricted product record"
print("Stage inventory: PASS (separate fresh seller accepted a foreign seller product ID)")

# Stage 3: a third new seller independently reaches the authenticated
# administrator directory; it does not reuse either previous test session.
office_seller = register_seller(
    "Office E2E Seller", "ledger-office-e2e@example.test"
)
office_invoice = office_seller.request("/invoice/2")
assert flags["FLAG_INVOICE"] in office_invoice, "Office Directory seller could not retrieve the historical invoice Flag"
office_seller.request("/seller/customers/add", {
    "name": "Office E2E Customer",
    "email": "ledger-office-customer-e2e@example.test",
    "phone": "555010206",
    "address": "Office E2E Customer Address",
})
office_customers = office_seller.request("/seller/customers")
office_customer_match = re.search(r'/seller/customers/([^/]+)/invoices', office_customers)
assert office_customer_match, "office seller customer was not created"
office_customer_id = office_customer_match.group(1)
office_seller.request("/seller/invoices/create", {
    "customer_id": office_customer_id,
    "due_date": "2030-01-01",
    "product_1_id": "P003",
    "quantity_1": "1",
    "discount_1": "0",
})
office_invoices = office_seller.request("/seller/invoices")
office_invoice_ids = re.findall(r'href="/invoice/([0-9]+)"', office_invoices)
assert office_invoice_ids, "office seller's foreign-product invoice was not created"
office_foreign_invoice = office_seller.request("/invoice/" + max(office_invoice_ids, key=int))
assert flags["FLAG_INVENTORY"] in office_foreign_invoice, "Office Directory seller could not retrieve the restricted product Flag"
office = office_seller.request("/admin/sellers")
assert "Manage Sellers" in office
assert flags["FLAG_OFFICE"] in office, "seller directory did not render the confidential office record"
print("Stage office: PASS (one fresh seller retrieved invoice, inventory and office Flags)")

blocked_edit = office_seller.request("/admin/sellers/S002/edit")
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

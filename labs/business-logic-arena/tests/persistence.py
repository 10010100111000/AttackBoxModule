#!/usr/bin/env python3
"""Verify ordinary account, order, entitlement and ledger data after container restart."""
import http.cookiejar, os, re, urllib.parse, urllib.request

BASE = os.environ.get("MARKETHUB_URL", "http://127.0.0.1:18000")
HOST = "market.ttp.test"
jar = http.cookiejar.CookieJar()
client = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def get(path):
    req = urllib.request.Request(BASE + path, headers={"Host": HOST})
    with client.open(req, timeout=15) as response:
        return response.read().decode("utf-8", "replace")


def post(path, data):
    body = get("/login")
    token = re.search(r'name="csrf_token" value="([^"]+)"', body).group(1)
    values = dict(data)
    values["csrf_token"] = token
    req = urllib.request.Request(BASE + path, data=urllib.parse.urlencode(values).encode(),
                                 headers={"Host": HOST})
    with client.open(req, timeout=15) as response:
        return response.read().decode("utf-8", "replace")


post("/login", {"email": "mira@markethub.test", "password": "market2026"})
orders = get("/orders")
assert "Your orders" in orders and 'href="/orders/1"' in orders and 'href="/orders/2"' in orders
assert "$60,000.00" in get("/billing")
assert "Gift card redemption MARKET-GIFT-25-2026" in get("/wallet")
assert "Archive reference:" in get("/articles/studio-vault-collection")
print("Restart persistence: account, orders, entitlements, fee credits and wallet ledger: PASS")

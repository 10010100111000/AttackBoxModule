#!/usr/bin/env python3
"""Verify restaurant order and loyalty records survive target restart."""
import http.cookiejar, os, re, urllib.parse, urllib.request

BASE = os.environ.get("RESTAURANT_URL", "http://127.0.0.1:18000")
HOST = "dine.ttp.test"
FLAGS = {
    "fractional": os.environ["FLAG_RESTAURANT_FRACTIONAL"],
    "modifiers": os.environ["FLAG_RESTAURANT_MODIFIERS"],
    "loyalty": os.environ["FLAG_RESTAURANT_LOYALTY"],
}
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
    req = urllib.request.Request(BASE + path, data=urllib.parse.urlencode(values, doseq=True).encode(),
                                 headers={"Host": HOST})
    with client.open(req, timeout=15) as response:
        return response.read().decode("utf-8", "replace")


post("/login", {"email": "sam@marketkitchen.test", "password": "kitchen2026"})
orders = get("/orders")
assert all(f'href="/orders/{number}"' in orders for number in ("1", "2", "3", "4"))
assert FLAGS["fractional"] in get("/orders/1")
assert FLAGS["modifiers"] in get("/orders/2")
assert "pending" in get("/orders/3") and FLAGS["loyalty"] in get("/rewards")
print("Restaurant restart persistence: orders, delivery notes, kitchen ticket and loyalty ledger: PASS")

#!/usr/bin/env python3
"""Independent player-side HTTP acceptance for Market Street Kitchen."""
from __future__ import annotations
import http.cookiejar, os, re, urllib.parse, urllib.request

BASE = os.environ.get("RESTAURANT_URL", "http://127.0.0.1:18000")
HOST = "dine.ttp.test"
FLAGS = {
    "fractional": os.environ["FLAG_RESTAURANT_FRACTIONAL"],
    "modifiers": os.environ["FLAG_RESTAURANT_MODIFIERS"],
    "loyalty": os.environ["FLAG_RESTAURANT_LOYALTY"],
}


class Client:
    def __init__(self):
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def get(self, path):
        req = urllib.request.Request(BASE + path, headers={"Host": HOST})
        with self.opener.open(req, timeout=15) as response:
            return response.read().decode("utf-8", "replace")

    def post(self, path, data):
        req = urllib.request.Request(BASE + path, data=urllib.parse.urlencode(data, doseq=True).encode(),
                                     headers={"Host": HOST})
        with self.opener.open(req, timeout=20) as response:
            return response.read().decode("utf-8", "replace")

    def csrf(self, path):
        body = self.get(path)
        match = re.search(r'name="csrf_token" value="([^"]+)"', body)
        assert match, f"CSRF token missing from {path}"
        return match.group(1)

    def login(self):
        token = self.csrf("/login")
        body = self.post("/login", {"csrf_token": token, "email": "sam@marketkitchen.test",
                                   "password": "kitchen2026"})
        assert "Welcome back, Sam Rivera" in body


client = Client()
assert "Fresh from our kitchen" in client.get("/")
menu = client.get("/menu")
assert "Royal Chicken Biryani" in menu and "Chef's Sharing Platter" in menu
client.login()
print("Restaurant home, menu and customer login: PASS")

token = client.csrf("/menu/royal-biryani")
client.post("/cart/add", {"csrf_token": token, "item_slug": "royal-biryani", "quantity": "0.1"})
cart = client.get("/cart")
assert "$9.90" in cart
token = client.csrf("/cart")
receipt = client.post("/checkout", {"csrf_token": token, "payment_method": "card"})
match = re.search(r'<h1>Order #(\d+)</h1>', receipt)
assert match
detail = client.get(f"/orders/{match.group(1)}")
assert "0.1" in detail and "completed" in detail and FLAGS["fractional"] in detail
print("Fractional item quantity changed the real order total and delivery record: PASS")

item_page = client.get("/menu/chefs-platter")
side_ids = re.findall(r'name="side_ids" value="(\d+)"', item_page)
assert len(side_ids) >= 3
token = client.csrf("/menu/chefs-platter")
client.post("/cart/add", {"csrf_token": token, "item_slug": "chefs-platter",
                          "quantity": "1", "side_ids": side_ids[:3]})
cart = client.get("/cart")
assert "Fries" in cart and "Cucumber Salad" in cart
token = client.csrf("/cart")
receipt = client.post("/checkout", {"csrf_token": token, "payment_method": "card"})
match = re.search(r'<h1>Order #(\d+)</h1>', receipt)
assert match
detail = client.get(f"/orders/{match.group(1)}")
assert "completed" in detail and "Fries" in detail and "Cucumber Salad" in detail and FLAGS["modifiers"] in detail
print("Server accepted extra sides beyond the menu selection limit: PASS")

token = client.csrf("/menu/grilled-chicken-bowl")
client.post("/cart/add", {"csrf_token": token, "item_slug": "grilled-chicken-bowl", "quantity": "1"})
token = client.csrf("/cart")
receipt = client.post("/checkout", {"csrf_token": token, "payment_method": "cash_on_delivery"})
match = re.search(r'<h1>Order #(\d+)</h1>', receipt)
assert match
detail = client.get(f"/orders/{match.group(1)}")
assert "processing" in detail and "pending" in detail
rewards = client.get("/rewards")
assert FLAGS["loyalty"] in rewards and "Points earned for order" in rewards
print("Unpaid cash-on-delivery order earned loyalty points before settlement: PASS")

token = client.csrf("/menu/seasonal-vegetable-bowl")
client.post("/cart/add", {"csrf_token": token, "item_slug": "seasonal-vegetable-bowl", "quantity": "1"})
token = client.csrf("/cart")
receipt = client.post("/checkout", {"csrf_token": token, "payment_method": "card", "redeem_points": "1"})
assert "$12.00" in receipt
print("Loyalty points were used as a discount on a later paid order: PASS")

other = Client()
token = other.csrf("/login")
other.post("/login", {"csrf_token": token, "email": "lee@marketkitchen.test", "password": "lee-kitchen-2026"})
assert FLAGS["fractional"] not in other.get("/orders")
assert FLAGS["loyalty"] not in other.get("/rewards")
print("Second customer cannot read another customer's orders or rewards: PASS")
print("RESTAURANT_PLAYER_HTTP_E2E=PASS")

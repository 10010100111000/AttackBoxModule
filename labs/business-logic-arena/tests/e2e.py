#!/usr/bin/env python3
"""Independent player-side HTTP acceptance for MarketHub."""
from __future__ import annotations
import http.cookiejar, os, re, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = os.environ.get("MARKETHUB_URL", "http://127.0.0.1:18000")
HOST = "market.ttp.test"
FLAGS = {
    "article": os.environ["FLAG_ARTICLE"],
    "billing": os.environ["FLAG_BILLING"],
    "gift_card": os.environ["FLAG_GIFT_CARD"],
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
        req = urllib.request.Request(BASE + path, data=urllib.parse.urlencode(data).encode(),
                                     headers={"Host": HOST})
        with self.opener.open(req, timeout=25) as response:
            return response.read().decode("utf-8", "replace")

    def csrf(self, path):
        body = self.get(path)
        match = re.search(r'name="csrf_token" value="([^"]+)"', body)
        assert match, f"CSRF token missing from {path}"
        return match.group(1)

    def login(self):
        token = self.csrf("/login")
        body = self.post("/login", {"csrf_token": token, "email": "mira@markethub.test",
                                    "password": "market2026"})
        assert "Welcome back, Mira Chen" in body


def post_redeem(cookie_header, token):
    data = urllib.parse.urlencode({"csrf_token": token, "code": "MARKET-GIFT-25-2026"}).encode()
    req = urllib.request.Request(BASE + "/wallet/redeem", data=data,
                                 headers={"Host": HOST, "Cookie": cookie_header})
    with urllib.request.urlopen(req, timeout=30) as response:
        body = response.read().decode("utf-8", "replace")
        assert "Gift card redeemed" in body
        return response.status


client = Client()
assert "Independent creator marketplace" in client.get("/")
catalog = client.get("/articles")
assert "Market Intelligence Brief" in catalog and "Studio Vault Collection" in catalog
client.login()
print("Public home, catalogue and merchant login: PASS")

token = client.csrf("/articles/market-intelligence-brief")
client.post("/cart/add", {"csrf_token": token, "article_slug": "market-intelligence-brief", "quantity": "1"})
client.post("/cart/add", {"csrf_token": token, "article_slug": "creator-strategy-review", "quantity": "1"})
cart = client.get("/cart")
assert "$110.00" in cart and "$20.00" in cart
token = client.csrf("/cart")
rejected = client.post("/checkout", {"csrf_token": token})
assert "Insufficient wallet credit" in rejected
print("Normal cart total and insufficient-funds rejection: PASS")

token = client.csrf("/cart")
client.post("/cart/update", {"csrf_token": token, "article_slug": "market-intelligence-brief", "quantity": "4"})
client.post("/cart/update", {"csrf_token": token, "article_slug": "creator-strategy-review", "quantity": "-2"})
cart = client.get("/cart")
assert "$20.00" in cart
order = client.post("/checkout", {"csrf_token": token})
assert "Order #" in order
article = client.get("/articles/market-intelligence-brief")
assert FLAGS["article"] in article
print("Semrush #771694: negative quantity changed a real order total and created an article entitlement: PASS")

billing = client.get("/billing")
assert "$20,000.00" in billing and "Accept fee discount" in billing
match = re.search(r'action="/billing/offers/(\d+)/accept"', billing)
assert match
offer_id = match.group(1)
token = client.csrf("/billing")
client.post(f"/billing/offers/{offer_id}/accept", {"csrf_token": token})
assert "$20,000.00" in client.get("/billing")
client.post(f"/billing/offers/{offer_id}/accept", {"csrf_token": token})
client.post(f"/billing/offers/{offer_id}/accept", {"csrf_token": token})
billing = client.get("/billing")
assert "$60,000.00" in billing and FLAGS["billing"] in billing
print("Stripe #1849626: replayed one-time acceptance created duplicate fee-credit rows: PASS")

wallet = client.get("/wallet")
assert "MARKET-GIFT-25-2026" in wallet and "$25.00" in wallet
token = client.csrf("/wallet/redeem")
cookie_header = "; ".join(f"{cookie.name}={cookie.value}" for cookie in client.jar)
with ThreadPoolExecutor(max_workers=7) as pool:
    statuses = list(pool.map(lambda _: post_redeem(cookie_header, token), range(7)))
assert statuses == [200] * 7
wallet = client.get("/wallet")
assert "$175.00" in wallet
assert wallet.count("Gift card redemption MARKET-GIFT-25-2026") == 7
print("Reverb #759247: one $25 gift card created seven independent wallet credits: PASS")

token = client.csrf("/articles/studio-vault-collection")
client.post("/cart/add", {"csrf_token": token, "article_slug": "studio-vault-collection", "quantity": "1"})
order = client.post("/checkout", {"csrf_token": token})
assert "Order #" in order
vault = client.get("/articles/studio-vault-collection")
assert FLAGS["gift_card"] in vault
token = client.csrf("/wallet/redeem")
again = client.post("/wallet/redeem", {"csrf_token": token, "code": "MARKET-GIFT-25-2026"})
assert "already been redeemed" in again
print("Gift-card proceeds: premium content purchased; later sequential redemption rejected: PASS")

other = Client()
token = other.csrf("/login")
other.post("/login", {"csrf_token": token, "email": "noah@market.test", "password": "noah-market-2026"})
try:
    other.get("/billing")
    raise AssertionError("buyer unexpectedly accessed merchant billing")
except urllib.error.HTTPError as error:
    assert error.code == 403
assert FLAGS["article"] not in other.get("/articles/market-intelligence-brief")
print("Negative authorization: buyer denied merchant billing and private article entitlement: PASS")
print("MARKETHUB_PLAYER_HTTP_E2E=PASS")

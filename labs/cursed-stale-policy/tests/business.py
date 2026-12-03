#!/usr/bin/env python3
"""Normal public-page navigation and asset smoke for Cursed Stale Policy."""
import os
from html.parser import HTMLParser
from urllib.parse import urljoin
from urllib.request import urlopen

BASE = os.environ.get("TARGET_URL", "http://127.0.0.1:8000").rstrip("/") + "/"


def get(path):
    with urlopen(urljoin(BASE, path), timeout=12) as response:
        return response.status, response.headers, response.read()


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.assets = []
        self.has_reference_heading = False
        self.has_empty_menu = False
        self.textareas = {}
        self.active_textarea = None

    def handle_data(self, data):
        if self.active_textarea:
            self.textareas[self.active_textarea] += data

    def handle_endtag(self, tag):
        if tag == "textarea":
            self.active_textarea = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
        if tag == "link" and attrs.get("rel") == "stylesheet" and attrs.get("href"):
            self.assets.append(attrs["href"])
        if tag == "script" and attrs.get("type") == "module" and attrs.get("src"):
            self.assets.append(attrs["src"])
        if tag == "h2" and "title" in attrs.get("class", "").split():
            self.has_reference_heading = True
        if tag == "button" and "navbar-toggler" in attrs.get("class", "").split():
            self.has_empty_menu = True
        if tag == "textarea":
            self.active_textarea = attrs.get("id")
            if self.active_textarea:
                self.textareas[self.active_textarea] = ""


status, _, home_bytes = get("/")
home = home_bytes.decode("utf-8", "replace")
assert status == 200 and "CSP Evaluator" in home
home_page = Page()
home_page.feed(home)
assert "/guidelines" in home_page.links, "Home page is missing the Guidelines link"
assert "/" in home_page.links, "Home page is missing its home link"
assert not home_page.has_empty_menu, "A non-functional mobile menu button is still rendered"
assert "Content Security Policy" in home and "Content for administrator review" in home
assert all(label in home for label in ("Sample Unsafe Policy", "Sample Safe Policy", "Check CSP", "Trigger Bot"))
assert home_page.textareas.get("xssInput", "").strip() == "", "The review editor must not prefill a working exploit payload"
assert "document.cookie" not in home, "A cookie-exfiltration payload must not be exposed in the public page"

status, _, guide_bytes = get("/guidelines")
guide = guide_bytes.decode("utf-8", "replace")
assert status == 200 and "Content Security Policy (CSP) Reference" in guide
guide_page = Page()
guide_page.feed(guide)
assert "/" in guide_page.links, "Guidelines page is missing the return-to-home link"
assert "#csp-guide" in guide_page.links, "Guidelines in-page navigation is missing"
assert guide_page.has_reference_heading, "CSP Directive Reference heading markup is malformed"
assert not guide_page.has_empty_menu, "A non-functional mobile menu button is still rendered on Guidelines"

for asset in set(home_page.assets + guide_page.assets):
    asset_status, _, body = get(asset)
    assert asset_status == 200 and len(body) > 100, f"Frontend asset failed: {asset}"
    if asset.endswith(".js"):
        assert b"fetch('/callback'" not in body, "The built public bundle must not ship a ready-made cookie callback payload"

for asset in ("/static/images/favicon.png", "/static/images/pumpkin.gif"):
    asset_status, _, body = get(asset)
    assert asset_status == 200 and len(body) > 100, f"Public image failed: {asset}"

print("PASS: home and Guidelines navigation, responsive header, guide heading, Vite assets and public images")

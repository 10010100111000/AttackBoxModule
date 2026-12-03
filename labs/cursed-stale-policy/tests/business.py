#!/usr/bin/env python3
"""Normal public-page navigation and asset smoke for Cursed Stale Policy."""
import os
import re
from urllib.parse import urljoin
from urllib.request import urlopen

BASE = os.environ.get("TARGET_URL", "http://127.0.0.1:8000").rstrip("/") + "/"


def get(path):
    with urlopen(urljoin(BASE, path), timeout=12) as response:
        return response.status, response.headers, response.read()


status, headers, home_bytes = get("/")
home = home_bytes.decode("utf-8", "replace")
assert status == 200 and "CSP Evaluator" in home
assert 'href="/guidelines"' in home
assert 'href="/" aria-label="CSP Analyser"' in home
assert 'bd-navbar-toggle' not in home and 'id="bdNavbar"' not in home

status, _, guide_bytes = get("/guidelines")
guide = guide_bytes.decode("utf-8", "replace")
assert status == 200 and "Content Security Policy (CSP) Reference" in guide
assert 'href="/" aria-label="CSP Analyser"' in guide
assert 'href="#csp-guide"' in guide
assert '<h2 class="title">CSP Directive Reference</h2>' in guide
assert 'bd-navbar-toggle' not in guide and 'id="bdNavbar"' not in guide

for page in (home, guide):
    css = re.search(r'<link rel="stylesheet" href="([^"]+\\.css)"', page)
    js = re.search(r'<script type="module" src="([^"]+\\.js)"', page)
    assert css and js, "Vite CSS/JavaScript asset references are missing"
    for asset in (css.group(1), js.group(1)):
        asset_status, _, body = get(asset)
        assert asset_status == 200 and len(body) > 100, f"Frontend asset failed: {asset}"

for asset in ("/static/images/favicon.png", "/static/images/pumpkin.gif"):
    asset_status, _, body = get(asset)
    assert asset_status == 200 and len(body) > 100, f"Public image failed: {asset}"

print("PASS: home and Guidelines navigation, responsive header, guide heading, Vite assets and public images")

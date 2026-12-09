#!/usr/bin/env python3
"""Runtime smoke checks for the Horizontall target; no exploit payloads are sent."""
from __future__ import annotations
import json
import sys
import urllib.error
import urllib.request

BASE = sys.argv[1].rstrip("/")

def get(path: str, host: str):
    req = urllib.request.Request(
        BASE + path,
        headers={"Host": host, "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            return response.status, response.read().decode(errors="replace")
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode(errors="replace")

status, body = get("/admin/init", "api-prod.horizontall.test")
if status != 200:
    raise SystemExit(f"Strapi admin init failed: HTTP {status}")
version = json.loads(body)["data"]["strapiVersion"]
if version != "3.0.0-beta.17.4":
    raise SystemExit(f"Unexpected Strapi version: {version}")

# The default public role must not gain blanket access to all content types.
# A 403 on the ungranted collection is an expected authorization boundary.
status, body = get("/users", "api-prod.horizontall.test")
if status != 403:
    raise SystemExit(f"Expected the real users-permissions route to deny anonymous enumeration, got HTTP {status}: {body[:300]}")

status, body = get("/", "horizontall.test")
if status != 200 or "horizontall" not in body.lower():
    raise SystemExit("Public landing page failed")
for anchor in ('href="#about"', 'href="#services"', 'href="#contact"'):
    if anchor not in body:
        raise SystemExit(f"Public landing page is missing navigation anchor: {anchor}")

status, script = get("/assets/app.js", "horizontall.test")
if status != 200 or "api-prod.horizontall.test" not in script:
    raise SystemExit("Public JavaScript API-discovery clue failed")
status, stylesheet = get("/assets/site.css", "horizontall.test")
if status != 200 or "body{" not in stylesheet:
    raise SystemExit("Public stylesheet failed")

status, reviews = get("/reviews", "api-prod.horizontall.test")
if status != 200:
    raise SystemExit(f"Public Strapi reviews API failed: HTTP {status}: {reviews[:300]}")
if not isinstance(json.loads(reviews), list):
    raise SystemExit(f"Public Strapi reviews API did not return a JSON list: {reviews[:300]}")

status, admin_page = get("/admin", "api-prod.horizontall.test")
if status != 200 or "<html" not in admin_page.lower():
    raise SystemExit(f"Strapi administration UI failed: HTTP {status}: {admin_page[:300]}")

print("Strapi version, authorization boundary, public assets, API discovery, reviews API and admin UI checks passed.")

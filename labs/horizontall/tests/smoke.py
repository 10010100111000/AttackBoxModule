#!/usr/bin/env python3
"""Runtime smoke checks for the Horizontall target; no exploit payloads are sent."""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

BASE = sys.argv[1].rstrip("/")


def get(path: str, host: str, origin: str | None = None):
    headers = {"Host": host, "Accept": "application/json"}
    if origin:
        headers["Origin"] = origin
    request = urllib.request.Request(BASE + path, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return response.status, response.read().decode(errors="replace"), response.headers
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode(errors="replace"), error.headers


status, body, _ = get("/admin/init", "api-prod.horizontall.test")
if status != 200:
    raise SystemExit(f"Strapi admin init failed: HTTP {status}")
version = json.loads(body)["data"]["strapiVersion"]
if version != "3.0.0-beta.17.4":
    raise SystemExit(f"Unexpected Strapi version: {version}")

# The default public role must not gain blanket access to all content types.
# A 403 on the ungranted collection is an expected authorization boundary.
status, body, _ = get("/users", "api-prod.horizontall.test")
if status != 403:
    raise SystemExit(
        "Expected the real users-permissions route to deny anonymous enumeration, "
        f"got HTTP {status}: {body[:300]}"
    )

status, page, _ = get("/", "horizontall.test")
if status != 200 or "horizontall" not in page.lower():
    raise SystemExit("Public landing page failed")
for anchor in ('href="#about"', 'href="#services"', 'href="#reviews"'):
    if anchor not in page:
        raise SystemExit(f"Public landing page is missing navigation anchor: {anchor}")
if '/assets/vue.min.js' not in page or '/assets/app.js' not in page:
    raise SystemExit("Public page is missing its local Vue runtime or application bundle")

status, script, _ = get("/assets/app.js", "horizontall.test")
if (
    status != 200
    or "api-prod.horizontall.test/reviews" not in script
    or "new Vue" not in script
    or "fetch(" not in script
):
    raise SystemExit("Public Vue bundle does not fetch the real reviews API")
status, vue_runtime, _ = get("/assets/vue.min.js", "horizontall.test")
if status != 200 or "Vue.js v2.6.14" not in vue_runtime:
    raise SystemExit("Pinned local Vue 2.6.14 runtime failed to load")
status, stylesheet, _ = get("/assets/site.css", "horizontall.test")
if status != 200 or ".review-grid" not in stylesheet:
    raise SystemExit("Public stylesheet failed")

status, reviews_body, cors_headers = get(
    "/reviews",
    "api-prod.horizontall.test",
    origin="http://horizontall.test",
)
if status != 200:
    raise SystemExit(f"Public Strapi reviews API failed: HTTP {status}: {reviews_body[:300]}")
reviews = json.loads(reviews_body)
if not isinstance(reviews, list) or len(reviews) < 3:
    raise SystemExit("Public Strapi reviews API did not return the three seeded records")
expected = {
    "wail": ("This is good service", 4),
    "doe": ("i'm satisfied with the product", 5),
    "john": ("create service with minimum price i hop i can buy more in the futur", 5),
}
actual = {
    record.get("name"): (record.get("description"), record.get("stars"))
    for record in reviews
    if isinstance(record, dict)
}
for name, review in expected.items():
    if actual.get(name) != review:
        raise SystemExit(f"Public reviews API returned unexpected data for {name}")
allowed_origin = cors_headers.get("Access-Control-Allow-Origin")
if allowed_origin not in ("*", "http://horizontall.test"):
    raise SystemExit(
        "Strapi reviews API does not allow the public site's browser origin: "
        + str(allowed_origin)
    )

status, admin_page, _ = get("/admin", "api-prod.horizontall.test")
if status != 200 or "<html" not in admin_page.lower():
    raise SystemExit(f"Strapi administration UI failed: HTTP {status}: {admin_page[:300]}")

print(
    "Strapi version and authorization boundary passed; the local Vue 2.6.14 "
    "frontend loads and its real reviews API data/CORS contract passed."
)

#!/usr/bin/env python3
"""Verify Strapi admin bootstrap, JWT authentication and protected admin routes."""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

base = sys.argv[1].rstrip("/")
host = "api-prod.horizontall.test"


def request(path: str, method: str = "GET", body: dict | None = None, token: str | None = None):
    headers = {"Host": host, "Accept": "application/json"}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(base + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            return response.status, response.read().decode(errors="replace")
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode(errors="replace")


status, raw = request(
    "/admin/auth/local",
    method="POST",
    body={
        "identifier": "admin@horizontall.test",
        "password": "HorizontallAdmin2026!",
    },
)
if status != 200:
    raise SystemExit(f"Strapi admin login failed: HTTP {status}: {raw[:400]}")
payload = json.loads(raw)
token = payload.get("jwt")
if not token or payload.get("user", {}).get("email") != "admin@horizontall.test":
    raise SystemExit("Strapi admin login returned an unexpected response")

status, raw = request("/admin/plugins", token=token)
if status != 200:
    raise SystemExit(f"Authenticated admin plugin listing failed: HTTP {status}: {raw[:400]}")
plugins = json.loads(raw).get("plugins")
if not isinstance(plugins, dict) or not plugins:
    raise SystemExit("Authenticated admin plugin listing returned no plugin metadata")

status, _ = request("/admin/plugins")
if status not in (401, 403):
    raise SystemExit(f"Unauthenticated admin plugin listing was not denied: HTTP {status}")

print("Strapi admin bootstrap, JWT session and protected admin route checks passed.")

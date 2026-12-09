#!/usr/bin/env python3
"""Verify Strapi admin authentication and database-backed account bootstrap."""
from __future__ import annotations
import json
import sys
import urllib.error
import urllib.request

base = sys.argv[1].rstrip("/")
request = urllib.request.Request(
    base + "/admin/auth/local",
    data=json.dumps({
        "identifier": "admin@horizontall.test",
        "password": "HorizontallAdmin2026!",
    }).encode(),
    headers={
        "Host": "api-prod.horizontall.test",
        "Accept": "application/json",
        "Content-Type": "application/json",
    },
    method="POST",
)
try:
    with urllib.request.urlopen(request, timeout=20) as response:
        payload = json.loads(response.read().decode())
except urllib.error.HTTPError as error:
    raise SystemExit(f"Strapi admin login failed: HTTP {error.code}: {error.read().decode()[:400]}")
if not payload.get("jwt") or payload.get("user", {}).get("email") != "admin@horizontall.test":
    raise SystemExit("Strapi admin login returned an unexpected response")
print("Strapi admin bootstrap and database-backed authentication passed.")

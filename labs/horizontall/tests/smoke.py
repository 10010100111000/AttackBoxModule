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
status, _ = get("/users", "api-prod.horizontall.test")
if status != 403:
    raise SystemExit(f"Unexpected unauthenticated users API status: HTTP {status}")

status, body = get("/", "horizontall.test")
if status != 200 or "horizontall" not in body.lower():
    raise SystemExit("Public landing page failed")

print("Strapi version, authorization boundary and static site smoke checks passed.")

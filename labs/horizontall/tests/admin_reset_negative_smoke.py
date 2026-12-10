#!/usr/bin/env python3
"""Verify Strapi rejects a normal invalid recovery code without changing the admin account."""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

BASE = sys.argv[1].rstrip("/")
HOST = "api-prod.horizontall.test"


request = urllib.request.Request(
    BASE + "/admin/auth/reset-password",
    data=json.dumps(
        {
            "code": "not-a-valid-recovery-code",
            "password": "Horizontall-Negative-Test-2026!",
            "passwordConfirmation": "Horizontall-Negative-Test-2026!",
        }
    ).encode(),
    headers={
        "Host": HOST,
        "Accept": "application/json",
        "Content-Type": "application/json",
    },
    method="POST",
)

try:
    with urllib.request.urlopen(request, timeout=20) as response:
        status = response.status
        body = response.read().decode(errors="replace")
except urllib.error.HTTPError as error:
    status = error.code
    body = error.read().decode(errors="replace")

if status != 400:
    raise SystemExit(
        f"Invalid Strapi recovery code was not rejected: HTTP {status}: {body[:400]}"
    )

try:
    payload = json.loads(body)
except json.JSONDecodeError:
    payload = {}

if "jwt" in payload:
    raise SystemExit("Invalid Strapi recovery code unexpectedly returned an administrator JWT")

# Confirm that the rejected request did not alter the bootstrap administrator.
login = urllib.request.Request(
    BASE + "/admin/auth/local",
    data=json.dumps(
        {
            "identifier": "admin@horizontall.test",
            "password": "HorizontallAdmin2026!",
        }
    ).encode(),
    headers={
        "Host": HOST,
        "Accept": "application/json",
        "Content-Type": "application/json",
    },
    method="POST",
)
try:
    with urllib.request.urlopen(login, timeout=20) as response:
        login_status = response.status
        login_body = response.read().decode(errors="replace")
except urllib.error.HTTPError as error:
    login_status = error.code
    login_body = error.read().decode(errors="replace")

if login_status != 200 or not json.loads(login_body).get("jwt"):
    raise SystemExit(
        "The bootstrap administrator could not authenticate after the rejected reset: "
        f"HTTP {login_status}: {login_body[:300]}"
    )

print("Strapi rejects an ordinary invalid recovery code and preserves the existing admin password.")

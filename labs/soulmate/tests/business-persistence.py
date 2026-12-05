#!/usr/bin/env python3
"""Verify dating-site records and uploaded profile images after a container restart."""
from __future__ import annotations

import base64
import os
import re

import requests

BASE = os.environ.get("BASE_URL", "http://127.0.0.1:18080").rstrip("/")
SITE_HOST = "soulmate.trytopwn.test"
USERNAME = os.environ["CI_TEST_USERNAME"]
PASSWORD = os.environ["CI_TEST_PASSWORD"]
EXPECTED_IMAGE = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVQIHWP4z8DwHwAFgAI/ScL/nQAAAABJRU5ErkJggg=="
)


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)
    print("[PASS] " + message, flush=True)


def token_from(response: requests.Response) -> str:
    match = re.search(r'name="csrf_token" value="([^"]+)"', response.text)
    if not match:
        raise AssertionError("CSRF token not present after restart")
    return match.group(1)


def main() -> None:
    session = requests.Session()
    headers = {"Host": SITE_HOST}

    response = session.get(BASE + "/login.php", headers=headers, timeout=10)
    check(response.status_code == 200, "login page is available after container restart")

    response = session.post(
        BASE + "/login.php",
        headers=headers,
        data={
            "csrf_token": token_from(response),
            "username": USERNAME,
            "password": PASSWORD,
        },
        allow_redirects=False,
        timeout=10,
    )
    check(response.status_code in (302, 303), "the pre-restart member account can sign in")

    dashboard = session.get(BASE + "/dashboard.php", headers=headers, timeout=10)
    check(
        dashboard.status_code == 200 and "CI Soulmate Updated" in dashboard.text,
        "the member record and edited display name survive container restart",
    )

    profile = session.get(BASE + "/profile.php", headers=headers, timeout=10)
    check(
        profile.status_code == 200
        and "A persistent profile from the automated acceptance test." in profile.text
        and "testing, security" in profile.text,
        "profile biography and interests survive container restart",
    )
    image = re.search(r'src="/(assets/images/profiles/[A-Za-z0-9._-]+)"', profile.text)
    check(image is not None, "the persisted profile still references its uploaded image")

    fetched = session.get(BASE + "/" + image.group(1), headers=headers, timeout=10)
    check(
        fetched.status_code == 200 and fetched.content == EXPECTED_IMAGE,
        "uploaded profile-image bytes survive container restart unchanged",
    )


if __name__ == "__main__":
    main()

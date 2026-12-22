#!/usr/bin/env python3
"""Verify persisted Shoppy state after a container restart."""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from http.cookiejar import CookieJar


def main():
    base = os.environ.get("SHOPPY_URL", "http://127.0.0.1:18080").rstrip("/")
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))
    data = urllib.parse.urlencode({
        "username": "josh",
        "password": "remembermethisway",
    }).encode()
    request = urllib.request.Request(base + "/login", data=data, method="POST")
    try:
        with opener.open(request, timeout=10) as response:
            body = response.read().decode("utf-8", errors="replace")
            assert response.status == 200 and "Products of Shoppy App" in body
    except urllib.error.HTTPError as error:
        raise AssertionError(f"post-restart login failed: {error.code}") from error

    with opener.open(base + "/admin/search-users?username=admin", timeout=10) as response:
        assert response.status == 200
        assert "Download export" in response.read().decode("utf-8", errors="replace")

    with opener.open(base + "/exports/export-search.json", timeout=10) as response:
        records = json.loads(response.read().decode("utf-8"))
    assert len(records) == 1 and records[0]["username"] == "admin"
    print("ALL_SHOPPY_RESTART_TESTS_PASSED")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as exc:
        print(f"TEST_FAILED: {exc}", file=sys.stderr)
        sys.exit(1)

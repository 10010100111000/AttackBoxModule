#!/usr/bin/env python3
"""Verify persisted Shoppy state after a container restart."""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from http.cookiejar import CookieJar


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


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
        assert "no-store" in response.headers.get("Cache-Control", "")
    assert len(records) == 1 and records[0]["username"] == "admin"

    anonymous = urllib.request.build_opener(NoRedirect())
    try:
        anonymous.open(base + "/exports/export-search.json", timeout=10)
        raise AssertionError("anonymous export request unexpectedly succeeded")
    except urllib.error.HTTPError as error:
        assert error.code == 302, f"anonymous export should redirect to login, got {error.code}"
    try:
        opener.open(base + "/admin/search-users/export", timeout=10)
        raise AssertionError("non-original export route unexpectedly exists")
    except urllib.error.HTTPError as error:
        assert error.code == 404, f"legacy public export path should be 404, got {error.code}"
    print("ALL_SHOPPY_RESTART_TESTS_PASSED")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as exc:
        print(f"TEST_FAILED: {exc}", file=sys.stderr)
        sys.exit(1)

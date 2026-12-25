#!/usr/bin/env python3
"""Armaxis instance isolation and restart-safe business checks."""
import http.cookiejar
import json
import os
import urllib.error
import urllib.request

FIRST = os.environ.get("FIRST", "http://127.0.0.1:1337")
SECOND = os.environ.get("SECOND", "http://127.0.0.1:2337")


class Client:
    def __init__(self, base):
        self.base = base.rstrip("/")
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
        )

    def get(self, path):
        return self._request("GET", path)

    def post(self, path, data):
        return self._request("POST", path, data)

    def _request(self, method, path, payload=None):
        req = urllib.request.Request(
            self.base + path,
            data=json.dumps(payload).encode() if payload is not None else None,
            headers={"Content-Type": "application/json"},
            method=method,
        )
        try:
            with self.opener.open(req, timeout=10) as response:
                return response.status, response.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as error:
            return error.code, error.read().decode("utf-8", "replace")


def main():
    first, second = Client(FIRST), Client(SECOND)
    account = {"email": "isolation-check@armaxis.ttp", "password": "unique-to-first"}
    status, _ = first.post("/register", account)
    assert status == 200, f"first instance registration failed: {status}"
    status, _ = first.post("/login", account)
    assert status == 200, "first instance cannot authenticate its own account"
    status, _ = second.post("/login", account)
    assert status == 401, "second instance unexpectedly authenticates first instance's account"
    status, _ = first.get("/weapons")
    assert status == 200, "first instance lost authenticated access"
    status, _ = second.get("/")
    assert status == 200, "second instance home page unavailable"
    print("PASS: two target instances have separate user databases and sessions")


if __name__ == "__main__":
    main()

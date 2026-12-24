#!/usr/bin/env python3
"""External-player smoke acceptance for the original Armaxis applications."""
import http.cookiejar
import json
import os
import re
import time
import urllib.error
import urllib.request

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:1337").rstrip("/")
MAIL_URL = os.environ.get("MAIL_URL", "http://127.0.0.1:8080").rstrip("/")
PLAYER_EMAIL = "test@armaxis.ttp"
PLAYER_PASSWORD = "armaxis-player-pass"
RESET_PASSWORD = "armaxis-player-reset-pass"


class Client:
    def __init__(self):
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def request(self, method, url, payload=None):
        data = None
        headers = {}
        if payload is not None:
            data = json.dumps(payload).encode()
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with self.opener.open(request, timeout=15) as response:
                return response.status, response.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as error:
            return error.code, error.read().decode("utf-8", "replace")

    def get(self, path):
        return self.request("GET", BASE_URL + path)

    def post(self, path, payload):
        return self.request("POST", BASE_URL + path, payload)


def mailbox_page():
    with urllib.request.urlopen(MAIL_URL + "/", timeout=10) as response:
        assert response.status == 200
        return response.read().decode("utf-8", "replace")


def wait_for_token():
    for _ in range(45):
        page = mailbox_page()
        match = re.search(r"Use this token to reset your password:\s*([a-f0-9]{32})", page, re.I)
        if match:
            return match.group(1)
        time.sleep(1)
    raise AssertionError("reset token did not arrive in the Armaxis mailbox")


def main():
    try:
        urllib.request.urlopen(MAIL_URL + "/deleteall", timeout=10).read()
    except Exception:
        pass

    player = Client()
    status, body = player.get("/")
    assert status == 200 and "Armaxis" in body, "main application homepage unavailable"

    status, body = player.post("/register", {"email": PLAYER_EMAIL, "password": PLAYER_PASSWORD})
    assert status == 200, f"registration failed: {status} {body}"

    status, body = player.post("/reset-password/request", {"email": PLAYER_EMAIL})
    assert status == 200, f"reset request failed: {status} {body}"
    token = wait_for_token()

    status, body = player.post("/reset-password", {
        "email": PLAYER_EMAIL,
        "token": token,
        "newPassword": RESET_PASSWORD
    })
    assert status == 200, f"same-account password reset failed: {status} {body}"

    status, body = player.post("/login", {"email": PLAYER_EMAIL, "password": RESET_PASSWORD})
    assert status == 200, f"login with reset password failed: {status} {body}"

    status, body = player.get("/weapons")
    assert status == 200 and "No weapons dispatched yet" in body, "normal user dispatch history unavailable"

    status, _ = player.get("/weapons/dispatch")
    assert status == 403, "normal user unexpectedly reached the administrator dispatch page"

    print("PASS: main site, registration, MailHog delivery, mailbox display, same-account reset, login and role boundary")


if __name__ == "__main__":
    main()

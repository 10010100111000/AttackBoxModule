#!/usr/bin/env python3
"""Verify normal model-portal data and session workflows after target restart."""
from __future__ import annotations

import http.cookiejar
import os
import re
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, Request, build_opener

TARGET = os.environ.get("TARGET", "artificial.trytopwn.test")
BASE_URL = "http://" + TARGET
USERNAME = "e2e_learner"
PASSWORD = "e2e-temporary-password"


def request(opener, path, data=None):
    headers = {}
    if data is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = Request(BASE_URL + path, data=data, headers=headers)
    with opener.open(req, timeout=30) as response:
        return response.read().decode("utf-8", "replace")


def main():
    browser = build_opener(HTTPCookieProcessor(http.cookiejar.CookieJar()))
    login = request(browser, "/login", urlencode({
        "username": USERNAME,
        "password": PASSWORD,
    }).encode("utf-8"))
    if "Model dashboard" not in login:
        raise RuntimeError("the registered learner could not log in after container restart")

    dashboard = request(browser, "/dashboard")
    if "e2e-model.h5" not in dashboard or "normal-model.h5" not in dashboard:
        raise RuntimeError("the learner's uploaded model records did not survive container restart")
    match = re.search(r'normal-model\.h5</strong>\s*<a href="/predict/(\d+)"', dashboard)
    if not match:
        raise RuntimeError("the persisted normal model has no Evaluate link")

    prediction = request(browser, "/predict/" + match.group(1))
    if "Prediction result" not in prediction or "normal-model.h5" not in prediction:
        raise RuntimeError("the persisted normal model file could not be evaluated after restart")

    home = request(browser, "/")
    if 'href="/logout"' not in home or "Open dashboard" not in home:
        raise RuntimeError("authenticated navigation was not restored after restart")

    request(browser, "/logout")
    protected = request(browser, "/dashboard")
    if "Sign in" not in protected or "Model dashboard" in protected:
        raise RuntimeError("logout did not invalidate the post-restart session")
    print("PASS: login, persisted user/model records, normal prediction and logout after container restart")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Verify the authenticated, non-exploit configuration-search route is reachable."""
from __future__ import annotations

import http.cookiejar
import json
import ssl
import urllib.parse
import urllib.request

BASE = "https://127.0.0.1:18443"
COOKIE_JAR = http.cookiejar.CookieJar()
OPENER = urllib.request.build_opener(
    urllib.request.HTTPCookieProcessor(COOKIE_JAR),
    urllib.request.HTTPSHandler(context=ssl._create_unverified_context()),
)

login_data = urllib.parse.urlencode(
    {"user": "admin", "pass": "abgrtyu", "sublogin": "1"}
).encode()
with OPENER.open(
    urllib.request.Request(
        BASE + "/lib/crud/userprocess.php",
        data=login_data,
        method="POST",
    ),
    timeout=10,
) as response:
    response.read()

with OPENER.open(BASE + "/dashboard.php", timeout=10) as response:
    dashboard = response.read().decode("utf-8", errors="replace")
if "Dashboard" not in dashboard:
    raise SystemExit("FAIL: administrator session was not established")

query = urllib.parse.urlencode(
    {
        "searchTerm": "ttp",
        "catId": "2",
        "numLinesStr": "",
        "noLines": "",
        "nodeId": "",
        "catCommand": "showcdpneigh*.txt",
    }
)
with OPENER.open(BASE + "/lib/crud/search.crud.php?" + query, timeout=10) as response:
    body = response.read().decode("utf-8", errors="replace")

try:
    result = json.loads(body)
except json.JSONDecodeError as exc:
    raise SystemExit("FAIL: authenticated search endpoint did not return JSON") from exc

if "fileCount" not in result or "searchResult" not in result:
    raise SystemExit("FAIL: authenticated search endpoint returned an unexpected response shape")

print("PASS: administrator session reaches the original search.crud.php endpoint")
print("PASS: ordinary configuration search returns the expected JSON response")
print("NOTE: this validates route reachability, not command-injection execution")

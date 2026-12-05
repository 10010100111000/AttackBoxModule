#!/usr/bin/env python3
"""Network-only smoke for the genuine OpenNetAdmin standalone user workflow."""
import os
import socket
import time

import requests

BASE = os.environ.get("TARGET_URL", "http://openadmin-target").rstrip("/")
HOST = os.environ.get("TARGET_HOST", "openadmin-target")

session = requests.Session()
login_page = session.get(BASE + "/ona/login.php", timeout=10)
assert login_page.status_code == 200 and "OpenNetAdmin Login" in login_page.text

form = "onausername=>admin;onapassword=>admin;standalone=>standalone"
response = session.post(
    BASE + "/ona/login.php",
    data=[
        ("xajax", "window_submit"),
        ("xajaxr", str(int(time.time() * 1000))),
        ("xajaxargs[]", "tooltips"),
        ("xajaxargs[]", form),
        ("xajaxargs[]", "logingo"),
    ],
    timeout=12,
)
assert response.status_code == 200
dashboard = session.get(BASE + "/ona/", timeout=12)
assert dashboard.status_code == 200 and "0wn Your Network" in dashboard.text, dashboard.text[:800]
assert "logout.php" in dashboard.text

logout_response = session.get(BASE + "/ona/logout.php", timeout=8)
assert logout_response.status_code == 200 and "logged out" in logout_response.text.lower()
after_logout = session.get(BASE + "/ona/", timeout=8)
assert after_logout.status_code == 200 and "0wn Your Network" not in after_logout.text

try:
    sock = socket.create_connection((HOST, 9001), timeout=2)
except OSError:
    pass
else:
    sock.close()
    raise AssertionError("Internal PHP-FPM listener must bind to target loopback only")

print("PASS: native ONA login, desktop landing, logout and loopback-only PHP-FPM boundary")

#!/usr/bin/env python3
"""Network-only smoke for the genuine OpenNetAdmin standalone user workflow."""
import os
import re
import socket
import time

import requests

BASE = os.environ.get("TARGET_URL", "http://openadmin-target").rstrip("/")
HOST = os.environ.get("TARGET_HOST", "openadmin-target")

session = requests.Session()
login_page = session.get(BASE + "/ona/login.php", timeout=10)
assert login_page.status_code == 200 and "OpenNetAdmin Login" in login_page.text
assert session.cookies.get("ONA_SESSION_ID"), "ONA did not issue its native session cookie"

form = "onausername=>admin,onapassword=>admin,standalone=>standalone"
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
assert response.status_code == 200 and "el('loggedin_user').innerHTML = 'admin';" in response.text, (
    "Native ONA xajax login did not establish the admin session",
    response.status_code,
    response.text[:1200],
)

dashboard = session.get(BASE + "/ona/", timeout=12)
assert dashboard.status_code == 200 and "0wn Your Network" in dashboard.text, dashboard.text[:800]
user_match = re.search(r'<span id="loggedin_user">([^<]+)</span>', dashboard.text)
assert user_match and user_match.group(1).strip() == "admin", (
    "Admin session did not persist across requests",
    user_match.group(1) if user_match else dashboard.text[:1200],
)
assert "logout.php" in dashboard.text

# Upstream ONA logout logs the event and returns a JavaScript redirect; it does
# not render a "logged out" banner or redirect to the login form directly.
logout_response = session.get(BASE + "/ona/logout.php", timeout=8, allow_redirects=False)
assert logout_response.status_code == 200 and "window.location" in logout_response.text, (
    logout_response.status_code, logout_response.text[:500]
)

# ONA defaults to its read-only guest session after logout.
after_logout = session.get(BASE + "/ona/", timeout=8)
assert after_logout.status_code == 200 and "0wn Your Network" in after_logout.text
user_match = re.search(r'<span id="loggedin_user">([^<]+)</span>', after_logout.text)
assert user_match and user_match.group(1).strip() == "guest", (
    "ONA did not drop the administrator session to guest after logout",
    user_match.group(1) if user_match else after_logout.text[:800],
)

try:
    sock = socket.create_connection((HOST, 9001), timeout=2)
except OSError:
    pass
else:
    sock.close()
    raise AssertionError("Internal PHP-FPM listener must bind to target loopback only")

print("PASS: native ONA admin login, persistent MySQL-backed session, logout-to-guest and loopback-only PHP-FPM boundary")

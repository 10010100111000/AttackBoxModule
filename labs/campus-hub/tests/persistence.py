#!/usr/bin/env python3
"""Verify CampusHub business records survive a container restart through SSO."""
import http.cookiejar
import re
import urllib.parse
import urllib.request

BASE = "http://127.0.0.1:18000"
HOST = "campus-hub.ttp.test"
FLAGS = [
    "TTP{q5m7v2c6r4n7x3ab}",
    "TTP{p3x7k2m6v4q5r7ab}",
    "TTP{d7q4m6x2p5v3k7ra}",
    "TTP{n4p7x2q6m5r3v7ca}",
    "TTP{a7k3v6m2q5x7r4bp}",
    "TTP{c4r7n2v5m6q3b7pk}",
    "TTP{s4x7n2p6q5v3r7ab}",
]


def app_for_page(page):
    name = page.split("&", 1)[0]
    if name in ("login", "register", "activate", "account"):
        return "idp"
    if name in ("courses", "course", "exams", "grades", "teacher", "home"):
        return "academic"
    if name == "card":
        return "finance"
    if name in ("repairs", "repair_detail"):
        return "housing"
    if name == "support_lookup":
        return "support"
    if name == "admin":
        return "admin"
    raise AssertionError(f"no SP mapping for {page!r}")


def login(identity, password):
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))

    def request(path, data=None):
        headers = {"Host": HOST}
        body = None
        if data is not None:
            body = urllib.parse.urlencode(data).encode()
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        req = urllib.request.Request(BASE + path, data=body, headers=headers)
        with opener.open(req, timeout=20) as response:
            return response.read().decode("utf-8", "replace")

    def app_path(app, page):
        parts = page.split("&")
        query = {"page": parts[0]}
        if app == "idp":
            query["sso_context"] = "idp"
        else:
            query["app"] = app
        suffix = "&".join(parts[1:])
        return "/index.php?" + urllib.parse.urlencode(query) + ("&" + suffix if suffix else "")

    def get(page):
        return request(app_path(app_for_page(page), page))

    # Start at Academic SP. The browser is redirected to Campus IDP for first login.
    body = request(app_path("academic", "home"))
    if 'name="identity"' in body:
        token = re.search(r'name="csrf_token" value="([^"]+)"', body).group(1)
        request("/index.php?sso_context=idp", {
            "action": "login",
            "csrf_token": token,
            "identity": identity,
            "password": password,
        })
        body = request(app_path("academic", "home"))
    assert identity or body
    assert "CAMPUSIDPSESSID" in [cookie.name for cookie in jar]
    assert "CAMPUSSP_ACADEMIC" in [cookie.name for cookie in jar]
    return get


get = login("lisi", "student2026")
for path in ("courses", "exams", "grades", "card"):
    body = get(path)
    for flag in FLAGS[:4]:
        if flag in body:
            break
assert FLAGS[0] in get("courses")
assert FLAGS[1] in get("exams")
assert FLAGS[2] in get("grades")
assert FLAGS[3] in get("card")
print("CampusHub restart persistence: enrolment, exam override, grade log and wallet ledger: PASS")

# The teacher's global-role escalation and repair ticket are also persistent.
get_admin = login("zhangwei", "student2026")
assert FLAGS[5] in get_admin("admin")
repair_list = get_admin("repairs")
ticket_match = re.search(r"page=repair_detail&amp;id=(\d+)", repair_list)
if not ticket_match:
    ticket_match = re.search(r"page=repair_detail&id=(\d+)", repair_list)
assert ticket_match, "repair ticket missing after restart"
repair_detail = get_admin("repair_detail&id=" + ticket_match.group(1))
assert FLAGS[4] in repair_detail and "completed" in repair_detail
print("CampusHub restart persistence: global role audit and processed repair ticket: PASS")

# Course role assignments remain available through the support SP.
teacher_get = login("teacher_wang", "teacher2026")
support_roles = teacher_get("support_lookup&type=username&identifier=lisi")
assert FLAGS[6] in support_roles and "课程助教" in support_roles
print("CampusHub restart persistence: course role disclosure record: PASS")

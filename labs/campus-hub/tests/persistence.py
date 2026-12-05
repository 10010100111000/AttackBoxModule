#!/usr/bin/env python3
"""Verify CampusHub business records survive a container restart."""
import http.cookiejar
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
]


def login(identity, password):
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    def get(path):
        req = urllib.request.Request(BASE + path, headers={"Host": HOST})
        with opener.open(req, timeout=15) as response:
            return response.read().decode("utf-8", "replace")
    login_page = get("/index.php?page=login")
    import re
    token = re.search(r'name="csrf_token" value="([^"]+)"', login_page).group(1)
    data = urllib.parse.urlencode({
        "action": "login", "csrf_token": token,
        "identity": identity, "password": password
    }).encode()
    req = urllib.request.Request(BASE + "/index.php", data=data,
                                 headers={"Host": HOST, "Content-Type": "application/x-www-form-urlencoded"})
    with opener.open(req, timeout=15) as response:
        response.read()
    return get


get = login("lisi", "student2026")
for path in ("/index.php?page=courses", "/index.php?page=exams",
             "/index.php?page=grades", "/index.php?page=card"):
    body = get(path)
    for flag in FLAGS[:4]:
        if flag in body:
            break
assert FLAGS[0] in get("/index.php?page=courses")
assert FLAGS[1] in get("/index.php?page=exams")
assert FLAGS[2] in get("/index.php?page=grades")
assert FLAGS[3] in get("/index.php?page=card")
print("CampusHub restart persistence: enrolment, exam override, grade log and wallet ledger: PASS")

#!/usr/bin/env python3
from __future__ import annotations
import http.cookiejar
import urllib.parse
import urllib.request
import secrets

BASE = "http://127.0.0.1/install/index.php"
cookies = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookies))

def post(fields, step):
    request = urllib.request.Request(
        BASE,
        data=urllib.parse.urlencode(fields).encode(),
        headers={"Host": "forum.collect.trytopwn.test", "User-Agent": "TryToPwn-MyBB-Installer/1.0"},
    )
    with opener.open(request, timeout=45) as response:
        body = response.read().decode("utf-8", "replace")
        print(f"[mybb-install] {step}: HTTP {response.status}, {len(body)} bytes", flush=True)
        if "Database connection" in body or "SQL Error" in body:
            raise RuntimeError(f"MyBB installer failed at {step}")
        return body

def main():
    request = urllib.request.Request(BASE, headers={"Host": "forum.collect.trytopwn.test"})
    with opener.open(request, timeout=20) as response:
        response.read()
    post({"action": "license"}, "license")
    post({"action": "requirements_check"}, "requirements")
    post({"action": "database_info"}, "database configuration")
    post({
        "action": "create_tables",
        "dbengine": "mysqli",
        "config[mysqli][dbhost]": "127.0.0.1",
        "config[mysqli][dbuser]": "webapp_user",
        "config[mysqli][dbpass]": "Str0ngP4ssw0rdB*12@1",
        "config[mysqli][dbname]": "forum",
        "config[mysqli][tableprefix]": "mybb_",
        "config[mysqli][encoding]": "utf8mb4",
    }, "table creation")
    post({"action": "populate_tables"}, "default data")
    post({"action": "templates"}, "theme installation")
    board_fields = {
        "bbname": "Collect Employee Forum",
        "bburl": "http://forum.collect.trytopwn.test",
        "websitename": "Collect",
        "websiteurl": "http://collect.trytopwn.test",
        "cookiedomain": ".collect.trytopwn.test",
        "cookiepath": "/",
        "contactemail": "support@collect.trytopwn.test",
    }
    post({"action": "configuration", **board_fields}, "board configuration form")
    admin_password = secrets.token_urlsafe(24)
    admin_fields = {
        "bbname": "Collect Employee Forum",
        "bburl": "http://forum.collect.trytopwn.test",
        "websitename": "Collect",
        "websiteurl": "http://collect.trytopwn.test",
        "cookiedomain": ".collect.trytopwn.test",
        "cookiepath": "/",
        "contactemail": "support@collect.trytopwn.test",
        "adminuser": "forumadmin",
        "adminpass": admin_password,
        "adminpass2": admin_password,
        "adminemail": "forumadmin@collect.trytopwn.test",
    }
    admin_response = post({"action": "adminuser", **board_fields, **admin_fields}, "administrator form and settings creation")
    if "Inserted" not in admin_response or "settings" not in admin_response:
        print("[mybb-install] administrator response excerpt:", admin_response[:3000], flush=True)
        raise RuntimeError("MyBB installer did not create the board settings; inspect configuration errors")
    post({"action": "final", **admin_fields}, "final setup")
    print("[mybb-install] finished", flush=True)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Discover BoardLight's CRM vhost from the literal public IP entry."""
import re
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE = "http://127.0.0.1:18080"


def request(path, host=None):
    headers = {}
    if host:
        headers["Host"] = host
    req = Request(BASE + path, headers=headers)
    try:
        with urlopen(req, timeout=15) as response:
            return response.status, response.read().decode("utf-8", "replace")
    except HTTPError as error:
        return error.code, error.read().decode("utf-8", "replace")


status, homepage = request("/")
assert status == 200 and "BoardLight" in homepage
assert "Dolibarr" not in homepage and 'id="login"' not in homepage
print("PASS: literal target IP:80 reaches the public company site without a Host override")

status, contact = request("/contact.php")
assert status == 200
match = re.search(r"info@([a-z0-9.-]+)", contact, re.I)
assert match, "public contact page did not disclose the company's base domain"
base_domain = match.group(1).lower()
assert base_domain == "boardlight.trytopwn.test", base_domain
print(f"PASS: public contact details disclose the base domain {base_domain}")

discovered = None
for candidate in ("www", "mail", "dev", "crm", "portal"):
    host = f"{candidate}.{base_domain}"
    code, body = request("/", host)
    if code == 200 and 'id="login"' in body and "Dolibarr" in body:
        discovered = host
        break

assert discovered == "crm.boardlight.trytopwn.test", f"CRM vhost not discovered: {discovered!r}"
assert "17.0.0" in body, "the discovered CRM does not expose the expected Dolibarr version"
Path("/tmp/boardlight-crm-host").write_text(discovered + "\n", encoding="utf-8")
print(f"PASS: Host enumeration discovered {discovered} and identified Dolibarr 17.0.0")

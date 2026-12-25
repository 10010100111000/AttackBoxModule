#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "labs" / "twomillion"
MANIFEST = json.loads((LAB / "flags/releases/1.0.0.json").read_text(encoding="utf-8"))
CHALLENGE = (ROOT / "challenges/twomillion/TwoMillion.md").read_text(encoding="utf-8")
ENV = (LAB / "site/.env").read_text(encoding="utf-8")

flags = MANIFEST["flags"]
assert set(flags) == {"web", "user", "root"}
assert len(set(flags.values())) == 3

for name, value in flags.items():
    assert re.fullmatch(r"TTP\{[a-z2-7]{16}\}", value), name
    assert f'answer: "{value}"' in CHALLENGE, f"{name} Challenge answer is out of sync"

assert f'WEB_FLAG="{flags["web"]}"' in ENV
assert (LAB / "flags/web.txt").read_text(encoding="utf-8").strip() == flags["web"]
assert (LAB / "flags/user.txt").read_text(encoding="utf-8").strip() == flags["user"]
assert (LAB / "flags/root.txt").read_text(encoding="utf-8").strip() == flags["root"]

for page in [*(LAB / "site/views").glob("*.html"), *(LAB / "site/css").glob("*.css")]:
    source = page.read_text(encoding="utf-8")
    references = re.findall(r'(?:href|src)=["\'](/(?:css|js|images)/[^"\']+)["\']', source)
    references += re.findall(r"url\(\s*['\"]?(/(?:css|js|images)/[^)'\"]+)", source)
    for asset in set(references):
        assert (LAB / "site" / asset.lstrip("/")).is_file(), f"{page.name}: missing {asset}"

dockerfile = (LAB / "Dockerfile").read_text(encoding="utf-8")
assert "FROM --platform=linux/amd64 ubuntu:jammy-20230624 AS base" in dockerfile
assert "2.35-0ubuntu3.3" in dockerfile
assert "chmod 4755 /usr/bin/su" in dockerfile
assert "stat -c '%a' /usr/bin/su" in dockerfile
assert "find /var/www/html -type f -name '*.php'" in dockerfile

vpn_source = (LAB / "site/controllers/VPNController.php").read_text(encoding="utf-8")
assert "$user = (string)$user;" in vpn_source
assert "$user = $this->remove_special_chars((string)$user)" not in vpn_source
assert "$username = $this->remove_special_chars((string)$_SESSION['username']);" in vpn_source
assert 'exec("/bin/bash /var/www/html/VPN/gen.sh $user", $output, $returnCode);' in vpn_source
assert "$username = (string)$json->username;" in vpn_source
assert "$this->regenerate_user_vpn($router, $username);" in vpn_source
assert 'shell_exec("/usr/bin/cat /var/www/html/VPN/user/$username.ovpn")' in vpn_source

admin_source = (LAB / "site/controllers/AdminController.php").read_text(encoding="utf-8")
assert "$is_admin = $this->is_admin($router);" in admin_source
assert "return $this->json(['message' => false]);" in admin_source
assert "['i' => [$json->is_admin], 's' => [$json->email]]" in admin_source

print("TwoMillion release flags, Challenge answers, static assets, vulnerability shape and Docker pins: PASS")

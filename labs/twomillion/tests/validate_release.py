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

for page in (LAB / "site/views").glob("*.html"):
    source = page.read_text(encoding="utf-8")
    for asset in re.findall(r'(?:href|src)=["\'](/(?:css|js|images)/[^"\']+)["\']', source):
        assert (LAB / "site" / asset.lstrip("/")).is_file(), f"{page.name}: missing {asset}"

dockerfile = (LAB / "Dockerfile").read_text(encoding="utf-8")
assert "2.35-0ubuntu3.3" in dockerfile
assert "test -u /usr/bin/su" in dockerfile
assert "find /var/www/html -type f -name '*.php'" in dockerfile

print("TwoMillion release manifest, Challenge answers, static assets and Docker pins: PASS")

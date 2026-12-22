#!/usr/bin/env python3
import os
import requests

base = os.getenv("UPDOWN_TARGET", "http://127.0.0.1")
s = requests.Session()

landing = s.get(base, timeout=10)
assert landing.status_code == 200 and "Is my Website up?" in landing.text

normal = s.post(base, data={"site": base, "debug": "1"}, timeout=10)
assert normal.status_code == 200 and "is up" in normal.text.lower()

blocked = s.get(base + "/dev/")
assert blocked.status_code == 403

allowed = s.get(base + "/dev/?page=checker", headers={"Special-Dev": "only4dev"}, timeout=10)
assert allowed.status_code == 200 and "Batch website checker" in allowed.text

admin = s.get(base + "/dev/?page=admin", headers={"Special-Dev": "only4dev"}, timeout=10)
assert admin.status_code == 200 and "Admin panel" in admin.text

print("Public status checker, dev access boundary and admin ordinary path: PASS")

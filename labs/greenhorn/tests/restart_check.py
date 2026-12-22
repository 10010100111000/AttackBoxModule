#!/usr/bin/env python3
import os
import requests

host = os.environ.get("GREENHORN_HOST", "greenhorn.ttp")
http_port = int(os.environ.get("GREENHORN_HTTP_PORT", "80"))
gitea_port = int(os.environ.get("GREENHORN_GITEA_PORT", "3000"))

session = requests.Session()
session.trust_env = False

home = session.get(f"http://{host}:{http_port}/", timeout=15)
assert home.status_code == 200 and "Welcome to GreenHorn" in home.text

repo = session.get(f"http://{host}:{gitea_port}/GreenAdmin/GreenHorn", timeout=20)
assert repo.status_code == 200 and "GreenHorn" in repo.text

raw = session.get(
    f"http://{host}:{gitea_port}/GreenAdmin/GreenHorn/raw/branch/main/data/settings/pass.php",
    timeout=15,
)
assert raw.status_code == 200 and "$ww" in raw.text

print("GreenHorn normal Web business and restart persistence: PASS")

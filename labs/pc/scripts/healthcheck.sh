#!/usr/bin/env bash
set -euo pipefail

python3 - <<'PY'
import socket
import urllib.request

for host, port in (("127.0.0.1", 22), ("127.0.0.1", 50051), ("127.0.0.1", 8000)):
    with socket.create_connection((host, port), timeout=3):
        pass

req = urllib.request.Request("http://127.0.0.1:8000/login", method="GET")
with urllib.request.urlopen(req, timeout=5) as resp:
    assert resp.status == 200, f"unexpected pyLoad status: {resp.status}"
PY

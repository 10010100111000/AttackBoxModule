#!/usr/bin/env bash
set -euo pipefail
curl -fsS http://127.0.0.1/ >/dev/null
curl -fsS http://127.0.0.1/api/v1/search/id/135 | grep -q '"note":"Ncat"'
python3 - <<'PY'
import socket
for port in (22, 5985, 5986):
    with socket.create_connection(("127.0.0.1", port), timeout=2):
        pass
PY

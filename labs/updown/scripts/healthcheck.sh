#!/usr/bin/env bash
set -euo pipefail
curl -fsS --max-time 4 http://127.0.0.1/ >/dev/null
nc -z -w 2 127.0.0.1 22
pgrep -x apache2 >/dev/null
pgrep -x sshd >/dev/null

#!/usr/bin/env bash
set -euo pipefail

curl -fsS http://127.0.0.1/ | grep -q 'Weighted Grade Calculator'
pgrep -x sshd >/dev/null
bash -c ':</dev/tcp/127.0.0.1/22' 2>/dev/null

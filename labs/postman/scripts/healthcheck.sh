#!/usr/bin/env bash
set -euo pipefail

curl -fsS http://127.0.0.1/ >/dev/null
curl -kfsS https://127.0.0.1:10000/ >/dev/null
redis-cli -h 127.0.0.1 -p 6379 ping | grep -qx "PONG"
pgrep -x sshd >/dev/null
pgrep -f 'miniserv\.pl' >/dev/null

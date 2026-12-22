#!/usr/bin/env bash
set -euo pipefail

curl -fsS http://127.0.0.1/ >/dev/null
curl -kfsS https://127.0.0.1/ >/dev/null
dig +short @127.0.0.1 friendzone.red A | grep -qx "127.0.0.1"
pgrep -x smbd >/dev/null
pgrep -x sshd >/dev/null
pgrep -x cron >/dev/null

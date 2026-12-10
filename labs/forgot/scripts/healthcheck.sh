#!/bin/bash
set -euo pipefail
curl -fsS --max-time 3 http://127.0.0.1/ >/dev/null
mysqladmin --socket=/run/mysqld/mysqld.sock ping --silent >/dev/null
pgrep -x sshd >/dev/null
pgrep -x varnishd >/dev/null
pgrep -f '/opt/forgot/scripts/admin_bot.py' >/dev/null

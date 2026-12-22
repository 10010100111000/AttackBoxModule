#!/usr/bin/env bash
set -euo pipefail

curl -fsS -H 'Host: dev.stocker.ttp' http://127.0.0.1/health >/dev/null
mongo --quiet admin --eval "db.auth('dev', 'IHeardPassphrasesArePrettySecure') && db.adminCommand('ping').ok" 2>/dev/null | grep -q '^1$'
pgrep -x sshd >/dev/null
pgrep -x nginx >/dev/null

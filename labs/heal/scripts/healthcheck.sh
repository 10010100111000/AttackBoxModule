#!/usr/bin/env bash
set -euo pipefail
curl -fsS -H 'Host: heal.ttp' http://127.0.0.1/ >/dev/null
curl -fsS -H 'Host: api.heal.ttp' http://127.0.0.1/ | grep -q 'Rails version'
curl -fsS -H 'Host: take-survey.heal.ttp' http://127.0.0.1/ >/dev/null
test -s /home/ralph/resume-builder/storage/development.sqlite3
test -s /var/lib/ttp/heal/survey-id
pg_isready -h 127.0.0.1 -p 5432 >/dev/null
curl -fsS http://127.0.0.1:8500/v1/agent/self >/dev/null

#!/bin/bash
set -euo pipefail
base="http://127.0.0.1"

"$(dirname "$0")/healthcheck.sh"

test "$(curl -sS -o /dev/null -w '%{http_code}' -H 'Host: caption.ttp' "$base/login")" = "200"
test "$(curl -sS -o /dev/null -w '%{http_code}' -H 'Host: caption.ttp' "$base/")" = "302"

curl -fsS -H 'Host: caption.ttp' "$base/login" -c /tmp/caption-margo.cookies \
  -d 'username=margo&password=vFr%26cS2%230%21' -o /dev/null
curl -fsS -H 'Host: caption.ttp' "$base/home" -b /tmp/caption-margo.cookies | grep -Fq 'Margo Silva'
curl -fsS -H 'Host: caption.ttp' "$base/firewalls?ip=10.10.10.10" -b /tmp/caption-margo.cookies | grep -Fq 'fw-sao-01'
curl -fsS -H 'Host: caption.ttp' "$base/routers" -b /tmp/caption-margo.cookies | grep -Fq 'rtr-sao-core-01'

curl -fsS -H 'Host: caption.ttp' "$base/support" -b /tmp/caption-margo.cookies -c /tmp/caption-margo.cookies \
  -d 'subject=CI+normal+request&message=Smoke+test+support+request' -o /dev/null
curl -fsS -H 'Host: caption.ttp' "$base/support" -b /tmp/caption-margo.cookies | grep -Fq 'CI normal request'

curl -fsS -H 'Host: caption.ttp' "$base/login" -c /tmp/caption-admin.cookies \
  -d 'username=admin&password=cFgjE%400%25l0' -o /dev/null
curl -fsS -H 'Host: caption.ttp' "$base/admin/audit" -b /tmp/caption-admin.cookies | grep -Fq 'network-review'

test "$(curl -sS -o /dev/null -w '%{http_code}' -H 'Host: caption.ttp' "$base/logs" -b /tmp/caption-admin.cookies)" = "403"
test "$(curl -sS -o /dev/null -w '%{http_code}' -H 'Host: caption.ttp' "$base/download?url=http://127.0.0.1:3923/")" = "403"
test "$(curl --path-as-is -sS -o /dev/null -w '%{http_code}' -H 'Host: caption.ttp' "$base//logs" -b /tmp/caption-admin.cookies)" = "403"
test "$(curl -sS -o /dev/null -w '%{http_code}' -H 'Host: caption.ttp' -X XCGFULLBAN "$base/")" = "200"

echo "Caption normal-business and proxy smoke checks passed."

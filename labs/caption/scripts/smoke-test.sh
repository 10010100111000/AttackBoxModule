#!/bin/bash
set -euo pipefail
base="http://127.0.0.1"
host_header="Host: caption.ttp"

set -a
. /etc/caption/portal.env
set +a

"$(dirname "$0")/healthcheck.sh"

test "$(curl -sS -o /dev/null -w '%{http_code}' -H "$host_header" "$base/login")" = "200"
test "$(curl -sS -o /dev/null -w '%{http_code}' -H "$host_header" "$base/")" = "302"

# Original GitBucket default credentials and private repository history.
curl -fsS -u root:root http://127.0.0.1:8080/api/v3/user | grep -Fq '"login":"root"'
rm -rf /tmp/caption-portal-smoke
git clone http://root:root@127.0.0.1:8080/git/root/Caption-Portal.git /tmp/caption-portal-smoke
test "$(git -C /tmp/caption-portal-smoke rev-list --count HEAD)" -ge 2
initial_commit="$(git -C /tmp/caption-portal-smoke rev-list --max-parents=0 HEAD)"
git -C /tmp/caption-portal-smoke show "$initial_commit:config/haproxy/haproxy.cfg" | grep -Fq 'user margo insecure-password'

curl -fsS -H "$host_header" "$base/login" -c /tmp/caption-margo.cookies \
  --data-urlencode 'username=margo' --data-urlencode "password=$CAPTION_MARGO_PASSWORD" -o /dev/null
curl -fsS -H "$host_header" "$base/home" -b /tmp/caption-margo.cookies | grep -Fq 'Margo Silva'
curl -fsS -H "$host_header" "$base/firewalls" -b /tmp/caption-margo.cookies | grep -Fq 'fw-sao-01'
curl -fsS -H "$host_header" "$base/routers" -b /tmp/caption-margo.cookies | grep -Fq 'rtr-sao-core-01'
curl -fsS -H "$host_header" "$base/routers?q=core" -b /tmp/caption-margo.cookies | grep -Fq 'rtr-sao-core-01'
if curl -fsS -H "$host_header" "$base/routers?q=core" -b /tmp/caption-margo.cookies | grep -Fq 'rtr-lon-edge-01'; then
  echo "Router search returned a non-matching device" >&2
  exit 1
fi
curl -fsS -H "$host_header" "$base/firewalls?site=London" -b /tmp/caption-margo.cookies | grep -Fq 'fw-lon-01'
if curl -fsS -H "$host_header" "$base/firewalls?site=London" -b /tmp/caption-margo.cookies | grep -Fq 'fw-sao-01'; then
  echo "Firewall site filter returned a non-matching device" >&2
  exit 1
fi

# Confirm the normal support workflow persists data for the logged-in user.
curl -fsS -D /tmp/caption-support-headers -H "$host_header" "$base/support" -b /tmp/caption-margo.cookies -c /tmp/caption-margo.cookies \
  --data-urlencode 'subject=CI normal request' --data-urlencode 'message=Smoke test support request' -o /dev/null
grep -Eqi '^Location: /support/tickets/[0-9]+' /tmp/caption-support-headers
curl -fsS -H "$host_header" "$base/support" -b /tmp/caption-margo.cookies | grep -Fq 'CI normal request'
ticket_path="$(awk 'tolower($1) == "location:" {print $2}' /tmp/caption-support-headers | tr -d '\r' | tail -n 1)"
curl -fsS -H "$host_header" "$base$ticket_path" -b /tmp/caption-margo.cookies | grep -Fq 'Smoke test support request'

curl -fsS -H "$host_header" "$base/login" -c /tmp/caption-admin.cookies \
  --data-urlencode 'username=admin' --data-urlencode "password=$CAPTION_ADMIN_PASSWORD" -o /dev/null
curl -fsS -H "$host_header" "$base/admin/audit" -b /tmp/caption-admin.cookies | grep -Fq 'network-review'

# Stop the deterministic reviewer briefly to remove timing races from this check.
supervisorctl -c /etc/supervisor/supervisord.conf stop adminbrowser
curl -fsS -X XCGFULLBAN -H "$host_header" "$base/" >/dev/null
curl -fsS -H "$host_header" -H 'X-Forwarded-Host: poison.test' \
  "$base/firewalls" -b /tmp/caption-margo.cookies | grep -Fq 'utm_source=poison.test'
curl -fsS -D /tmp/caption-cache-headers -H "$host_header" \
  "$base/firewalls" -b /tmp/caption-margo.cookies | grep -Fq 'utm_source=poison.test'
grep -qi '^X-Cache: HIT' /tmp/caption-cache-headers
supervisorctl -c /etc/supervisor/supervisord.conf start adminbrowser

# The front proxy still denies the protected paths, including the old slash bypass.
test "$(curl -sS -o /dev/null -w '%{http_code}' -H "$host_header" "$base/logs" -b /tmp/caption-admin.cookies)" = "403"
test "$(curl -sS -o /dev/null -w '%{http_code}' -H "$host_header" "$base/download?url=http://127.0.0.1:3923/")" = "403"
test "$(curl --path-as-is -sS -o /dev/null -w '%{http_code}' -H "$host_header" "$base//logs" -b /tmp/caption-admin.cookies)" = "403"

echo "Caption GitBucket, Portal business, cache and proxy smoke checks passed."

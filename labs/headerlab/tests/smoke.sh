#!/bin/sh
set -eu

BASE_URL="${BASE_URL:-http://headerlab.test}"
EMPLOYEE_JAR="${TMPDIR:-/tmp}/headerlab-employee.cookies"
ADMIN_JAR="${TMPDIR:-/tmp}/headerlab-admin.cookies"
rm -f "$EMPLOYEE_JAR" "$ADMIN_JAR"

curl -fsS "$BASE_URL/health" | grep -qx "ok"
curl -fsS "$BASE_URL/" | grep -q "平台公告"
curl -fsS "$BASE_URL/announcements/gateway-maintenance" | grep -q "网关维护窗口"

curl -sS -c "$EMPLOYEE_JAR" -b "$EMPLOYEE_JAR" -o /dev/null -D /tmp/headerlab-login.headers \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data "username=alex&password=Alex-Employee-26%21" "$BASE_URL/login"
grep -qi "^Location: /dashboard" /tmp/headerlab-login.headers
curl -fsS -b "$EMPLOYEE_JAR" "$BASE_URL/dashboard" | grep -q "你好，Alex Chen"
curl -fsS -b "$EMPLOYEE_JAR" "$BASE_URL/projects" | grep -q "Gateway Modernization"
curl -fsS -b "$EMPLOYEE_JAR" "$BASE_URL/tasks" | grep -q "Review forwarded headers"
curl -fsS -b "$EMPLOYEE_JAR" "$BASE_URL/files" | grep -q "gateway-trust-policy.pdf"

curl -sS -o /dev/null -w "%{http_code}" -H "X-Forwarded-Host: reset-attacker.example" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data "email=alex%40headerlab.test" "$BASE_URL/reset-password" | grep -qx "200"

curl -sS -c "$ADMIN_JAR" -b "$ADMIN_JAR" -o /dev/null -D /tmp/headerlab-admin-login.headers \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data "username=admin&password=HeaderLab-Admin-26%21" "$BASE_URL/login"
grep -qi "^Location: /dashboard" /tmp/headerlab-admin-login.headers
curl -fsS -b "$ADMIN_JAR" "$BASE_URL/admin/outbox" | grep -q "reset-attacker.example"

curl -sS -o /dev/null -w "%{http_code}" -b "$ADMIN_JAR" \\
  -H "X-Forwarded-For: 198.51.100.77" -H "User-Agent: HeaderLab-XFF-Smoke" \\
  -H "Content-Type: application/x-www-form-urlencoded" \\
  --data "username=invalid-user&password=invalid-password" "$BASE_URL/login" | grep -qx "401"
curl -fsS -b "$ADMIN_JAR" "$BASE_URL/admin/audit" | grep -q "198.51.100.77"

curl -fsS -H "X-Forwarded-Host: cache-attacker.example" \
  "$BASE_URL/announcements/gateway-maintenance?scenario=cache-check" >/tmp/headerlab-cache-poison.html
curl -fsS "$BASE_URL/announcements/gateway-maintenance?scenario=cache-check" >/tmp/headerlab-cache-hit.html
grep -q "cache-attacker.example" /tmp/headerlab-cache-hit.html

echo "HeaderLab HTTP smoke acceptance passed."

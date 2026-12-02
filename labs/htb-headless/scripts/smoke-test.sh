#!/bin/sh
# Non-exploit integration checks for the target's normal services and UI.
set -eu
base="http://127.0.0.1:5000"
marker="TTP_HEADLESS_CI_REPORT_MARKER"

curl -fsS "$base/" | grep -qi "UNDER CONSTRUCTION"
curl -fsS "$base/support" | grep -q "Contact Support"
# Verify a legitimate customer support request creates a real retrievable ticket.
curl -fsSL --data-urlencode "fname=CI" --data-urlencode "lname=Customer" \
  --data-urlencode "email=ci@example.invalid" \
  --data-urlencode "phone=0000000000" \
  --data-urlencode "message=Ordinary support inquiry for the team" \
  "$base/support" | grep -Fq "Support request received"
code=$(curl -sS -o /dev/null -w "%{http_code}" "$base/dashboard")
test "$code" = "401"

curl -fsS -A "$marker" \
  --data-urlencode "fname=CI" \
  --data-urlencode "lname=Smoke" \
  --data-urlencode "email=ci@example.invalid" \
  --data-urlencode "phone=0000000000" \
  --data-urlencode "message=<CI> Please review this ordinary support request" \
  "$base/support" >/tmp/headless-support-response.html

report_file=""
for candidate in /home/dvir/app/hacking_reports/*.html; do
  if [ -f "$candidate" ] && grep -q "$marker" "$candidate"; then
    report_file="$candidate"
    break
  fi
done
test -n "$report_file"
report_name=$(basename "$report_file")
attempt=0
while [ "$attempt" -lt 20 ]; do
  if [ -s /tmp/headless-last-reviewed-report ] && grep -Fxq "$report_name" /tmp/headless-last-reviewed-report; then
    break
  fi
  attempt=$((attempt + 1))
  sleep 1
done
grep -Fxq "$report_name" /tmp/headless-last-reviewed-report

admin_cookie='ImFkbWluIg.dmzDkZNEm6CK0oyL1fbM-SnXpH0'
curl -fsS -b "is_admin=$admin_cookie" \
  --data-urlencode "date=2023-09-15" "$base/dashboard" | \
  grep -q "Systems are up and running!"

test "$(id -u dvir)" = "1000"
test -w /home/dvir/app
test -s /home/dvir/user.txt
test -s /root/root.txt
test "$(stat -c '%U:%a' /home/dvir/user.txt)" = "dvir:400"
test "$(stat -c '%U:%a' /root/root.txt)" = "root:600"
test -x /usr/bin/syscheck
grep -Fq './initdb.sh' /usr/bin/syscheck
visudo -cf /etc/sudoers >/dev/null
sudo -l -U dvir | grep -Fq '/usr/bin/syscheck'
ps -eo user,args | grep -E '[a]pp.py' | grep -q '^dvir'
pgrep -f '[i]nspect_reports.py' >/dev/null
ss -lnt | grep -q ':22 '
echo "PASS: Headless non-exploit application/runtime integration checks"

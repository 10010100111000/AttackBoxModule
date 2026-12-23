#!/bin/bash
set -euo pipefail

pgrep -x mongod >/dev/null
pgrep -x sshd >/dev/null
pgrep -x apache2 >/dev/null

mongo --quiet --eval 'db.adminCommand({ping:1}).ok' 2>/dev/null | grep -qx '1'

http_code="$(curl -sS -o /dev/null -w '%{http_code}' http://127.0.0.1/)"
test "$http_code" = "403"

curl -fsS -H 'Host: staging-order.mango.ttp' http://127.0.0.1/ | grep -q 'Welcome Back!'
curl -kfsS -H 'Host: mango.ttp' https://127.0.0.1/ | grep -q 'Search Results: 0 results found'

stat -c '%U:%G:%a' /usr/lib/jvm/java-11-openjdk-amd64/bin/jjs | grep -qx 'root:admin:6754'
test "$(stat -c '%s' /usr/lib/jvm/java-11-openjdk-amd64/bin/jjs)" = "10352"

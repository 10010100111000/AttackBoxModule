#!/bin/bash
set -euo pipefail

pgrep -x mongod >/dev/null
pgrep -x sshd >/dev/null
pgrep -x apache2 >/dev/null

mongo --quiet --eval 'db.adminCommand({ping:1}).ok' 2>/dev/null | grep -qx '1'
mongo --quiet --eval 'db.getSiblingDB("mango").users.count()' 2>/dev/null | grep -qx '2'
mongo --quiet --eval 'db.getSiblingDB("mango").users.findOne({username:"admin"})._id' 2>/dev/null | grep -Fq '5d8e25334f3bf1432628927b'
mongo --quiet --eval 'db.getSiblingDB("mango").users.findOne({username:"mango"})._id' 2>/dev/null | grep -Fq '5d8e25364f3bf1432628927c'
mongo --quiet --eval 'var d=db.getSiblingDB("mango").users.findOne({username:"admin"}); print(Object.keys(d).sort().join(","))' 2>/dev/null | grep -qx '_id,password,service_reference,username'
mongo --quiet --eval 'var d=db.getSiblingDB("mango").users.findOne({username:"mango"}); print(Object.keys(d).sort().join(","))' 2>/dev/null | grep -qx '_id,password,username'
mongo --quiet --eval 'db.getSiblingDB("mango").users.getIndexes().map(function(x){return x.name}).sort().join(",")' 2>/dev/null | grep -qx '_id_'

http_response="$(wget --timeout=5 --tries=1 --server-response -O /dev/null http://127.0.0.1/ 2>&1 || true)"
http_code="$(printf '%s\n' "$http_response" | awk '$1 ~ /^HTTP\// { code=$2 } END { print code }')"
test "$http_code" = "403"

wget --timeout=5 --tries=1 -qO- --header='Host: staging-order.mango.ttp' http://127.0.0.1/ | grep -q 'Welcome Back!'
wget --no-check-certificate --timeout=5 --tries=1 -qO- --header='Host: mango.ttp' https://127.0.0.1/ | grep -q 'Search Results: 0 results found'
wget --no-check-certificate --timeout=5 --tries=1 -qO- --header='Host: mango.ttp.codepen.io' https://127.0.0.1/analytics.php | grep -q '2.7.17/flexmonster.js'
openssl x509 -in /etc/ssl/certs/apache.crt -noout -ext subjectAltName | grep -q 'DNS:mango.ttp.codepen.io'

stat -c '%U:%G:%a' /usr/lib/jvm/java-11-openjdk-amd64/bin/jjs | grep -qx 'root:admin:6754'
test "$(stat -c '%s' /usr/lib/jvm/java-11-openjdk-amd64/bin/jjs)" = "10320"
test "$(mongod --version | sed -n '1s/^db version v//p')" = "4.0.12"
test "$(mongo --version | sed -n '1s/^MongoDB shell version v//p')" = "4.0.12"

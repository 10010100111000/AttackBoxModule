#!/bin/bash
set -euo pipefail

pgrep -x mongod >/dev/null
pgrep -x sshd >/dev/null
pgrep -x apache2 >/dev/null

mongo --quiet --eval '
var users = db.getSiblingDB("mango").users;
var admin = users.findOne({username:"admin"});
var mango = users.findOne({username:"mango"});
if (users.count() !== 2 || !admin || !mango) quit(1);
if (admin._id.toString().indexOf("5d8e25334f3bf1432628927b") === -1) quit(1);
if (mango._id.toString().indexOf("5d8e25364f3bf1432628927c") === -1) quit(1);
if (Object.keys(admin).sort().join(",") !== "_id,password,service_reference,username") quit(1);
if (Object.keys(mango).sort().join(",") !== "_id,password,username") quit(1);
if (users.getIndexes().map(function(x){return x.name}).sort().join(",") !== "_id_") quit(1);
print("mango-seed-ok");
' 2>/dev/null | grep -qx 'mango-seed-ok'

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

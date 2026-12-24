#!/bin/bash
set -euo pipefail

install -d -o mongodb -g mongodb -m 0755 /var/log/mongodb /var/lib/mongodb /run/mongodb
install -d -o root -g root -m 0755 /run/sshd /run/apache2

runuser -u mongodb -- /usr/bin/mongod --config /etc/mongod.conf --fork

ready=0
for attempt in $(seq 1 30); do
    if mongo --quiet --eval 'db.adminCommand({ping:1}).ok' 2>/dev/null | grep -qx '1'; then
        ready=1
        break
    fi
    sleep 1
done

test "$ready" = "1"
mongo --quiet /opt/mango/seed.js

/usr/sbin/sshd
exec apache2ctl -D FOREGROUND

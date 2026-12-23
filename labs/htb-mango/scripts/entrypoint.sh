#!/bin/bash
set -euo pipefail

install -d -m 0755 /run/sshd /run/apache2 /var/log/mongodb /var/lib/mongodb

/usr/bin/mongod --config /etc/mongodb.conf --fork

for attempt in $(seq 1 30); do
    if mongo --quiet --eval 'db.adminCommand({ping:1}).ok' 2>/dev/null | grep -qx '1'; then
        break
    fi
    sleep 1
done

mongo --quiet /opt/mango/seed.js

/usr/sbin/sshd
exec apache2ctl -D FOREGROUND

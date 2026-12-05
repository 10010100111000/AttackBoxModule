#!/bin/sh
set -eu

# The User Flag is fixed by the PR release manifest and baked into the image.
# Startup verifies the seed; it never creates, rotates or accepts Flag values.
test -s /home/puma/user.txt
test -s /home/puma/.maltrail/trails.csv
test "$(stat -c '%U:%a' /home/puma/user.txt)" = "puma:400"
test "$(stat -c '%U' /opt/maltrail/server.py)" = "root"
test "$(stat -c '%U:%a' /etc/maltrail/maltrail.conf)" = "root:644"

mkdir -p /run/sshd /run/supervisor /var/log/maltrail /home/puma/.maltrail /var/lib/request-baskets
chown puma:puma /var/log/maltrail /home/puma/.maltrail
chown rbaskets:rbaskets /var/lib/request-baskets
ssh-keygen -A

exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf

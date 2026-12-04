#!/bin/bash
set -euo pipefail

mkdir -p /run/sshd /var/log/supervisor
ssh-keygen -A

# The SQLite users and model metadata are seeded at image-build time.
# Startup only verifies the baked database and reference model; it never
# generates or rotates a Flag.
test -s /home/app/app/instance/users.db
test -s /home/app/app/models/reference-forecast.h5

exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf

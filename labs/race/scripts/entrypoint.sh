#!/bin/sh
set -eu

mkdir -p /run/sshd /var/run/sshd
if [ ! -f /etc/ssh/ssh_host_ed25519_key ]; then
    ssh-keygen -A
fi

# Temporary prototype defaults only. The final Lab account database and
# service credentials must be reconstructed from the pinned reference data.
exec /usr/bin/supervisord -c /etc/supervisor/conf.d/race.conf

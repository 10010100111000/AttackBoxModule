#!/bin/sh
set -eu

mkdir -p /run/sshd /var/run/sshd
if [ ! -f /etc/ssh/ssh_host_ed25519_key ]; then
    ssh-keygen -A
fi

# Start the target services under Supervisor after ensuring SSH host keys exist.
exec /usr/bin/supervisord -c /etc/supervisor/conf.d/race.conf

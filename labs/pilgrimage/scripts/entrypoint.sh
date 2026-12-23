#!/bin/bash
set -euo pipefail

mkdir -p /run/php /run/sshd /run/supervisor /var/log/supervisor /root/.ssh
chmod 0700 /root/.ssh
if [ ! -s /etc/ssh/ssh_host_ed25519_key ]; then
    ssh-keygen -A
fi

if [ ! -s /var/db/pilgrimage ]; then
    sqlite3 /var/db/pilgrimage < /opt/pilgrimage/schema.sql
fi
chown www-data:www-data /var/db/pilgrimage
chmod 0640 /var/db/pilgrimage

install -o emily -g emily -m 0400 /opt/pilgrimage/flags/user.txt /home/emily/user.txt
install -o root -g root -m 0600 /opt/pilgrimage/flags/root.txt /root/root.txt
chown emily:emily /home/emily
chmod 0750 /home/emily

exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf

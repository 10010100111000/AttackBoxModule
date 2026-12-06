#!/bin/bash
set -euo pipefail
umask 027

mkdir -p /run/sshd /run/varnish /var/lib/varnish /var/varnish /var/log/varnish \
  /var/lib/caption /home/margo/.ssh /home/margo/logs \
  /root/logservice /var/log/supervisor /etc/caption
ssh-keygen -A

chown -R vcache:varnish /run/varnish /var/lib/varnish /var/varnish /var/log/varnish
chown root:caption-web /etc/caption/portal.env
chmod 0640 /etc/caption/portal.env
chown root:caption-web /opt/caption/flags/web.txt /opt/caption/flags/proxy.txt
chmod 0640 /opt/caption/flags/web.txt /opt/caption/flags/proxy.txt

install -o margo -g margo -m 0640 /opt/caption/flags/user.txt /home/margo/user.txt
install -o root -g root -m 0600 /opt/caption/flags/root.txt /root/root.txt

set -a
. /etc/caption/portal.env
set +a
/opt/caption/venv/bin/python /opt/caption/app/init_db.py

chown -R caption-web:caption-web /var/lib/caption
chown -R margo:margo /home/margo
chmod 0750 /home/margo
chmod 0700 /home/margo/.ssh
chmod 0600 /home/margo/.ssh/id_ecdsa /home/margo/.ssh/authorized_keys
chmod 0640 /home/margo/user.txt
find /home/margo/logs -type f -exec chmod 0644 {} +
chown -R root:root /root/logservice
chmod 0600 /root/root.txt

exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf

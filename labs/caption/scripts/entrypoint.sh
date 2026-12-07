#!/bin/bash
set -euo pipefail
umask 027

mkdir -p /run/sshd /run/varnish /var/lib/varnish /var/varnish /var/log/varnish \
  /var/lib/caption /home/margo/.ssh /home/margo/logs \
  /root/logservice /var/log/supervisor /etc/caption
ssh-keygen -A

# Generate credentials in the writable container layer, never in the shared image.
# Keep them stable across a restart of this same instance.
if [ ! -s /etc/caption/portal.env ]; then
  jwt_secret="$(openssl rand -hex 32)"
  admin_password="$(openssl rand -hex 24)"
  cat > /etc/caption/portal.env <<EOF
CAPTION_JWT_SECRET='${jwt_secret}'
CAPTION_DB='/var/lib/caption/portal.db'
CAPTION_FLAG_DIR='/opt/caption/flags'
CAPTION_MARGO_PASSWORD='vFr&cS2#0!'
CAPTION_ADMIN_PASSWORD='${admin_password}'
EOF
fi
chown root:caption-web /etc/caption/portal.env
chmod 0640 /etc/caption/portal.env

if [ ! -s /etc/varnish/secret ]; then
  openssl rand -hex 32 > /etc/varnish/secret
fi
chmod 0600 /etc/varnish/secret

if [ ! -s /home/margo/.ssh/id_ecdsa ]; then
  ssh-keygen -q -t ecdsa -b 521 -N "" -f /home/margo/.ssh/id_ecdsa
  cp /home/margo/.ssh/id_ecdsa.pub /home/margo/.ssh/authorized_keys
fi
chown -R margo:margo /home/margo/.ssh
chmod 0700 /home/margo/.ssh
chmod 0600 /home/margo/.ssh/id_ecdsa /home/margo/.ssh/authorized_keys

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

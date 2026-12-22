#!/usr/bin/env bash
set -euo pipefail

# Ensure idempotent directory ownership and permissions on startup/restart
mkdir -p /run/sshd /run/redis /var/log/redis /var/lib/redis/.ssh /var/webmin
chown -R redis:redis /run/redis /var/log/redis /var/lib/redis
chmod 0700 /var/lib/redis/.ssh

# Start OpenSSH (TCP 22)
/usr/sbin/sshd

# Start Redis as unprivileged redis user (TCP 6379)
su -s /bin/sh redis -c '/usr/bin/redis-server /etc/redis/redis.conf'

# Start Webmin 1.910 MiniServ (HTTPS TCP 10000)
/etc/webmin/start

# Start Apache2 in foreground (HTTP TCP 80)
rm -f /var/run/apache2/apache2.pid
exec apache2ctl -D FOREGROUND

#!/usr/bin/env bash
set -euo pipefail

# Ensure idempotent directory permissions on startup/restart
chmod 0777 /etc/Development
chmod 0755 /etc/general /etc/hole

# Start BIND9 DNS (TCP/UDP 53)
named -u bind

# Start Samba (TCP 139/445)
smbd -D
nmbd -D

# Start vsftpd (TCP 21)
mkdir -p /var/run/vsftpd/empty
vsftpd /etc/vsftpd.conf &

# Start OpenSSH (TCP 22)
mkdir -p /run/sshd
/usr/sbin/sshd

# Start Cron (runs /opt/server_admin/reporter.py as root every minute)
cron

# Start Apache2 in foreground (HTTP 80 & HTTPS 443)
rm -f /var/run/apache2/apache2.pid
exec apache2ctl -D FOREGROUND

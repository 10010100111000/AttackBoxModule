#!/bin/sh
set -eu

chmod 0777 /etc/Development
chmod 0755 /etc/general /etc/Files

# Start BIND9 DNS (TCP/UDP 53)
named -u named -c /etc/bind/named.conf

# Start Samba (TCP 139/445)
mkdir -p /run/samba
smbd -D
nmbd -D

# Start vsftpd (TCP 21)
mkdir -p /var/run/vsftpd/empty
vsftpd /etc/vsftpd/vsftpd.conf &

# Start OpenSSH (TCP 22)
mkdir -p /run/sshd
/usr/sbin/sshd

# Start BusyBox crond (runs /opt/server_admin/reporter.py as root every minute)
crond -b -l 8

# Start Apache2 in foreground (HTTP 80 & HTTPS 443)
rm -f /run/apache2/httpd.pid
exec httpd -D FOREGROUND

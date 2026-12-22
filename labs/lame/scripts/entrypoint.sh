#!/usr/bin/env bash
set -euo pipefail

mkdir -p /run/sshd /var/run/vsftpd/empty /usr/local/samba/private /usr/local/samba/var/locks /srv/ftp /var/lib/samba/printers

# Start OpenSSH (TCP 22)
/usr/sbin/sshd

# Start vsftpd (TCP 21, anonymous read-only empty dir)
/usr/sbin/vsftpd /etc/vsftpd.conf &

# Start Samba 3.0.20 nmbd + smbd in foreground (TCP 139/445)
/usr/local/samba/sbin/nmbd -D -s /usr/local/samba/lib/smb.conf
exec /usr/local/samba/sbin/smbd -F -S -s /usr/local/samba/lib/smb.conf

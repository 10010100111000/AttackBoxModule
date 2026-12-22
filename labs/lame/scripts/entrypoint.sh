#!/usr/bin/env bash
set -euo pipefail

mkdir -p /run/sshd /var/run/vsftpd/empty /usr/local/samba/private /usr/local/samba/var/locks /srv/ftp /var/lib/samba/printers /var/log

/usr/sbin/sshd
/usr/sbin/vsftpd /etc/vsftpd.conf &

# Original vulnerable DistCC service, deliberately running as the unprivileged daemon account.
/usr/local/distcc/bin/distccd --daemon --allow 0.0.0.0/0 --listen 0.0.0.0 --port 3632 --user daemon --log-file /var/log/distccd.log

/usr/local/samba/sbin/nmbd -D -s /usr/local/samba/lib/smb.conf
exec /usr/local/samba/sbin/smbd -F -S -s /usr/local/samba/lib/smb.conf

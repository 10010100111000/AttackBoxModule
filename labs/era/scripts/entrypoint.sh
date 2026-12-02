#!/bin/bash
set -euo pipefail
mkdir -p /run/sshd /run/php /var/log/nginx /var/run/vsftpd/empty
ssh-keygen -A >/dev/null 2>&1
/usr/sbin/php-fpm8.2 -F & p1=$!
/usr/sbin/sshd -D -e & p2=$!
/usr/sbin/vsftpd /etc/vsftpd.conf & p3=$!
/usr/sbin/cron -f & p4=$!
/usr/sbin/nginx -g 'daemon off;' & p5=$!
trap 'kill "$p1" "$p2" "$p3" "$p4" "$p5" 2>/dev/null || true' EXIT INT TERM
wait -n "$p1" "$p2" "$p3" "$p4" "$p5"

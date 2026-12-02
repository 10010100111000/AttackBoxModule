#!/bin/bash
set -euo pipefail
# CI baked all five seeds into the image. There is no runtime Flag generation.
for name in archive identity ftp user root; do test -s "/opt/era/flags/$name.txt"; done
test -s /var/www/file/files/site-backup-30-08-24.zip
test -s /var/www/file/files/signing.zip
test -s /opt/era/template.sqlite
mkdir -p /run/sshd /run/php /var/log/nginx /var/run/vsftpd/empty
cp /opt/era/template.sqlite /var/lib/era/filedb.sqlite
chown www-data:www-data /var/lib/era/filedb.sqlite
chmod 0660 /var/lib/era/filedb.sqlite
ssh-keygen -A >/dev/null 2>&1
/usr/sbin/php-fpm8.2 -F &
p1=$!
/usr/sbin/sshd -D -e &
p2=$!
/usr/sbin/vsftpd /etc/vsftpd.conf &
p3=$!
/usr/sbin/cron -f &
p4=$!
/usr/sbin/nginx -g 'daemon off;' &
p5=$!
stop() {
  kill "$p1" "$p2" "$p3" "$p4" "$p5" 2>/dev/null || true
  wait 2>/dev/null || true
}
trap stop EXIT INT TERM
wait -n "$p1" "$p2" "$p3" "$p4" "$p5"

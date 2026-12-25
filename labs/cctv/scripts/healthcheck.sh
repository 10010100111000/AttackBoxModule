#!/usr/bin/env bash
set -euo pipefail

mysqladmin --protocol=socket --socket=/var/run/mysqld/mysqld.sock -uroot ping >/dev/null
test -f /var/lib/cctv/db-initialized
mysql --protocol=socket --socket=/var/run/mysqld/mysqld.sock -uroot -N -e "SELECT COUNT(*) FROM zm.Users" | grep -qx 3
test "$(stat -c '%U:%G:%a' /var/run/mysqld)" = "mysql:mysql:770"
test "$(stat -c '%U:%G:%a' /var/run/mysqld/mysqld.sock)" = "mysql:mysql:660"
runuser -u www-data -- env MYSQL_PWD=zmpass mysql --protocol=socket --socket=/var/run/mysqld/mysqld.sock --user=zmuser -N -e "SELECT COUNT(*) FROM zm.Users" | grep -qx 3
curl -fsS -H 'Host: cctv.ttp' http://127.0.0.1/ >/dev/null
curl -sS -o /dev/null -H 'Host: cctv.ttp' http://127.0.0.1/zm/
curl -fsS http://127.0.0.1:8765/ >/dev/null
for port in 22 1935 3306 33060 5000 7999 8554 8888 9081; do
  timeout 2 bash -c ">/dev/tcp/127.0.0.1/$port"
done

# A listening port is not enough: require a real frame from Motion's MJPEG output.
timeout 8 ffmpeg -hide_banner -loglevel error -f mpjpeg \
  -i http://127.0.0.1:9081/ -frames:v 1 -f null - >/dev/null 2>&1
test -s /opt/video/backups/server.log

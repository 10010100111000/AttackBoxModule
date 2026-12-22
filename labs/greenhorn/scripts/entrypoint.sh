#!/usr/bin/env bash
set -euo pipefail

mkdir -p /run/php /var/log/supervisor
/usr/sbin/nginx -t
/usr/sbin/php-fpm7.4 -t
chown -R git:git /var/lib/gitea
exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf

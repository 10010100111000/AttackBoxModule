#!/bin/sh
set -eu
mkdir -p /run/php /run/sshd /run/nginx
ssh-keygen -A
chown -R www-data:www-data /var/www/portal.variatype.test/public/files
chmod 2775 /var/www/portal.variatype.test/public /var/www/portal.variatype.test/public/files
exec /usr/bin/supervisord -c /etc/supervisor/conf.d/variatype.conf

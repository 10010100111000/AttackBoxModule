#!/bin/bash
set -euo pipefail

cd /var/www/app
ssh-keygen -A
mkdir -p /run/sshd /var/www/app/storage/framework/cache /var/www/app/storage/framework/sessions /var/www/app/storage/framework/views
chown -R www-data:www-data /var/www/app/storage /var/www/app/bootstrap/cache /var/www/app/database
chmod -R 775 /var/www/app/storage /var/www/app/bootstrap/cache
su -s /bin/sh www-data -c 'cd /var/www/app && php artisan migrate --force && php artisan db:seed --force'
php artisan storage:link >/dev/null 2>&1 || true
exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf

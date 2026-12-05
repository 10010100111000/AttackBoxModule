#!/bin/sh
set -eu

mkdir -p /var/lib/campus-hub
chown -R www-data:www-data /var/lib/campus-hub
php /var/www/campushub/database/seed.php
chown -R www-data:www-data /var/lib/campus-hub

exec "$@"

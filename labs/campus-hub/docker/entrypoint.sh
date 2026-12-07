#!/bin/sh
set -eu

php /var/www/campushub/database/seed.php
exec "$@"

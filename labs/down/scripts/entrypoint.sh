#!/bin/sh
set -eu
test -s /home/www-data/user.txt
exec "$@"

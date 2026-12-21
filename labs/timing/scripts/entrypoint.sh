#!/usr/bin/env bash
set -euo pipefail

service mariadb start

mysql -u root < /opt/timing/init.sql

exec apache2-foreground

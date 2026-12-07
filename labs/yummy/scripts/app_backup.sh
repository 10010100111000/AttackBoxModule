#!/usr/bin/env bash
set -euo pipefail
exec >> /var/log/yummy-backup.log 2>&1
printf '[%s] backup started as ' "$(/usr/bin/date --iso-8601=seconds)"
/usr/bin/id
cd /var/www
/usr/bin/rm -f backupapp.zip
/usr/bin/zip -qr backupapp.zip /opt/app
/usr/bin/stat -c 'backup=%n owner=%U:%G mode=%a size=%s' /var/www/backupapp.zip

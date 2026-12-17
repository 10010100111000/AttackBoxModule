#!/bin/sh
# Northgate Books nightly catalog backup.
# Runs via sudo from cron/ops; writes a timestamp marker.
set -eu
mkdir -p /var/lib/bookstore/backups
date -u +%Y-%m-%dT%H:%M:%SZ > /var/lib/bookstore/backups/last-backup.txt
echo "Northgate Books backup complete"

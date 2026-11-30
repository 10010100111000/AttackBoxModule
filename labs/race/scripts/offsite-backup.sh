#!/usr/bin/env bash
set -e

OFFSITE_HOST="offsite-backup.race.vl"
SOURCE_DIR="/var/www/html/racers/backup/"

# Disabled USER/PASS for security reasons. Will be provided via environment from cron.
# OFFSITE_USER="max"
# OFFSITE_PASS="ruxai0GaemaS1Rah"

/usr/bin/curl --resolve offsite-backup.race.vl:22:127.0.0.1 --insecure --connect-timeout 60 -u "${OFFSITE_USER}:${OFFSITE_PASS}" -T "${SOURCE_DIR}" "sftp://${OFFSITE_HOST}/backups/"

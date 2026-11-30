#!/usr/bin/bash

OFFSITE_HOST="offsite-backup.race.vl"
SOURCE_DIR="/var/www/html/racers/backup/"
# Keep the credentials in the process URL, as on the reference host. curl
# clears the argument passed to --user/-u on some builds, hiding the clue.
/usr/bin/curl --insecure --connect-timeout 60 -T "$SOURCE_DIR" "sftp://${OFFSITE_USER}:${OFFSITE_PASS}@${OFFSITE_HOST}/backups/"

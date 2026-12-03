#!/usr/bin/env bash
set -euo pipefail

BASE=/var/www/HackNet
BACKUPS="$BASE/backups"
DB_ROOT_PASSWORD="${DB_ROOT_PASSWORD:?DB_ROOT_PASSWORD is required}"
GPG_KEY_PASSPHRASE="${GPG_KEY_PASSPHRASE:?GPG_KEY_PASSPHRASE is required}"

mariadb --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" -e \
  "DROP DATABASE IF EXISTS hacknet_archive; CREATE DATABASE hacknet_archive CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;"
mariadb --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" hacknet_archive < "$BASE/archive/create.sql"
mariadb-dump --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" --skip-comments --compact --single-transaction hacknet_archive > /tmp/backup01.sql

mariadb --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" hacknet_archive < "$BASE/archive/add_root_password.sql"
mariadb-dump --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" --skip-comments --compact --single-transaction hacknet_archive > /tmp/backup02.sql

mariadb --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" hacknet_archive < "$BASE/archive/add_followup.sql"
mariadb-dump --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" --skip-comments --compact --single-transaction hacknet_archive > /tmp/backup03.sql

mariadb --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" -e "DROP DATABASE hacknet_archive;"

install -d -o sandy -g www-data -m 0700 /home/sandy/.gnupg
chown -R sandy:www-data /home/sandy/.gnupg

if ! su -s /bin/bash sandy -c 'gpg --batch --with-colons --list-secret-keys 2>/dev/null | grep -q "^sec:"'; then
    su -s /bin/bash sandy -c "gpg --batch --pinentry-mode loopback --passphrase '${GPG_KEY_PASSPHRASE}' --quick-generate-key 'Sandy (My key for backups) <sandy@hacknet.trytopwn.test>' rsa1024 sign 0"
    FPR="$(su -s /bin/bash sandy -c 'gpg --batch --with-colons --list-secret-keys 2>/dev/null' | awk -F: '$1 == "fpr" { print $10; exit }')"
    test -n "$FPR"
    su -s /bin/bash sandy -c "gpg --batch --pinentry-mode loopback --passphrase '${GPG_KEY_PASSPHRASE}' --quick-add-key '${FPR}' rsa1024 encr 0"
    su -s /bin/bash sandy -c "gpg --batch --yes --pinentry-mode loopback --passphrase '${GPG_KEY_PASSPHRASE}' --armor --output '/home/sandy/.gnupg/private-keys-v1.d/armored_key.asc' --export-secret-keys '${FPR}'"
fi

FPR="$(su -s /bin/bash sandy -c 'gpg --batch --with-colons --list-secret-keys 2>/dev/null' | awk -F: '$1 == "fpr" { print $10; exit }')"
test -n "$FPR"

for version in 01 02 03; do
    chown sandy:www-data "/tmp/backup${version}.sql"
    su -s /bin/bash sandy -c "gpg --batch --yes --trust-model always --recipient '${FPR}' --output '${BACKUPS}/backup${version}.sql.gpg' --encrypt '/tmp/backup${version}.sql'"
done

rm -f /tmp/backup01.sql /tmp/backup02.sql /tmp/backup03.sql
chown -R sandy:www-data "$BACKUPS" /home/sandy/.gnupg
chmod 0644 "$BACKUPS"/*.gpg
chmod 0700 /home/sandy/.gnupg
tar -czf /home/sandy/hacknet-recovery.tar \
    -C /home/sandy/.gnupg/private-keys-v1.d armored_key.asc \
    -C "$BACKUPS" backup01.sql.gpg backup02.sql.gpg backup03.sql.gpg
chown sandy:www-data /home/sandy/hacknet-recovery.tar
chmod 0600 /home/sandy/hacknet-recovery.tar
rm -f "$BASE"/archive/*.sql
touch "$BACKUPS/.archive-ready"
chown sandy:www-data "$BACKUPS/.archive-ready"

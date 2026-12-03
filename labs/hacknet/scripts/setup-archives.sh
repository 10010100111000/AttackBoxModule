#!/usr/bin/env bash
set -euo pipefail
umask 077

BASE=/var/www/HackNet
BACKUPS="$BASE/backups"
ARCHIVE_SOURCE=/usr/local/share/hacknet/archive
DB_ROOT_PASSWORD="$(cat /root/.hacknet-db-root-password)"
LINUX_ROOT_PASSWORD="$(cat /root/.hacknet-root-password)"
GPG_KEY_PASSPHRASE="$(cat /root/.hacknet-gpg-passphrase)"

mariadb --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" -e \
  "DROP DATABASE IF EXISTS hacknet_archive; CREATE DATABASE hacknet_archive CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;"
mariadb --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" hacknet_archive < "$ARCHIVE_SOURCE/create.sql"
mariadb-dump --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" --skip-comments --compact --single-transaction hacknet_archive > /tmp/backup01.sql

mariadb --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" hacknet_archive <<SQL
INSERT INTO SocialNetwork_socialmessage (id,date,text,is_read,recipient_id,sender_id) VALUES
(3,'2024-12-29 20:29:36.987384','Hey, can you share the MySQL root password with me? I need to make some changes to the database.',1,22,18),
(4,'2024-12-29 20:29:55.938483','The root password? What kind of changes are you planning?',1,18,22),
(5,'2024-12-29 20:30:14.430878','Just tweaking some schema settings for the new project. Won’t take long, I promise.',1,22,18),
(6,'2024-12-29 20:30:41.806921','Alright. Be careful. The password is ${LINUX_ROOT_PASSWORD}. Let me know when you are done.',1,18,22),
(7,'2024-12-29 20:30:56.880458','Got it. Thanks a lot! I will let you know as soon as I am finished.',1,22,18);
SQL
mariadb-dump --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" --skip-comments --compact --single-transaction hacknet_archive > /tmp/backup02.sql

mariadb --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" hacknet_archive < "$ARCHIVE_SOURCE/add_followup.sql"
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
touch "$BACKUPS/.archive-ready"
chown sandy:www-data "$BACKUPS/.archive-ready"
rm -f /root/.hacknet-gpg-passphrase

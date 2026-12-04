#!/usr/bin/env bash
set -euo pipefail
trap 'status=$?; printf "HackNet archive setup failed at line %s (exit %s)\\n" "$LINENO" "$status" >&2' ERR
umask 077

BASE=/var/www/HackNet
BACKUPS="$BASE/backups"
ARCHIVE_SOURCE=/usr/local/share/hacknet/archive
DB_ROOT_PASSWORD="$(cat /root/.hacknet-db-root-password)"
LINUX_ROOT_PASSWORD="$(cat /root/.hacknet-root-password)"
GPG_KEY_PASSPHRASE="$(cat /root/.hacknet-gpg-passphrase)"
BACKUP_STAGE_FLAG="$(cat /root/.hacknet-backup-flag)"

mariadb --default-character-set=utf8mb4 --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" -e \
  "DROP DATABASE IF EXISTS hacknet_archive; CREATE DATABASE hacknet_archive CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;"

mariadb-dump --default-character-set=utf8mb4 --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" --single-transaction hacknet \
  | mariadb --default-character-set=utf8mb4 --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" hacknet_archive

mariadb --default-character-set=utf8mb4 --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" hacknet_archive < "$ARCHIVE_SOURCE/base-messages.sql"
BASE_MESSAGE_COUNT="$(mariadb --default-character-set=utf8mb4 --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" hacknet_archive -N -e 'SELECT COUNT(*) FROM SocialNetwork_socialmessage')"
test "$BASE_MESSAGE_COUNT" = "41"
mariadb-dump --default-character-set=utf8mb4 --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" --skip-comments --compact --single-transaction hacknet_archive > /tmp/backup01.sql

mariadb --default-character-set=utf8mb4 --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" hacknet_archive <<SQL
INSERT INTO SocialNetwork_socialmessage (id,date,text,is_read,sender_id,recipient_id) VALUES
(47,'2024-12-29 20:29:36.987384','Hey, can you share the MySQL root password with me? I need to make some changes to the database.',1,22,18),
(48,'2024-12-29 20:29:55.938483','The root password? What kind of changes are you planning?',1,18,22),
(49,'2024-12-29 20:30:14.430878','Just tweaking some schema settings for the new project. Won’t take long, I promise.',1,22,18),
(50,'2024-12-29 20:30:41.806921','Alright. But be careful, okay? Here’s the password: ${LINUX_ROOT_PASSWORD}. Let me know when you’re done.',1,18,22),
(51,'2024-12-29 20:30:56.880458','Got it. Thanks a lot! I’ll let you know as soon as I’m finished.',1,22,18),
(52,'2024-12-29 20:31:16.112930','Cool. If anything goes wrong, ping me immediately.',0,18,22),
(53,'2024-12-29 20:31:45.000000','Backup review marker: ${BACKUP_STAGE_FLAG}.',1,22,18);
SQL
SECOND_MESSAGE_COUNT="$(mariadb --default-character-set=utf8mb4 --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" hacknet_archive -N -e 'SELECT COUNT(*) FROM SocialNetwork_socialmessage')"
test "$SECOND_MESSAGE_COUNT" = "48"
if grep -Fq "${LINUX_ROOT_PASSWORD}" /tmp/backup01.sql; then
    echo "Root credential leaked into baseline backup01" >&2
    exit 1
fi
if grep -Fq "${BACKUP_STAGE_FLAG}" /tmp/backup01.sql; then
    echo "Backup checkpoint marker leaked into baseline backup01" >&2
    exit 1
fi
mariadb-dump --default-character-set=utf8mb4 --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" --skip-comments --compact --single-transaction hacknet_archive > /tmp/backup02.sql
grep -Fq "Alright. But be careful, okay? Here’s the password: ${LINUX_ROOT_PASSWORD}. Let me know when you’re done." /tmp/backup02.sql
grep -Fq "Backup review marker: ${BACKUP_STAGE_FLAG}." /tmp/backup02.sql

mariadb --default-character-set=utf8mb4 --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" hacknet_archive < "$ARCHIVE_SOURCE/add_followup.sql"
THIRD_MESSAGE_COUNT="$(mariadb --default-character-set=utf8mb4 --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" hacknet_archive -N -e 'SELECT COUNT(*) FROM SocialNetwork_socialmessage')"
test "$THIRD_MESSAGE_COUNT" = "49"
mariadb-dump --default-character-set=utf8mb4 --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" --skip-comments --compact --single-transaction hacknet_archive > /tmp/backup03.sql
mariadb --default-character-set=utf8mb4 --protocol=socket -uroot -p"${DB_ROOT_PASSWORD}" -e "DROP DATABASE hacknet_archive;"

install -d -o sandy -g sandy -m 0700 /home/sandy/.gnupg
chown -R sandy:sandy /home/sandy/.gnupg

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
    su -s /bin/bash sandy -c "gpg --batch --yes --pinentry-mode loopback --passphrase '${GPG_KEY_PASSPHRASE}' --decrypt '${BACKUPS}/backup${version}.sql.gpg' >/dev/null"
done

rm -f /tmp/backup01.sql /tmp/backup02.sql /tmp/backup03.sql
chown -R sandy:sandy "$BACKUPS" /home/sandy/.gnupg
chmod 0644 "$BACKUPS"/*.sql.gpg
chmod 0700 /home/sandy/.gnupg
touch "$BACKUPS/.archive-ready"
chown sandy:sandy "$BACKUPS/.archive-ready"
rm -f /root/.hacknet-gpg-passphrase

#!/usr/bin/env bash
set -euo pipefail

echo "CHECK mariadb"
mariadb-admin --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot ping --silent

echo "CHECK Roundcube HTTP"
curl --max-time 5 -fsS -H 'Host: mail.outbound.test' http://127.0.0.1/ | grep -q '"rcversion":10610'

echo "CHECK player and internal service ports"
nc -z 127.0.0.1 22
nc -z 127.0.0.1 143
nc -z 127.0.0.1 587

echo "CHECK Jacob identity Flag seed"
identity_count="$(mariadb --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot -N roundcube -e "SELECT COUNT(*) FROM identities i JOIN users u ON u.user_id=i.user_id WHERE u.username='jacob' AND i.standard=1 AND i.signature LIKE 'Outbound support signature.%'")"
test "$identity_count" -ge 1

echo "CHECK Jacob IMAP inbox"
mailbox_status="$(timeout 5 doveadm mailbox status -u jacob messages INBOX)"
mailbox_count="$(printf '%s\n' "$mailbox_status" | grep -oE 'messages=[0-9]+' | cut -d= -f2)"
test -n "$mailbox_count" && test "$mailbox_count" -ge 3
echo "CHECK complete: Jacob INBOX messages=$mailbox_count"

#!/usr/bin/env bash
set -euo pipefail

mysqladmin --protocol=socket -uroot ping --silent >/dev/null
/usr/local/bin/mongo --quiet --host 127.0.0.1:27017 \
  --eval 'db.isMaster().ismaster' 2>/dev/null | grep -q '^true

test -S /run/dbus/system_bus_socket
dbus-send --system --dest=org.freedesktop.DBus --type=method_call \
  --print-reply / org.freedesktop.DBus.ListNames >/dev/null 2>&1

status=$(curl -sS -o /dev/null -w '%{http_code}' http://127.0.0.1/)
test "$status" = '403'
test -S /run/php-fpm/www.sock
office_page=$(curl -fsS -H 'Host: office.paper' http://127.0.0.1/)
printf '%s' "$office_page" | grep -Fq 'Blunder Tiffin'

curl -fsS -H 'Host: chat.office.paper' \
  http://127.0.0.1/api/info | jq -e '.version == "3.18.2"' >/dev/null

pkaction --version 2>&1 | grep -q '0.115'
rpm -q --qf '%{VERSION}-%{RELEASE}\n' polkit | grep -Fx '0.115-11.el8'
ss -lnt | grep -q ':22 '
ss -lnt | grep -q ':80 '
ss -lnt | grep -q ':443 '
pgrep -x httpd >/dev/null
pgrep -x php-fpm >/dev/null
pgrep -x sshd >/dev/null
pgrep -x mongod >/dev/null
pgrep -f '[h]ubot.*--adapter rocketchat' >/dev/null


test -S /run/dbus/system_bus_socket
dbus-send --system --dest=org.freedesktop.DBus --type=method_call \
  --print-reply / org.freedesktop.DBus.ListNames >/dev/null 2>&1

status=$(curl -sS -o /dev/null -w '%{http_code}' http://127.0.0.1/)
test "$status" = '403'
test -S /run/php-fpm/www.sock
office_page=$(curl -fsS -H 'Host: office.paper' http://127.0.0.1/)
printf '%s' "$office_page" | grep -Fq 'Blunder Tiffin'

curl -fsS -H 'Host: chat.office.paper' \
  http://127.0.0.1/api/info | jq -e '.version == "3.18.2"' >/dev/null

pkaction --version 2>&1 | grep -q '0.115'
rpm -q --qf '%{VERSION}-%{RELEASE}\n' polkit | grep -Fx '0.115-11.el8'
ss -lnt | grep -q ':22 '
ss -lnt | grep -q ':80 '
ss -lnt | grep -q ':443 '
pgrep -x httpd >/dev/null
pgrep -x php-fpm >/dev/null
pgrep -x sshd >/dev/null
pgrep -x mongod >/dev/null
pgrep -f '[h]ubot.*--adapter rocketchat' >/dev/null

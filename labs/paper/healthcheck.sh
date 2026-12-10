#!/usr/bin/env bash
set -euo pipefail

trap 'status=$?; printf "[healthcheck] failed at line %s: %s (exit %s)\n" "$LINENO" "$BASH_COMMAND" "$status" >&2; exit "$status"' ERR

mysqladmin --protocol=socket -uroot ping --silent >/dev/null
/usr/local/bin/mongo --quiet --host 127.0.0.1:27017 \
  --eval 'db.isMaster().ismaster' 2>/dev/null | grep -q '^true$'

test -S /run/dbus/system_bus_socket
pgrep -x polkitd >/dev/null
pgrep -x accounts-daemon >/dev/null
bus_names=$(dbus-send --system --dest=org.freedesktop.DBus --type=method_call \
  --print-reply /org/freedesktop/DBus org.freedesktop.DBus.ListNames)
printf '%s' "$bus_names" | grep -Fq 'org.freedesktop.PolicyKit1'
printf '%s' "$bus_names" | grep -Fq 'org.freedesktop.Accounts'

status=$(curl -sS -o /dev/null -w '%{http_code}' http://127.0.0.1/)
test "$status" = '403'

test -S /run/php-fpm/www.sock
office_page=$(curl -fsS -H 'Host: office.paper' http://127.0.0.1/)
printf '%s' "$office_page" | grep -Fq 'Blunder Tiffin'

curl -fsS -H 'Host: chat.office.paper' \
  http://127.0.0.1/api/info | jq -e '.version == "3.18.2"' >/dev/null

rpm -q --qf '%{VERSION}-%{RELEASE}\n' polkit | grep -Fx '0.115-11.el8'
ss -lnt | grep -q ':22 '
ss -lnt | grep -q ':80 '
ss -lnt | grep -q ':443 '
pgrep -x httpd >/dev/null
pgrep -x php-fpm >/dev/null
pgrep -x sshd >/dev/null
pgrep -x mongod >/dev/null
pgrep -f '[h]ubot.*--adapter rocketchat' >/dev/null

#!/usr/bin/env bash
set -euo pipefail
: "${GUARDIAN_DOMAIN:?GUARDIAN_DOMAIN is required}"

mysqladmin --protocol=socket --socket=/run/mysql/guardian.sock -uroot -p'Gu4rd14n_un1_1s_th3_b3st' ping --silent >/dev/null
curl -fsS -H "Host: guardian.${GUARDIAN_DOMAIN}" http://127.0.0.1/ >/dev/null
curl -fsS -H "Host: portal.guardian.${GUARDIAN_DOMAIN}" http://127.0.0.1/login.php >/dev/null
curl -fsS -H "Host: gitea.guardian.${GUARDIAN_DOMAIN}" http://127.0.0.1/ >/dev/null
raw_headers="$(curl -fsS -D - -o /dev/null -H "Host: gitea.guardian.${GUARDIAN_DOMAIN}" "http://127.0.0.1:3000/Guardian/guardian.${GUARDIAN_DOMAIN}/raw/branch/main/index.html")"
printf '%s\n' "$raw_headers" | grep -Eiq '^Content-Type: text/html'
review_pid="$(pgrep -f '[r]eview.py' | head -n 1)"
test -n "$review_pid"
grep -zFq "GUARDIAN_BASE_URL=http://portal.guardian.$GUARDIAN_DOMAIN" "/proc/$review_pid/environ"

for flag in   /var/lib/guardian/flags/lecturer.txt   /var/lib/guardian/flags/admin.txt   /var/lib/guardian/flags/web.txt   /home/jamil/user.txt   /home/mark/mark.txt   /root/root.txt
do
  test -s "$flag"
done

chat_record="$(mysql --protocol=socket --socket=/run/mysql/guardian.sock -uroot -p'Gu4rd14n_un1_1s_th3_b3st' -Nse 'SELECT message FROM guardiandb.messages WHERE message_id=5')"
chat_flag="$(cat /opt/guardian/flags/chat_idor.txt)"
grep -Fq "$chat_flag" <<< "$chat_record"

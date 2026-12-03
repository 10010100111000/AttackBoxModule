#!/bin/bash
set -euo pipefail
target=era-ci
if [ "$#" -gt 0 ]; then target="$1"; fi
for i in $(seq 1 45); do
  status="$(docker inspect --format '{{if .State.Health}}{{.State.Health.Status}}{{else}}none{{end}}' "$target")"
  if [ "$status" = healthy ]; then break; fi
  if [ "$status" = unhealthy ]; then docker logs "$target" >&2; exit 1; fi
  sleep 3
done
test "$(docker inspect --format '{{.State.Health.Status}}' "$target")" = healthy
docker exec "$target" bash -ec '
set -eEuo pipefail
trap "echo Era smoke failed near line \$LINENO >&2" ERR
php -m | grep -i sqlite3 >/dev/null
php -m | grep -i ssh2 >/dev/null
php -m | grep -i zip >/dev/null
for p in /var/www/file/*.php; do php -l "$p"; done
php -l /usr/local/lib/era/seed.php
nginx -t
curl -fsS -H "Host: era.test" http://127.0.0.1/ | grep -F "Spaces for" >/dev/null
curl -fsS -H "Host: era.test" http://127.0.0.1/ | grep -F "id=" >/dev/null
curl -fsS -H "Host: era.test" http://127.0.0.1/ | grep -F "file.era.test/" >/dev/null
echo "PASS complete studio navigation and file portal entry"
curl -fsS -H "Host: file.era.test" http://127.0.0.1/ | grep -F "Welcome to Era Storage!" >/dev/null
curl -fsS -H "Host: file.era.test" http://127.0.0.1/assets/identity.css | grep -F "Identity by HTML5 UP" >/dev/null
curl -fsS -H "Host: file.era.test" http://127.0.0.1/assets/era.css | grep -F ".era-menu" >/dev/null
curl -fsS -H "Host: file.era.test" http://127.0.0.1/login.php | grep -F "id=\"wrapper\"" >/dev/null
test "$(curl -sS -o /dev/null -w "%{http_code}" -H "Host: file.era.test" http://127.0.0.1/does-not-exist.php)" = 404
curl -fsS -H "Host: file.era.test" http://127.0.0.1/login.php | grep -F "Sign in" >/dev/null
curl -fsS -H "Host: file.era.test" http://127.0.0.1/register.php | grep -F "Create an account" >/dev/null
curl -fsS -H "Host: file.era.test" http://127.0.0.1/security_login.php | grep -F "security questions" >/dev/null
curl -fsS -H "Host: file.era.test" http://127.0.0.1/ | grep -F "href=\"/register.php\">Create Account</a>" >/dev/null
curl -fsS -H "Host: file.era.test" http://127.0.0.1/login.php | grep -F "href=\"/register.php\">Create an account</a>" >/dev/null
curl -fsS -H "Host: file.era.test" http://127.0.0.1/security_login.php | grep -F "href=\"/register.php\">Create an account</a>" >/dev/null
test "$(curl -sS -o /dev/null -w "%{http_code}" -H "Host: file.era.test" http://127.0.0.1/files/site-backup-30-08-24.zip)" = 403
test "$(curl -sS -o /dev/null -w "%{http_code}" -H "Host: file.era.test" "http://127.0.0.1/download.php?id=54&dl=true")" = 302
echo "PASS: direct backup storage is denied and unauthenticated IDOR is blocked"
curl -fsS -H "Host: file.era.test" -d "username=eraciuser&password=TestPass123" http://127.0.0.1/register.php >/dev/null
curl -fsS -H "Host: file.era.test" -c /tmp/era-ci-cookie -b /tmp/era-ci-cookie -d "username=eraciuser&password=TestPass123" http://127.0.0.1/login.php >/dev/null
curl -fsS -H "Host: file.era.test" -b /tmp/era-ci-cookie http://127.0.0.1/manage.php | grep -F "Manage files" >/dev/null

echo "CHECK real upload and download for a new regular account"
printf "ERA ordinary upload smoke fixture\n" > /tmp/era-upload.txt
upload_page="$(curl -fsS -H "Host: file.era.test" -b /tmp/era-ci-cookie -F "uploaded_file=@/tmp/era-upload.txt;filename=era-smoke.txt" http://127.0.0.1/upload.php)"
printf "%s\n" "$upload_page" | grep -F "Upload saved with file ID" >/dev/null
uploaded_id="$(printf "%s\n" "$upload_page" | grep -oE "Upload saved with file ID [0-9]+" | tail -n 1 | grep -oE "[0-9]+$")"
test -n "$uploaded_id"
curl -fsS -H "Host: file.era.test" -b /tmp/era-ci-cookie "http://127.0.0.1/download.php?id=$uploaded_id" | grep -F "Your download is ready" >/dev/null
curl -fsS -H "Host: file.era.test" -b /tmp/era-ci-cookie "http://127.0.0.1/download.php?id=$uploaded_id&dl=true" | cmp - /tmp/era-upload.txt
curl -fsS -H "Host: file.era.test" -b /tmp/era-ci-cookie "http://127.0.0.1/manage.php?q=era-smoke" | grep -F "era-smoke" >/dev/null
curl -fsS -H "Host: file.era.test" -b /tmp/era-ci-cookie "http://127.0.0.1/manage.php?q=absent" | grep -F "No files found" >/dev/null
echo "PASS searchable owner file list"
echo "PASS normal account file storage"
php -r '\''
$d=new SQLite3("/var/lib/era/filedb.sqlite");
if($d->querySingle("SELECT count(*) FROM users")<5) exit(1);
if($d->querySingle("SELECT count(*) FROM files WHERE file_id IN (54,150)")!==2) exit(1);
if($d->querySingle("SELECT user_name FROM users WHERE user_id=1")!=="admin_ef01cab31aa") exit(1);
'\''
unzip -t /var/www/file/files/site-backup-30-08-24.zip | grep -F "No errors detected" >/dev/null
unzip -l /var/www/file/files/site-backup-30-08-24.zip | grep -F "filedb.sqlite" >/dev/null
unzip -t /var/www/file/files/signing.zip | grep -F "No errors detected" >/dev/null
for f in archive identity ftp user root; do test -s "/opt/era/flags/$f.txt"; done
test "$(cat /home/eric/user.txt)" = "$(cat /opt/era/flags/user.txt)"
test "$(cat /root/root.txt)" = "$(cat /opt/era/flags/root.txt)"
test "$(stat -c "%U:%G:%a" /home/eric/user.txt)" = "root:eric:640"
test "$(stat -c "%U:%G:%a" /root/root.txt)" = "root:root:600"
test "$(stat -c "%U:%G:%a" /opt/era/private/identity.txt)" = "root:www-data:640"
test "$(stat -c "%U:%G:%a" /opt/AV/periodic-checks/monitor)" = "root:devs:760"
test "$(stat -c "%U:%G:%a" /root/initiate_monitoring.sh)" = "root:root:700"
test -f /srv/era-ftp/yuri/php8.2_conf/ssh2.so
php -r "if (!in_array(\"ssh2.exec\", stream_get_wrappers(), true)) exit(1);"
su -s /bin/sh eric -c "test -w /opt/AV/periodic-checks/monitor && test -r /home/eric/user.txt && test ! -r /root/root.txt"
curl -fsS --user yuri:mustang ftp://127.0.0.1/deployment/transfer-audit.txt | grep -F "ERA migration audit" >/dev/null
curl -fsS --user yuri:mustang ftp://127.0.0.1/php8.2_conf/ssh2.so -o /tmp/era-ftp-ssh2.so
file /tmp/era-ftp-ssh2.so | grep -F "ELF" >/dev/null
cmp /tmp/era-ftp-ssh2.so /usr/lib/php/*/ssh2.so
echo "PASS: FTP exported binary is the real php-ssh2 extension"
file /opt/AV/periodic-checks/monitor | grep -F "ELF" >/dev/null
objcopy --dump-section .text_sig=/tmp/era-ci-cms.der /opt/AV/periodic-checks/monitor
openssl asn1parse -inform DER -in /tmp/era-ci-cms.der | grep -F "Era Inc." >/dev/null
openssl asn1parse -inform DER -in /tmp/era-ci-cms.der | grep -F "yurivich@era.com" >/dev/null
echo "CHECK original, signed monitoring executable is accepted under root cron service"
test -f /etc/cron.d/era-monitor
grep -F "/root/initiate_monitoring.sh" /etc/cron.d/era-monitor >/dev/null
bash /root/initiate_monitoring.sh
grep -F "[*] Signed executable accepted." /opt/AV/periodic-checks/status.log >/dev/null
grep -F "[SUCCESS] No threats detected." /opt/AV/periodic-checks/status.log >/dev/null
echo "PASS: root-owned monitor script parses embedded ASN.1 and executes signed ELF"
echo "PASS: Era startup, account creation, SQLite, ZIP, FTP, signed ELF and permissions"
'

#!/bin/bash
set -euo pipefail

mysqladmin ping --silent >/dev/null
curl -fsS --max-time 5 http://127.0.0.1/ona/ | grep -F 'v18.1.1' >/dev/null
curl -fsS --max-time 5 http://127.0.0.1:52846/index.php | grep -F 'OpenAdmin Trusted' >/dev/null
pgrep -u internalapp php-fpm7.2 >/dev/null
ss -ltn | grep -F '127.0.0.1:9001' >/dev/null

deny_read() {
  local user="$1"
  local path="$2"
  if runuser -u "$user" -- test -r "$path"; then
    echo "OpenAdmin permission boundary failed: $user can read $path" >&2
    exit 1
  fi
}

runuser -u internalapp -- test -r /home/joanna/.ssh/id_rsa
runuser -u internalapp -- test -r /var/www/internal/index.php
deny_read www-data /home/joanna/user.txt
deny_read www-data /home/joanna/.ssh/id_rsa
deny_read www-data /var/www/internal/index.php
deny_read jimmy /home/joanna/user.txt
deny_read jimmy /home/joanna/.ssh/id_rsa
deny_read joanna /root/root.txt

php -r '$s=@fsockopen("127.0.0.1",22,$e,$m,3); if (!$s) exit(1); $b=fgets($s); fclose($s); if (strpos($b,"SSH-2.0-")!==0) exit(1);'

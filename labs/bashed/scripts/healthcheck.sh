#!/bin/bash
set -euo pipefail

base=http://127.0.0.1
curl -fsS --max-time 4 "$base/" | grep -F "Arrexel's Development Site" >/dev/null
for path in /about.html /single.html /contact.html /assets/site.css /images/phpbash-project.svg; do
  curl -fsS --max-time 4 "$base$path" >/dev/null
done
dev_index="$(curl -fsS --max-time 4 "$base/dev/")"
grep -Fq 'phpbash.php' <<<"$dev_index"
grep -Fq 'phpbash.min.php' <<<"$dev_index"
php_index="$(curl -fsS --max-time 4 "$base/php/")"
grep -Fq 'sendMail.php' <<<"$php_index"
curl -fsS --max-time 4 "$base/uploads/" >/dev/null
curl -fsS --max-time 4 "$base/dev/phpbash.php" | grep -F 'sendCommand' >/dev/null
curl -fsS --max-time 4 "$base/dev/phpbash.min.php" | grep -F 'sendCommand' >/dev/null
pidof cron >/dev/null

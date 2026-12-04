#!/usr/bin/env bash
# Exercise the ordinary real-service workflow in one disposable Era container.
set -euo pipefail
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
site='http://127.0.0.1'
host='Host: file.era.test'
curl -fsS -H "$host" "$site/register.php" | grep -Fq 'Create an account'
home="$(curl -fsS -H "$host" "$site/")"
printf '%s' "$home" | grep -Fq 'href="/register.php">Create an account</a>'
printf '%s' "$home" | grep -Fq 'href="/login.php">Sign In</a>'
login_page="$(curl -fsS -H "$host" "$site/login.php")"
printf '%s' "$login_page" | grep -Fq 'href="/register.php">Create an account</a>'
recovery_page="$(curl -fsS -H "$host" "$site/security_login.php")"
printf '%s' "$recovery_page" | grep -Fq 'href="/register.php">Create an account</a>'
registration_headers="$(curl -sS -D - -o /dev/null -H "$host" -d 'username=erae2euser&password=TestPass123' "$site/register.php")"
printf '%s' "$registration_headers" | grep -Fqi 'Location: /login.php?registered=1'
registered_page="$(curl -fsS -H "$host" "$site/login.php?registered=1")"
printf '%s' "$registered_page" | grep -Fq 'Your account has been created. Sign in to continue.'
printf '%s' "$registered_page" | grep -Fq 'set your three security answers'
echo 'PASS Era guest navigation, registration links and successful-registration confirmation'
curl -fsS -H "$host" -c "$tmp/regular.cookies" -b "$tmp/regular.cookies" \
 -d 'username=erae2euser&password=TestPass123' "$site/login.php" >/dev/null
member_page="$(curl -fsS -H "$host" -b "$tmp/regular.cookies" "$site/manage.php")"
printf '%s' "$member_page" | grep -Fq 'Signed in as erae2euser'
printf '%s' "$member_page" | grep -Fq 'href="/">Home</a>'
if printf '%s' "$member_page" | grep -Fq 'href="/register.php">Create Account</a>'; then
  echo 'Registration link should not appear in the signed-in navigation' >&2
  exit 1
fi
printf 'ERA document workflow verification\n' > "$tmp/document.txt"
upload="$(curl -fsS -H "$host" -b "$tmp/regular.cookies" \
 -F "uploaded_file=@$tmp/document.txt;filename=project-notes.txt" "$site/upload.php")"
id="$(printf '%s' "$upload" | grep -oE 'Upload saved with file ID [0-9]+' | tail -1 | grep -oE '[0-9]+$')"
test -n "$id"
curl -fsS -H "$host" -b "$tmp/regular.cookies" "$site/manage.php?q=upload-" | grep -Fq "File #$id"
curl -fsS -H "$host" -b "$tmp/regular.cookies" "$site/download.php?id=$id&dl=true" | cmp - "$tmp/document.txt"
curl -fsS -H "$host" -b "$tmp/regular.cookies" "$site/manage.php?q=not-present" | grep -Fq 'No files found'
echo 'PASS Era registration, login, upload, file listing, search, download'
curl -fsS -H "$host" -b "$tmp/regular.cookies" \
 --data-urlencode 'username=erae2euser' \
 --data-urlencode 'new_answer1=school' \
 --data-urlencode 'new_answer2=pet' \
 --data-urlencode 'new_answer3=city' "$site/reset.php" | grep -Fq 'Security questions updated'
curl -fsS -H "$host" -c "$tmp/recovery.cookies" -b "$tmp/recovery.cookies" \
 --data-urlencode 'username=erae2euser' \
 --data-urlencode 'answer1=school' \
 --data-urlencode 'answer2=pet' \
 --data-urlencode 'answer3=city' "$site/security_login.php" >/dev/null
curl -fsS -H "$host" -b "$tmp/recovery.cookies" "$site/manage.php" | grep -Fq 'Signed in as erae2euser'
curl -fsS -H "$host" -b "$tmp/recovery.cookies" "$site/logout.php" >/dev/null
status="$(curl -sS -H "$host" -b "$tmp/recovery.cookies" -o /dev/null -w '%{http_code}' "$site/manage.php")"
test "$status" = 302
echo 'PASS Era account recovery, recovery login, logout'
curl -fsS --user yuri:mustang ftp://127.0.0.1/php8.2_conf/ssh2.ini | grep -Fq ssh2
php -r '
  $s=@fopen("ssh2.exec://eric:america@127.0.0.1:22/whoami", "r");
  if (!$s) { fwrite(STDERR, "SSH2 stream unavailable\n"); exit(1); }
  stream_set_blocking($s, true);
  $output=trim(stream_get_contents($s));
  fclose($s);
  if ($output !== "eric") { fwrite(STDERR, "SSH2 result mismatch: ".json_encode($output)."\n"); exit(1); }
'
echo 'PASS Era native FTP and internal SSH2 service'
bash /root/initiate_monitoring.sh
grep -Fq '[SUCCESS] No threats detected.' /opt/AV/periodic-checks/status.log
echo 'PASS Era original scheduled monitor'

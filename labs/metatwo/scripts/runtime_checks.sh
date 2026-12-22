#!/bin/sh
# Engineering-only runtime checks. Player exploitation is tested separately.
set -eu

WP=/var/www/metapress.htb/blog
STATE=/var/lib/metatwo
SECRET_DIR=/run/metatwo-secrets
METATWO_FTP_USER="$(cat "$SECRET_DIR/ftp-user")"
METATWO_FTP_PASSWORD="$(cat "$SECRET_DIR/ftp-password")"
wp_cmd() { runuser -u www-data -- wp --path="$WP" "$@"; }
check() { printf 'CHECK %s\n' "$1"; }

check "required services"
for svc in nginx php-fpm mariadbd sshd proftpd; do
  pgrep -x "$svc" >/dev/null || { echo "Missing process: $svc" >&2; exit 1; }
done
mysqladmin ping --silent >/dev/null

check "WordPress and BookingPress versions"
test -f "$STATE/wordpress-ready"
wp_cmd core is-installed
wp_cmd plugin is-active bookingpress-appointment-booking
approved_redirect="$(wp_cmd eval 'global $BookingPress; echo $BookingPress->bookingpress_get_settings("redirect_url_after_booking_approved", "general_setting");')"
pending_redirect="$(wp_cmd eval 'global $BookingPress; echo $BookingPress->bookingpress_get_settings("redirect_url_after_booking_pending", "general_setting");')"
test "$approved_redirect" = '/thank-you/' || { echo "BookingPress approved redirect is not same-origin: $approved_redirect" >&2; exit 1; }
test "$pending_redirect" = '/thank-you/' || { echo "BookingPress pending redirect is not same-origin: $pending_redirect" >&2; exit 1; }
thankyou_id="$(wp_cmd post list --post_type=page --post_status=publish --name=thank-you --field=ID | head -n 1)"
test -n "$thankyou_id" || { echo 'BookingPress thank-you page missing' >&2; exit 1; }
thankyou_content="$(wp_cmd post get "$thankyou_id" --field=post_content)"
if printf '%s' "$thankyou_content" | grep -Fq 'http://127.0.0.1/'; then
  echo 'BookingPress thank-you page contains a frozen loopback asset URL' >&2
  exit 1
fi
wp_cmd core version | grep -Fxq '5.6.2'
wp_cmd plugin get bookingpress-appointment-booking --field=version | grep -Fxq '1.0.10'
php -r 'foreach (["exif", "xml", "mysqli", "ftp"] as $ext) { if (!extension_loaded($ext)) {fwrite(STDERR, "missing PHP extension: $ext\n"); exit(1);} }'
php -r '$max=ini_get("upload_max_filesize"); if ((int)$max < 16) {fwrite(STDERR, "media upload limit too low: $max\n"); exit(1);}'

check "normal public business"
homepage="$(curl -fsS --max-time 10 http://127.0.0.1/)"
printf '%s\n' "$homepage" | grep -Fq 'MetaPress'
events="$(curl -fsS --max-time 10 http://127.0.0.1/events/)"
printf '%s\n' "$events" | grep -Fiq 'bookingpress'
printf '%s\n' "$events" | grep -Fq 'Startup meeting'
wp_cmd db query "SELECT COUNT(*) FROM wp_bookingpress_categories WHERE bookingpress_category_name='Startup sessions';" --skip-column-names | grep -Fxq 1
wp_cmd db query "SELECT COUNT(*) FROM wp_bookingpress_services WHERE bookingpress_service_name='Startup meeting';" --skip-column-names | grep -Fxq 1
wp_cmd db query "SELECT COUNT(*) FROM wp_bookingpress_services s JOIN wp_bookingpress_categories c ON s.bookingpress_category_id=c.bookingpress_category_id WHERE s.bookingpress_service_name='Startup meeting' AND c.bookingpress_category_name='Startup sessions';" --skip-column-names | grep -Fxq 1

check "WordPress media parser and writable upload path"
test -f "$WP/wp-includes/ID3/getid3.php"
test -d "$WP/wp-content/uploads"
test -f "$WP/wp-config.php"
php -l "$WP/wp-config.php" >/dev/null
wp_config_bytes=$(wc -c < "$WP/wp-config.php")
[ "$wp_config_bytes" -le 2800 ] || { echo "wp-config.php exceeds XXE callback budget: $wp_config_bytes bytes" >&2; exit 1; }
runuser -u www-data -- test -w "$WP/wp-content/uploads"
runuser -u www-data -- php -r '$p="/var/www/metapress.htb/blog/wp-config.php"; $v=@file_get_contents("php://filter/read=convert.base64-encode/resource=".$p); if (!is_string($v) || !$v || strpos(base64_decode($v), "FTP_PASS") === false) {fwrite(STDERR, "PHP filter cannot read wp-config\n"); exit(1);} echo "PHP filter stream can read wp-config\n";'
runuser -u www-data -- php -r '
$p = "/var/www/metapress.htb/blog/wp-config.php";
$xml = "<!DOCTYPE root [<!ENTITY x SYSTEM \"php://filter/read=convert.base64-encode/resource=" . $p . "\">]><root>&x;</root>";
$doc = simplexml_load_string($xml, "SimpleXMLElement", LIBXML_NOENT);
if (!$doc || strpos(base64_decode((string) $doc), "FTP_PASS") === false) {
    fwrite(STDERR, "SimpleXML external PHP entity cannot read wp-config\n");
    exit(1);
}
echo "SimpleXML external PHP entity can read wp-config\n";
'

check "FTP jail and original mailer tree"
test -f /var/www/metapress.htb/mailer/send_email.php
test -f /var/www/metapress.htb/mailer/PHPMailer/src/PHPMailer.php
test -f /var/www/metapress.htb/mailer/PHPMailer/LICENSE
test "$(cat /var/www/metapress.htb/mailer/PHPMailer/VERSION)" = '6.6.3'
test -f /var/www/metapress.htb/blog/wp-includes/version.php
curl -fsS --max-time 8 --user "$METATWO_FTP_USER:$METATWO_FTP_PASSWORD" ftp://127.0.0.1/ >/dev/null

check "bootstrap secret isolation"
test "$(stat -c '%a:%U:%G' "$SECRET_DIR")" = '700:root:root'
for secret in jnelson-password root-password ftp-user ftp-password mailer-user mailer-password passpie-password wp-admin-password wp-manager-password; do
  test "$(stat -c '%a:%U:%G' "$SECRET_DIR/$secret")" = '600:root:root'
  if runuser -u www-data -- test -r "$SECRET_DIR/$secret"; then
    echo "www-data can read bootstrap secret: $secret" >&2
    exit 1
  fi
  if runuser -u jnelson -- test -r "$SECRET_DIR/$secret"; then
    echo "jnelson can read bootstrap secret: $secret" >&2
    exit 1
  fi
done
if tr '\000' '\n' < /proc/1/environ | grep -q '^METATWO_'; then
  echo "Supervisor inherited bootstrap credentials" >&2
  exit 1
fi
# The PHP endpoint below verifies the actual worker environment and file boundary.
secret_check="$WP/metatwo-secret-check.php"
trap 'rm -f "$secret_check"' EXIT
cat > "$secret_check" <<'PHP'
<?php
$names = [
    'METATWO_JNELSON_PASSWORD', 'METATWO_ROOT_PASSWORD',
    'METATWO_FTP_USER', 'METATWO_FTP_PASSWORD',
    'METATWO_MAILER_USER', 'METATWO_MAILER_PASSWORD',
    'METATWO_PASSPIE_PASSWORD', 'METATWO_WP_ADMIN_PASSWORD',
    'METATWO_WP_MANAGER_PASSWORD',
];
foreach ($names as $name) {
    if (getenv($name) !== false) {
        http_response_code(500);
        exit('PHP-FPM inherited bootstrap credential: ' . $name);
    }
}
$secret = @file_get_contents('/run/metatwo-secrets/root-password');
if ($secret !== false) {
    http_response_code(500);
    exit('PHP-FPM can read a bootstrap secret');
}
echo 'PHP-FPM secret isolation passed';
PHP
chown root:root "$secret_check"
chmod 0644 "$secret_check"
secret_response="$(curl -sS --max-time 10 http://127.0.0.1/metatwo-secret-check.php)"
if [ "$secret_response" != 'PHP-FPM secret isolation passed' ]; then
  printf 'PHP-FPM secret isolation response: %s\n' "$secret_response" >&2
  exit 1
fi
rm -f "$secret_check"
trap - EXIT

check "SSH account and stable Flag files"
id jnelson >/dev/null
if runuser -u jnelson -- test -r /proc/1/environ; then
  echo "Container supervisor environment is readable by jnelson" >&2
  exit 1
fi
test -f /home/jnelson/user.txt
test "$(stat -c '%a:%U:%G' /home/jnelson/user.txt)" = '444:jnelson:jnelson'
test -f /root/root.txt
test "$(stat -c '%a:%U:%G' /root/root.txt)" = '400:root:root'

check "Flag Manifest consistency"
python3 - <<'PY'
import json
import re
from pathlib import Path

manifest = json.loads(Path("/opt/metatwo/flags/releases/0.1.0.json").read_text())
pattern = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
for key, path in (("user", "/home/jnelson/user.txt"), ("root", "/root/root.txt")):
    actual = Path(path).read_text().strip()
    expected = manifest["flags"][key]
    if not pattern.fullmatch(actual) or actual != expected:
        raise SystemExit("Flag/Manifest mismatch: " + key)
PY

check "Passpie vault integrity"
test -f /home/jnelson/.passpie/.keys
test "$(stat -c '%U' /home/jnelson/.passpie)" = jnelson
runuser -u jnelson -- env HOME=/home/jnelson passpie --database=/home/jnelson/.passpie list | grep -Fq root

echo 'NON-EXPLOIT RUNTIME CHECKS PASSED'
echo 'Player-side SQLi, XXE, credential recovery and Flag retrieval are tested separately.'

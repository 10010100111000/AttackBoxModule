#!/bin/sh
set -eu
# Surface healthcheck errors in container logs so CI can identify the failure.
exec 2>/proc/1/fd/2
test -f /var/lib/metatwo/wordpress-ready || { echo 'WordPress seed marker missing' >&2; exit 1; }
mysqladmin ping --silent >/dev/null || { echo 'MariaDB ping failed' >&2; exit 1; }
php-fpm -t >/dev/null 2>&1 || { echo 'PHP-FPM config invalid' >&2; exit 1; }
sshd -t || { echo 'SSHD config invalid' >&2; exit 1; }
pgrep -x proftpd >/dev/null || { echo 'ProFTPD process missing' >&2; exit 1; }
fetch_page() {
  curl -fsS --max-time 2 --noproxy '*' -H "Host: ${METATWO_HOST:-127.0.0.1}" "http://127.0.0.1$1"
}
homepage=$(fetch_page /) || { echo 'MetaTwo homepage unavailable' >&2; exit 1; }
printf '%s\n' "$homepage" | grep -Fq 'MetaPress' || { echo 'MetaPress title missing from homepage' >&2; exit 1; }
events=$(fetch_page /events/) || { echo 'MetaTwo events unavailable' >&2; exit 1; }
printf '%s\n' "$events" | grep -Fiq 'bookingpress' || { echo 'BookingPress form missing on events page' >&2; exit 1; }
printf '%s\n' "$events" | grep -Fq 'Startup meeting' || { echo 'Seeded startup meeting not rendered on events page' >&2; exit 1; }

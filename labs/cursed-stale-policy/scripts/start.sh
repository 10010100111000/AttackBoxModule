#!/bin/sh
set -eu

# The review bot reads this baked release Flag and places it in its browser cookie.
# Runtime startup never generates, rotates or accepts Flag environment variables.
if [ ! -s /flag.txt ] || ! grep -Eq '^TTP\\{[a-z2-7]{16}\\}$' /flag.txt; then
  echo "Cursed Stale Policy: missing or invalid baked administrator Flag" >&2
  exit 1
fi
chmod 0444 /flag.txt

exec /usr/bin/supervisord -c /etc/supervisord.conf

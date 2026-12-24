#!/bin/sh
set -eu
mkdir -p /var/mail /email
# Per-instance MailHog API credentials; original app reads this password on every inbox request.
MAIL_PASSWORD="$(head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n')"
htpasswd -nbBC 10 test "$MAIL_PASSWORD" > /mailhog-auth
printf '%s' "$MAIL_PASSWORD" > /email/password.txt
chmod 0400 /mailhog-auth /email/password.txt
exec supervisord -c /etc/supervisor/conf.d/supervisord.conf

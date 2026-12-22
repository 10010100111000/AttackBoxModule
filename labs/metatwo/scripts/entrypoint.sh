#!/bin/sh
set -eu

STATE=/var/lib/metatwo
mkdir -p "$STATE" /run/sshd /var/run/mysqld /var/log/metatwo /var/www/metapress.htb
ssh-keygen -A

# Bootstrap credentials are supplied by the image runtime configuration.
# Copy them into a root-only runtime directory, then remove them from the
# environment before any player-facing service is started.
: "${METATWO_JNELSON_PASSWORD:?METATWO_JNELSON_PASSWORD is required}"
: "${METATWO_ROOT_PASSWORD:?METATWO_ROOT_PASSWORD is required}"
: "${METATWO_FTP_USER:?METATWO_FTP_USER is required}"
: "${METATWO_FTP_PASSWORD:?METATWO_FTP_PASSWORD is required}"
: "${METATWO_MAILER_USER:?METATWO_MAILER_USER is required}"
: "${METATWO_MAILER_PASSWORD:?METATWO_MAILER_PASSWORD is required}"
: "${METATWO_PASSPIE_PASSWORD:?METATWO_PASSPIE_PASSWORD is required}"
: "${METATWO_WP_ADMIN_PASSWORD:?METATWO_WP_ADMIN_PASSWORD is required}"
: "${METATWO_WP_MANAGER_PASSWORD:?METATWO_WP_MANAGER_PASSWORD is required}"
# Keep bootstrap credentials in a root-only runtime directory. They must not
# be inherited by PHP-FPM, nginx, SSH, FTP or the supervisor process.
umask 077
SECRET_DIR=/run/metatwo-secrets
install -d -o root -g root -m 0700 "$SECRET_DIR"
printf '%s' "$METATWO_JNELSON_PASSWORD" > "$SECRET_DIR/jnelson-password"
printf '%s' "$METATWO_ROOT_PASSWORD" > "$SECRET_DIR/root-password"
printf '%s' "$METATWO_FTP_USER" > "$SECRET_DIR/ftp-user"
printf '%s' "$METATWO_FTP_PASSWORD" > "$SECRET_DIR/ftp-password"
printf '%s' "$METATWO_MAILER_USER" > "$SECRET_DIR/mailer-user"
printf '%s' "$METATWO_MAILER_PASSWORD" > "$SECRET_DIR/mailer-password"
printf '%s' "$METATWO_PASSPIE_PASSWORD" > "$SECRET_DIR/passpie-password"
printf '%s' "$METATWO_WP_ADMIN_PASSWORD" > "$SECRET_DIR/wp-admin-password"
printf '%s' "$METATWO_WP_MANAGER_PASSWORD" > "$SECRET_DIR/wp-manager-password"
chmod 0600 "$SECRET_DIR"/*

case "$METATWO_FTP_USER" in
  *[!a-zA-Z0-9_.-]*|'') echo 'Invalid FTP username' >&2; exit 1 ;;
esac

if ! id jnelson >/dev/null 2>&1; then
  useradd -m -s /bin/bash jnelson
fi
if ! id "$METATWO_FTP_USER" >/dev/null 2>&1; then
  useradd -M -d /var/www/metapress.htb -s /usr/sbin/nologin "$METATWO_FTP_USER"
fi
usermod -d /var/www/metapress.htb -s /usr/sbin/nologin "$METATWO_FTP_USER"

# Initialize operating-system credentials and flags exactly once. A normal
# container restart must not reset player passwords or restore deleted flags.
if [ ! -f "$STATE/accounts-initialized" ]; then
  printf 'jnelson:%s\n' "$METATWO_JNELSON_PASSWORD" | chpasswd
  printf 'root:%s\n' "$METATWO_ROOT_PASSWORD" | chpasswd
  printf '%s:%s\n' "$METATWO_FTP_USER" "$METATWO_FTP_PASSWORD" | chpasswd
  if [ ! -f /home/jnelson/user.txt ]; then
    install -o jnelson -g jnelson -m 0444 /opt/metatwo/flags/user.txt /home/jnelson/user.txt
  fi
  if [ ! -f /root/root.txt ]; then
    install -o root -g root -m 0400 /opt/metatwo/flags/root.txt /root/root.txt
  fi
  touch "$STATE/accounts-initialized"
fi

chown root:root /var/www/metapress.htb
chmod 0755 /var/www/metapress.htb
if [ ! -d /var/www/metapress.htb/mailer ]; then
  install -d -o "$METATWO_FTP_USER" -g "$METATWO_FTP_USER" -m 0755 /var/www/metapress.htb/mailer
fi
if [ ! -d /var/www/metapress.htb/mailer/PHPMailer ]; then
  cp -a /opt/metatwo/PHPMailer /var/www/metapress.htb/mailer/PHPMailer
  chown -R "$METATWO_FTP_USER:$METATWO_FTP_USER" /var/www/metapress.htb/mailer/PHPMailer
fi
if [ ! -f /var/www/metapress.htb/mailer/send_email.php ]; then
  cat > /var/www/metapress.htb/mailer/send_email.php <<PHP
<?php
/*
 * This script will be used to send an email to all our users when ready for launch.
 */
use PHPMailer\\PHPMailer\\PHPMailer;
use PHPMailer\\PHPMailer\\SMTP;
use PHPMailer\\PHPMailer\\Exception;

require 'PHPMailer/src/Exception.php';
require 'PHPMailer/src/PHPMailer.php';
require 'PHPMailer/src/SMTP.php';

\$mail = new PHPMailer(true);
\$mail->SMTPDebug = 3;
\$mail->isSMTP();
\$mail->Host = "mail.metapress.htb";
\$mail->SMTPAuth = true;
\$mail->Username = "$METATWO_MAILER_USER";
\$mail->Password = "$METATWO_MAILER_PASSWORD";
\$mail->SMTPSecure = "tls";
\$mail->Port = 587;
\$mail->From = "$METATWO_MAILER_USER";
\$mail->FromName = "James Nelson";
\$mail->addAddress("users@metapress.htb");
\$mail->isHTML(true);
\$mail->Subject = "Startup";
\$mail->Body = "<i>We just started our new blog metapress.htb!</i>";

try {
    \$mail->send();
    echo "Message has been sent successfully";
} catch (Exception \$e) {
    echo "Mailer Error: " . \$mail->ErrorInfo;
}
PHP
  chown "$METATWO_FTP_USER:$METATWO_FTP_USER" /var/www/metapress.htb/mailer/send_email.php
  chmod 0644 /var/www/metapress.htb/mailer/send_email.php
fi

# The recovered FTP hostname is part of the original wp-config.php. Resolve it
# locally inside the single-container reconstruction.
grep -q 'ftp.metapress.htb' /etc/hosts || echo '127.0.0.1 ftp.metapress.htb' >> /etc/hosts
chown mysql:mysql /var/run/mysqld

# Create the original-style Passpie vault once; preserve it on container restarts.
passpie_db=/home/jnelson/.passpie
if [ ! -f "$STATE/passpie-initialized" ]; then
  if [ ! -f "$passpie_db/.keys" ]; then
    runuser -u jnelson -- env HOME=/home/jnelson passpie --database="$passpie_db" init --no-git --passphrase="$METATWO_PASSPIE_PASSWORD" >/dev/null
  fi
  if ! runuser -u jnelson -- env HOME=/home/jnelson passpie --database="$passpie_db" list 2>/dev/null | grep -q root; then
    runuser -u jnelson -- env HOME=/home/jnelson passpie --database="$passpie_db" add root@ssh --password="$METATWO_ROOT_PASSWORD" >/dev/null
  fi
  if ! runuser -u jnelson -- env HOME=/home/jnelson passpie --database="$passpie_db" list 2>/dev/null | grep -q jnelson; then
    runuser -u jnelson -- env HOME=/home/jnelson passpie --database="$passpie_db" add jnelson@ssh --password="$METATWO_JNELSON_PASSWORD" >/dev/null
  fi
  chown -R jnelson:jnelson "$passpie_db"
  chmod 0700 "$passpie_db"
  touch "$STATE/passpie-initialized"
fi

# Replace PID 1 with a clean supervisor environment. Only the root-run
# one-shot seed script reads the protected files above; application daemons
# never receive bootstrap credentials through their process environment.
unset METATWO_JNELSON_PASSWORD METATWO_ROOT_PASSWORD METATWO_FTP_USER METATWO_FTP_PASSWORD
unset METATWO_MAILER_USER METATWO_MAILER_PASSWORD METATWO_PASSPIE_PASSWORD
unset METATWO_WP_ADMIN_PASSWORD METATWO_WP_MANAGER_PASSWORD
exec /usr/bin/supervisord -c /etc/supervisor/supervisord.conf

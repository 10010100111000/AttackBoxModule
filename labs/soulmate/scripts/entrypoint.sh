#!/usr/bin/env bash
set -Eeuo pipefail

mkdir -p /run/sshd /run/php /home/ben/.ssh /var/www/soulmate.htb/data /var/www/soulmate.htb/public/assets/images/profiles
chown ben:ben /home/ben/.ssh
chmod 0700 /home/ben/.ssh
chmod 0750 /var/www/soulmate.htb/data
chown -R www-data:www-data /var/www/soulmate.htb/data /var/www/soulmate.htb/public/assets/images/profiles

runuser -u www-data -- php /var/www/soulmate.htb/scripts/init-db.php
ssh-keygen -A >/dev/null 2>&1
/opt/erlang/bin/epmd -daemon -address 127.0.0.1

php-fpm8.1 --nodaemonize &
php_pid=$!
/usr/sbin/sshd -D -e &
sshd_pid=$!
ERL_EPMD_ADDRESS=127.0.0.1 /opt/erlang/bin/escript /usr/local/lib/erlang_login/start.escript &
erlang_pid=$!
nginx -g 'daemon off;' &
nginx_pid=$!

crushftp_pid=""
if [ -f /opt/crushftp/CrushFTP.jar ]; then
    if [ ! -d /opt/crushftp/users/MainUsers/crushadmin ]; then
        crushftp_admin_password="$(head -c 48 /dev/urandom | base64 | tr -d '\n')"
        runuser -u crushftp -- bash -c 'cd /opt/crushftp && exec java -Xmx512m -jar CrushFTP.jar -a crushadmin "$1"' _ "$crushftp_admin_password"
        unset crushftp_admin_password
    fi
    echo "[soulmate] Starting the real CrushFTP service"
    runuser -u crushftp -- bash -c 'cd /opt/crushftp && exec java -Xmx512m -jar CrushFTP.jar -d' &
    crushftp_pid=$!
    /usr/local/bin/soulmate-provision-crushftp
else
    echo "[soulmate] WARNING: CrushFTP archive not supplied. Core-only mode is for engineering checks, not player deployment." >&2
fi

cleanup() {
    kill "$php_pid" "$sshd_pid" "$erlang_pid" "$nginx_pid" 2>/dev/null || true
    if [ -n "$crushftp_pid" ]; then
        kill "$crushftp_pid" 2>/dev/null || true
        pkill -u crushftp -f 'CrushFTP.jar' 2>/dev/null || true
    fi
    wait 2>/dev/null || true
}
trap cleanup EXIT INT TERM

wait -n "$php_pid" "$sshd_pid" "$erlang_pid" "$nginx_pid"
exit 1

#!/bin/bash
set -euo pipefail
FLAG_DIR=/opt/health/flags
for name in web user root; do
    path="$FLAG_DIR/$name.txt"
    [[ -s "$path" ]] || { echo "[health] missing baked $name Flag: $path" >&2; exit 1; }
    value="$(cat "$path")"
    [[ "$value" =~ ^TTP\{[a-z2-7]{16}\}$ ]] || { echo "[health] invalid $name Flag format" >&2; exit 1; }
done
USER_FLAG="$(cat "$FLAG_DIR/user.txt")"
ROOT_FLAG="$(cat "$FLAG_DIR/root.txt")"
WEB_FLAG="$(cat "$FLAG_DIR/web.txt")"
[[ "$USER_FLAG" != "$ROOT_FLAG" && "$WEB_FLAG" != "$USER_FLAG" && "$WEB_FLAG" != "$ROOT_FLAG" ]] || { echo "[health] release Flags must be distinct" >&2; exit 1; }

install -d -o mysql -g mysql -m 0750 /var/lib/mysql /run/mysqld
install -d -o root -g root -m 0755 /run/sshd /root/.ssh
install -d -o susanne -g susanne -m 0750 /home/susanne
install -d -o gogs -g gogs -m 0750 /opt/gogs/data /opt/gogs/data/repositories /opt/gogs/data/attachments /opt/gogs/data/sessions /opt/gogs/log
chmod 0700 /root/.ssh
printf 'susanne:%s\n' 'february15' | chpasswd
printf 'root:%s\n' "$(head -c 32 /dev/urandom | base64 -w0)" | chpasswd

if [[ ! -s /root/.ssh/id_rsa ]]; then ssh-keygen -q -t rsa -b 2048 -N '' -f /root/.ssh/id_rsa; fi
cp /root/.ssh/id_rsa.pub /root/.ssh/authorized_keys
chmod 0600 /root/.ssh/id_rsa /root/.ssh/authorized_keys
chown -R root:root /root/.ssh
printf '%s\n' "$USER_FLAG" > /home/susanne/user.txt
chown susanne:susanne /home/susanne/user.txt
chmod 0600 /home/susanne/user.txt
printf '%s\n' "$ROOT_FLAG" > /root/root.txt
chown root:root /root/root.txt
chmod 0600 /root/root.txt
unset WEB_FLAG USER_FLAG ROOT_FLAG FLAG_DIR

if [[ ! -d /var/lib/mysql/mysql ]]; then
    mariadb-install-db --user=mysql --datadir=/var/lib/mysql --skip-test-db --auth-root-authentication-method=normal
fi
mariadbd --user=mysql --datadir=/var/lib/mysql --socket=/run/mysqld/mysqld.sock --pid-file=/run/mysqld/mysqld.pid --bind-address=127.0.0.1 --skip-log-error --innodb-buffer-pool-size=96M --performance-schema=OFF &
MYSQL_PID=$!
for i in $(seq 1 90); do
    if mariadb-admin --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot ping --silent >/dev/null 2>&1; then break; fi
    if ! kill -0 "$MYSQL_PID" 2>/dev/null; then echo "[health] MariaDB exited during startup" >&2; wait "$MYSQL_PID" || true; exit 1; fi
    sleep 1
done
mariadb-admin --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot ping --silent >/dev/null
mariadb --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot <<'SQL'
CREATE DATABASE IF NOT EXISTS laravel CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'laravel'@'127.0.0.1' IDENTIFIED BY 'HealthDb-2026-Local';
ALTER USER 'laravel'@'127.0.0.1' IDENTIFIED BY 'HealthDb-2026-Local';
GRANT ALL PRIVILEGES ON laravel.* TO 'laravel'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL

[[ -f /var/www/health/.env ]] || cp /var/www/health/.env.example /var/www/health/.env
chown root:www-data /var/www/health/.env
chmod 0644 /var/www/health/.env
cd /var/www/health
if ! grep -q '^APP_KEY=base64:' /var/www/health/.env; then php artisan key:generate --force --no-interaction; fi
php artisan config:clear
php artisan migrate --force
php artisan config:cache

cat > /etc/cron.d/health-scheduler <<'CRON'
* * * * * root cd /var/www/health && /usr/bin/php artisan schedule:run >> /var/log/health-scheduler.log 2>&1
CRON
chmod 0644 /etc/cron.d/health-scheduler

if [[ ! -s /opt/gogs/data/gogs.db ]]; then
    runuser -u gogs -- env USER=gogs HOME=/opt/gogs sh -c 'cd /opt/gogs && exec ./gogs web' &
    GOGS_PID=$!
    READY=0
    for i in $(seq 1 60); do
        if curl -fsS -c /tmp/gogs.cookies http://127.0.0.1:3000/install -o /tmp/gogs-install.html; then READY=1; break; fi
        kill -0 "$GOGS_PID" 2>/dev/null || { echo "[health] Gogs exited during install" >&2; exit 1; }
        sleep 1
    done
    [[ "$READY" -eq 1 ]] || { echo "[health] Gogs installer did not become ready" >&2; exit 1; }
    CSRF="$(grep -o 'name="_csrf" value="[^"]*"' /tmp/gogs-install.html | head -n 1 | sed 's/.*value="//;s/"$//')"
    [[ -n "$CSRF" ]] || { echo "[health] Gogs installer CSRF token missing" >&2; exit 1; }
    curl -fsS -b /tmp/gogs.cookies -c /tmp/gogs.cookies -X POST http://127.0.0.1:3000/install \
        --data-urlencode "_csrf=$CSRF" --data-urlencode "database=SQLite3" \
        --data-urlencode "database_path=/opt/gogs/data/gogs.db" \
        --data-urlencode "repo_path=/opt/gogs/data/repositories" \
        --data-urlencode "run_user=gogs" --data-urlencode "domain=localhost" \
        --data-urlencode "app_url=http://127.0.0.1:3000/" \
        --data-urlencode "admin_name=susanne" --data-urlencode "admin_pwd=february15" \
        --data-urlencode "confirm_passwd=february15" \
        --data-urlencode "admin_email=susanne@health.test" >/dev/null
    GOGS_USER_READY=0
    for i in $(seq 1 30); do
        if curl -fsS 'http://127.0.0.1:3000/api/v1/users/search?q=susanne' | grep -q susanne; then GOGS_USER_READY=1; break; fi
        sleep 1
    done
    [[ "$GOGS_USER_READY" -eq 1 ]] || { echo "[health] Gogs account was not created" >&2; exit 1; }
    kill "$GOGS_PID" 2>/dev/null || true
    wait "$GOGS_PID" 2>/dev/null || true
fi
chown -R gogs:gogs /opt/gogs/data
chmod 0750 /opt/gogs/data
WEB_FLAG_SQL="$(cat /opt/health/flags/web.txt)"
sqlite3 /opt/gogs/data/gogs.db "UPDATE user SET description='${WEB_FLAG_SQL}' WHERE lower_name='susanne';"
unset WEB_FLAG_SQL

ssh-keygen -A
sshd -t
/usr/sbin/sshd
/usr/sbin/cron
runuser -u gogs -- env USER=gogs HOME=/opt/gogs sh -c 'cd /opt/gogs && exec ./gogs web' &
GOGS_PID=$!
apache2ctl -D FOREGROUND &
APACHE_PID=$!
cleanup() {
    kill "$APACHE_PID" "$GOGS_PID" "$MYSQL_PID" 2>/dev/null || true
    pkill -x cron 2>/dev/null || true
    pkill -x sshd 2>/dev/null || true
    wait 2>/dev/null || true
}
trap cleanup EXIT
wait -n "$APACHE_PID" "$GOGS_PID" "$MYSQL_PID"
exit 1

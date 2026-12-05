#!/usr/bin/env bash
set -euo pipefail

CREDENTIALS=/opt/codify/credentials.json
ROOT_PASSWORD="$(node -e 'const c=require("/opt/codify/credentials.json"); process.stdout.write(c.root_password)')"
JOSHUA_PASSWORD="$(node -e 'const c=require("/opt/codify/credentials.json"); process.stdout.write(c.joshua_password)')"
if [[ -z "$ROOT_PASSWORD" || -z "$JOSHUA_PASSWORD" ]]; then
  echo "[codify] credential manifest is invalid" >&2
  exit 1
fi

http_ready() {
  node -e '
    const http = require("http");
    const port = Number(process.argv[1]);
    const req = http.get({ host: "127.0.0.1", port, path: "/" }, (res) => {
      res.resume();
      process.exit(res.statusCode === 200 ? 0 : 1);
    });
    req.setTimeout(1500, () => req.destroy(new Error("HTTP readiness timeout")));
    req.on("error", () => process.exit(1));
  ' "$1"
}

printf 'root:%s\n' "$ROOT_PASSWORD" | chpasswd
printf 'joshua:%s\n' "$JOSHUA_PASSWORD" | chpasswd
printf '%s\n' "$ROOT_PASSWORD" > /root/.creds
chmod 0600 /root/.creds

mkdir -p /run/sshd /run/mysqld /var/log/codify /var/backups/mysql
chown mysql:mysql /run/mysqld
ssh-keygen -A

if [[ ! -d /var/lib/mysql/mysql ]]; then
  mariadb-install-db --user=mysql --datadir=/var/lib/mysql --auth-root-authentication-method=normal --skip-test-db
fi

/usr/sbin/mariadbd \
  --user=mysql \
  --console \
  --bind-address=0.0.0.0 \
  --port=3306 \
  --socket=/run/mysqld/mysqld.sock \
  --pid-file=/run/mysqld/mysqld.pid \
  --datadir=/var/lib/mysql &
DB_PID=$!

DB_READY=0
for _ in $(seq 1 60); do
  if [[ -f /var/lib/mysql/.codify-initialized ]]; then
    if mariadb --protocol=socket --socket=/run/mysqld/mysqld.sock --user=root --password="$ROOT_PASSWORD" --batch --skip-column-names -e 'SELECT 1' >/dev/null 2>&1; then
      DB_READY=1
      break
    fi
  else
    if mariadb --protocol=socket --socket=/run/mysqld/mysqld.sock --user=root --batch --skip-column-names -e 'SELECT 1' >/dev/null 2>&1; then
      DB_READY=1
      break
    fi
  fi
  sleep 1
done
if [[ "$DB_READY" -ne 1 ]]; then
  echo "[codify] MariaDB did not become ready" >&2
  exit 1
fi

if [[ ! -f /var/lib/mysql/.codify-initialized ]]; then
  mariadb --protocol=socket --socket=/run/mysqld/mysqld.sock --user=root <<SQL
ALTER USER 'root'@'localhost' IDENTIFIED BY '${ROOT_PASSWORD}';
CREATE USER IF NOT EXISTS 'root'@'127.0.0.1' IDENTIFIED BY '${ROOT_PASSWORD}';
ALTER USER 'root'@'127.0.0.1' IDENTIFIED BY '${ROOT_PASSWORD}';
GRANT ALL PRIVILEGES ON *.* TO 'root'@'127.0.0.1' WITH GRANT OPTION;
CREATE USER IF NOT EXISTS 'root'@'%' IDENTIFIED BY '${ROOT_PASSWORD}';
ALTER USER 'root'@'%' IDENTIFIED BY '${ROOT_PASSWORD}';
GRANT ALL PRIVILEGES ON *.* TO 'root'@'%' WITH GRANT OPTION;
CREATE DATABASE IF NOT EXISTS codify;
CREATE TABLE IF NOT EXISTS codify.backup_inventory (
  id INT PRIMARY KEY,
  label VARCHAR(80) NOT NULL,
  status VARCHAR(24) NOT NULL
);
INSERT INTO codify.backup_inventory (id, label, status)
VALUES (1, 'playground-database', 'ready')
ON DUPLICATE KEY UPDATE label=VALUES(label), status=VALUES(status);
FLUSH PRIVILEGES;
SQL
  touch /var/lib/mysql/.codify-initialized
fi

mariadb --protocol=socket --socket=/run/mysqld/mysqld.sock --user=root --password="$ROOT_PASSWORD" --batch --skip-column-names -e 'SELECT 1' >/dev/null

/usr/sbin/sshd -D -e &
SSHD_PID=$!

runuser -u svc -- /usr/local/bin/node /var/www/editor/index.js >>/var/log/codify/editor.log 2>&1 &
NODE_PID=$!

NODE_READY=0
for _ in $(seq 1 45); do
  if http_ready 3000; then
    NODE_READY=1
    break
  fi
  sleep 1
done
if [[ "$NODE_READY" -ne 1 ]]; then
  echo "[codify] Express playground did not become ready" >&2
  exit 1
fi

/usr/sbin/apachectl -DFOREGROUND &
APACHE_PID=$!

APACHE_READY=0
for _ in $(seq 1 30); do
  if http_ready 80; then
    APACHE_READY=1
    break
  fi
  sleep 1
done
if [[ "$APACHE_READY" -ne 1 ]]; then
  echo "[codify] Apache reverse proxy did not become ready" >&2
  exit 1
fi

cleanup() {
  trap - EXIT TERM INT
  for pid in "$APACHE_PID" "$NODE_PID" "$SSHD_PID" "$DB_PID"; do
    kill -TERM "$pid" 2>/dev/null || true
  done
  wait 2>/dev/null || true
}
trap cleanup EXIT TERM INT

wait -n "$APACHE_PID" "$NODE_PID" "$SSHD_PID" "$DB_PID"
exit 1

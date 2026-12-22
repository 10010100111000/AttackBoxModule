#!/usr/bin/env bash
set -euo pipefail

install -d -o mysql -g mysql -m 0755 /run/mysqld /var/lib/mysql
install -d -o root -g root -m 0700 /var/lib/linkvortex
install -d -o root -g root -m 0755 /var/quarantined /opt/ghost
install -d -o root -g root -m 0700 /root/.ssh

if [ ! -d /var/lib/mysql/mysql ]; then
  mysqld --initialize-insecure --user=mysql --datadir=/var/lib/mysql
fi

mysqld --user=mysql --daemonize --pid-file=/run/mysqld/mysqld.pid --socket=/run/mysqld/mysqld.sock --bind-address=127.0.0.1
ready=false
for attempt in $(seq 1 60); do
  if mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot ping >/dev/null 2>&1; then
    ready=true
    break
  fi
  sleep 1
done
if [ "$ready" != true ]; then
  echo "MySQL did not become ready during LinkVortex initialization." >&2
  exit 1
fi

mysql --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot <<'SQL'
CREATE DATABASE IF NOT EXISTS ghost CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'ghost'@'127.0.0.1' IDENTIFIED BY 'ghost-db-linkvortex';
ALTER USER 'ghost'@'127.0.0.1' IDENTIFIED BY 'ghost-db-linkvortex';
GRANT ALL PRIVILEGES ON ghost.* TO 'ghost'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL
mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot shutdown

if [ ! -s /var/lib/linkvortex/bob-password ]; then
  python3 -c 'import secrets; print(secrets.token_urlsafe(18))' > /var/lib/linkvortex/bob-password
  chown root:root /var/lib/linkvortex/bob-password
  chmod 0600 /var/lib/linkvortex/bob-password
fi
BOB_PASSWORD="$(cat /var/lib/linkvortex/bob-password)"
printf 'bob:%s\n' "$BOB_PASSWORD" | chpasswd
unset BOB_PASSWORD

python3 - <<'PY'
import json
from pathlib import Path
template = json.loads(Path("/opt/linkvortex/config/ghost-runtime.production.json").read_text())
password = Path("/var/lib/linkvortex/bob-password").read_text().strip()
template["mail"]["options"]["auth"]["pass"] = password
runtime = Path("/var/lib/linkvortex/ghost-runtime.production.json")
runtime.write_text(json.dumps(template, indent=2) + "\n")
runtime.chmod(0o640)
PY
chown root:node /var/lib/linkvortex/ghost-runtime.production.json

if [ ! -f /var/lib/linkvortex/seed-complete ]; then
  install -o node -g node -m 0640 /opt/linkvortex/config/ghost-seed.production.json /var/lib/ghost/config.production.json
else
  install -o node -g node -m 0640 /var/lib/linkvortex/ghost-runtime.production.json /var/lib/ghost/config.production.json
fi

if [ ! -s /etc/ssh/ssh_host_ed25519_key ]; then
  ssh-keygen -A
fi
if [ ! -s /root/.ssh/id_rsa ]; then
  ssh-keygen -q -t rsa -b 3072 -N '' -f /root/.ssh/id_rsa
fi
cp /root/.ssh/id_rsa.pub /root/.ssh/authorized_keys
chown -R root:root /root/.ssh
chmod 0700 /root/.ssh
chmod 0600 /root/.ssh/id_rsa /root/.ssh/authorized_keys
chmod 0644 /root/.ssh/id_rsa.pub

install -o bob -g bob -m 0400 /opt/linkvortex/flags/user.txt /home/bob/user.txt
install -o root -g root -m 0400 /opt/linkvortex/flags/root.txt /root/root.txt
visudo -cf /etc/sudoers.d/linkvortex-bob

exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf

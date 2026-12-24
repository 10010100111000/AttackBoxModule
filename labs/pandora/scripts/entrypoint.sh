#!/bin/sh
set -eu

mkdir -p /run/mysqld /run/sshd /var/log/pandora /etc/pandora
grep -q 'pandora.panda.ttp' /etc/hosts || printf '%s\n' '127.0.0.1 pandora.panda.ttp' >> /etc/hosts
chown mysql:mysql /run/mysqld

MYSQL_ROOT_PASSWORD_FILE=/etc/pandora/mysql-root-password
if [ ! -s "$MYSQL_ROOT_PASSWORD_FILE" ]; then
    openssl rand -hex 24 > "$MYSQL_ROOT_PASSWORD_FILE"
fi
chown root:root "$MYSQL_ROOT_PASSWORD_FILE"
chmod 0600 "$MYSQL_ROOT_PASSWORD_FILE"
MYSQL_ROOT_PASSWORD=$(cat "$MYSQL_ROOT_PASSWORD_FILE")

DB_PASSWORD_FILE=/etc/pandora/db-password
if [ ! -s "$DB_PASSWORD_FILE" ]; then
    openssl rand -hex 16 > "$DB_PASSWORD_FILE"
fi
chown root:root "$DB_PASSWORD_FILE"
chmod 0600 "$DB_PASSWORD_FILE"
DB_PASSWORD=$(cat "$DB_PASSWORD_FILE")

ADMIN_PASSWORD_FILE=/etc/pandora/admin-password
if [ ! -s "$ADMIN_PASSWORD_FILE" ]; then
    openssl rand -hex 16 > "$ADMIN_PASSWORD_FILE"
fi
chown root:root "$ADMIN_PASSWORD_FILE"
chmod 0600 "$ADMIN_PASSWORD_FILE"
ADMIN_PASSWORD=$(cat "$ADMIN_PASSWORD_FILE")

if [ ! -d /var/lib/mysql/mysql ]; then
    mysqld --initialize-insecure --user=mysql --datadir=/var/lib/mysql
fi

# A Docker container restart reuses its writable layer. If mysqld is killed
# before it can remove its PID/socket files, mysqld_safe refuses to start on
# the next boot. Remove only stale runtime artifacts; never unlink a live PID.
MYSQL_PID_FILE="/var/lib/mysql/$(hostname).pid"
if [ -f "$MYSQL_PID_FILE" ]; then
    OLD_MYSQL_PID=$(cat "$MYSQL_PID_FILE" 2>/dev/null || true)
    if [ -n "$OLD_MYSQL_PID" ] && kill -0 "$OLD_MYSQL_PID" 2>/dev/null \
        && [ -r "/proc/$OLD_MYSQL_PID/cmdline" ] \
        && tr '\000' ' ' < "/proc/$OLD_MYSQL_PID/cmdline" | grep -q '[m]ysqld'; then
        echo "MySQL process $OLD_MYSQL_PID is still alive; reusing its server"
    else
        rm -f "$MYSQL_PID_FILE"
        rm -f /run/mysqld/mysqld.sock /run/mysqld/mysqld.sock.lock
    fi
fi

ready=0
root_auth_mode=
if MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql --protocol=socket -uroot -Nse "SELECT 1" >/dev/null 2>&1; then
    root_auth_mode=password
    ready=1
elif mysql --protocol=socket -uroot -Nse "SELECT 1" >/dev/null 2>&1; then
    root_auth_mode=empty
    ready=1
else
    mysqld_safe --user=mysql --datadir=/var/lib/mysql --bind-address=127.0.0.1 --skip-name-resolve >/var/log/pandora/mysqld.log 2>&1 &
    MYSQL_PID=$!
fi
for attempt in $(seq 1 90); do
    [ "$ready" -eq 1 ] && break
    if mysql --protocol=socket -uroot -Nse "SELECT 1" >/dev/null 2>&1; then
        root_auth_mode=empty
        ready=1
        break
    fi
    if MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql --protocol=socket -uroot -Nse "SELECT 1" >/dev/null 2>&1; then
        root_auth_mode=password
        ready=1
        break
    fi
    sleep 1
done
if [ "$ready" -ne 1 ]; then
    cat /var/log/pandora/mysqld.log >&2 || true
    for mysql_error_log in /var/lib/mysql/*.err; do
        [ -f "$mysql_error_log" ] && tail -n 120 "$mysql_error_log" >&2 || true
    done
    ls -la /var/lib/mysql/*.pid /run/mysqld/* 2>&1 || true
    exit 1
fi

if [ "$root_auth_mode" = empty ]; then
    mysql --protocol=socket -uroot <<SQL
ALTER USER 'root'@'localhost' IDENTIFIED BY '${MYSQL_ROOT_PASSWORD}';
FLUSH PRIVILEGES;
SQL
fi

mysql_root() {
    MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql --protocol=socket -uroot "$@"
}

SEED_MARKER=/var/lib/mysql/.ttp-pandora-seed-0.1.0
if [ -f "$SEED_MARKER" ]; then
    table_count=$(mysql_root -Nse "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='pandora' AND table_name IN ('tagente','tevento','tusuario')")
    if [ "$table_count" != 3 ]; then
        rm -f "$SEED_MARKER"
    fi
fi

if [ ! -f "$SEED_MARKER" ]; then
    mysql_root -e "DROP DATABASE IF EXISTS pandora; CREATE DATABASE pandora CHARACTER SET utf8 COLLATE utf8_general_ci;"
else
    mysql_root -e "CREATE DATABASE IF NOT EXISTS pandora CHARACTER SET utf8 COLLATE utf8_general_ci;"
fi

mysql_root <<SQL
CREATE USER IF NOT EXISTS 'pandora'@'localhost' IDENTIFIED BY '${DB_PASSWORD}';
CREATE USER IF NOT EXISTS 'pandora'@'127.0.0.1' IDENTIFIED BY '${DB_PASSWORD}';
ALTER USER 'pandora'@'localhost' IDENTIFIED BY '${DB_PASSWORD}';
ALTER USER 'pandora'@'127.0.0.1' IDENTIFIED BY '${DB_PASSWORD}';
GRANT ALL PRIVILEGES ON pandora.* TO 'pandora'@'localhost';
GRANT ALL PRIVILEGES ON pandora.* TO 'pandora'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL

if [ ! -f "$SEED_MARKER" ]; then
    mysql_root pandora < /opt/pandora-source/pandoradb.sql
    mysql_root pandora < /opt/pandora-source/pandoradb_data.sql
    mysql_root pandora < /opt/pandora-source/seed.sql
    touch "$SEED_MARKER"
fi

if [ -f /etc/pandora/pandora_server.conf ]; then
    sed -i -E "s/^dbuser .*/dbuser pandora/; s/^dbpass .*/dbpass ${DB_PASSWORD}/; s/^dbhost .*/dbhost 127.0.0.1/; s/^(networkserver|discoveryserver|pluginserver|predictionserver|wmiserver|webserver|inventoryserver|exportserver|eventserver|icmpserver|snmpserver|transactionalserver|syslogserver|wuxserver) .*/\\1 0/; s/^dataserver .*/dataserver 1/" /etc/pandora/pandora_server.conf
    if ! grep -Fxq 'servername pandora' /etc/pandora/pandora_server.conf; then sed -i '/^servername /d' /etc/pandora/pandora_server.conf; printf '%s\n' 'servername pandora' >> /etc/pandora/pandora_server.conf; fi
    chown root:pandora /etc/pandora/pandora_server.conf
    chmod 0640 /etc/pandora/pandora_server.conf
fi

if ! grep -Fq "$DB_PASSWORD" /var/www/pandora/pandora_console/include/config.php 2>/dev/null; then
    {
        printf '%s\n' '<?php'
        printf '%s\n' '$config["dbtype"] = "mysql";'
        printf '%s\n' '$config["mysqli"] = true;'
        printf '%s\n' '$config["dbname"] = "pandora";'
        printf '%s\n' '$config["dbuser"] = "pandora";'
        printf '%s\n' "\$config[\"dbpass\"] = \"${DB_PASSWORD}\";"
        printf '%s\n' '$config["dbhost"] = "localhost";'
        printf '%s\n' '$config["homedir"] = "/var/www/pandora/pandora_console";'
        printf '%s\n' '$config["homeurl"] = "/pandora_console/";'
        printf '%s\n' '$config["homeurl_static"] = "/pandora_console/";'
        printf '%s\n' '?>'
        cat /var/www/pandora/pandora_console/include/config.inc.php
    } > /var/www/pandora/pandora_console/include/config.php
    chown root:matt /var/www/pandora/pandora_console/include/config.php
    chmod 0640 /var/www/pandora/pandora_console/include/config.php
fi

if [ ! -s /etc/ssh/ssh_host_ed25519_key ]; then ssh-keygen -q -t ed25519 -N '' -f /etc/ssh/ssh_host_ed25519_key; fi
if [ ! -s /etc/ssh/ssh_host_rsa_key ]; then ssh-keygen -q -t rsa -b 3072 -N '' -f /etc/ssh/ssh_host_rsa_key; fi

for account in daniel matt; do
    password_file="/etc/pandora/${account}-password"
    if [ ! -s "$password_file" ]; then
        openssl rand -hex 16 > "$password_file"
    fi
    chown root:root "$password_file"
    chmod 0600 "$password_file"
done
DANIEL_PASSWORD=$(cat /etc/pandora/daniel-password)
MATT_PASSWORD=$(cat /etc/pandora/matt-password)
printf 'daniel:%s\n' "$DANIEL_PASSWORD" | chpasswd
printf 'matt:%s\n' "$MATT_PASSWORD" | chpasswd
install -d -o matt -g matt -m 0700 /home/matt/.ssh

mysql_root pandora <<SQL
UPDATE tusuario
SET password=MD5('${ADMIN_PASSWORD}')
WHERE id_user='admin';

INSERT INTO tconfig (token, value)
VALUES ('list_ACL_IPs_for_API', '127.0.0.1')
ON DUPLICATE KEY UPDATE value=VALUES(value);

INSERT INTO tusuario (
    id_user, fullname, firstname, lastname, middlename, password,
    comments, is_admin, language, timezone, block_size, id_skin,
    disabled, section, data_section, not_login, metaconsole_access
) VALUES (
    'daniel', 'Daniel API account', 'Daniel', 'API', '',
    MD5('${DANIEL_PASSWORD}'),
    'API-only account used by the Pandora host check utility',
    0, 'default', '', 20, 0, 0, 'Default', '', 1, 'advanced'
)
ON DUPLICATE KEY UPDATE
    password=VALUES(password), disabled=0, not_login=1;

INSERT INTO tusuario_perfil (id_usuario, id_perfil, id_grupo, assigned_by, id_policy, tags)
SELECT 'daniel', 1, 0, 'admin', 0, ''
WHERE NOT EXISTS (
    SELECT 1 FROM tusuario_perfil
    WHERE id_usuario='daniel' AND id_perfil=1 AND id_grupo=0
);

INSERT INTO tusuario (
    id_user, fullname, firstname, lastname, middlename, password,
    comments, is_admin, language, timezone, block_size, id_skin,
    disabled, section, data_section, not_login, metaconsole_access
) VALUES (
    'matt', 'Matt', 'Matt', 'Pandora', '',
    MD5('${MATT_PASSWORD}'),
    'Matt monitoring account; not a Pandora Console administrator',
    0, 'default', '', 20, 0, 0, 'Default', '', 0, 'advanced'
)
ON DUPLICATE KEY UPDATE
    password=VALUES(password), is_admin=0, disabled=0, not_login=0;

DELETE FROM tusuario_perfil WHERE id_usuario='matt' AND id_perfil<>1;
INSERT INTO tusuario_perfil (id_usuario, id_perfil, id_grupo, assigned_by, id_policy, tags)
SELECT 'matt', 1, 0, 'admin', 0, ''
WHERE NOT EXISTS (
    SELECT 1 FROM tusuario_perfil
    WHERE id_usuario='matt' AND id_perfil=1 AND id_grupo=0
);
SQL

admin_account_count=$(mysql_root pandora -Nse "SELECT COUNT(*) FROM tusuario WHERE id_user='admin' AND is_admin=1 AND disabled=0 AND not_login=0")
matt_account_count=$(mysql_root pandora -Nse "SELECT COUNT(*) FROM tusuario WHERE id_user='matt' AND is_admin=0 AND disabled=0 AND not_login=0")
matt_profile_count=$(mysql_root pandora -Nse "SELECT COUNT(*) FROM tusuario_perfil WHERE id_usuario='matt' AND id_perfil=1 AND id_grupo=0")
if [ "$admin_account_count" != 1 ] || [ "$matt_account_count" != 1 ] || [ "$matt_profile_count" != 1 ]; then
    echo 'Pandora Console admin/Matt identity seed is inconsistent' >&2
    exit 1
fi

# Reconstruct representative Daniel, Matt and empty PHP session fixtures.
# Public writeups show different live row counts; the exact count is not an invariant.
SESSION_MARKER=/var/lib/mysql/.ttp-pandora-sessions-0.1.0
if [ ! -f "$SESSION_MARKER" ]; then
    sessions_sql=$(mktemp)
    {
        for attempt in $(seq 1 31); do
            session_id=$(openssl rand -hex 13)
            printf "INSERT INTO tsessions_php (id_session, last_active, data) VALUES ('%s', UNIX_TIMESTAMP(), UNHEX('69645f7573756172696f7c733a363a2264616e69656c223b'));\\n" "$session_id"
        done
        for attempt in $(seq 1 21); do
            session_id=$(openssl rand -hex 13)
            printf "INSERT INTO tsessions_php (id_session, last_active, data) VALUES ('%s', UNIX_TIMESTAMP(), NULL);\\n" "$session_id"
        done
        matt_session_id=$(openssl rand -hex 13)
        printf "INSERT INTO tsessions_php (id_session, last_active, data) VALUES ('%s', UNIX_TIMESTAMP(), UNHEX('69645f7573756172696f7c733a343a226d617474223b616c6572745f6d73677c613a303a7b7d6e65775f636861747c623a303b'));\\n" "$matt_session_id"
    } > "$sessions_sql"
    mysql_root pandora < "$sessions_sql"
    rm -f "$sessions_sql"
    touch "$SESSION_MARKER"
fi

/usr/sbin/sshd
if [ -x /etc/init.d/pandora_server ]; then /etc/init.d/pandora_server start; fi

# Start Apache before probing its API. The previous order waited for an API
# served by Apache while Apache itself was only exec'd after this script ended.
if [ "${1:-}" = "apache2-foreground" ]; then
    setpriv --no-new-privs "$@" &
    APACHE_PID=$!
else
    exec "$@"
fi

# host_check is a one-shot API client followed by the original long sleep.
# Wait for the real Console API before launching it; otherwise an early boot
# race makes the original utility exit and removes its process from the SNMP MIB.
api_ready=0
for attempt in $(seq 1 90); do
    if setpriv --reuid=daniel --regid=daniel --init-groups env HOME=/home/daniel \
        /usr/bin/curl --connect-timeout 2 --max-time 4 -fsS \
        "http://127.0.0.1/pandora_console/include/api.php?op=get&op2=all_agents&return_type=csv&other_mode=url_encode_separator_%7C&user=daniel&pass=$DANIEL_PASSWORD" \
        | grep -Fq 'pandora-core'; then
        api_ready=1
        break
    fi
    sleep 1
done
if [ "$api_ready" -ne 1 ]; then
    echo 'Pandora all_agents API did not become ready for host_check' >&2
    tail -n 80 /var/log/pandora/host_check.log 2>/dev/null || true
    tail -n 80 /var/log/pandora/pandora_server.error 2>/dev/null || true
    kill "$APACHE_PID" 2>/dev/null || true
    wait "$APACHE_PID" 2>/dev/null || true
    exit 1
fi

/usr/sbin/snmpd -f -Lo -C -c /etc/snmp/snmpd.conf >/var/log/pandora/snmpd.log 2>&1 &
setpriv --reuid=daniel --regid=daniel --init-groups env \
    HOME=/home/daniel USER=daniel LOGNAME=daniel \
    /bin/sh -c "sleep 30; /bin/bash -c '/usr/bin/host_check -u daniel -p $DANIEL_PASSWORD'" \
    >/var/log/pandora/host_check.log 2>&1 &

wait "$APACHE_PID"

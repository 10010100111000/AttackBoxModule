#!/bin/sh
set -eu
umask 027

mkdir -p /run/sshd /run/mysqld /run/dbus /run/oouch /var/lib/mysql /var/lib/oouch /srv/ftp
chown mysql:mysql /run/mysqld /var/lib/mysql
chmod 0755 /run/sshd /run/dbus /run/oouch
# The authorization uWSGI process runs as www-data and binds its Unix socket here.
chown www-data:www-data /run/oouch

if ! grep -q 'consumer.oouch.test' /etc/hosts; then
    echo '127.0.0.1 consumer.oouch.test auth.oouch.test' >> /etc/hosts
fi


if [ ! -d /var/lib/mysql/mysql ]; then
    mysql_install_db --user=mysql --datadir=/var/lib/mysql
fi

# The Lab target consolidates the original two MySQL containers into one
# daemon while retaining independent databases and least-privilege users.
mysqld_safe --datadir=/var/lib/mysql --socket=/run/mysqld/mysqld.sock \
    --pid-file=/run/mysqld/mysqld.pid --skip-networking=0 --bind-address=127.0.0.1 &
ready=0
for attempt in $(seq 1 60); do
    if mysqladmin --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot ping >/dev/null 2>&1; then
        ready=1
        break
    fi
    sleep 1
done
if [ "$ready" -ne 1 ]; then
    echo 'MariaDB did not become ready' >&2
    exit 1
fi

mysql --protocol=socket --socket=/run/mysqld/mysqld.sock -uroot <<'SQL'
CREATE DATABASE IF NOT EXISTS Consumer CHARACTER SET utf8 COLLATE utf8_general_ci;
CREATE DATABASE IF NOT EXISTS Authorization CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'qtc'@'127.0.0.1' IDENTIFIED BY 'qtc-consumer-db-password';
CREATE USER IF NOT EXISTS 'authorization'@'127.0.0.1' IDENTIFIED BY 'oouch-authorization-db-password';
GRANT ALL PRIVILEGES ON Consumer.* TO 'qtc'@'127.0.0.1';
GRANT ALL PRIVILEGES ON Authorization.* TO 'authorization'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL

export OOUCH_CONSUMER_DATABASE_URI='mysql://qtc:qtc-consumer-db-password@127.0.0.1:3306/Consumer'
export OOUCH_AUTH_DB=Authorization
export OOUCH_AUTH_DB_USER=authorization
export OOUCH_AUTH_DB_PASSWORD='oouch-authorization-db-password'
export OOUCH_DB_HOST=127.0.0.1
export OOUCH_DB_PORT=3306
export OOUCH_ADMIN_USERNAME=qtc
export OOUCH_ADMIN_PASSWORD='OouchConsumer!2026'
export OOUCH_ALICE_PASSWORD='AliceMember!2026'
export OOUCH_AUTH_ADMIN_PASSWORD='OouchAuthorization!2026'
export OOUCH_DEVELOPER_PASSWORD='OouchDeveloper!2026'
export OOUCH_QTC_SSH_PRIVATE_KEY=/run/oouch/qtc-host-key
export OOUCH_CONSUMER_CLIENT_ID=oouch-consumer-client
export OOUCH_CONSUMER_CLIENT_SECRET='oouch-consumer-client-secret'
export OOUCH_CONSUMER_BASE='http://consumer.oouch.test:5000'
export OOUCH_AUTH_BASE='http://auth.oouch.test:8000'
export OOUCH_DOCUMENTS=/opt/oouch/documents

# Public SSH key returned by /api/get_ssh authenticates to the public qtc
# account. A different private key in qtc's home reaches qtc-app on loopback.
ssh-keygen -q -t rsa -b 2048 -N '' -f /run/oouch/qtc-host-key
ssh-keygen -q -t rsa -b 2048 -N '' -f /home/qtc/.ssh/id_rsa
chown qtc:qtc /home/qtc/.ssh/id_rsa /home/qtc/.ssh/id_rsa.pub
chmod 0400 /home/qtc/.ssh/id_rsa
chmod 0644 /home/qtc/.ssh/id_rsa.pub
install -o qtc -g qtc -m 0600 /run/oouch/qtc-host-key.pub /home/qtc/.ssh/authorized_keys
install -o qtc-app -g qtc-app -m 0600 /home/qtc/.ssh/id_rsa.pub /home/qtc-app/.ssh/authorized_keys

cat > /home/qtc/.note.txt <<'NOTE'
Implementing an IPS using DBus and iptables == Genius?
NOTE
chown root:root /home/qtc/.note.txt
chmod 0644 /home/qtc/.note.txt
chown -R qtc:qtc /home/qtc/.ssh
chmod 0700 /home/qtc/.ssh
chmod 0600 /home/qtc/.ssh/authorized_keys /home/qtc/.ssh/id_rsa
chmod 0644 /home/qtc/.ssh/id_rsa.pub
chown -R qtc-app:qtc-app /home/qtc-app/.ssh
chmod 0700 /home/qtc-app/.ssh
chmod 0600 /home/qtc-app/.ssh/authorized_keys

# Keep the consumer source readable to qtc-app. The original Flask secret is
# intentionally present in app.py and is part of the session-forgery path.
install -d -o root -g root -m 0755 /code/oouch
ln -sf /opt/oouch/consumer/app.py /code/oouch/routes.py
chown root:root /opt/oouch/consumer/app.py
chmod 0644 /opt/oouch/consumer/app.py

# Anonymous FTP is read-only and exposes only the project clue.
printf 'Flask -> Consumer\nDjango -> Authorization Server\n' > /srv/ftp/project.txt
# vsftpd refuses an anonymous chroot whose root directory is writable.
# Keep the FTP jail owned by root; anonymous users can only read project.txt.
chown -R root:root /srv/ftp
chmod 0755 /srv/ftp
chmod 0644 /srv/ftp/project.txt

# Internal short hostnames resolve to loopback; players map the same names to the target IP.
if ! grep -q 'consumer.oouch.test' /etc/hosts; then
    echo '127.0.0.1 consumer.oouch.test auth.oouch.test' >> /etc/hosts
fi

# Seed the two application databases and the OAuth consumer.
# Apply built-in auth and OAuth migrations first so auth_user exists before
# the unmigrated Oouch Profile table adds its foreign-key constraint.
python /opt/oouch/authorization/manage.py migrate --noinput
python /opt/oouch/authorization/manage.py migrate --run-syncdb --noinput
python /opt/oouch/authorization/manage.py collectstatic --noinput
cd /opt/oouch/authorization
python -m oouch.seed
cd /
python /opt/oouch/consumer/init_db.py
rm -f /run/oouch/qtc-host-key /run/oouch/qtc-host-key.pub

ssh-keygen -A
/usr/sbin/sshd -t -f /etc/oouch/sshd_config
/usr/sbin/sshd -t -f /etc/oouch/sshd_config_internal

exec /usr/bin/supervisord -n -c /etc/oouch/supervisord.conf

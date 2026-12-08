#!/bin/bash
set -euo pipefail
umask 027

for host in gym.trytopwn.test ftp.trytopwn.test development-test.trytopwn.test; do
    if ! grep -q " $host" /etc/hosts; then
        printf '127.0.0.1 %s\n' "$host" >> /etc/hosts
    fi
done

mkdir -p /run/mysqld /run/sshd /run/supervisor /run/crossfit/queue \
    /var/www/development-test /srv/ftp/messages /var/lib/reviewbot/profile \
    /var/backups/mariadb /var/log/crossfit /root/.ssh /opt/ironpulse/flags
chown mysql:mysql /run/mysqld /var/lib/mysql
chown root:reviewbot /run/crossfit
chmod 0775 /run/crossfit
usermod -aG reviewbot www-data
chown www-data:reviewbot /run/crossfit/queue
chmod 2770 /run/crossfit/queue
runuser -u www-data -- sh -c 'touch /run/crossfit/queue/.queue-owner-test && mv /run/crossfit/queue/.queue-owner-test /run/crossfit/queue/.queue-owner-test.claimed'
runuser -u reviewbot -- sh -c 'mv /run/crossfit/queue/.queue-owner-test.claimed /run/crossfit/queue/.queue-reviewbot-test.claimed'
rm -f /run/crossfit/queue/.*-test*
chown reviewbot:reviewbot /var/lib/reviewbot /var/lib/reviewbot/profile
chown isaac:ftp /srv/ftp/messages
chmod 2775 /srv/ftp/messages
chown root:admins /var/local
chmod 0775 /var/local
chown root:root /root/.ssh
chmod 0700 /root/.ssh
touch /var/log/crossfit/mariadb-init.log
chown mysql:mysql /var/log/crossfit/mariadb-init.log
chmod 0640 /var/log/crossfit/mariadb-init.log
chown isaac:admins /home/isaac
chmod 0750 /home/isaac
chown hank:hank /home/hank
chmod 0750 /home/hank

# The ordinary account password is represented by the original SHA-512-crypt hash.
# Root password login is disabled; a random hash keeps the account unlocked for SSH keys.
usermod -p '$6$e20D6nUeTJOIyRio$A777Jj8tk5.sfACzLuIqqfZOCsKTVCfNEQIbH79nZf09mM.Iov/pzDCE8xNZZCM9MuHKMcjqNUd8QUEzC1CZG/' hank
passwd -l isaac >/dev/null 2>&1 || true
root_password="$(openssl rand -hex 24)"
usermod -p "$(openssl passwd -6 "$root_password")" root
unset root_password

if [ ! -d /var/lib/mysql/mysql ]; then
    mariadb-install-db --user=mysql --datadir=/var/lib/mysql --skip-test-db >/dev/null
fi

if [ ! -s /var/lib/mysql/.crossfit_initialized ]; then
    /usr/sbin/mariadbd --user=mysql --skip-networking \
        --socket=/run/mysqld/mysqld-init.sock \
        --pid-file=/run/mysqld/mysqld-init.pid \
        --log-error=/var/log/crossfit/mariadb-init.log &
    db_pid=$!
    ready=0
    for attempt in $(seq 1 60); do
        if mariadb-admin --socket=/run/mysqld/mysqld-init.sock -uroot ping >/dev/null 2>&1; then
            ready=1
            break
        fi
        sleep 1
    done
    if [ "$ready" != 1 ]; then
        cat /var/log/crossfit/mariadb-init.log >&2
        echo "IronPulse database initialization failed" >&2
        exit 1
    fi
    mariadb --socket=/run/mysqld/mysqld-init.sock -uroot < /opt/crossfit/sql/init.sql
    mariadb-admin --socket=/run/mysqld/mysqld-init.sock -uroot shutdown
    wait "$db_pid" 2>/dev/null || true
    rm -f /run/mysqld/mysqld-init.sock /run/mysqld/mysqld-init.pid
    touch /var/lib/mysql/.crossfit_initialized
    chown mysql:mysql /var/lib/mysql/.crossfit_initialized
fi

python3 - <<'PY'
import zipfile
path = "/var/backups/mariadb/comments.zip"
if not zipfile.is_zipfile(path):
    with zipfile.ZipFile(path, "w"):
        pass
PY
chown root:root /var/backups/mariadb/comments.zip
chmod 0600 /var/backups/mariadb/comments.zip

if [ ! -s /etc/ssl/private/vsftpd.key ] || [ ! -s /etc/ssl/certs/vsftpd.crt ]; then
    openssl req -x509 -nodes -newkey rsa:2048 -days 3650 \
        -keyout /etc/ssl/private/vsftpd.key \
        -out /etc/ssl/certs/vsftpd.crt \
        -subj "/CN=ftp.trytopwn.test" \
        -addext "subjectAltName=DNS:ftp.trytopwn.test" >/dev/null 2>&1
fi
chmod 0600 /etc/ssl/private/vsftpd.key
chmod 0644 /etc/ssl/certs/vsftpd.crt

ssh-keygen -A
install -o www-data -g www-data -m 0400 /opt/crossfit/flags/web.txt /opt/ironpulse/flags/web.txt
install -o hank -g hank -m 0400 /opt/crossfit/flags/user.txt /home/hank/user.txt
install -o root -g root -m 0600 /opt/crossfit/flags/root.txt /root/root.txt
chown root:root /etc/cron.d/crossfit
chmod 0644 /etc/cron.d/crossfit
touch /var/log/crossfit/review.log
chown reviewbot:reviewbot /var/log/crossfit/review.log

exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf

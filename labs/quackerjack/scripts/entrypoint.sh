#!/bin/bash
set -euo pipefail

mkdir -p /run/sshd /run/rpcbind /var/run/samba /var/log/samba /var/log/mariadb
ssh-keygen -A

if [ ! -s /etc/pki/tls/private/quackerjack.key ] || [ ! -s /etc/pki/tls/certs/quackerjack.crt ]; then
    openssl req -x509 -nodes -days 3650 -newkey rsa:2048 \
      -keyout /etc/pki/tls/private/quackerjack.key \
      -out /etc/pki/tls/certs/quackerjack.crt \
      -subj "/CN=quackerjack"
    chmod 0600 /etc/pki/tls/private/quackerjack.key
fi

/usr/libexec/mysqld --user=mysql --console --datadir=/var/lib/mysql --bind-address=0.0.0.0 --log-error=/var/log/mariadb/mariadb.log &
MYSQL_PID=$!

ready=0
for _ in $(seq 1 60); do
    if mysqladmin ping --silent >/dev/null 2>&1; then
        ready=1
        break
    fi
    sleep 1
done
if [ "$ready" -ne 1 ]; then
    echo "MariaDB failed to start" >&2
    cat /var/log/mariadb/mariadb.log || true
    exit 1
fi

/usr/sbin/rpcbind -w -f &
RPCBIND_PID=$!
/usr/sbin/smbd -F -s /etc/samba/smb.conf &
SMBD_PID=$!
/usr/sbin/vsftpd /etc/vsftpd/vsftpd.conf &
VSFTPD_PID=$!
/usr/sbin/sshd -D -e &
SSHD_PID=$!
/usr/sbin/crond -n &
CROND_PID=$!
/usr/sbin/httpd -DFOREGROUND &
HTTPD_PID=$!

shutdown() {
    timeout 5 mysqladmin -uroot shutdown >/dev/null 2>&1 || true
    for pid in "$HTTPD_PID" "$CROND_PID" "$SSHD_PID" "$VSFTPD_PID" "$SMBD_PID" "$RPCBIND_PID" "$MYSQL_PID"; do
        kill "$pid" >/dev/null 2>&1 || true
    done
    wait || true
}
trap shutdown TERM INT

while true; do
    for pid in "$MYSQL_PID" "$RPCBIND_PID" "$SMBD_PID" "$VSFTPD_PID" "$SSHD_PID" "$CROND_PID" "$HTTPD_PID"; do
        if ! kill -0 "$pid" >/dev/null 2>&1; then
            echo "A Quackerjack service exited unexpectedly (pid $pid)" >&2
            exit 1
        fi
    done
    sleep 2
done

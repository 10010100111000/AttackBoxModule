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

/usr/sbin/sshd -t
/usr/sbin/httpd -t
testparm -s /etc/samba/smb.conf >/dev/null

/usr/sbin/mysqld --user=mysql --console --datadir=/var/lib/mysql --bind-address=0.0.0.0 --log-error=/var/log/mariadb/mariadb.log &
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
/usr/sbin/vsftpd /etc/vsftpd/vsftpd.conf >/var/log/vsftpd-startup.log 2>&1 &
VSFTPD_PID=$!
/usr/sbin/sshd -D -e &
SSHD_PID=$!
/usr/sbin/crond -n &
CROND_PID=$!
/usr/sbin/httpd -DFOREGROUND &
HTTPD_PID=$!

echo "Started MariaDB pid=$MYSQL_PID"
echo "Started rpcbind pid=$RPCBIND_PID"
echo "Started smbd pid=$SMBD_PID"
echo "Started vsftpd pid=$VSFTPD_PID"
echo "Started sshd pid=$SSHD_PID"
echo "Started crond pid=$CROND_PID"
echo "Started httpd pid=$HTTPD_PID"

SHUTTING_DOWN=0
shutdown() {
    if [ "$SHUTTING_DOWN" -eq 1 ]; then
        return
    fi
    SHUTTING_DOWN=1
    timeout 5 mysqladmin -uroot shutdown >/dev/null 2>&1 || true
    for pid in "$HTTPD_PID" "$CROND_PID" "$SSHD_PID" "$VSFTPD_PID" "$SMBD_PID" "$RPCBIND_PID" "$MYSQL_PID"; do
        kill "$pid" >/dev/null 2>&1 || true
    done
    wait || true
}
trap shutdown EXIT
trap 'exit 0' TERM INT

SERVICES=(
    "MariaDB:$MYSQL_PID"
    "rpcbind:$RPCBIND_PID"
    "smbd:$SMBD_PID"
    "vsftpd:$VSFTPD_PID"
    "sshd:$SSHD_PID"
    "crond:$CROND_PID"
    "httpd:$HTTPD_PID"
)

while true; do
    for service in "${SERVICES[@]}"; do
        name="${service%%:*}"
        pid="${service#*:}"
        if ! kill -0 "$pid" >/dev/null 2>&1; then
            echo "Quackerjack service exited unexpectedly: $name (pid $pid)" >&2
            case "$name" in
                MariaDB) tail -100 /var/log/mariadb/mariadb.log || true ;;
                smbd) tail -100 /var/log/samba/log.smbd || true ;;\n                vsftpd) tail -100 /var/log/vsftpd-startup.log || true ;;
                httpd) tail -100 /var/log/httpd/quackerjack-error.log || true ;;
            esac
            exit 1
        fi
    done
    sleep 2
done

#!/bin/sh
set -eu
test -s /home/user/user.txt
test -s /root/root.txt
test -s /home/user/.ssh/id_rsa
printf '127.0.0.1 forge.test admin.forge.test\n' >> /etc/hosts
printf '127.0.0.1 forge.test admin.forge.test\n' >> /etc/hosts
mkdir -p /run/sshd /var/run/vsftpd/empty /opt/forge/uploads
ssh-keygen -A
/usr/sbin/sshd
/usr/sbin/vsftpd /etc/vsftpd.conf &
ftp_pid=$!
/opt/venv/bin/python /opt/forge/app.py &
web_pid=$!
cleanup() {
  kill "$web_pid" "$ftp_pid" 2>/dev/null || true
  kill "$(cat /run/sshd.pid 2>/dev/null)" 2>/dev/null || true
  wait 2>/dev/null || true
}
trap cleanup EXIT
wait -n "$web_pid" "$ftp_pid"
exit 1

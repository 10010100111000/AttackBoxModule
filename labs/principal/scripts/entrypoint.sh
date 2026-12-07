#!/bin/sh
set -eu

mkdir -p /run/sshd
ROOT_PASSWORD="$(openssl rand -hex 32)"
printf 'root:%s\n' "$ROOT_PASSWORD" | chpasswd
unset ROOT_PASSWORD
ssh-keygen -A
/usr/sbin/sshd -t
/usr/sbin/sshd

exec runuser -u principal -- java -jar /opt/principal/app.jar

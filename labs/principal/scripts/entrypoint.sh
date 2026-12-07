#!/bin/sh
set -eu

mkdir -p /run/sshd
ssh-keygen -A
/usr/sbin/sshd -t
/usr/sbin/sshd

exec runuser -u principal -- java -jar /opt/principal/app.jar

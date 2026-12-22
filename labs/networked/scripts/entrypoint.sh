#!/bin/bash
set -e
mkdir -p /run/httpd /run/sshd
ssh-keygen -A
/usr/sbin/sshd
/usr/sbin/crond
exec /usr/sbin/httpd -DFOREGROUND

#!/bin/sh
set -eu

mkdir -p /run/sshd /run/apache2 /var/lock/apache2
ssh-keygen -A
/usr/sbin/sshd -t
exec /usr/bin/supervisord -n -c /etc/supervisor/conf.d/conversor.conf

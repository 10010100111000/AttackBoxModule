#!/bin/bash
set -euo pipefail
cd /var/www/app
ssh-keygen -A
mkdir -p /run/sshd
exec /usr/bin/supervisord -n -c /etc/supervisor/supervisord.conf

#!/usr/bin/env bash
set -euxo pipefail
command -v setpriv
command -v tini
tini --version | grep -F 'tini version 0.18.0'
test "$(ps -o comm= -p 1 | tr -d ' ')" = tini
php -v | head -n 1 | grep -F 'PHP 7.2.34'
php -i | grep -F 'mysqli.default_socket => /run/mysqld/mysqld.sock'
mysql --version | grep -F 'Distrib 5.7.42'
apache2 -v | head -n 1 | grep -F 'Apache/2.4.38'
dpkg-query -W -f='${Version}' openssh-server | grep -F '7.9p1'
dpkg-query -W -f='${Version}' snmpd | grep -F '5.7.3'
grep -Fq "\$pandora_version = 'v7.0NG.742';" /var/www/pandora/pandora_console/include/config_process.php
grep -Fx 'servername pandora' /etc/pandora/pandora_server.conf
! grep -Fq 'servername pandora\n' /etc/pandora/pandora_server.conf
apache2ctl -M 2>/dev/null | grep -F mpm_itk
apache2ctl -L 2>/dev/null | grep -F EnableCapabilities
apache2ctl -L 2>/dev/null | grep -F LimitUIDRange
apache2ctl -L 2>/dev/null | grep -F LimitGIDRange
printf '%s\n' "$(dpkg-query -W -f='${Version}' libapache2-mpm-itk)"
echo 'PASS: Pandora source and runtime component versions are pinned'

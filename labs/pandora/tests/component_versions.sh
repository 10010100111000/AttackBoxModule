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
grep -Fq "'PC191218'" /var/www/pandora/pandora_console/include/config_process.php
grep -Fxq 'console=7.0NG.742 build=PC191218 sha256=aed9252129e153e60ec421b82d4c7d5e6eadf1b666e2471f38bd84f2cae3e79c' /opt/pandora-source/source-versions.txt
grep -Fxq 'server=7.0NG.742_FIX_PERL2020 build=200103 sha256=e043ce647d2c2137b06f8a2c86bd10d4bf534b0b3269fd320f4a19bd562110fb' /opt/pandora-source/source-versions.txt
grep -Fx 'servername pandora' /etc/pandora/pandora_server.conf
! grep -Fq 'servername pandora\n' /etc/pandora/pandora_server.conf
apache2ctl -M 2>/dev/null | grep -F mpm_itk
apache2ctl -L 2>/dev/null | grep -F EnableCapabilities
apache2ctl -L 2>/dev/null | grep -F LimitUIDRange
apache2ctl -L 2>/dev/null | grep -F LimitGIDRange
printf '%s\n' "$(dpkg-query -W -f='${Version}' libapache2-mpm-itk)"
echo 'PASS: Pandora source and runtime component versions are pinned'

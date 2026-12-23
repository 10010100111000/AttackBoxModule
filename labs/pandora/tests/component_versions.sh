#!/usr/bin/env bash
set -euo pipefail
php -v | head -n 1 | grep -F 'PHP 7.2.34'
mysql --version | grep -F 'Distrib 5.7.42'
apache2 -v | head -n 1 | grep -F 'Apache/2.4.38'
sshd -V 2>&1 | grep -F 'OpenSSH_7.9p1'
dpkg-query -W -f='${Version}\n' snmpd | grep -F '5.7.3+dfsg-5+deb10u2'
grep -Fq "\$pandora_version = 'v7.0NG.742';" /var/www/pandora/pandora_console/include/config_process.php
apache2ctl -M 2>/dev/null | grep -F mpm_itk
apache2ctl -L 2>/dev/null | grep -F EnableCapabilities
dpkg-query -W -f='${Version}\\n' libapache2-mpm-itk
echo 'PASS: Pandora source and runtime component versions are pinned'

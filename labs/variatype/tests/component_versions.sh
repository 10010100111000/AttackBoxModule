#!/bin/sh
set -eu
/opt/variatype/venv/bin/python -c 'import fontTools; assert fontTools.__version__ == "4.50.0"'
/usr/bin/python3 -c 'import setuptools; assert setuptools.__version__ == "78.1.0"'
/usr/local/bin/fontforge -lang=py -c 'import fontforge'
test "$(cat /usr/local/FONTFORGE_SOURCE_COMMIT)" = "a1dad3e81da03d5d5f3c4c1c1b9b5ca5ebcfcecf"
grep -q 'NOPASSWD: /usr/bin/python3 /opt/font-tools/install_validator.py' /etc/sudoers.d/variatype
grep -Fq '*/2 * * * * steve' /etc/cron.d/variatype
id steve | grep -q www-data
test "$(stat -c '%U:%G:%a' /home/steve/user.txt)" = "root:steve:640"
test "$(stat -c '%U:%G:%a' /root/root.txt)" = "root:root:600"
test -d /root/.ssh
test ! -e /opt/variatype/tests
test ! -e /opt/variatype/SOURCE-LOCK.txt
test "$(stat -c '%U:%G:%a' /etc/variatype/portal-users.php)" = "root:www-data:640"
/usr/sbin/sshd -t
php-fpm8.2 -t

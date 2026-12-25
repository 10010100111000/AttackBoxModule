#!/bin/sh
set -eu

fail() { echo "FAIL: $*" >&2; exit 1; }
pass() { echo "PASS: $*"; }

# Public virtual hosts and real upstream applications.
curl -fsSL -H 'Host: monitorsthree.ttp' http://127.0.0.1/ | grep -qi 'MonitorsThree' || fail 'main website'
curl -fsSL -H 'Host: cacti.monitorsthree.ttp' http://127.0.0.1/cacti/ | grep -qi 'Cacti' || fail 'Cacti web UI'
curl -fsSL http://127.0.0.1:8200/ | grep -qi 'Duplicati' || fail 'Duplicati web UI'
pass 'main site, Cacti and Duplicati respond'

portal_cookie=$(mktemp)
false_cookie=$(mktemp)
true_cookie=$(mktemp)
cacti_cookie=$(mktemp)
cacti_probe=/var/www/html/cacti/resource/monitorsthree-resource-smoke.php
trap 'rm -f "$false_cookie" "$true_cookie" "$portal_cookie" "$cacti_cookie" "$cacti_probe"' EXIT
portal_body=$(curl -fsSL -c "$portal_cookie" -b "$portal_cookie" -H 'Host: monitorsthree.ttp' --data-urlencode 'username=admin@monitorsthree.ttp' --data-urlencode 'password=greencacti2001' http://127.0.0.1/login.php)
printf '%s' "$portal_body" | grep -q 'Operations Console' || fail 'recovered portal admin credentials'
pass 'portal login with recovered admin credentials'

false_body=$(curl -fsSL -c "$false_cookie" -b "$false_cookie" -H 'Host: monitorsthree.ttp' --data-urlencode "username=admin' AND '1'='2' -- " http://127.0.0.1/forgot_password.php)
true_body=$(curl -fsSL -c "$true_cookie" -b "$true_cookie" -H 'Host: monitorsthree.ttp' --data-urlencode "username=admin' AND '1'='1' -- " http://127.0.0.1/forgot_password.php)
printf '%s' "$false_body" | grep -q 'Unable to process request, try again!' || fail 'false Boolean SQLi response'
printf '%s' "$true_body" | grep -q 'Successfully sent password reset request!' || fail 'true Boolean SQLi response'
pass 'forgot-password Boolean SQL injection behavior'

# Database contents and credentials used by the intended path.
test "$(mariadb -uroot -Nse "SELECT COUNT(*) FROM monitorsthree_db.users")" = 4 || fail 'portal user count'
test "$(mariadb -uroot -Nse "SELECT password FROM monitorsthree_db.users WHERE username='admin'")" = '31a181c8372e3afc59dab863430610e8' || fail 'portal admin MD5'
test "$(mariadb -uroot -Nse "SELECT cacti FROM cacti.version")" = '1.2.26' || fail 'Cacti version'
test "$(mariadb -uroot -Nse "SELECT password FROM cacti.user_auth WHERE username='admin'")" = '$2y$10$tjPSsSP6UovL3OTNeam4Oe24TSRuSRRApmqf5vPinSer3mDuyG90G' || fail 'Cacti admin bcrypt'
test "$(mariadb -uroot -Nse "SELECT password FROM cacti.user_auth WHERE username='marcus'")" = '$2y$10$Fq8wGXvlM3Le.5LIzmM9weFs9s6W2i1FLg3yrdNGmkIaxo79IBjtK' || fail 'Cacti Marcus bcrypt'
marcus_hash=$(mariadb -uroot -Nse "SELECT password FROM cacti.user_auth WHERE username='marcus'")
php -r 'exit(password_verify($argv[1], $argv[2]) ? 0 : 1);' '12345678910' "$marcus_hash" || fail 'Marcus bcrypt does not match local password'
test "$(mariadb -uroot -Nse "SELECT internal_reference FROM monitorsthree_db.changelog WHERE id=1")" = 'TTP{monitorsweb4h2qx}' || fail 'Web Flag database mapping'
pass 'portal and Cacti seed data'

cacti_login_page=$(curl -fsSL -c "$cacti_cookie" -b "$cacti_cookie" -H 'Host: cacti.monitorsthree.ttp' http://127.0.0.1/cacti/index.php)
cacti_csrf=$(printf '%s' "$cacti_login_page" | grep -o "csrfMagicToken='[^']*'" | head -n1 | cut -d"'" -f2)
test -n "$cacti_csrf" || fail 'Cacti login CSRF token'
cacti_login=$(curl -fsSL -c "$cacti_cookie" -b "$cacti_cookie" -H 'Host: cacti.monitorsthree.ttp' --data-urlencode "__csrf_magic=$cacti_csrf" --data-urlencode 'action=login' --data-urlencode 'login_username=admin' --data-urlencode 'login_password=greencacti2001' --data-urlencode 'remember_me=on' http://127.0.0.1/cacti/index.php)
cacti_import=$(curl -fsSL -c "$cacti_cookie" -b "$cacti_cookie" -H 'Host: cacti.monitorsthree.ttp' http://127.0.0.1/cacti/package_import.php)
printf '%s' "$cacti_import" | grep -q 'Package Import' || fail 'Cacti package import page'
grep -Fq "if (strpos(\$name, 'scripts/') !== false || strpos(\$name, 'resource/') !== false)" /var/www/html/cacti/lib/import.php || fail 'Cacti vulnerable resource import branch'
grep -Fq "\$file = fopen(\$filename, 'wb');" /var/www/html/cacti/lib/import.php || fail 'Cacti resource file write primitive'
su -s /bin/sh www-data -c 'test -w /var/www/html/cacti/resource' || fail 'Cacti resource directory is not writable by www-data'
pass 'Cacti admin import permission and 1.2.26 resource-write preconditions'

printf '%s\n' '<?php echo "MONITORSTHREE_CACTI_RESOURCE_OK"; ?>' | su -s /bin/sh www-data -c 'cat > /var/www/html/cacti/resource/monitorsthree-resource-smoke.php' || fail 'www-data could not create a PHP resource probe'
cacti_probe_body=$(curl -fsSL -H 'Host: cacti.monitorsthree.ttp' http://127.0.0.1/cacti/resource/monitorsthree-resource-smoke.php) || fail 'Cacti resource PHP request'
test "$cacti_probe_body" = 'MONITORSTHREE_CACTI_RESOURCE_OK' || fail 'Cacti resource PHP did not execute'
rm -f "$cacti_probe"
pass 'Cacti resource PHP execution over HTTP'
php /opt/monitorsthree/tests/cacti-package-import-smoke.php || fail 'Cacti signed package import'
pass 'Cacti signed Package Import writes a selected resource file'

# Confirm the Marcus credential pivot is accessible from the actual web service
# account, rather than only from the root-owned CI harness.
su -s /bin/sh www-data -c 'test -r /var/www/html/cacti/include/config.php' || fail 'www-data cannot inspect Cacti DB configuration'
web_marcus_hash=$(su -s /bin/sh www-data -c "mariadb -h localhost -u cactiuser -pcactiuser -Nse 'SELECT password FROM cacti.user_auth WHERE username=\"marcus\"'") || fail 'www-data cannot query Cacti user hashes'
test "$web_marcus_hash" = "$marcus_hash" || fail 'www-data query did not recover the Marcus account hash'
pass 'www-data can discover Cacti DB configuration and query the Marcus credential hash'

# The original Duplicati configuration is intentionally readable to Marcus,
# while SQL seed material and immutable flag sources remain root-only.
test -r /opt/duplicati/config/Duplicati-server.sqlite || fail 'Duplicati server database missing'
test -r /opt/duplicati/config/CTADPNHLTC.sqlite || fail 'Duplicati backup database missing'
test "$(stat -c %U:%G:%a /opt/duplicati/config)" = 'root:marcus:750' || fail 'Duplicati config directory permissions'
test "$(stat -c %U:%G:%a /opt/duplicati/config/Duplicati-server.sqlite)" = 'root:marcus:640' || fail 'Duplicati server database permissions'
su -s /bin/sh www-data -c 'test ! -r /opt/duplicati/config/Duplicati-server.sqlite && test ! -r /opt/duplicati/config/CTADPNHLTC.sqlite' || fail 'www-data can read Duplicati config databases'
su -s /bin/sh marcus -c 'test -r /opt/duplicati/config/Duplicati-server.sqlite && test -r /opt/duplicati/config/CTADPNHLTC.sqlite' || fail 'Marcus cannot read original Duplicati databases'
test "$(sqlite3 /opt/duplicati/config/Duplicati-server.sqlite "SELECT DBPath FROM Backup WHERE ID=4")" = '/config/CTADPNHLTC.sqlite' || fail 'original Duplicati DBPath'
test "$(sqlite3 /opt/duplicati/config/Duplicati-server.sqlite "SELECT TargetURL FROM Backup WHERE ID=4")" = 'file:///source/opt/backups/cacti/' || fail 'original Duplicati backup target'
test "$(sqlite3 /opt/duplicati/config/Duplicati-server.sqlite "SELECT Name FROM Backup WHERE Name='Cacti 1.2.26 Backup'")" = 'Cacti 1.2.26 Backup' || fail 'Cacti 1.2.26 Backup profile'
test -f /source/var/www/html/cacti/include/config.php || fail 'Cacti backup source path'
test "$(find /source/opt/backups/cacti -maxdepth 1 -name 'duplicati-*.dlist.zip' | wc -l | tr -d ' ')" -ge 3 || fail 'original Duplicati dlist archives'
test "$(find /source/opt/backups/cacti -maxdepth 1 -name 'duplicati-*.dblock.zip' | wc -l | tr -d ' ')" -ge 3 || fail 'original Duplicati dblock archives'
test "$(find /source/opt/backups/cacti -maxdepth 1 -name 'duplicati-*.dindex.zip' | wc -l | tr -d ' ')" -ge 3 || fail 'original Duplicati dindex archives'
su -s /bin/sh marcus -c 'test -r /opt/duplicati/config/Duplicati-server.sqlite' || fail 'Marcus cannot read Duplicati database'
DUPLICATI_SERVER_PASSPHRASE=$(sqlite3 /opt/duplicati/config/Duplicati-server.sqlite "SELECT Value FROM Option WHERE BackupID=-2 AND Name='server-passphrase'")
DUPLICATI_SERVER_PASSPHRASE_SALT=$(sqlite3 /opt/duplicati/config/Duplicati-server.sqlite "SELECT Value FROM Option WHERE BackupID=-2 AND Name='server-passphrase-salt'")
test "$(printf '%s' "$DUPLICATI_SERVER_PASSPHRASE" | base64 -d | wc -c | tr -d ' ')" = 32 || fail 'Duplicati server passphrase must be a Base64 SHA-256 hash'
test "$(printf '%s' "$DUPLICATI_SERVER_PASSPHRASE_SALT" | base64 -d | wc -c | tr -d ' ')" = 32 || fail 'Duplicati server salt must be 32 random bytes'
test "$(printf '%s' "$DUPLICATI_SERVER_PASSPHRASE" | sha256sum | cut -d' ' -f1)" != '4b11e77cce251488d46865add1b3de3d05c33cb43e6f301dfc9c29f5078c06e3' || fail 'Duplicati server passphrase was not rotated'
test "$(printf '%s' "$DUPLICATI_SERVER_PASSPHRASE_SALT" | sha256sum | cut -d' ' -f1)" != '75ee75f9697186dc4d286a36540f6ec75b333ef52bb25d8eaa18cb31f6ffad2d' || fail 'Duplicati server salt was not rotated'
test "$(sqlite3 /opt/duplicati/config/Duplicati-server.sqlite "SELECT Value FROM Option WHERE BackupID=-2 AND Name='allowed-hostnames'")" = '*' || fail 'original Duplicati allowed-hostnames setting'
export DUPLICATI_SERVER_PASSPHRASE DUPLICATI_SERVER_PASSPHRASE_SALT
php /opt/monitorsthree/tests/duplicati-auth-smoke.php || fail 'Duplicati passphrase authentication'
php /opt/monitorsthree/tests/duplicati-backup-restore-smoke.php || fail 'Duplicati backup and restore API'
unset DUPLICATI_SERVER_PASSPHRASE DUPLICATI_SERVER_PASSPHRASE_SALT
su -s /bin/sh www-data -c 'test ! -r /opt/monitorsthree/sql/cacti-seed.sql' || fail 'Cacti seed SQL is readable by www-data'
su -s /bin/sh www-data -c 'test ! -r /usr/local/sbin/monitorsthree-duplicati' || fail 'Duplicati seed wrapper is readable by www-data'
pass 'Duplicati database permissions and root-only seed files'

# Flags and the filesystem view used by the Duplicati restore path.
test "$(stat -c %a /home/marcus/user.txt)" = 640 || fail 'User Flag mode'
test "$(stat -c %a /root/root.txt)" = 644 || fail 'Root Flag mode'
test "$(stat -c %a /run/monitorsthree-flags/web.txt)" = 400 || fail 'Web Flag source mode'
test "$(cat /home/marcus/user.txt)" = "$(jq -r '.flags.user' /etc/monitorsthree/flags.json)" || fail 'User Flag value'
test "$(cat /root/root.txt)" = "$(jq -r '.flags.root' /etc/monitorsthree/flags.json)" || fail 'Root Flag value'
test "$(stat -c %U:%G:%a /home/marcus/user.txt)" = 'root:marcus:640' || fail 'User Flag owner and group'
test "$(stat -c %U:%G:%a /root/root.txt)" = 'root:root:644' || fail 'Root Flag owner and group'
test "$(stat -c %a /source/root)" = 700 || fail 'host root directory mode'
test "$(stat -c %a /source/tmp)" = 1777 || fail 'Marcus-writable Duplicati upload directory'
su -s /bin/sh marcus -c 'test -w /tmp && test -w /source/tmp' || fail 'Marcus cannot write to the Duplicati upload directory'
test -s /home/marcus/.ssh/id_rsa || fail 'Marcus SSH private key missing'
test -s /home/marcus/.ssh/id_rsa.pub || fail 'Marcus SSH public key missing'
test "$(ssh-keygen -y -f /home/marcus/.ssh/id_rsa | awk '{print $1 " " $2}')" = "$(awk '{print $1 " " $2}' /home/marcus/.ssh/authorized_keys)" || fail 'Marcus SSH keypair mismatch'
test -d /source/root/.ssh || fail 'root SSH directory missing'
test -f /source/root/.ssh/authorized_keys || fail 'root authorized_keys missing'
test ! -s /source/root/.ssh/authorized_keys || fail 'root authorized_keys must be empty at boot'
test ! -e /source/root/.ssh/id_rsa || fail 'root private key must not be baked into the image'
test "$(stat -c %U:%G:%a /source/root/.ssh)" = 'root:root:700' || fail 'root SSH directory owner and mode'
test "$(stat -c %U:%G:%a /source/root/.ssh/authorized_keys)" = 'root:root:600' || fail 'root authorized_keys owner and mode'
sshd -t -f /etc/ssh/sshd_config || fail 'OpenSSH configuration syntax'
grep -qx 'PermitRootLogin prohibit-password' /etc/ssh/sshd_config || fail 'root public-key login policy'
grep -qx 'PubkeyAuthentication yes' /etc/ssh/sshd_config || fail 'SSH public-key authentication policy'
grep -qx 'PasswordAuthentication no' /etc/ssh/sshd_config || fail 'SSH password authentication policy'
grep -qx 'AllowTcpForwarding local' /etc/ssh/sshd_config || fail 'SSH local forwarding policy'
grep -qx 'PermitOpen 127.0.0.1:8200' /etc/ssh/sshd_config || fail 'SSH Duplicati forwarding restriction'
marcus_ssh=$(ssh -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o PasswordAuthentication=no -i /home/marcus/.ssh/id_rsa marcus@127.0.0.1 id -un 2>/dev/null) || fail 'Marcus SSH key login'
test "$marcus_ssh" = marcus || fail 'Marcus SSH identity'
su -s /bin/sh marcus -c 'test ! -r /source/root/.ssh/authorized_keys' || fail 'Marcus can read root authorized_keys directly'
su -s /bin/sh marcus -c 'test ! -r /root/root.txt' || fail 'Marcus can read Root Flag directly'
test -d /source/root && test ! -L /source/root || fail '/source/root must be a real directory'
test -s /source/root/root.txt || fail 'Root Flag backup source'
su -s /bin/sh marcus -c 'test ! -r /source/root/root.txt' || fail 'Marcus can read the Root Flag backup source directly'
test -d /source/home/marcus && test ! -L /source/home/marcus || fail '/source/home/marcus must be a real directory'
test -d /source/opt && test ! -L /source/opt || fail '/source/opt must be a real directory'
test -d /source/etc/cron.d && test ! -L /source/etc/cron.d || fail '/source/etc/cron.d must be a real directory'
test -d /source/tmp || fail 'Duplicati upload directory'
test -d /source/opt/backups/cacti || fail 'Duplicati backup destination'
test -d /source/var/www/html/cacti || fail 'Duplicati Cacti source directory'
pass 'Flag permissions and Duplicati filesystem paths'


# Internal services stay on loopback; only SSH and HTTP are exposed.
ss -lnt | grep -q '127.0.0.1:3306' || fail 'MariaDB loopback listener'
ss -lnt | grep -q '127.0.0.1:8200' || fail 'Duplicati loopback listener'
ss -lnt | grep -q '127.0.0.1:8084' || fail 'MonoDoc loopback listener'
pass 'internal service network boundaries'

echo 'PASS: MonitorsThree smoke contract complete'

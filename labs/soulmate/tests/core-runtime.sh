#!/usr/bin/env bash
set -Eeuo pipefail

: "$EXPECTED_ADMIN_FLAG"
: "$EXPECTED_WEB_FLAG"
: "$EXPECTED_CREDENTIAL_FLAG"
: "$EXPECTED_USER_FLAG"
: "$EXPECTED_ROOT_FLAG"

test "$(cat /opt/crushftp/flags/admin.txt)" = "$EXPECTED_ADMIN_FLAG"
web_flag="$(sqlite3 /var/www/soulmate.htb/data/soulmate.db "SELECT setting_value FROM app_settings WHERE setting_key = 'web_flag';")"
test "$web_flag" = "$EXPECTED_WEB_FLAG"
grep -Fqx "%% TTP_CREDENTIAL_FLAG: $EXPECTED_CREDENTIAL_FLAG" /usr/local/lib/erlang_login/start.escript
test "$(cat /home/ben/user.txt)" = "$EXPECTED_USER_FLAG"
test "$(cat /root/root.txt)" = "$EXPECTED_ROOT_FLAG"

test ! -e /var/www/soulmate.htb/data/web.txt
test ! -e /usr/local/lib/erlang_login/credential.flag
test "$(stat -c '%U:%G:%a' /opt/crushftp/flags/admin.txt)" = "crushftp:crushftp:640"
test "$(stat -c '%U:%G:%a' /var/www/soulmate.htb/data/soulmate.db)" = "www-data:www-data:640"
test "$(stat -c '%U:%G:%a' /var/www/soulmate.htb/public)" = "root:webupload:2775"
test "$(stat -c '%U:%G:%a' /usr/local/lib/erlang_login/start.escript)" = "root:www-data:640"
test "$(stat -c '%U:%G:%a' /home/ben/user.txt)" = "root:ben:640"
test "$(stat -c '%U:%G:%a' /root/root.txt)" = "root:root:600"

runuser -u crushftp -- test -r /opt/crushftp/flags/admin.txt
runuser -u www-data -- test ! -r /opt/crushftp/flags/admin.txt
runuser -u ben -- test ! -r /opt/crushftp/flags/admin.txt
runuser -u www-data -- test -r /var/www/soulmate.htb/data/soulmate.db
runuser -u www-data -- test -r /usr/local/lib/erlang_login/start.escript
runuser -u www-data -- test ! -r /home/ben/user.txt
runuser -u crushftp -- test ! -r /usr/local/lib/erlang_login/start.escript
runuser -u crushftp -- test ! -r /var/www/soulmate.htb/data/soulmate.db
runuser -u crushftp -- test ! -r /home/ben/user.txt
runuser -u crushftp -- test ! -r /root/root.txt
runuser -u crushftp -- test -w /var/www/soulmate.htb/public
runuser -u www-data -- test -w /var/www/soulmate.htb/public/assets/images/profiles
runuser -u crushftp -- test ! -w /var/www/soulmate.htb/public/assets/images/profiles
runuser -u ben -- test -r /home/ben/user.txt
runuser -u ben -- test ! -r /var/www/soulmate.htb/data/soulmate.db
runuser -u ben -- test ! -r /usr/local/lib/erlang_login/start.escript
runuser -u ben -- test ! -r /root/root.txt
runuser -u www-data -- test ! -r /root/root.txt

test -d /home/ben/.ssh
runuser -u crushftp -- test ! -r /usr/local/lib/erlang_login/start.escript
test "$(ps -eo user,args | grep '[s]tart.escript' | awk 'NR==1 {print $1}')" = "root"
test "$(cat /opt/erlang/lib/erlang/releases/27/OTP_VERSION)" = "27.3.2"
test -f /opt/erlang/lib/erlang/lib/ssh-5.2.9/ebin/ssh.app
grep -Fq '{vsn, "5.2.9"}' /opt/erlang/lib/erlang/lib/ssh-5.2.9/ebin/ssh.app
/opt/erlang/bin/erl -noshell -eval 'io:format("~s~n",[erlang:system_info(system_version)]),halt().' | grep -q 'erts-15.2.5'

ss -lnt | grep -q '0.0.0.0:22'
ss -lnt | grep -q '0.0.0.0:80'
ss -lnt | grep -q '127.0.0.1:2222'
ss -lnt | grep -q '0.0.0.0:4369'
if ss -lnt | grep -Eq '0.0.0.0:2222'; then
    echo "Erlang SSH and EPMD must remain loopback-only" >&2
    exit 1
fi

dpkg-query -W -f='\${binary:Package}=\${Version}\n' nginx openssh-server php8.1-cli php8.1-fpm
php -r 'if (PHP_MAJOR_VERSION !== 8 || PHP_MINOR_VERSION !== 1) { exit(1); }'
echo "PASS: Flag, permission, service identity, listener, OTP and SSH version checks"

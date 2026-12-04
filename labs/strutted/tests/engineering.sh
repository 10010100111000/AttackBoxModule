#!/usr/bin/env bash
set -Eeuo pipefail
test -f /home/james/user.txt
test -f /root/root.txt
test "$(stat -c '%a %U:%G' /home/james/user.txt)" = "600 james:james"
test "$(stat -c '%a %U:%G' /root/root.txt)" = "600 root:root"
test -f /var/lib/strutted/data/url_mappings.db
test "$(stat -c '%a %U:%G' /var/lib/strutted/data)" = "750 tomcat:tomcat"
test "$(stat -c '%a %U:%G' /var/lib/strutted/data/url_mappings.db)" = "640 tomcat:tomcat"
test ! -e /etc/strutted/web.flag
web_flag="$(sqlite3 /var/lib/strutted/data/url_mappings.db "SELECT CONFIG_VALUE FROM APP_CONFIG WHERE CONFIG_KEY = 'web_flag';")"
[[ "$web_flag" =~ ^TTP\{[a-z2-7]{16}\}$ ]]
runuser -u tomcat -- test -r /var/lib/strutted/data/url_mappings.db
if runuser -u james -- test -r /var/lib/strutted/data/url_mappings.db; then
  echo "James can read the Web Flag database" >&2
  exit 1
fi
runuser -u tomcat -- test -r /etc/tomcat9/tomcat-users.xml
if runuser -u tomcat -- test -r /home/james/user.txt; then
  echo "Tomcat can read James User Flag" >&2
  exit 1
fi
if runuser -u james -- test -r /root/root.txt; then
  echo "James can read Root Flag" >&2
  exit 1
fi
tomcat_pid="$(pgrep -f 'org.apache.catalina.startup.Bootstrap' | head -n 1)"
grep -q '^NoNewPrivs:[[:space:]]*1$' "/proc/$tomcat_pid/status"
sudo -l -U james | grep -q '/usr/sbin/tcpdump'
runuser -u james -- sudo -n /usr/sbin/tcpdump --version >/dev/null
test -x /usr/sbin/tcpdump
echo "Strutted engineering boundaries: PASS"

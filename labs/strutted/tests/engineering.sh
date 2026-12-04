#!/usr/bin/env bash
set -Eeuo pipefail
test -f /home/james/user.txt
test -f /root/root.txt
test "$(stat -c '%a %U:%G' /home/james/user.txt)" = "600 james:james"
test "$(stat -c '%a %U:%G' /root/root.txt)" = "600 root:root"
runuser -u tomcat -- test -r /etc/tomcat9/tomcat-users.xml
if runuser -u tomcat -- test -r /home/james/user.txt; then
  echo "Tomcat can read James User Flag" >&2
  exit 1
fi
if runuser -u james -- test -r /root/root.txt; then
  echo "James can read Root Flag" >&2
  exit 1
fi
sudo -l -U james | grep -q '/usr/sbin/tcpdump'
runuser -u james -- sudo -n /usr/sbin/tcpdump --version >/dev/null
test -x /usr/sbin/tcpdump
echo "Strutted engineering boundaries: PASS"

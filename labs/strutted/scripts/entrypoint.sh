#!/usr/bin/env bash
set -Eeuo pipefail
umask 027
install -d -o root -g root -m 0755 /run/sshd
ssh-keygen -A
sshd -t
/usr/sbin/sshd -D -e &
ssh_pid=$!
cd /var/lib/tomcat9
runuser -u tomcat -- setpriv --no-new-privs env JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 CATALINA_HOME=/usr/share/tomcat9 CATALINA_BASE=/var/lib/tomcat9 /usr/share/tomcat9/bin/catalina.sh run &
tomcat_pid=$!
nginx -g 'daemon off;' &
nginx_pid=$!
cleanup() {
  trap - EXIT INT TERM
  kill -TERM "$nginx_pid" "$tomcat_pid" "$ssh_pid" 2>/dev/null || true
  wait "$nginx_pid" "$tomcat_pid" "$ssh_pid" 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 143' TERM
trap 'exit 130' INT
wait -n "$nginx_pid" "$tomcat_pid" "$ssh_pid"
status=$?
exit "$status"

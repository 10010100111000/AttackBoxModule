#!/usr/bin/env bash
set -euo pipefail
export JAVA_HOME=/opt/java/openjdk FLINK_HOME=/home/david/flink FLINK_CONF_DIR=/home/david/flink/conf
export PATH=/home/david/flink/bin:/opt/java/openjdk/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
install -d -m 0755 /run/sshd
ssh-keygen -A
/usr/sbin/sshd
as_david() { runuser -u david -- env HOME=/home/david JAVA_HOME="$JAVA_HOME" FLINK_HOME="$FLINK_HOME" FLINK_CONF_DIR="$FLINK_CONF_DIR" PATH="$PATH" "$@"; }
cleanup() { as_david "$FLINK_HOME/bin/stop-cluster.sh" >/dev/null 2>&1 || true; }
trap cleanup EXIT INT TERM
as_david "$FLINK_HOME/bin/start-cluster.sh"
ready=false
for attempt in $(seq 1 90); do
  if curl -fsS http://127.0.0.1:8081/overview >/tmp/flink-overview.json && grep -q '"flink-version":"2.0.0"' /tmp/flink-overview.json; then ready=true; break; fi
  sleep 2
done
if [ "$ready" != true ]; then cat /tmp/flink-overview.json 2>/dev/null || true; exit 1; fi
while pgrep -u david -f 'StandaloneSessionClusterEntrypoint' >/dev/null && pgrep -u david -f 'TaskManagerRunner' >/dev/null; do sleep 5; done
exit 1

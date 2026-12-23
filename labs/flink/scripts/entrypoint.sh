#!/usr/bin/env bash
set -euo pipefail
export JAVA_HOME=/opt/java/openjdk FLINK_HOME=/home/david/flink FLINK_CONF_DIR=/home/david/flink/conf
export PATH=/home/david/flink/bin:/opt/java/openjdk/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
install -d -m 0755 /run/sshd
ssh-keygen -A
/usr/sbin/sshd

as_david() {
    runuser -u david -- env \
        HOME=/home/david \
        JAVA_HOME="$JAVA_HOME" \
        FLINK_HOME="$FLINK_HOME" \
        FLINK_CONF_DIR="$FLINK_CONF_DIR" \
        PATH="$PATH" \
        "$@"
}

dump_flink_logs() {
    for logfile in "$FLINK_HOME"/log/*.log; do
        [ -f "$logfile" ] || continue
        echo "===== $logfile =====" >&2
        tail -n 120 "$logfile" >&2 || true
    done
}

cleanup() {
    as_david "$FLINK_HOME/bin/stop-cluster.sh" >/dev/null 2>&1 || true
}
trap cleanup EXIT
trap 'exit 0' INT TERM

as_david "$FLINK_HOME/bin/start-cluster.sh"

jobmanager_ready=false
for attempt in $(seq 1 90); do
    if curl -fsS http://127.0.0.1:8081/overview >/tmp/flink-overview.json \
        && grep -q '"flink-version":"2.0.0"' /tmp/flink-overview.json; then
        jobmanager_ready=true
        break
    fi
    sleep 2
done

if [ "$jobmanager_ready" != true ]; then
    echo "Flink JobManager did not become ready." >&2
    cat /tmp/flink-overview.json 2>/dev/null || true
    dump_flink_logs
    exit 1
fi

# start-cluster.sh launches daemon JVMs asynchronously. Do not treat the
# short interval before TaskManager appears as a cluster failure.
cluster_ready=false
for attempt in $(seq 1 60); do
    if pgrep -u david -f 'StandaloneSessionClusterEntrypoint' >/dev/null \
        && pgrep -u david -f 'TaskManagerRunner' >/dev/null; then
        cluster_ready=true
        break
    fi
    sleep 2
done

if [ "$cluster_ready" != true ]; then
    echo "Flink cluster daemons did not both become ready." >&2
    dump_flink_logs
    exit 1
fi

while pgrep -u david -f 'StandaloneSessionClusterEntrypoint' >/dev/null \
   && pgrep -u david -f 'TaskManagerRunner' >/dev/null; do
    sleep 5
done

echo "A Flink cluster process exited unexpectedly." >&2
dump_flink_logs
exit 1

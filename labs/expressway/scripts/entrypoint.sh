#!/usr/bin/env bash
set -Eeuo pipefail

mkdir -p /run/sshd /run/sudo /run/charon /var/run/sshd
/usr/sbin/sshd -D -e &
ssh_pid=$!
/usr/sbin/in.tftpd --foreground --listen --address 0.0.0.0:69 --user tftp --secure /srv/tftp &
tftp_pid=$!
/usr/sbin/ipsec start --nofork &
ipsec_pid=$!

cleanup() {
    for pid in "$ssh_pid" "$tftp_pid" "$ipsec_pid"; do
        kill "$pid" 2>/dev/null || true
    done
    wait 2>/dev/null || true
}
trap cleanup EXIT INT TERM

wait -n "$ssh_pid" "$tftp_pid" "$ipsec_pid"
status=$?
exit "$status"

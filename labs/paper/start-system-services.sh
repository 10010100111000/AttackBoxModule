#!/usr/bin/env bash
set -Eeuo pipefail

bus_names() {
  dbus-send --system --dest=org.freedesktop.DBus --type=method_call \
    --print-reply /org/freedesktop/DBus org.freedesktop.DBus.ListNames
}

wait_for_bus_name() {
  local name="$1"
  local pid="$2"
  local log_file="$3"
  for attempt in $(seq 1 30); do
    if bus_names 2>/dev/null | grep -Fq "$name"; then
      return 0
    fi
    if ! kill -0 "$pid" 2>/dev/null; then
      log "$name process exited during D-Bus registration"
      tail -n 100 "$log_file" >&2 || true
      return 1
    fi
    sleep 1
  done
  log "$name did not register on the system bus"
  tail -n 100 "$log_file" >&2 || true
  return 1
}

start_system_services() {
  log 'starting PolicyKit authority'
  POLKITD_BIN=$(rpm -ql polkit | grep '/polkitd$' | head -n 1)
  test -x "$POLKITD_BIN"
  "$POLKITD_BIN" --no-debug >/var/log/polkitd.log 2>&1 &
  POLKIT_PID=$!
  wait_for_bus_name 'org.freedesktop.PolicyKit1' "$POLKIT_PID" /var/log/polkitd.log

  log 'starting AccountsService'
  ACCOUNTS_BIN=$(rpm -ql accountsservice | grep '/accounts-daemon$' | head -n 1)
  test -x "$ACCOUNTS_BIN"
  GVFS_DISABLE_FUSE=1 GIO_USE_VFS=local GVFS_REMOTE_VOLUME_MONITOR_IGNORE=1 \
    "$ACCOUNTS_BIN" --debug --replace >/var/log/accountsservice.log 2>&1 &
  ACCOUNTS_PID=$!
  wait_for_bus_name 'org.freedesktop.Accounts' "$ACCOUNTS_PID" /var/log/accountsservice.log
  if ! dbus-send --system --dest=org.freedesktop.Accounts --type=method_call \
      --print-reply /org/freedesktop/Accounts org.freedesktop.Accounts.ListCachedUsers \
      >/var/log/accountsservice-start.log 2>&1; then
    log 'AccountsService ListCachedUsers failed'
    cat /var/log/accountsservice-start.log >&2 || true
    tail -n 100 /var/log/accountsservice.log >&2 || true
    return 1
  fi
}

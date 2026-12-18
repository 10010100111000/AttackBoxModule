#!/bin/sh
# Generate a genuine Vim swap file from the vulnerable login handler.
# The target image's vim-tiny version creates the artifact so players can
# recover it with the same editor family used by the original machine.
set -eu

LOGIN_DIR="${LOGIN_DIR:-/var/www/html/login}"
cd "$LOGIN_DIR"
rm -f .login.php.swp login.php.swp

VIM_BIN="$(command -v vim)"
test -n "$VIM_BIN"

TERM=xterm "$VIM_BIN" -Nu NONE -i NONE -es \
  -c 'call append(line("$") - 1, "/* UNSAVED_SWAP_RECOVERY_MARKER */")' \
  -c 'preserve' -c 'sleep 30' login.php >/tmp/base-vim-swap.log 2>&1 &
vim_pid=$!
cleanup() {
  kill -9 "$vim_pid" 2>/dev/null || true
  wait "$vim_pid" 2>/dev/null || true
}
trap cleanup EXIT HUP INT TERM

swap_file="$LOGIN_DIR/.login.php.swp"
for attempt in $(seq 1 100); do
  if [ -s "$swap_file" ] && grep -a -q 'UNSAVED_SWAP_RECOVERY_MARKER' "$swap_file"; then
    break
  fi
  sleep 0.1
done
if ! grep -a -q 'UNSAVED_SWAP_RECOVERY_MARKER' "$swap_file"; then
  cat /tmp/base-vim-swap.log
  ls -la "$LOGIN_DIR"
  exit 1
fi

cleanup
trap - EXIT HUP INT TERM
mv "$swap_file" "$LOGIN_DIR/login.php.swp"
chmod 0644 "$LOGIN_DIR/login.php.swp"

# Validate the generated artifact through Vim's normal filename-based recovery.
# The served artifact is named login.php.swp for HTTP discovery; Vim expects
# only one hidden .login.php.swp candidate next to the original login.php buffer.
cp "$LOGIN_DIR/login.php.swp" /tmp/base-login.php.swp
rm -f "$LOGIN_DIR/login.php.swp" "$LOGIN_DIR/.login.php.swp"
cp /tmp/base-login.php.swp "$LOGIN_DIR/.login.php.swp"
TERM=xterm "$VIM_BIN" -Nu NONE -i NONE -es -V1/tmp/base-vim-recover-verbose.log \
  -r "$LOGIN_DIR/login.php" -c 'w! /tmp/base-login-recovered.php' -c 'qa!' \
  >/tmp/base-vim-recover.log 2>&1 || {
    cat /tmp/base-vim-recover.log
    cat /tmp/base-vim-recover-verbose.log 2>/dev/null || true
    ls -la "$LOGIN_DIR"
    exit 1
  }
if [ ! -s /tmp/base-login-recovered.php ]; then
  cat /tmp/base-vim-recover.log
  cat /tmp/base-vim-recover-verbose.log 2>/dev/null || true
  ls -la "$LOGIN_DIR"
  exit 1
fi
grep -q 'strcmp' /tmp/base-login-recovered.php
grep -q '\$_POST' /tmp/base-login-recovered.php
grep -q 'UNSAVED_SWAP_RECOVERY_MARKER' /tmp/base-login-recovered.php
mv /tmp/base-login.php.swp "$LOGIN_DIR/login.php.swp"
rm -f "$LOGIN_DIR/.login.php.swp" /tmp/base-login-recovered.php /tmp/base-vim-recover-verbose.log

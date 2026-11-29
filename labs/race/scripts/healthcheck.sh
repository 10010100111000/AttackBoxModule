#!/bin/sh
set -eu
curl -fsS http://127.0.0.1/racers/ >/dev/null
curl -fsS -u admin:admin http://127.0.0.1/sysinfo/ >/dev/null
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub >/dev/null

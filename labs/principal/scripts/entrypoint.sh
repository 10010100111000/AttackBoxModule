#!/bin/sh
set -eu

mkdir -p /run/sshd

# Generate a per-instance user CA on first start. The writable container layer
# keeps this key stable across restarts without baking one shared CA into GHCR.
if [ ! -s /opt/principal/ssh/ca ] || [ ! -s /opt/principal/ssh/ca.pub ]; then
  rm -f /opt/principal/ssh/ca /opt/principal/ssh/ca.pub
  ssh-keygen -q -t rsa -b 4096 -N '' -C 'Principal SSH user CA' -f /opt/principal/ssh/ca
  chown root:deployers /opt/principal/ssh/ca
  chmod 0640 /opt/principal/ssh/ca
  chmod 0644 /opt/principal/ssh/ca.pub
fi

ssh-keygen -A
/usr/sbin/sshd -t
/usr/sbin/sshd

exec runuser -u principal -- java -jar /opt/principal/app.jar

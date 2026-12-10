#!/bin/sh
set -eu
curl -fsS -H 'Host: consumer.oouch.trytopwn.test' http://127.0.0.1:5000/health >/dev/null
curl -fsS -H 'Host: authorization.oouch.trytopwn.test' http://127.0.0.1:8000/ >/dev/null
test -S /tmp/uwsgi.socket
test -S /run/oouch/authorization.sock
test -S /run/dbus/system_bus_socket
test -f /home/qtc/user.txt
test -f /root/root.txt

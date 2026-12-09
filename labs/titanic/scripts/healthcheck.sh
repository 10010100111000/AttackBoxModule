#!/usr/bin/env bash
set -euo pipefail
curl -fsS -H 'Host: titanic.trytopwn.test' http://127.0.0.1/ | grep -qi 'Titanic Ocean Lines'
curl -fsS -H 'Host: dev.titanic.trytopwn.test' http://127.0.0.1/explore/repos >/dev/null
curl -fsS http://127.0.0.1:3000/ >/dev/null
test -s /home/developer/gitea/data/gitea/gitea.db
test -s /home/developer/user.txt
test -s /root/root.txt
pgrep -x cron >/dev/null
pgrep -x sshd >/dev/null

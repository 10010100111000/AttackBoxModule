#!/usr/bin/env bash
set -Eeuo pipefail
curl -fsS -H 'Host: topology.ttp' http://127.0.0.1/ | grep -q 'Topology Group'
curl -fsS -H 'Host: latex.topology.ttp' http://127.0.0.1/equation.php | grep -q 'LaTeX Equation Generator'
pgrep -x cron >/dev/null
pgrep -x sshd >/dev/null

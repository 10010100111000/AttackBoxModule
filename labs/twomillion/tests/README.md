# TwoMillion application acceptance

Run this from a temporary non-root test container on the same isolated Docker network as the target.

\`\`\`sh
python3 -m pip install -r labs/twomillion/tests/requirements.txt
TWOMILLION_TARGET=http://twomillion-target python3 labs/twomillion/tests/app_acceptance.py
\`\`\`

This check covers the captured public pages, invite generation and verification, registration, email login, dashboard and Access routes, the AdminController JSON-string authorization behavior, stale-session behavior, and normal VPN connection-pack generation.

It does not claim the complete player path has passed. The VPN command-injection output channel, SSH/User stage and Root stage still require a separate end-to-end run against a built image.

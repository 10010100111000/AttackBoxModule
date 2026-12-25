# TwoMillion application acceptance

Run this from a temporary non-root test container on the same isolated Docker network as the target.

\`\`\`sh
python3 -m pip install -r labs/twomillion/tests/requirements.txt
TWOMILLION_TARGET=http://twomillion-target python3 labs/twomillion/tests/app_acceptance.py
\`\`\`

This check covers the captured public pages, invite generation and verification, registration, email login, dashboard and Access routes, the AdminController JSON-string authorization behavior, stale-session behavior, and normal VPN connection-pack generation.

This check does not exercise command injection or the Root stage. The separate host_acceptance.py check verifies SSH credential reuse and exact User Flag retrieval. The full player path remains pending until command injection and Root exploitation have both been runtime verified from a fresh target.

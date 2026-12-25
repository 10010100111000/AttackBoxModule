# TwoMillion Docker Web-stage acceptance

Run the application checks from a temporary non-root test container on the same isolated Docker network as the target.

~~~sh
python3 -m pip install -r labs/twomillion/tests/requirements.txt
TWOMILLION_TARGET=http://twomillion-target python3 labs/twomillion/tests/app_acceptance.py
~~~

The acceptance test covers the captured public pages, invite generation and verification, registration, email login, dashboard and Access routes, the AdminController authorization type-confusion behavior, stale-session behavior, and normal VPN connection-pack generation.

The source-level release check confirms the original raw-username data flow in the administrator VPN route. Runtime command-injection execution and Web Flag retrieval remain a separate acceptance item and must pass before GHCR publication.

This Docker edition intentionally ends at the Web Flag. The SSH credential-reuse/User stage and the original CVE-2023-0386 Root stage are deferred to the VM edition.

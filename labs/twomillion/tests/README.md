# TwoMillion Docker Web-stage acceptance

Run the application checks from a temporary non-root test container on the same isolated Docker network as the target.

~~~sh
python3 -m pip install -r labs/twomillion/tests/requirements.txt
TWOMILLION_TARGET=http://twomillion-target python3 labs/twomillion/tests/app_acceptance.py
~~~

The acceptance test starts with a fresh ordinary account and exercises invite generation and verification, registration, unauthenticated API denial, email login, authenticated API route discovery, dashboard and Access pages, account-name rendering, the Rules and Change Log routes, the AdminController authorization type-confusion behavior, stale-session behavior, re-login, and normal VPN profile generation.

It then submits a controlled command-injection input through the real administrator VPN API. The response must prove execution in the www-data service context and contain the exact Web Flag loaded from the versioned release manifest. Direct HTTP access to the application configuration must remain blocked.

The Docker edition intentionally ends at the Web Flag. The SSH credential-reuse/User stage and the original CVE-2023-0386 Root stage are deferred to the VM edition.

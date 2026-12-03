# Imagery acceptance tests

The attacker image is CI-only and is not part of the published target. It runs as an unprivileged user and reaches the target through the normal HTTP application and its own callback listener on the isolated CI network.

The full-chain test exercises the real administrator Chromium review, the administrative file-read route, offline MD5 and pyAesCrypt recovery, the actual ImageMagick crop command, local account switching with `su`, and the real Charcol-managed root cron path. It proves command execution through player-reachable HTTP evidence files created by the injected command; it does not use Docker exec, target filesystem mounts, database access from the runner, reverse-shell helpers, SSH key injection, or test-only target endpoints.

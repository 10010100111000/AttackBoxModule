# Imagery acceptance tests

The attacker image is CI-only and is not part of the published target. It runs as an unprivileged user and reaches the target only through HTTP, the intentionally created reverse-shell callback, and SSH.

The full-chain test exercises the real administrator Chromium review, the administrative file-read route, offline MD5 and pyAesCrypt recovery, the actual ImageMagick crop command, an SSH key pivot, and the real Charcol-managed root cron path. It must not use Docker exec, target filesystem mounts, database access from the runner, or test-only endpoints.

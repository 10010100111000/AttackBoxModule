# Bashed — genuine Arrexel/phpbash and root cron

Retired HTB Linux machine reconstruction using the original Arrexel/phpbash project under Apache/PHP. Not an official HTB image; the HTB landing page source was not published, so the public homepage is a small independent reconstruction.

## Real components and trust boundaries

- Original Arrexel/phpbash single-file web shell, pinned by Git object hash dd7ff714ad62ddcf2a06a7a44af9c342b7d83552; Apache License 2.0 retained.
- Apache/PHP invokes the original shell_exec() implementation as www-data.
- Native sudoers permits www-data to switch to scriptmanager without a password.
- A real root cron entry executes every Python file in /scripts once per minute.
- /scripts/test.py is owned and writable by scriptmanager; the cron process runs it as root.

## Challenge reuse

The following learner Challenges share this one Lab image and the same runtime environment:

- [Bashed](../../challenges/startpoint/bashed/Bashed.md): integrated Web foothold and root cron path.
- [Developer Console](../../challenges/code-execution/bashed/phpbash-webshell.md): focused phpbash discovery and www-data execution.
- [Scheduled Maintenance](../../challenges/linux-privilege-escalation/bashed/root-cron.md): focused scriptmanager/root cron privilege boundary.

The focused Challenges intentionally reuse the corresponding User or Root Flag from the integrated Challenge. They do not create separate Docker images or duplicate the vulnerable application.

## Build

~~~sh
docker build -f labs/bashed/Dockerfile -t ttp-bashed:dev labs/bashed
docker run -d --name bashed --network none --memory 256m --pids-limit 192 ttp-bashed:dev
docker inspect -f '{{.State.Health.Status}}' bashed
~~~

## Flags

User and Root Flags are versioned CI release artifacts baked into the image at /home/arrexel/user.txt and /root/root.txt. The entrypoint only validates their format and sets ownership/permissions; it does not accept Flag environment variables or generate new values. Rebuilding the same version preserves the same pair; a new release version rotates both Flags and synchronizes the three Challenge answers.

## Automated acceptance

The dedicated workflow .github/workflows/bashed-e2e.yml generates or reuses a versioned User/Root Manifest, verifies all three Challenge answer mappings, builds one target image and a separate non-root attacker, then discovers the original phpbash interface over HTTP, proves execution as www-data, pivots to scriptmanager, modifies the actual /scripts/test.py and waits for the real root cron job to run it. The target receives no Flag environment variables. On main, verified release artifacts are committed automatically; PR runs use a temporary CI version and do not commit.

The Lab E2E is separate from Worker lifecycle, platform scheduling and backend grading.

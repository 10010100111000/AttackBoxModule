# TwoMillion — Docker Web-stage reconstruction

This is the first delivery of the TwoMillion reconstruction: a Web-only Docker target. It reproduces the original application's public pages, invite and account flows, administrator authorization flaw, and VPN command-injection path. It is not presented as a complete reproduction of the original HTB machine.

## Target stack

- Ubuntu 22.04 userspace from the official jammy-20230624 base image, using the September 29, 2023 package snapshot.
- Nginx, PHP 8.1 FPM and MariaDB.
- One target container exposes HTTP/80 only.
- Required player hostname: 2million.trytopwn.test.
- The original captured public HTML and JavaScript are reused; the private PHP backend is reconstructed from independently published source fragments and observed API contracts.

## Reconstructed Web behavior

The application implements the observed invite, registration, login, dashboard, Access, Rules, Change Log and API routes. The API version and route-discovery endpoints require an authenticated session; the invite endpoints remain available before registration. Dashboard and Access pages render the authenticated account name and its connection-pack filename.

The original AdminController authorization type bug is retained: is_admin() returns a JSON string, while update_settings() treats that non-empty string as a boolean. A logged-in non-admin can therefore update the account role. After re-login, the administrator VPN route accepts a user-controlled name and passes it unchanged into both the VPN generation command and the profile-read shell command. This preserves the original www-data command-injection path.

The application configuration remains at /var/www/html/.env, owned by root:www-data with mode 0640. Nginx blocks direct HTTP access to /.env; the Web Flag is intended to be retrieved through the server-side command-execution path.

## Docker-stage scope

The Docker edition contains one objective: the Web Flag.

The original User step is a short credential-reuse path: read the database password from .env, reuse it for SSH as the local admin account, and read the User Flag. It does not add a separate local enumeration or privilege-boundary exercise, so this stage is intentionally omitted from the Docker edition.

The Docker image therefore does not include the local admin account, OpenSSH service, User Flag or Root Flag. The original SSH credential-reuse stage and the original CVE-2023-0386 OverlayFS Root stage are deferred to the VM edition, where the target can run its own Guest Kernel. No CVE-2023-4911 substitute is included in this Docker image.

The Web Flag is an additional TryToPwn objective in the original-style application configuration. Its release value is fixed in flags/releases/1.0.0.json; the manifest is build metadata and is not copied into the runtime image.

The Rules and Change Log routes are retained as ancillary informational pages. Their original full page copy was not present in the recovered public capture, so only this low-value page content is simplified; the routes remain authenticated and are covered by the application acceptance test.

## Local build

~~~sh
docker build -f labs/twomillion/Dockerfile -t ttp-twomillion:web labs/twomillion
docker run --rm -d --name twomillion-web -p 127.0.0.1:18080:80 ttp-twomillion:web
~~~

Add 127.0.0.1 2million.trytopwn.test to the player's hosts file, then open http://2million.trytopwn.test:18080/.

Keep the vulnerable application on an isolated lab network; do not expose it to the public Internet.

## Verification status

The Docker Web-stage acceptance passed on Run 51750185804. It verified the image build, healthcheck, landing page, unauthenticated API denial, authenticated API route discovery, invite generation and verification, registration, login, account-specific dashboard and Access rendering, Rules and Change Log routes, administrator role type confusion, stale-session behavior, VPN profile generation, and the complete command-injection-to-Web-Flag path as www-data.

The Web stage is verified on this branch. GHCR publication has not yet occurred.

The VM edition remains a separate follow-up: restore the SSH/admin credential-reuse path, then reproduce the original CVE-2023-0386 Root stage inside an isolated Guest Kernel.

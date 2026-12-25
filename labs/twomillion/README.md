# TwoMillion — Docker-only HTB reconstruction

TwoMillion reconstructs the retired HTB Linux/Easy machine as one target container. The original public HTML and JavaScript capture is reused; the private PHP backend is reconstructed from independently published source fragments and public route observations.

## Target stack

- Ubuntu 22.04 userspace from the official `jammy-20230624` base image, upgraded against the September 29, 2023 package snapshot.
- Nginx, PHP 8.1 FPM, MariaDB and OpenSSH.
- One target container exposes HTTP/80 and SSH/22.
- The application database is htb_prod. The database account and local admin account reuse the original public credential.
- Required player hostname: 2million.trytopwn.test.

## Reconstructed behavior

The application implements the observed invite, registration, login, dashboard, Access and API routes. The original authorization type bug is retained: AdminController::is_admin() returns a JSON string, while update_settings() treats that non-empty string as a boolean. A logged-in non-admin can therefore update the account role. The administrator VPN route first passes the supplied username through the VPN regeneration sanitizer, but then uses the original raw username in a shell_exec cat command. That mismatch preserves the original www-data command-injection foothold.

The .env file contains the database credential reused by the local admin account. The Web Flag is an additional TryToPwn objective stored in that same configuration file.

## Docker-only Root adaptation

The original HTB machine used CVE-2023-0386 in the shared Linux kernel. Docker containers share the host kernel, so running that kernel exploit inside a target container would cross the intended isolation boundary. This Lab does not run CVE-2023-0386.

The Root stage instead uses the genuine glibc dynamic-loader vulnerability CVE-2023-4911 (Looney Tunables) in the pinned Ubuntu 22.04 userspace. The public PoC is compiled in a build stage, and its patched libc is included in /opt/looney. This is a deliberate Docker adaptation, not a claim that the original HTB target used CVE-2023-4911.

## Flags

- Web: /var/www/html/.env (root:www-data, 0640).
- User: /home/admin/user.txt (root:admin, 0640).
- Root: /root/root.txt (root:root, 0600).

Release 1.0.0 values are immutable in flags/releases/1.0.0.json and baked into the image. The target does not rotate Flags at startup.

## Local build

```sh
docker build -f labs/twomillion/Dockerfile -t ttp-twomillion:dev labs/twomillion
docker run --rm -d --name twomillion-dev -p 127.0.0.1:18080:80 -p 127.0.0.1:10022:22 ttp-twomillion:dev
```

Add 127.0.0.1 2million.trytopwn.test to the player's hosts file, then open http://2million.trytopwn.test:18080/. The published Lab uses the allocated target address.

Keep the vulnerable services on an isolated lab network; do not expose them to the public Internet.

## Verification status

The implementation branch contains the target runtime, reconstructed application, captured public pages, source lock, release manifest and application acceptance harness. Docker build, full player-path E2E, SSH/User and Root acceptance have not yet been run; the Lab remains in progress.


## Target build validation

The feature branch has a single-purpose Docker build check. It builds this Lab image only; it does not publish to GHCR or run the broader repository workflow matrix.

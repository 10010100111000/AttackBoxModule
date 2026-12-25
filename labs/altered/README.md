# Altered

HTB Altered Web-stage reconstruction for TryToPwn.

## Scope

This implementation is **Docker Web only**. It stops after the Web Flag.

Included:
- Ubuntu 20.04 userspace
- Nginx 1.18.0
- PHP 7.4.3 / PHP-FPM
- Laravel Framework 8.83.1 reconstruction
- MySQL 8.0.28
- UHC login, account recovery, PIN validation and player dashboard
- PHP loose-comparison type juggling
- Three-column profile SQL injection
- MySQL LOAD_FILE and INTO OUTFILE behavior
- One Web Flag readable by the application and MySQL service accounts

Not included:
- User Flag or a fabricated User escalation
- Root Flag or Root stage
- SSH, PAM-Wordle, Dirty Pipe or any kernel exploit
- QEMU, guest kernels, VPS deployment or nested virtualization

The original machine's user.txt is readable by www-data after the Web foothold, so it is not a meaningful privilege boundary. This reconstruction therefore does not create a separate User stage.

The Docker container shares the Docker host kernel. No kernel exploit is included or claimed.

## Application reconstruction

The original UHC Laravel application repository was not found. Controllers, Blade templates, migrations and seed data in app/ are behavior-based reconstructions from public writeups and screenshots.

- Laravel Framework 8.83.1 is a reconstruction pin, not a proven original Altered version.
- Eight UHC player password hashes were recovered from public SQL enumeration.
- Synthetic email addresses and the profile MD5 salt are reconstruction details.
- The reset PIN is generated per session; 7409 is one publicly observed PIN, not a hardcoded value.
- The Web Flag is a TTP-only checkpoint, not an original HTB flag.

## Build and run

From the repository root:

\`\`\`sh
docker build -t altered-web:dev labs/altered
docker run -d --name altered-web --memory 1g -p 8080:80 altered-web:dev
\`\`\`

Open http://127.0.0.1:8080/login.

The image contains Nginx, PHP-FPM and MySQL in one ordinary Docker container, supervised by Supervisor. MySQL remains bound to loopback; only HTTP port 80 is exposed.

## Web checks

Run these from the repository root after the container is healthy:

\`\`\`sh
bash labs/altered/tests/web-smoke.sh
CONTAINER=altered-web bash labs/altered/tests/db-file-io.sh
docker rm -f altered-web
\`\`\`

The smoke test checks login rendering, username enumeration, session-bound PIN setup and the X-Forwarded-For rate-limit behavior. The file-I/O test checks MySQL LOAD_FILE and INTO OUTFILE through PHP-FPM, then removes its temporary PHP file. The dedicated workflow also runs desktop Chromium G3.5 acceptance against the public UHC references: login/reset form geometry, single-field password change, the eight-row player table, AJAX profile updates, logout and browser diagnostics. The review is desktop-only and does not add a mobile layout.

## Verification status

**Verified:** GitHub Actions run [#51760931217](https://github.com/10010100111000/AttackBoxModule/actions/runs/51760931217) built the linux/amd64 image, initialized MySQL, ran Laravel migrations and seed, started Nginx/PHP-FPM/MySQL under Supervisor, passed Healthcheck and completed the declared Web attack path. The external-player E2E verified login enumeration, X-Forwarded-For PIN rate-limit bypass, password reset, PHP loose-comparison type juggling, three-column UNION reflection, MySQL `LOAD_FILE` retrieval of the Web Flag and `INTO OUTFILE` PHP execution. Desktop Chromium G3.5 passed 55 checks at the original desktop screenshot dimensions, including the one-field reset UI, eight-player dashboard, AJAX profile updates and logout; zero browser errors or same-origin HTTP errors. Screenshots are attached to the workflow run as `altered-desktop-browser-review`. The original UHC application source and exact Laravel version remain unconfirmed; Laravel 8.83.1 is a reconstruction pin. The public reset flow uses a single new-password field; the reconstruction intentionally does not add a password-confirmation field.

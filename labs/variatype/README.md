# VariaType — TryToPwn Lab

VariaType is a single-container Linux reconstruction of the retired HTB VariaType machine. It retains a public Flask font generator, a PHP client-validation portal, a shared delivery workflow, a scheduled FontForge validation worker, SSH access and a privileged validator installer.

## Player entry points

- TCP/80 — Nginx virtual hosts variatype.test and portal.variatype.test.
- TCP/22 — OpenSSH; password authentication is disabled.
- The public application accepts DesignSpace documents and TTF/OTF master fonts.
- The client portal provides sign-in, a dashboard, delivery listing, file review and download.

Initially add only the public hostname to the player's hosts file:

~~~text
<TARGET_IP> variatype.test
~~~

The client portal is a separate virtual host and should be discovered during reconnaissance. Add its hostname only after it has been identified.

## Challenges

The same target backs two Challenges with different learning objectives:

- **字体交付 — Web Security**: a no-Flag knowledge question verifies the Linux identity used by PHP-FPM. It covers the public Web foothold and stops before the Linux account pivot.
- **VariaType — Linux Privilege Escalation**: the cumulative challenge includes the Web foothold, the Steve User Flag and the Root Flag.

The Web question is not backed by an artificial intermediate Flag. Both real account Flags remain versioned in release 0.1.0. The cumulative challenge preserves the User-then-Root Flag order.

## Runtime layout

- Nginx serves the PHP portal and proxies the main site to Gunicorn/Flask on loopback.
- Flask runs as variatype; PHP-FPM runs as www-data.
- Both applications share /var/www/portal.variatype.test/public/files.
- Cron runs /home/steve/bin/process_client_submissions.sh as steve every two minutes.
- The worker processes designated client submissions from the shared queue; generated font deliveries remain available in the Portal.
- FontForge is compiled headlessly from the pinned upstream commit.
- The privileged validator invokes system Python and setuptools 78.1.0.
- SSH, cron, Nginx, PHP-FPM and Flask run inside the same target container.

## Measured footprint

Measured by the post-main-sync dedicated CI run on Ubuntu 24.04 after the target became healthy:

- Compressed Docker image size reported by Docker: **402,442,572 bytes** (about 384 MiB).
- Idle runtime memory: **77.05 MiB**.
- Idle process count: **14 PIDs**.

These are CI-runner measurements, not resource guarantees for every host or runtime configuration.

## Fidelity and security boundaries

The public site and portal behavior are reconstructed from the retired machine's observable routes, public screenshots and published technical analysis. The original private Flask source is not claimed as an upstream source release.

The vulnerable components are real upstream implementations:
- FontTools 4.50.0
- FontForge 20230101 at commit a1dad3e81da03d5d5f3c4c1c1b9b5ca5ebcfcecf
- setuptools 78.1.0

The corresponding patched releases/source are not substituted into the target image. Debian package revisions for Nginx, PHP and OpenSSH are compatibility choices from Bookworm and may not match the exact original package build.

The exposed portal Git repository is generated during image build and contains real commit history. A historical commit contains the portal account's plaintext credential; the current portal source loads a password hash from /etc/variatype, outside the document root. The hash is readable to PHP-FPM but is not the plaintext credential.

CI test scripts are build/review artifacts and are deliberately excluded from the Docker build context and target image. Source provenance and the original-machine reconstruction boundary are documented in reports/variatype/research.md. The target does not ship the player E2E payloads or the maintainer's vulnerability inventory.

## Flags

Two real account Flags are provided:
- Steve User Flag: /home/steve/user.txt
- Root Flag: /root/root.txt

The immutable release is recorded in flags/releases/0.1.0.json. The target image bakes in the same values as the Challenge answers. Container startup does not generate or rotate flags.

## Verification

The dedicated workflow builds the target, checks component versions and runtime image boundaries, exercises normal font generation, verifies the exposed Git history and file-read behavior, runs a real player-side User-to-Root chain over HTTP/SSH, checks that scheduled processing preserves generated deliveries, and performs browser-level public-site and Portal acceptance with screenshots. Each Challenge has its own independently authored player-facing Writeup; the optional Lab-level walkthrough is not used to generate Challenge content.

The player-side test does not use docker exec, container filesystem mounts, direct database access or a test-only Flag endpoint to retrieve either Flag. Docker is used only by CI to build, start, inspect health, copy a test-only version checker into /tmp and clean up the target.

The original private Flask application source was not publicly available; the ordinary Flask/PHP business glue is an independently authored reconstruction. The vulnerable FontTools, FontForge and setuptools components are genuine upstream implementations at the pinned affected versions. The audit-branch acceptance passed in [Run #49720161367](https://github.com/10010100111000/AttackBoxModule/actions/runs/49720161367): the complete player-side User-to-Root path, scheduled processing, browser workflows and independent Challenge content/Flag consistency all passed.

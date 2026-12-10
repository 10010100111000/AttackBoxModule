# VariaType — TryToPwn Lab

VariaType is a single-container Linux reconstruction of the retired HTB VariaType machine. It retains the original font-foundry workflow: a public Flask font generator, a PHP client-validation portal, a shared delivery directory, a scheduled FontForge validation worker, SSH access and a privileged validator installer.

## Player entry points

- TCP/80 — Nginx virtual hosts `variatype.test` and `portal.variatype.test`.
- TCP/22 — OpenSSH for the local `steve` account and root public-key access.
- The public application accepts DesignSpace documents and TTF/OTF master fonts.
- The client portal provides sign-in, a dashboard, delivery listing and file download.

Add both names to the player's hosts file, pointing to the Lab target:

```text
<TARGET_IP> variatype.test portal.variatype.test
```

## Runtime layout

- Nginx serves the PHP portal and proxies the main site to Gunicorn/Flask on loopback.
- Flask runs as `variatype`; PHP-FPM runs as `www-data`.
- Both applications share `/var/www/portal.variatype.test/public/files`.
- Cron runs `/home/steve/bin/process_client_submissions.sh` as `steve` every two minutes.
- FontForge is compiled headlessly from the pinned upstream commit.
- The privileged validator invokes system Python and setuptools 78.1.0.
- SSH, cron, Nginx, PHP-FPM and Flask run inside the same target container.

## Measured footprint

Measured by the dedicated GitHub Actions run on the Ubuntu 24.04 runner after the target became healthy:

- Compressed Docker image size reported by Docker: **402,476,234 bytes** (about 384 MiB).
- Idle runtime memory: **76.86 MiB**.
- Idle process count: **14 PIDs**.

These are CI-runner measurements, not resource guarantees for every host or runtime configuration.

## Fidelity

The public site and portal behavior are reconstructed from the retired machine's observable routes, public screenshots and published technical analysis. The original private Flask source is not claimed as an upstream source release. The exposed portal Git repository is generated during the image build and contains a real commit history; it is not a fake endpoint.

The vulnerable components are real upstream implementations:
- FontTools 4.50.0
- FontForge 20230101 at commit `a1dad3e81da03d5d5f3c4c1c1b9b5ca5ebcfcecf`
- setuptools 78.1.0

The corresponding patched releases/source are not substituted into the target image. Debian package revisions for Nginx, PHP and OpenSSH are compatibility choices from Bookworm and may not match the exact original package build.

## Flags

Two independent targets are provided:
- Steve user account: `/home/steve/user.txt`
- Root account: `/root/root.txt`

The immutable release is recorded in `flags/releases/0.1.0.json`. The target image bakes in the same values as the Challenge answers. Container startup does not generate or rotate flags.

## Verification

**Verified**

The dedicated workflow [VariaType build and runtime smoke #48510404613](https://github.com/10010100111000/AttackBoxModule/actions/runs/48510404613) passed on the current Lab branch head `4aea93d6bcd6662787560e7316a7c1dec6858fad`.

The run verifies:

- Single-container image build, health and service startup.
- Exact FontTools, FontForge and setuptools vulnerable versions/source commit.
- Public website routes, portal login, delivery listing, exposed Git history and authenticated file-read behavior.
- Normal DesignSpace upload, real variable-font generation and download.
- Independent player-side User-to-Root chain using only HTTP and SSH from the test client. The test recovers the portal account from the exposed Git repository, uses the real file-processing workflow and scheduled worker, retrieves the User Flag through the portal and verifies the Root Flag over SSH.
- Exact User/Root Flag equality with the immutable release Manifest and Challenge answers.
- Generated Challenge Writeup consistency.

The player-side test does not use `docker exec`, container filesystem mounts, direct database access or a test-only Flag endpoint to retrieve either Flag. Docker is used only by the workflow to build, start, inspect health and clean up the target.

The original private Flask application source was not publicly available; the ordinary application glue is an independent reconstruction. The vulnerable FontTools, FontForge and setuptools components are genuine upstream implementations at the pinned affected versions. PR #266 is open for review. No merge or GHCR publication has been performed.

# HTB Soulmate — TryToPwn reconstruction

**Status:** implementation in progress; the single-container reconstruction uses Ubuntu 22.04 with real PHP-FPM, OpenSSH and Erlang/OTP services. Full target acceptance is blocked on an authorized CrushFTP binary.

- Source write-up: https://0xdf.gitlab.io/2026/02/14/htb-soulmate.html
- Selected branch: \`lab/htb-soulmate\`
- Target: one Linux container, multiple real services, five immutable Flags and six Challenges.

## Reconstructed service layout

The target OS family is Ubuntu 22.04, matching the source machine's reported distribution. The web application uses PHP 8.1; Erlang/OTP 27.3.2 is built from its upstream source tag. The source write-up fingerprints Nginx 1.18.0 and OpenSSH 8.9p1; the acceptance log records the exact Jammy package revisions used by each build rather than claiming an unverified byte-for-byte match. The CrushFTP release is pinned separately as a proprietary build dependency.

| Service | Listener | Purpose |
|---|---:|---|
| Nginx + PHP-FPM + SQLite | TCP/80 | Soulmate dating-site business flow |
| CrushFTP | internal TCP/8080, routed by Nginx and not Docker-published | Vulnerable file-transfer WebInterface and VFS |
| OpenSSH | TCP/22 | ben user foothold |
| Erlang/OTP SSH daemon | loopback TCP/2222 | Erlang Shell running in the daemon's root process |
| EPMD | loopback TCP/4369 | Erlang node discovery; not published |

Only TCP/22 and TCP/80 are exposed by the target. The FTP management host is \`ftp.soulmate.trytopwn.test\`; the main site is \`soulmate.trytopwn.test\`. Add both names to the player's hosts file, pointing at the assigned target IP.

The PHP dating application is a functional reconstruction of the public behavior described in the source write-up. It is not claimed to be the unavailable original source tree.

| Business flow | Route | Expected behavior |
|---|---|---|
| Public landing page | \`/\` | Marketing page, contact address and registration/sign-in entry points |
| Registration | \`/register.php\` | Validates input, creates a persistent account, then returns the user to sign-in |
| Sign-in | \`/login\` | Authenticates the stored account and starts a session |
| Account dashboard | \`/dashboard.php\` | Requires authentication and displays account details |
| Profile management | \`/profile.php\` | Updates name, biography, interests, phone and profile image |
| Sign-out | \`/logout.php\` | Validates CSRF, destroys the session and returns to sign-in |

The public landing page does not enumerate private member profiles. The separate player-side helper in `tests/acceptance.py` exercises registration, sign-in, dashboard/profile editing, valid and invalid profile-image uploads, logout and session enforcement. This helper is not part of the core CI gate; the current CI intentionally limits itself to build/startup, health, PHP syntax, Flag placement/permissions and listener boundaries. Persistence across a container restart is not claimed as verified by this workflow.

## Intended learning path and Flags

1. **CrushFTP admin access** — reproduce the real CVE-2025-31161 authentication bypass and reach the management UI. In User Manager, create a read-only VFS mapping such as \`/admin-checkpoint\` to the real local directory \`/opt/crushftp/flags\`, then download \`admin.txt\` to retrieve the Admin Flag.
2. **VFS to PHP execution** — use the real CrushFTP User Manager/VFS to add a separate \`/webProd\` virtual path for the exploit-created admin account, mapped to the actual PHP document root; upload a PHP file and prove execution as \`www-data\`. The Web Flag is stored in the real application SQLite database at \`app_settings.web_flag\`, not in a standalone text file.
3. **Erlang credential discovery** — inspect the real Erlang SSH startup script and configuration. The Credential Flag is embedded as the \`TTP_CREDENTIAL_FLAG\` marker in \`start.escript\`, beside the real \`ben\` authentication configuration.
4. **OpenSSH foothold** — authenticate as \`ben\` and read \`/home/ben/user.txt\`.
5. **Erlang root boundary** — connect to loopback TCP/2222 and verify the Erlang Shell runs in the root-owned daemon process; read \`/root/root.txt\`.

The five Flags deliberately occupy different checkpoints: a CrushFTP-local file exposed through VFS, a SQLite application setting, an Erlang service-configuration marker, and the traditional User/Root files. The build seeds are mounted read-only with BuildKit and are not copied into an intermediate image layer as loose text files.

The selected runtime is **Erlang/OTP 27.3.2** (ERTS 15.2.5), matching the source process fingerprint. ERTS 15.2.5 is the runtime-system version, not the OTP patch version. The source is pinned to upstream commit \`7b8942ef7b540bbd1393999e56d0e96b6ab3c276\`. The source write-up documents the Root transition: reuse the ben credential to SSH to loopback TCP/2222; the real Erlang SSH daemon starts an Erlang Shell inside its root-owned VM. Acceptance must prove \`os:cmd("id")\` returns UID 0 and \`file:read_file("/root/root.txt")\` returns the Root Flag. This is a service-configuration/privilege-boundary path, not a CVE-2025-32433 exploit; no such CVE exploitation claim is made.

CVE-2025-54309 is not used as a required gate: the source research records a second CrushFTP authentication path, but its race behavior is not selected as the deterministic CI path. The primary CrushFTP gate is CVE-2025-31161.

## Proprietary CrushFTP dependency

CrushFTP is proprietary software. No CrushFTP JAR or ZIP is stored in Git, and no image containing it may be published to GHCR or distributed to learners until the required licensing/redistribution permission is confirmed.

The reconstruction currently targets CrushFTP **10.8.0 build 4** as a research-compatible vulnerable build. It is below the vendor's 10.8.5 security threshold, but the exact build on the retired HTB machine has not been independently established. CrushFTP 10 support ended in March 2026. See [vendor dependency instructions](vendor/README.md).

The Dockerfile accepts an authorized archive as a BuildKit secret named \`crushftp_archive\` and verifies its SHA-256. Without that archive it builds a **core-only engineering image**; that image is not a deployable Soulmate target and does not simulate CrushFTP.

## Build and checks

Core-only engineering build:

\`\`\`sh
docker buildx build --load -f labs/soulmate/Dockerfile -t ttp-soulmate:core labs/soulmate
\`\`\`

Full target build, only with an authorized archive and permission to use it:

\`\`\`sh
docker buildx build --load \\
  --secret id=crushftp_archive,src=/secure/path/CrushFTP10_10.8.0_4.zip \\
  --build-arg CRUSHFTP_SHA256="$(sha256sum /secure/path/CrushFTP10_10.8.0_4.zip | cut -d' ' -f1)" \\
  --build-arg CRUSHFTP_REQUIRED=1 \\
  -t ttp-soulmate:local -f labs/soulmate/Dockerfile labs/soulmate
\`\`\`

The core CI follows the Lab CI policy: it verifies reproducible startup, health, the five Flag values and their intended storage/permissions, service identities, PHP syntax, and that the real PHP-FPM service running as www-data can read the Web Flag from SQLite and the Credential Flag from the Erlang startup configuration. It also checks the expected listening ports, loopback-only Erlang services, and pinned OTP/ERTS versions. It does not automate the CrushFTP exploit or VFS upload attack chain. The player-side acceptance script is available for manual validation; CrushFTP authentication bypass and User Manager/VFS behavior still require the authorized vendor archive and hands-on verification. Do not interpret a core CI pass as full target acceptance.

For a manual full-chain acceptance after reproducing CVE-2025-31161 and creating the real \`/webProd\` VFS mapping, upload \`labs/soulmate/tests/webshell-probe.php\` to \`/webProd/webshell-probe.php\`. Then run the acceptance script with \`WEB_SHELL_URL\`, \`EXPECTED_WEB_FLAG\`, \`EXPECTED_CREDENTIAL_FLAG\`, \`EXPECTED_USER_FLAG\` and \`EXPECTED_ROOT_FLAG\` set. The script verifies that the uploaded PHP executes as www-data, reads the Web Flag from SQLite and the Credential Flag from the real Erlang startup script, extracts the ben password from that script, authenticates to OpenSSH, forwards to loopback Erlang SSH and reads the Root Flag. This helper deliberately does not pretend to automate the CrushFTP CVE or VFS UI; those steps still require validation against the licensed service.

## Image and runtime constraints

- One target container; no Docker socket, privileged mode, host PID namespace or container escape.
- Multi-stage OTP build, pinned Erlang/OTP source version, health check and restart-safe data initialization.
- CrushFTP, when present, runs as an unprivileged service account in a dedicated webupload group. It can create files in the public document root but cannot traverse the private SQLite data directory or read the Erlang startup configuration. PHP-FPM can read the SQLite database and startup configuration and can write profile images; the exploit-created admin account's VFS mapping exposes the public document root for upload.
- Erlang SSH and EPMD stay loopback-only. OpenSSH port forwarding is limited to \`127.0.0.1:2222\`.
- The core-only engineering image (without CrushFTP) measured **215,751,113 bytes**; under the CI 512 MiB memory limit it used **68.41 MiB** and **37 PIDs**. These are measured core-only figures, not estimates. The full licensed image size and runtime footprint remain unmeasured until the authorized CrushFTP archive is supplied.

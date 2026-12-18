# HTB Nocturnal

A standalone reconstruction of the original HTB Nocturnal Linux machine. The public PHP file-sharing application, SQLite database, OpenSSH user pivot and internal ISPConfig control panel are kept on one target host.

## Normal file-sharing functionality

The previous public PHP site exposed only bare, unstyled form pages, and uploading a document under an existing filename silently replaced the bytes while inserting a duplicate SQLite `files` row each time. Its file list also omitted size and upload date, and offered no way for members to remove their own documents. The rebuilt Web interface now has consistent public/login/registration/document/admin pages, populated document metadata and functioning search, while continuing to use the existing genuine PHP 7.4/SQLite document application. Members can upload, view, replace and delete their own files; deletions are protected by an unpredictable session token and an owner-scoped database lookup. No fake API or external document service is involved.

**Intentional vulnerability remains unchanged:** `/view.php?username=...&file=...` does not perform an owner/session check, has the same username oracle, and still allows discovering Amanda's ODT as a legitimate training step. The admin source browser and intentionally unsafe backup shell command in `admin.php` remain intact, as do SQLite hash recovery, actual SSH and ISPConfig CVE-2023-46818. The new acceptance asserts actual file listing, no duplicate same-name rows, updated file bytes and deletion through real HTTP before continuing through all four existing Flag stages.

## Player path

1. Register a normal account and upload a document to understand the application workflow.
2. Identify the IDOR in the view.php username/file parameters and compare response differences to enumerate usernames.
3. Retrieve Amanda's privacy.odt document. It contains a TryToPwn Web checkpoint and a custom application administrator credential.
4. Sign in to the admin panel, inspect the disclosed PHP source, and exploit newline/Tab command injection in the backup password field to execute as www-data.
5. Read the application's .env and SQLite database, recover Tobias's custom MD5 password offline, and authenticate through OpenSSH.
6. Discover ISPConfig 3.2.x on loopback TCP/8080 and reach it through SSH local port forwarding.
7. Reuse Tobias's recovered SSH password for the ISPConfig admin account and exploit CVE-2023-46818 in the real language editor to obtain root execution.

## Challenges and Flags

One target image with four independent Challenges and four distinct versioned Flags. Each Challenge starts from the public service on a clean target and repeats any required earlier stages, submitting only its own Flag:

- Web 01 — IDOR and username enumeration; Flag is in Amanda's leaked ODT document.
- Web 02 — backup command injection; Flag is readable as www-data.
- Linux 01 — SQLite MD5 credential recovery and SSH User access.
- Linux 02 — internal service discovery, SSH tunneling, credential reuse and ISPConfig root escalation.

The first two Flags are disclosed TryToPwn teaching checkpoints, not original HTB Flags. The original-style User and Root paths are retained at /home/tobias/user.txt and /root/root.txt.

## Lab-created credentials

The reconstruction deliberately uses its own accounts and passwords rather than copying the original machine's credentials:

- amanda — application administrator; password is disclosed only by the IDOR document.
- tobias — SSH user and ISPConfig admin password; password must be recovered from the SQLite MD5 hash.

## Runtime

- Ubuntu 20.04 target with Nginx 1.18, PHP-FPM 7.4, SQLite, MariaDB for ISPConfig, OpenSSH and cron.
- The internal ISPConfig panel is served by a root-owned PHP CLI built-in server on loopback TCP/8080, matching the original Nocturnal runtime; Apache is used for ISPConfig installation at image-build time. The public application is served by Nginx.
- The exact original ISPConfig patch version is not established. The reproduction pins the official vulnerable 3.2.10p1 release.
- ISPConfig listens only on 127.0.0.1:8080; TCP/8080 is not exposed to the attacker network.
- The vulnerable language editor is enabled through admin_allow_langedit=yes.
- One published target image, a separate non-root browser, and a separate non-root network attacker. Acceptance creates a new target container for each of the four Challenges.

## Desktop frontend acceptance

The consolidated frontend-review workflow runs a separate non-root Chromium container on the same internal-only Docker network as the target, using a fixed **1440×1000 desktop viewport**. It covers:

- Public Home/About pages, guest navigation and guest access gates.
- Registration, duplicate-account feedback, invalid login and successful login.
- Member navigation and role-based denial of Administration.
- Real PDF upload, document metadata (size/date), Open link, filename search, same-name replacement without duplicate rows and owner-scoped deletion with the session token.
- Administrator login, backup form and the actual PHP source viewer.
- Local stylesheet loading and browser JavaScript errors.

Screenshots are retained as the `nocturnal-desktop-browser-evidence` CI artifact. This UI acceptance runs before the independent network-only four-Flag player path and does not change the vulnerable IDOR, backup command injection, SSH pivot or ISPConfig escalation.

## Validation

**Historical validation only: the original single-instance integrated chain recovered four of four exact versioned Flags. This does not prove that the four focused Challenges each start from a clean instance.** The historical GitHub Actions acceptance run succeeded on December 2, 2026:

- [Nocturnal full-chain E2E run 46938711430](https://github.com/10010100111000/AttackBoxModule/actions/runs/46938711430).
- Normal registration/upload, unauthenticated username enumeration and Amanda's ODT IDOR Flag: PASS.
- PHP backup newline/Tab injection as www-data, SQLite and MD5 credential recovery, and real Tobias SSH User Flag: PASS.
- Loopback-only ISPConfig through SSH tunneling, authenticated real CVE-2023-46818 language-editor PHP injection, UID 0 and the exact Root Flag: PASS.
- Four Flag seeds matched the release manifest and all four Challenge answer fields.
- Target image 160,080,135 bytes; disposable attacker image 46,031,534 bytes. At acceptance, the target used 109.1 MiB RAM and 46 PIDs.

The target and UID 65534 attacker run in separate containers on an internal-only Docker network. The learner-path tests run each of the four Challenges against its own fresh target instance. They do not mount the target filesystem, receive a Docker socket, retrieve Flags through docker exec, or use an artificial root helper. The actual ISPConfig program is served on loopback by a root-owned PHP CLI web process, which makes this intentionally vulnerable single-target reconstruction's Root execution path functional.

See source-lock.json for original-machine source evidence, reproduction-specific choices and acceptance scope.

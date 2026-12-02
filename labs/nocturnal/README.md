# HTB Nocturnal

A standalone reconstruction of the original HTB Nocturnal Linux machine. The public PHP file-sharing application, SQLite database, OpenSSH user pivot and internal ISPConfig control panel are kept on one target host.

## Player path

1. Register a normal account and upload a document to understand the application workflow.
2. Identify the IDOR in the view.php username/file parameters and compare response differences to enumerate usernames.
3. Retrieve Amanda's privacy.odt document. It contains a TryToPwn Web checkpoint and a custom application administrator credential.
4. Sign in to the admin panel, inspect the disclosed PHP source, and exploit newline/Tab command injection in the backup password field to execute as www-data.
5. Read the application's .env and SQLite database, recover Tobias's custom MD5 password offline, and authenticate through OpenSSH.
6. Discover ISPConfig 3.2.x on loopback TCP/8080 and reach it through SSH local port forwarding.
7. Reuse Tobias's recovered SSH password for the ISPConfig admin account and exploit CVE-2023-46818 in the real language editor to obtain root execution.

## Challenges and Flags

One target image with four cumulative Challenges and four distinct versioned Flags:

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
- One target container and one separate disposable non-root attacker for E2E.

## Validation

**Validated: four of four exact versioned Flags recovered by an independent, non-root, network-only attacker.** The full GitHub Actions acceptance run succeeded on December 2, 2026:

- [Nocturnal full-chain E2E run 46937264385](https://github.com/10010100111000/AttackBoxModule/actions/runs/46937264385).
- Normal registration/upload, unauthenticated username enumeration and Amanda's ODT IDOR Flag: PASS.
- PHP backup newline/Tab injection as www-data, SQLite and MD5 credential recovery, and real Tobias SSH User Flag: PASS.
- Loopback-only ISPConfig through SSH tunneling, authenticated real CVE-2023-46818 language-editor PHP injection, UID 0 and the exact Root Flag: PASS.
- Four Flag seeds matched the release manifest and all four Challenge answer fields.
- Target image 160,080,135 bytes; disposable attacker image 46,031,534 bytes. At acceptance, the target used 109.1 MiB RAM and 46 PIDs.

The target and UID 65534 attacker run in separate containers on an internal-only Docker network. The learner-path test does not mount the target filesystem, receive a Docker socket, retrieve Flags through docker exec, or use an artificial root helper. The actual ISPConfig program is served on loopback by a root-owned PHP CLI web process, which makes this intentionally vulnerable single-target reconstruction's Root execution path functional.

See source-lock.json for original-machine source evidence, reproduction-specific choices and acceptance scope.

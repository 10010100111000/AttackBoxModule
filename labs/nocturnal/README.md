# HTB Nocturnal

A standalone reconstruction of the original HTB Nocturnal Linux machine. The Lab keeps the PHP file-sharing application, local ISPConfig service, and intended attack path on one target host.

## Player path

1. Enumerate the public file-sharing application and register a normal account.
2. Identify the `view.php` object authorization weakness; enumerate valid usernames from response differences and retrieve another user's uploaded document.
3. Recover the application administrator credential from that document and access the admin panel.
4. Exploit newline/tab command injection in the backup password field to execute as `www-data`.
5. Read the application's `.env` and SQLite database, recover the `tobias` password hash, crack it offline and authenticate over SSH.
6. Discover ISPConfig on loopback TCP/8080 and reach it through SSH local port forwarding.
7. Reuse the recovered administrator credential and exploit the real ISPConfig 3.2.10p1 CVE-2023-46818 language editor path to obtain root execution.

## Challenge and Flag plan

One target image with four cumulative Challenges / four distinct versioned Flags:

- Web 01 — IDOR and username enumeration.
- Web 02 — backup command injection and the `www-data` boundary.
- Linux 01 — SQLite credential recovery and SSH User access.
- Linux 02 — internal service discovery, SSH tunneling and ISPConfig root escalation.

The first two are explicitly disclosed TryToPwn teaching checkpoints. They are not presented as original HTB Flags. User and Root retain the natural `/home/tobias/user.txt` and `/root/root.txt` locations.

## Runtime intent

- Ubuntu 20.04 target.
- PHP application and SQLite database on the public web service.
- OpenSSH for the user pivot.
- ISPConfig 3.2.10p1 on loopback only; it must not be exposed directly to the attacker network.
- One target container plus a separate disposable non-root attacker for acceptance.

## Validation status

Implementation has just started. Docker build, startup/health, the four exact Flag paths, and a complete independent network-only E2E are pending. The Lab must not be marked complete or have validated curriculum skills updated until the dedicated full-chain E2E passes.

See [source-lock.json](source-lock.json) for source evidence and reconstruction boundaries.

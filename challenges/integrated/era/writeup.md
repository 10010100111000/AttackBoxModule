# Era — Walkthrough Notes

> Source: [0xdf's HTB Era research](https://0xdf.gitlab.io/2025/11/29/htb-era.html). This Lab is independently authored for TryToPwn, with separate versioned Flags and some adapted file names. The original HTB machine is not redistributed here.

## Setup

Map the lab IP to `era.test` and `file.era.test` in your hosts file. A real Nginx instance routes the studio page and PHP file portal using these two virtual hosts. External services are HTTP and FTP; SSH is intentionally bound to the loopback interface for the internal PHP SSH2 feature.

## 1. File access control and source archive

Register a regular account in the file portal and inspect your own upload/download links. File references use numeric IDs. The download lookup finds records without confirming that the logged-in account owns the requested record. Recover the administrator's archive, then examine its real PHP application source and SQLite database. An audit document inside the backup contains the Archive Flag.

## 2. Account security questions

The account-recovery UI includes an action for updating security questions, but the update selects a username supplied by the browser instead of selecting the authenticated account. Compare the update implementation to the separate security-question login page. The administrator audit panel contains the Identity Flag.

## 3. FTP and credential reuse

Examine the bcrypt hashes from the recovered SQLite snapshot. Several web accounts share credentials with local services, but FTP access is deliberately restricted to the designated transfer account. A real vsftpd session can retrieve the deployment audit containing the FTP Flag. No simulated FTP replies are used.

## 4. Internal SSH and ordinary user

The administrator file preview accepts a formatting argument and builds its input using PHP `fopen()`. PHP's SSH2 extension adds real SSH stream wrappers. Review the URL construction and consider how internal SSH account access interacts with the preview flow. The User Flag is protected by native Unix file permissions inside the ordinary user's home directory.

## 5. ELF signature and the root trust boundary

Inspect group membership, the monitor ELF program, its `.text_sig` section, and the periodic task. The signing assets are real OpenSSL/CMS files; however, the cron task only checks for the expected signer identity in the embedded structure. It does not cryptographically authenticate the executable bytes against the signed digest. The monitor is group-writable, yet the periodic task executes it as root. The Root Flag is protected by root-only Unix permissions inside the target container.

## Flag model

The five objectives share a single container and five build-time Flag seeds. The integrated Challenge includes all five answers, while focused Challenges bind to one stage each. Flag order is educational, not enforced by artificial unlock endpoints. Do not configure runtime Worker Flag injection.

## Verification scope

CI is limited to image build, native service startup, regular user flow, authentic SQLite/ZIP/FTP assets, ELF signature structure, Flag permissions and answer synchronization. Attack automation and Worker deployments are outside this Lab's CI.

## Technical fidelity notes (December 2026)

FTP exposes an authentic `ssh2.so` compiled extension and a matching `ssh2.ini` instead of a fabricated file. The PHP admin preview opens `ssh2.exec://` through the native extension, but does not return the command stream contents in HTTP. In the root stage, `/root/initiate_monitoring.sh` scans the ASN.1 DER signer strings (`Era Inc.`, `yurivich@era.com`) inside `.text_sig`, without cryptographic verification of the actual executable. The monitoring ELF is writable but not executable by the `devs` group, mirroring the file-permission shape of the original source.

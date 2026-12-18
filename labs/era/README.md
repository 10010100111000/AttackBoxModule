# Era — independently authored single-container lab

**Status:** Era CI checks the five independently obtainable Flag targets as well as native Web-SSH2 and signed-monitor exploitation paths. See the latest PR checks for verification status. This is an independently developed HTB Era-inspired lab, not an official HTB image.

## Web upstream provenance

The original file portal's front-end Sass tree matches **HTML5 UP Identity**: `base/_reset.scss`, `components/_actions.scss`, `components/_icons.scss`, `layout/_wrapper.scss`, `layout/_main.scss`, `layout/_footer.scss` and associated vendor utilities. Source used for styling: https://github.com/zce/html5up/tree/master/identity (mirror of the HTML5 UP Identity theme). Original HTML5 UP design copyright and **Creative Commons Attribution 3.0** license are retained in `site/assets/identity-license.txt`; `site/assets/identity.css` is a modified copy with external font and demo-image imports removed. The custom PHP business app is **not** claimed to be part of the Identity project and remains an independently authored reconstruction.

The reference machine's public marketing page used a Bootstrap 3-era static design, but its complete original template has not been verified. The lab instead includes an independently authored responsive multi-section studio website with work, studio, services and contact sections, plus a link to the separate file portal. This is a functional reconstruction, not a claim of visual identity with the original website. The root binary-signature research also references https://github.com/NUAA-WatchDog/linux-elf-binary-signer, but that source is not the Web application.

## Services

- Debian 12-slim, Nginx, PHP 8.2-FPM, PHP SSH2, SQLite, native vsftpd and OpenSSH. The FTP export exposes the genuine installed `ssh2.so` binary at `php8.2_conf/ssh2.so`, giving a real service-discovery clue; it does not run an FTP simulator.
- Build-time GCC/objcopy and OpenSSL CMS prepare a genuine signed ELF. A root-owned cron task checks the embedded signer identity but does **not** verify the executable content. The `devs` group has write permissions to the monitor (mode `0760`, root-owned). Its root-only cron entrypoint is `/root/initiate_monitoring.sh`, parsing the `.text_sig` DER as ASN.1 and checking the `Era Inc.` / `yurivich@era.com` identity strings, but not verifying the ELF executable bytes.
- One Linux container with no privileged Docker requirement, no Chromium, and no Worker hooks.
- Network entrypoints: FTP (21) and HTTP (80). SSH listens on **127.0.0.1 inside the container**, as in the reference machine's external service shape; it is available to the PHP SSH2 extension rather than exposed externally.

## Domains

Start at `http://<靶机IP>:80/`; the landing page links to the file portal. The portal uses the `file.era.test` Host virtual host, so after discovering that hostname, map only `file.era.test` to the target IP. The landing page is the default HTTP virtual host and is reachable directly by IP. Never use the original HTB domain.

## Five progressive Flag objectives

| Stage | Flag location | Focused Challenge cumulative submission |
| --- | --- | --- |
| archive | `site-backup-30-08-24.zip` → `ops/archive-audit.txt` | Archive |
| identity | Administrator `/manage.php` → `Administration audit` → `Review token` | Archive + Identity |
| ftp | FTP TCP 21 → `/deployment/transfer-audit.txt` → `Reference` | Archive + FTP |
| user | Linux user `eric`: `/home/eric/user.txt` | Archive + FTP + Identity + User |
| root | Linux root: `/root/root.txt` | Archive + FTP + Identity + User + Root |

There are **six Challenge documents**: five focused objectives plus the integrated `challenges/era/Era.md`. Every Challenge starts from a fresh target and independently repeats the required path from reachable services; none depends on another Challenge's session or completion record. Later stages cumulatively submit the Flags from the prerequisite stages. The Identity and FTP objectives are separate branches after Archive: Identity Recovery requires Archive + Identity, while Credential Discovery requires Archive + FTP. The Local Access stage requires both branches before User access; Signature Audit and the integrated Era Challenge submit all five Flags.

The exact five answers are generated **once per release version** and checked into the source together with the Challenge quizzes. The container entrypoint **never generates or injects** Flags; `scripts/generate_era_release.py` synchronizes the version manifest, baked seed files and quizzes. The release dispatcher can generate a new version on a feature branch.

## Local build and validation

```sh
python3 scripts/generate_era_release.py --version 0.1.0 --check
docker build -t era:dev -f labs/era/Dockerfile labs/era
docker run -d --name era-dev -p 8080:80 -p 2121:21 era:dev
bash labs/era/tests/smoke.sh era-dev
```

For FTP passive connections made from outside the container, route ports 30000–30010 on the lab network. Runtime/Worker network configuration is outside the scope of the image.

`tests/e2e.sh` checks normal user journeys in the disposable target: registration, login, upload, download, recovery login/logout, native FTP/SSH2, and the original monitor. `tests/flag-targets.sh` separately checks all five exact target values and is an isolated target-location test, not a player-chain proof.

`tests/player-chain-e2e-rootflag-fixed.py` runs in a separate attacker container on an isolated Docker network. It starts with only the public target IP, discovers the file portal Host from the landing-page link, registers and logs in, enumerates download IDs to obtain the backup ZIP, extracts the real SQLite database, and cracks the bcrypt hashes with John using a deterministic CI candidate list. It then authenticates to the native FTP service, retrieves the deployment audit and SSH2 extension, abuses the recovery-answer ownership flaw to establish an administrator session, and invokes the native SSH2 command stream through the actual HTTP preview. The blind preview reports the User Flag through an isolated callback. The same player session extracts the original monitor's `.text_sig`, attaches it to a CI proof ELF, and replaces the group-writable monitor. The real root cron executes that ELF; the helper reports its effective UID and whether the root-only Flag file is readable, without reading or exporting the Root Flag contents. No `docker exec`, target filesystem mount, pre-seeded session, or direct target Flag read is used by this external chain.

The external player script verifies the Archive, FTP, Identity, User and Root paths in their real prerequisite order. The workflow now runs it with stage-specific stop points against six fresh target containers: Archive, Identity, FTP, User, Root and integrated Era. Each focused run asserts its cumulative Flag set before stopping; the Root and integrated runs both complete the full chain. The Root-stage proof is returned through the same eric SSH2 command channel after the real root cron executes the CI-only proof ELF. No docker exec, target mounts or direct test-runner access to the target filesystem is used for player Flag retrieval.

`.github/workflows/era-smoke.yml` runs release/quiz consistency checks, Docker build and health, normal-service E2E, independent Flag-target checks, the HTTP preview smoke, and the external player-chain test on pushes to the audit branch and on relevant pull requests. The existing shared `lab-images.yml` builds changed Lab directories and publishes images on `main` pushes. Test clients are copied only into the isolated attacker image and are not packaged into the published target image.

## Registration and guest navigation

The file portal exposes account creation from its anonymous navigation, landing page, password login and security-question login. After successful registration, the user is redirected to the password login page with an explicit account-created confirmation. Signed-in navigation returns to Home and shows file-management actions instead of guest registration links. The normal-service E2E verifies these visitor paths and the registration-to-login handoff before checking uploads, recovery, FTP/SSH2 and the original monitor behavior.

## Provenance / boundaries

Source reference: https://0xdf.gitlab.io/2025/11/29/htb-era.html

The storage portal supports ordinary owner-scoped file search, file-size and upload-time metadata, upload and download flows. Search is intentionally separate from the lab's unscoped file download behavior.

The storage portal uses real PHP entry files (index/login/register/security_login/reset/upload/manage/download/logout) and a shared application router; every request executes native PHP with SQLite and Session state. The IDOR, insecure security-question ownership and PHP stream parsing are intentionally scoped to the target image. There are no attack-container artifacts, host mounts, privileged runtime flags or production Worker validations.

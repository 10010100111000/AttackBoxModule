# Era — independently authored single-container lab

**Branch:** `lab/htb-era`. **Status:** Era smoke, normal-service E2E, Flag/Challenge consistency, and changed-Lab image matrix passed on commit `28e5e70` (GitHub Actions Era run `46982160216`). This is an independent HTB-inspired lab, not an official HTB image. This is an independently developed HTB Era-inspired reconstruction, not an official HTB image.

## Web upstream provenance

The original file portal's front-end Sass tree matches **HTML5 UP Identity**: `base/_reset.scss`, `components/_actions.scss`, `components/_icons.scss`, `layout/_wrapper.scss`, `layout/_main.scss`, `layout/_footer.scss` and associated vendor utilities. Source used for styling: https://github.com/zce/html5up/tree/master/identity (mirror of the HTML5 UP Identity theme). Original HTML5 UP design copyright and **Creative Commons Attribution 3.0** license are retained in `site/assets/identity-license.txt`; `site/assets/identity.css` is a modified copy with external font and demo-image imports removed. The custom PHP business app is **not** claimed to be part of the Identity project and remains an independently authored reconstruction.

The reference machine's public marketing page used a Bootstrap 3-era static design, but its complete original template has not been verified. The lab instead includes an independently authored responsive multi-section studio website with work, studio, services and contact sections, plus a link to the separate file portal. This is a functional reconstruction, not a claim of visual identity with the original website. The root binary-signature research also references https://github.com/NUAA-WatchDog/linux-elf-binary-signer, but that source is not the Web application.

## Services

- Debian 12-slim, Nginx, PHP 8.2-FPM, PHP SSH2, SQLite, native vsftpd and OpenSSH. The FTP export exposes the genuine installed `ssh2.so` binary at `php8.2_conf/ssh2.so`, giving a real service-discovery clue; it does not run an FTP simulator.
- Build-time GCC/objcopy and OpenSSL CMS prepare a genuine signed ELF. A root-owned cron task checks the embedded signer identity but does **not** verify the executable content. The `devs` group has write permissions to the monitor (mode `0760`, root-owned). Its root-only cron entrypoint is `/root/initiate_monitoring.sh`, parsing the `.text_sig` DER as ASN.1 and checking the `Era Inc.` / `yurivich@era.com` identity strings, but not verifying the ELF executable bytes.
- One Linux container with no privileged Docker requirement, no Chromium, and no Worker hooks.
- Network entrypoints: FTP (21) and HTTP (80). SSH listens on **127.0.0.1 inside the container**, as in the reference machine's external service shape; it is available to the PHP SSH2 extension rather than exposed externally.

## Domains

Map the target IP to `era.test` and `file.era.test` in the learner's hosts file. The first is the studio website; the second is the PHP file portal. Never use the original HTB domain.

## Five stage-specific Flag objectives

| Stage | Location | Exercise |
| --- | --- | --- |
| archive | In `site-backup-30-08-24.zip` audit document | Authenticated file IDOR / source backup |
| identity | Admin-only file platform audit panel | Update security questions against arbitrary account |
| ftp | `/deployment/transfer-audit.txt` on yuri's FTP | Password hashes and credential reuse |
| user | `/home/eric/user.txt` (root:eric, 0640) | PHP SSH2 stream wrapper and local account; admin preview has blind execution behavior |
| root | `/root/root.txt` | ELF signer trust and group-writable cron monitor |

Each Flag is independent and there are **six Challenge documents**: five focused objectives plus `challenges/integrated/era/Era.md` with all five quiz answers. A Challenge does not automatically unlock another.

The exact five answers are generated **once per release version** and checked into the source together with the Challenge quizzes. The container entrypoint **never generates or injects** Flags; `scripts/generate_era_release.py` synchronizes the version manifest, baked seed files and quizzes. The release dispatcher can generate a new version on a feature branch.

## Local build and validation

```sh
python3 scripts/generate_era_release.py --version 0.1.0 --check
docker build -t era:dev -f labs/era/Dockerfile labs/era
docker run -d --name era-dev -p 8080:80 -p 2121:21 era:dev
bash labs/era/tests/smoke.sh era-dev
```

For FTP passive connections made from outside the container, route ports 30000–30010 on the lab network. Runtime/Worker network configuration is outside the scope of the image.

`tests/e2e.sh` exercises a complete normal user journey inside the same disposable container: registration, login, upload, file lookup, download integrity, recovery-question login, logout, native FTP, internal SSH2 and execution of the unmodified scheduled monitor. The workflow copies this test file into the running CI container rather than packaging a test client into the published image. These checks do **not** claim to prove all five offensive exploitation paths.\n\n`.github/workflows/era-smoke.yml` runs a self-contained Docker health/functional smoke test on PR changes. The existing shared `lab-images.yml` already builds changed Lab directories, and publishes images on main pushes. It should not be modified to build every Lab.

## Provenance / boundaries

Source reference: https://0xdf.gitlab.io/2025/11/29/htb-era.html

The storage portal supports ordinary owner-scoped file search, file-size and upload-time metadata, upload and download flows. Search is intentionally separate from the lab's unscoped file download behavior. 

The storage portal uses real PHP entry files (index/login/register/security_login/reset/upload/manage/download/logout) and a shared application router; every request executes native PHP with SQLite and Session state. The IDOR, insecure security-question ownership and PHP stream parsing are intentionally scoped to the target image. There are no attack-container artifacts, host mounts, privileged runtime flags or production Worker validations.

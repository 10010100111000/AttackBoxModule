# Next Lab Implementation Queue

**Updated:** 2026-12-02  
**Machine inventory:** `catalog/machine-research.json`  
**Web skill coverage:** `catalog/web-curriculum.json`

## Current decision

Stop expanding long-form research reports. Machine names, source, difficulty, status, statistics and queue are maintained in JSON. The backlog is rolling and must not block implementation.

- Build one Lab at a time.
- One target host per Lab; multiple real services/apps and multiple Challenges/Flags are allowed.
- Do not reject a candidate because its skills overlap with existing Labs.
- Do not use pure brute force as the main learning gate.
- Do not include container/host escape-dependent targets.
- Worker deployment and platform operations remain outside this repository's Lab build scope.

## Next implementation queue

| Order | Candidate | Difficulty | Product fit | Engineering risk | Status |
|---:|---|---|---|---|---|
| 1 | **Conversor (HTB)** | Easy | High | Low | Recommended; awaiting user approval |
| 2 | Bamboo (HTB) | Medium | High | High | Queued |
| 3 | Artificial (HTB) | Easy | High | High | Queued |
| 4 | DevArea (HTB) | Medium | High | Medium | Queued |
| 5 | Eureka (HTB) | Hard | High | High | Queued |

The queue is a proposed build order, not a claim that these machines have already been reproduced. Candidate metadata and source links are in `catalog/machine-research.json`.

## Explicit exclusions and separate tracking

- **Browsed:** excluded by explicit user decision; do not schedule.
- **Environment:** tracked separately; it is not a new candidate and does not block the next Lab.
- **VulnHub:** supplemental research only. Prefer HTB and OffSec PG for product-facing candidates.

## Build workflow

1. Select one queue item.
2. Write a short Lab Design with real component/version, same-host service boundaries, Challenge/Flag objectives and Docker risk.
3. Implement the target image and initialization.
4. CI checks image build, startup, health, exposed ports/critical routes and the Lab-specific intended player path.
5. Synchronize CI-generated fixed Flags with Challenge answers.
6. Merge and move to the next candidate.

Do not write lengthy per-machine attack-path reports before the user has selected a Lab for implementation.

## Existing implementation records

## Race — first implementation

### Reference and pinned facts

- Primary reference: https://0xdf.gitlab.io/2025/09/02/htb-race.html
- Grav core tag: 1.7.43.
- Grav composer.json blob: cf446dad68eb3dc8dfd26df5c2da4b72069f30b4.
- Grav composer.lock blob: 3eac3563b4161ca4f340a9a9fbc12ece0a2f78f8.
- Grav system/defines.php blob: dbce23997ef13a8392c8d355bb1d2d1a43018827; confirms 1.7.43.
- Grav is flat-file; no external database is required by the reference path.
- Base Grav requires PHP 7.3.6+ and GD; ImageMagick, MinIO, Redis and browser are not base requirements.
- CVE-2024-28116 affects Grav before 1.7.45 and is the verified Twig sandbox route for 1.7.43.
- Do not claim CVE-2024-27923 affects Grav 1.7.43; that issue is fixed in 1.7.43.
- The root stage is a local filesystem TOCTOU/FIFO race, not Web business-state race-condition coverage.

### Target components to pin

- Grav 1.7.43 core and exact lockfile.
- Official Grav Admin distribution paired with Grav core 1.7.43; Admin reports 1.10.43 in the current source lock.
- Actual bundled versions were read from the built image in CI and pinned: Admin 1.10.43, Form 7.2.1, Login 3.7.6, Email 4.0.4.
- phpSysInfo 3.3.4 is pinned and used by the current passing CI.
- Apache + PHP runtime with only required extensions.
- OpenSSH server and cron.
- Original-style site content, account YAMLs, backup profile and secure cron runner.
- No database, MinIO, browser, or unnecessary build tooling in runtime.

### Player path and Challenges

The same Race image now serves two independent Challenge objectives:

- `Race Web` — category `Web Security`, tags `Info Disclosure` and `SSTI`, one Web Flag at the real `www-data` execution boundary. It stops after the Grav Twig sandbox bypass.
- `Race` — category `Linux Privilege Escalation`, tag `TOCTOU`, User and Root Flags. It retains the complete chain and continues from the Web foothold through SSH `max` to FIFO/TOCTOU Root.

The three-Flag release 1.1.0 passed [versioned release CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46501844699) and [Lab image CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46501857422). The prior two-Flag manifest 1.0.0 remains historical. GHCR publishing was skipped.

Both Challenges use `lab: race`; no duplicate app image or separate runtime is created.

The integrated reference path is:
1. phpSysInfo Basic Auth and process list reveal the backup service credential.
2. The credential authenticates to the restricted Grav backup account.
3. Grav Admin backup exports the file-backed CMS tree and account YAMLs.
4. A fresh password-reset token for the higher-privilege editor account is recovered from a new backup.
5. Editor access reaches Twig sandbox bypass (CVE-2024-28116) and a www-data foothold.
6. Backup script comments reveal SSH credentials for max.
7. max obtains User Flag and uses the original secure-cron-runner FIFO/TOCTOU flaw to obtain Root Flag.

Flag count follows each Challenge objective. Race Web has one Web Flag at the www-data boundary; the integrated Race has User and Root Flags. Do not add a Flag for every information disclosure or intermediate step. A focused Challenge is justified when it offers a distinct, independently useful learning objective.

### Build gates

- Gates B–F passed in [Race full-chain CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46481105348): Ubuntu 22.04 image build/startup, phpSysInfo process disclosure, native Grav backup/reset flow, Twig RCE, SSH pivot and FIFO/TOCTOU Root.
- Final runtime image after excluding CI tests and duplicate Flag seeds and adding the restricted Web Flag: 123,289,994 bytes (117.6 MiB), measured in CI run 46501857422.
- Gate A passed: Grav core 1.7.43, Admin 1.10.43, Form 7.2.1, Login 3.7.6, Email 4.0.4 and phpSysInfo 3.3.4 are recorded from the actual built image.
- Gate G passed: release workflow run 46501844699 generated Web/User/Root Flags 1.1.0, synchronized manifest/seeds and both Challenge answer sets, rebuilt the image and passed the focused Web plus integrated Linux player paths. `publish_image=false` skipped GHCR. Publication still requires a separate explicit `publish_image=true` run.
- GHCR publication remains disabled by default and requires a separate explicit `publish_image=true` run after approval.

## Environment — merged; main image publication pending

**Environment (HTB, Linux, Medium) is implemented and merged into main.** Its dedicated independent-attacker E2E passed the complete Laravel login bypass → real UniSharp upload/PHP execution → Web Flag → GPG vault → SSH hish → User Flag → sudo-preserved BASH_ENV → Root Flag path. The release manifest, image seeds and both Challenge answer sets are synchronized. The implementation is merged; see [PR #105](https://github.com/10010100111000/AttackBoxModule/pull/105) and [successful E2E run](https://github.com/10010100111000/AttackBoxModule/actions/runs/46680975483). The reproduction pins UniSharp v2.8.1 and confirms the CVE-2024-21546 upload path; the exact original HTB package patch remains unconfirmed. The intended design is one compact Debian 12/Nginx/PHP-FPM/Laravel image reused by two Challenges: `Environment Web` (Web Security) and `Environment` (Linux Privilege Escalation). The User Flag permission change from the original reported `root:hish 0644` to `hish:hish 0600` is an explicit, documented learning-design deviation to make the Web → SSH → Root progression submit three distinct Flags.

### Implemented Challenge structure

Reuse one Environment image for two distinct objectives:

- `Environment Web` — category `Web Security`; tags `Auth Bypass` and `File Upload`. One Web Flag at the real `www-data` execution boundary. The objective covers public-site reconnaissance, Laravel environment disclosure/override, the preprod login path, and the profile-image upload leading to PHP execution.
- `Environment` — category `Linux Privilege Escalation`; tags `Credential Access` and `Sudo`. Keep the integrated User/Root path: inspect the accessible Hish home directory and GPG key vault, pivot to SSH as hish, then exploit the preserved `BASH_ENV` variable in the sudo-authorized `/usr/bin/systeminfo` command.

Both Challenges use the same `lab: environment` image. The focused Web Challenge ends at www-data; the integrated Challenge continues through the GPG credential pivot and sudo BASH_ENV to Root. The original User Flag is readable from the Web foothold; the TryToPwn reproduction intentionally changes only its owner/mode to `hish:hish 0600`, so the SSH stage has a meaningful User Flag submission. This is documented as a deliberate deviation, not an original-machine fact.

### Reference facts to reproduce

- Target OS: Debian 12.
- Observed services: Nginx 1.22.1 and OpenSSH 9.2p1 (Debian 12 package line).
- Web runtime: PHP 8.2.28 and Laravel 11.30.0.
- CVE-2024-52301 is the confirmed Laravel environment manipulation issue: Laravel 11 versions before 11.31.0 are affected when `register_argc_argv` is enabled and the request supplies crafted argv/environment parameters. The vulnerable app's `preprod` branch creates a session for the privileged Hish account.
- The upload path shown in public writeups is the app's own profile-image endpoint: a GIF89a/GIF89a-like polyglot passes the image check, and a trailing-dot filename such as `.php.` is normalized into an executable PHP file. The CVE attribution is unresolved: HTB's CVE-2024-2154 identifier is unrelated, and CVE-2025-27515 requires wildcard-array validation. Treat this as an application upload-validation/filename-normalization flaw until the actual controller and request prove the advisory match.
- Do **not** blindly attribute the upload path to CVE-2024-21546 (UniSharp Laravel Filemanager before 2.9.1) or CVE-2025-27515 (a separate Laravel validation issue). The HTB machine synopsis appears to abbreviate the upload CVE as CVE-2024-2154; that label is not sufficient evidence that UniSharp is installed. Inspect the actual route, controller, composer.lock and affected code path before assigning any CVE.
- After www-data, the documented path exposes Hish's `/home/hish/backup/keyvault.gpg` and GPG keyring material. Use real GPG decryption, not a fake credential file or simulated command.
- The sudo rule preserves `BASH_ENV` and permits `/usr/bin/systeminfo`; verify the exact sudoers entry and ensure the command is a real Bash-executed script so the environment startup behavior is genuine.

### Completed implementation and acceptance gates

All seven implementation gates below were completed in PR #105; the full single-target attack path and exact three-Flag comparisons passed in [E2E run #46680975483](https://github.com/10010100111000/AttackBoxModule/actions/runs/46680975483). The list records the delivered requirements and remains the reference for future maintenance.

1. Reproduce CVE-2024-52301 on the pinned Laravel 11.30.0 source with the real PHP SAPI and `register_argc_argv` setting. Verify both the harmless environment display change and the actual preprod login branch.
2. Reconstruct the profile upload controller from the real route/behavior. Verify the MIME/polyglot check, filename sanitization and Nginx/PHP execution behavior. Do not add UniSharp or claim a CVE unless the package/source proves it.
3. Pin the exact Laravel dependencies from composer.lock and build the actual application with production dependencies only. Preserve the original page, login and profile flow; do not replace them with mock endpoints.
4. Reproduce GPG with real key material and a real encrypted key vault. Verify www-data can read the intended keyring and vault, and that the decrypted credential authenticates to hish over SSH.
5. Reproduce the exact sudoers `env_keep` behavior and real `/usr/bin/systeminfo` script. The BASH_ENV path must work because of Bash startup semantics, not a wrapper or fabricated SUID helper.
6. Build one compact Debian 12 image with Nginx/PHP, SSH, GPG and sudo. Use multi-stage dependency installation, remove Composer/build tooling from runtime, add healthcheck and resource limits.
7. Add a Web Flag readable by www-data after the actual PHP execution boundary; keep User/Root flags in their authentic target locations. Generate all three through CI and synchronize both Challenge answer sets.
8. CI validates the focused Web objective and integrated Linux objective against the same fresh image. Test scripts and attacker helpers remain outside the published target image.

References: [HTB Environment](https://www.hackthebox.com/machines/environment), [Ryuki's Environment writeup](https://blog.ryuki.dev/ctf/htb/machines/environment), [Axura's Environment writeup](https://4xura.com/writeups-for-ctfs/htb-writeup-environment/), [CVE-2024-52301 advisory](https://github.com/advisories/GHSA-gv7v-rgg6-548h), [CVE-2024-21546 UniSharp advisory](https://advisories.gitlab.com/composer/unisharp/laravel-filemanager/CVE-2024-21546/).

## Next Lab: Browsed

**Next candidate: Browsed (HTB, Linux, Medium).** Detailed research and build design are recorded in [BROWSED_LAB_PLAN.md](BROWSED_LAB_PLAN.md). It reuses one target image for a focused Web Challenge and an integrated Linux Privilege Escalation Challenge. The source-supported path is Manifest V3 extension upload → real headless Chrome logs → internal Gitea/Flask discovery → browser-context localhost fetch → Bash arithmetic injection as larry → SSH → CPython 3.12 pycache poisoning through sudo.

The plan is approved for research/design only. Do not create its implementation branch until Environment PR #105 is merged and its main-branch image publication is confirmed.

## Later candidate research

Code: pin exact Flask/Python/SQLAlchemy dependencies and reproduce the SQLite/backup path.

Interpreter: pin Mirth Connect 4.4.0, Java and the real local Flask path; measure footprint before implementation.

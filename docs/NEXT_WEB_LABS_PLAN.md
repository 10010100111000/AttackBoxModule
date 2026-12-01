# Next Web Lab Build Plan

**Updated:** 2026-12-01  
**Status:** Race is merged into main; all 31 main Labs pass unified E2E; Environment PR #105 has passed its complete Web → GPG → SSH → BASH_ENV attack-chain E2E and awaits merge/main release; Browsed is next  
**Scope:** Web curriculum coverage first, with high content density per target image.

## Challenge category policy

TryToPwn 第一阶段采用六个可扩展主分类：Web Security、Linux Fundamentals、Linux Privilege Escalation、Windows Fundamentals、Windows Privilege Escalation、Active Directory。分类按 Challenge 的主要学习目标确定，不是固定的 OS 枚举；未来有稳定内容方向时可以新增。Tag 通常 1–3 个，优先行业通用英文缩写。完整规则见 [Challenge Taxonomy](CHALLENGE_TAXONOMY.md)。

## Current baseline

- Existing main Labs: 31; all 31 pass the current independent-attacker E2E.
- Race is merged as the 31st main Lab; its dedicated full-chain CI passed on Ubuntu 22.04.
- Selected Web scenario backlog: 21 planned variants remain.
- Environment is not counted in the main inventory until PR #105 merges; its head commit `c54c829` passed all six relevant CI workflows, including the full three-stage attack path.
- No Worker deployment or platform grading work is part of this build plan.
- A Lab may reuse one target image across several Challenges and Flags. A coherent composite from multiple real sources is allowed when dependencies and attack paths genuinely fit together.

## Next Lab portfolio

All five candidates are retained. This is a build sequence, not a competition where four must be discarded.

| Order | Lab | Primary Web learning | Additional path | Current status |
|---:|---|---|---|---|
| 1 | Race | Grav CMS discovery, password-reset workflow, Twig SSTI, information disclosure | SSH pivot, filesystem TOCTOU/FIFO root | Merged into main; two Challenges and Web/User/Root Flags 1.1.0 pass CI; GHCR publication remains a separate release action |
| 2 | Environment | Laravel environment/authentication handling, real UniSharp upload, GPG credential recovery | SSH pivot, sudo-preserved BASH_ENV root | PR #105 complete; full Web/GPG/SSH/Root E2E and all PR CI checks pass; merge/main release pending |
| 3 | Browsed | Manifest V3 browser-extension security, browser-context internal fetch, source discovery | Bash arithmetic injection, CPython 3.12 bytecode-cache privilege escalation | Next design plan written; implementation waits for Environment main release; Chrome/Manifest V3 and resource gates remain |
| 4 | Code | Python execution sandbox boundary, application/database discovery | Credential pivot, backup path traversal | Planned; lightweight reference baseline |
| 5 | Interpreter | Java/XStream deserialization, internal service discovery | Database credentials, SSH, local Python service | Planned; Java/Mirth footprint gate |

BoidCMS remains a small Web-only supplement. Connected and Cobblestone remain later candidates.

## Portfolio design rules

1. Do not impose a fixed number of vulnerabilities, Challenges or Flags.
2. Prefer multiple meaningful attack paths and stages per target image.
3. Do not split near-identical impacts of one vulnerability into artificial Challenges.
4. Use one comprehensive Challenge with multiple stage Flags where that is the clearest learning experience; add focused Challenges only for genuinely distinct objectives.
5. Use real affected versions, real components and real vulnerability/misconfiguration mechanics.
6. Composite construction is allowed; disclose it as a TryToPwn composite and preserve authentic component behavior.
7. Do not fabricate footholds, SSH credentials, sudo rules, root mechanisms or Flag locations.
8. CI generates versioned Flags and synchronizes manifests, image seeds and Challenge answers. No runtime randomization.
9. Build one Lab at a time; no parallel implementation branches for all five.
10. CI checks build/startup/health and each Lab's dedicated independent-attacker E2E checks the intended player path. Test attacker artifacts are temporary and never published.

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

## Environment — implementation and E2E complete on PR #105

**Environment (HTB, Linux, Medium) is implemented in PR #105.** Its dedicated independent-attacker E2E passed the complete Laravel login bypass → real UniSharp upload/PHP execution → Web Flag → GPG vault → SSH hish → User Flag → sudo-preserved BASH_ENV → Root Flag path. The release manifest, image seeds and both Challenge answer sets are synchronized. The PR remains separate from main until merge; see [PR #105](https://github.com/10010100111000/AttackBoxModule/pull/105) and [successful E2E run](https://github.com/10010100111000/AttackBoxModule/actions/runs/46680975483). The reproduction pins UniSharp v2.8.1 and confirms the CVE-2024-21546 upload path; the exact original HTB package patch remains unconfirmed. The intended design is one compact Debian 12/Nginx/PHP-FPM/Laravel image reused by two Challenges: `Environment Web` (Web Security) and `Environment` (Linux Privilege Escalation). The User Flag permission change from the original reported `root:hish 0644` to `hish:hish 0600` is an explicit, documented learning-design deviation to make the Web → SSH → Root progression submit three distinct Flags.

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

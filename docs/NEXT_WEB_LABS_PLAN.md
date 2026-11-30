# Next Web Lab Build Plan

**Updated:** 2026-11-30  
**Status:** Race Web and integrated Linux Challenges pass CI; versioned Flags 1.1.0 validated; Environment is next  
**Scope:** Web curriculum coverage first, with high content density per target image.

## Challenge category policy

TryToPwn 第一阶段采用六个可扩展主分类：Web Security、Linux Fundamentals、Linux Privilege Escalation、Windows Fundamentals、Windows Privilege Escalation、Active Directory。分类按 Challenge 的主要学习目标确定，不是固定的 OS 枚举；未来有稳定内容方向时可以新增。Tag 通常 1–3 个，优先行业通用英文缩写。完整规则见 [Challenge Taxonomy](CHALLENGE_TAXONOMY.md)。

## Current baseline

- Existing main Labs: 30; all 30 pass the current independent-attacker E2E.
- Race is the 31st Lab under PR #104; its dedicated full-chain CI passed on Ubuntu 22.04.
- Selected Web scenario backlog: 21 planned variants remain.
- No Worker deployment or platform grading work is part of this build plan.
- A Lab may reuse one target image across several Challenges and Flags. A coherent composite from multiple real sources is allowed when dependencies and attack paths genuinely fit together.

## Next Lab portfolio

All five candidates are retained. This is a build sequence, not a competition where four must be discarded.

| Order | Lab | Primary Web learning | Additional path | Current status |
|---:|---|---|---|---|
| 1 | Race | Grav CMS discovery, password-reset workflow, Twig SSTI, information disclosure | SSH pivot, filesystem TOCTOU/FIFO root | Two Challenges validated; Web/User/Root Flags 1.1.0 passed CI; GHCR not published |
| 2 | Environment | Laravel environment/authentication handling, file upload validation | GPG, SSH, BASH_ENV root | Planned; upload CVE attribution requires source verification |
| 3 | Browsed | Browser extension security, browser-context SSRF, internal service access | Bash arithmetic injection, Python bytecode privesc | Planned; Chromium/Manifest V3 feasibility gate |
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

## Next Lab: Environment

**Next implementation candidate: Environment (HTB, Linux, Medium).** Keep the same one-Lab-at-a-time rule. Its official synopsis and public writeups suggest a strong dual-Challenge design sharing one Linux image:

- `Environment Web` — category `Web Security`; Laravel environment manipulation (CVE-2024-52301), management login, profile-image upload and PHP execution; one Web Flag at the Web execution boundary.
- `Environment` — category `Linux Privilege Escalation`; continue from the Web foothold through GPG key material, SSH user `hish`, and sudo `BASH_ENV` to Root; User/Root Flags.

**Research gates before implementation:**
1. Pin the exact Laravel 11.30.0 and PHP 8.2 runtime, and reproduce CVE-2024-52301 with the real `register_argc_argv`/Laravel argv behavior.
2. Resolve the upload vulnerability attribution from the actual Environment app and package lock. HTB's synopsis labels the upload issue `CVE-2024-2154` (likely a truncated/mistyped `CVE-2024-21546`); IppSec's walkthrough refers to `CVE-2025-27515`; other writeups describe a profile-image polyglot/trailing-dot upload. Do not choose an ID until the real controller, dependency and affected code path are inspected.
3. Reproduce the GPG keyring/backup and credential pivot without hardcoding a shell or fake SSH access.
4. Verify the exact sudoers `env_keep` entry and real `/usr/bin/systeminfo` behavior for `BASH_ENV` on the selected base OS.
5. Measure the full image before committing to the target; keep Nginx/PHP/Laravel and GPG/SSH/sudo dependencies minimal.
6. Generate Web/User/Root Flags through CI and validate both focused and integrated Challenge objectives against one image.

References: [HTB Environment](https://www.hackthebox.com/machines/environment), [IppSec walkthrough](https://www.youtube.com/watch?v=XUEr-CM3Y6Q), [0xJB writeup](https://01xjb.github.io/writeups/hackthebox/linux/medium/environment/).

## Later candidate research

Browsed: test real Manifest V3 extension loading and service-worker behavior using the existing Headless Chromium baseline; measure memory.  
Browsed: test real Manifest V3 extension loading and service-worker behavior using the existing Headless Chromium baseline; measure memory.  
Code: pin exact Flask/Python/SQLAlchemy dependencies and reproduce the SQLite/backup path.  
Interpreter: pin Mirth Connect 4.4.0, Java and the real local Flask path; measure footprint before implementation.

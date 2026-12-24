# Heal source and behavior lock

This file records the original machine's observable components and the behavior the reconstruction must preserve. It is not a walkthrough.

## Locked component baseline

| Component | Original baseline | Reconstruction |
|---|---|---|
| OS | Ubuntu 22.04 | Ubuntu 22.04 |
| Nginx | 1.18.0 | Jammy package |
| OpenSSH | 8.9p1 | Jammy package |
| Ruby | 3.3.5 | Exact Ruby release |
| Rails | 7.1.4 | Exact Rails release |
| SQLite | 3.45.2 | Vendored by the pinned Rails `sqlite3` gem 1.7.3 |
| PHP | 8.1 | Jammy PHP runtime for LimeSurvey |
| React | 18.3.1 / ReactDOM 18.3.1 | Exact versions pinned in package manifest |
| React Router | 6.24.1 | Exact version pinned in package manifest |
| React Scripts | 3.0.1 | Exact version pinned in package manifest |
| Axios | 1.7.2 | Exact version pinned in package manifest |
| LimeSurvey | 6.6.4 | Upstream release source |
| PostgreSQL | 14 series | Jammy package |
| Consul | 1.19.2 | Pinned official binary |

## Original service topology

- `heal.ttp`: React resume-builder frontend rooted at `/home/ralph/resume-builder`, served by React Scripts on loopback port 3000.
- `api.heal.ttp`: the independent `ResumeApi` Rails application is rooted at `/home/ralph/resume_api`, served by Puma on loopback port 3001; its SQLite database is under `storage/` and exports are under `private/exports/`, relative to that root.
- `take-survey.heal.ttp`: LimeSurvey 6.6.4 served by Nginx FastCGI and PHP 8.1-FPM from `/var/www/limesurvey`.
- Public ports: HTTP 80 and SSH 22.
- Internal services: PostgreSQL on loopback 5432 and Consul Agent API on loopback 8500.
- Original Consul catalog includes `Heal React APP`, `PostgreSQL`, `Ruby API service`, and `consul`. Separate process/listener evidence shows the React development server on loopback 3000, Puma/Rails on loopback 3001, and PostgreSQL on loopback 5432. The public evidence does not expose the original service-to-port tuples or registration mechanism. The reconstruction maps each service name to the corresponding observed process port and uses Consul agent service stanzas; that mapping is an evidence-based inference, not a verbatim capture of the original registrations.

## Intended player path

1. Register a normal resume-builder account and use the real resume export/download workflow.
2. Discover the authenticated file disclosure in the Rails download handler. The disclosed Rails SQLite database contains the Ralph account's bcrypt hash.
3. Audit the hash with a small, controlled password list. The recovered password is reused for the LimeSurvey administrator account.
4. LimeSurvey 6.6.4's built-in `Authdb` plugin is expected to be active in the default seed; service checks verify that state. On a fresh installation the first login request may initialize the plugin, so the acceptance client retries the same login URL once with the same cookie session before submitting credentials. It then verifies access to the real PluginManager. The original Heal writeup uses the `Y1LD1R1M-1337/Limesurvey-RCE` repository for its upload automation, but the uploaded archive's plugin metadata is taken from Olle Haerstedt's `MassAction` `config.xml`, modified to declare LimeSurvey `6.0` compatibility. The actual plugin name and runtime path are `MassAction` and `upload/plugins/MassAction/php-rev.php`. The acceptance fixture must therefore use the MassAction metadata (version `2.0.0`, author Olle Haerstedt, compatibility `6.0`) with a callback-only `php-rev.php` for CI. Do not confuse the exploit-script repository name `Y1LD1R1M` with the installed plugin name. The player-path test now uses `tests/fixtures/MassAction`, creates a `MassAction.zip`, verifies the installed plugin row under the `MassAction` name, and requests `/upload/plugins/MassAction/php-rev.php`. The fixture uses the original upstream MassAction 2.0.0 metadata (Olle Haerstedt, compatibility 6.0) and a callback-only PHP file for CI. The obsolete `Y1LD1R1M` fixture has been removed; the Y1LD1R1M repository remains a reference for the upload automation, not the installed plugin identity. The callback is a non-interactive test proof; the player-facing primitive remains direct PHP execution in the uploaded plugin directory.
5. Read the LimeSurvey application configuration and identify the database password. That password is reused by the local SSH account `ron`.
6. The original Root path registers a Consul service through `PUT /v1/agent/service/register` with `Check.Args` that changes `/bin/bash` to SUID, then uses `ron`'s SSH session to invoke Bash privileged mode and read the Root Flag. The service check runs as the root-owned Consul Agent; the check must reach `passing` even when its command has no stdout. The acceptance test must validate the SUID transition and the subsequent unprivileged-to-privileged Bash identity change, not read `/root/root.txt` directly through Consul. The legacy ACL default policy is allow; the `encrypt` value is a gossip-encryption key, not an ACL token.

## Accuracy constraints

- Resume export defaults to PNG through IMGKit (quality 50) with the Rails stylesheet; PDF export uses `wkhtmltopdf --proxy None --user-style-sheet` with the same stylesheet. Preserve `--proxy None`: it is part of the released machine's observable behavior and prevents treating PDF rendering as an unrestricted SSRF primitive.
- The Rails download weakness is an application-level path traversal/file disclosure, not a named Rails CVE.
- LimeSurvey's relevant path is authenticated plugin upload, installation, and activation through the real PluginManager, followed by a direct request to the uploaded PHP file below the installed plugin directory. Do not mislabel it as an unauthenticated vulnerability or claim CVE-2021-44967 affects 6.6.4.
- CVE-2021-41805 concerns a Consul Enterprise namespace ACL privilege escalation and is not the Consul Community Edition 1.19.2 script-check path used by this machine. The Root path is the exposed local Agent API plus `enable_script_checks` and the permissive default ACL policy.
- Do not substitute a custom PHP upload endpoint for LimeSurvey's real plugin manager.
- Preserve the real Consul 1.19.2 Agent API, legacy ACL datacenter/default-policy behavior, exposed gossip key, `service/register` endpoint, `Check.Args` execution, and service deregistration. Do not replace it with a mock API, direct `check/register` shortcut, scheduled shell script, or synthetic SUID shortcut.
- The player-path test now registers the original `malicious_service` request shape (no explicit service ID, `127.0.0.1:1234`, `Check.Args`, `Interval: 10s`), waits for the first scheduled check to reach `passing`, verifies Bash starts at 0755 and becomes 4755 through the Consul Agent check, and confirms `ron` retains real UID while Bash privileged mode obtains effective UID 0. The temporary service is deregistered after the check. Root Flag content is checked separately by `service_acceptance.py` as an out-of-band fixture-integrity assertion; it is no longer read directly through Consul. This separates the player-path privilege proof from the immutable flag-content check.
- The original Consul configuration uses `node_name = "heal-internal"`, `datacenter = "server1"`, and `acl_datacenter = "heal-server"`. The original process command includes `-node=consul-01`, which overrides the file-level node name; preserve both values and assert the Agent API effective `NodeName` is `consul-01`. Preserve the datacenter mismatch while validating the unauthenticated Agent API path; startup warnings about ACL token resolution are not, by themselves, proof that the original exploit path is broken.
- The original SQLite `users` schema has `fullname`, `username`, and `is_admin`; it also has a `token_blacklists` table. The reconstruction now uses those original fields, restores the blacklist table, and exposes logout with token invalidation.
- The original Rails database configuration exposes both `storage/development.sqlite3` and `storage/test.sqlite3`. Public evidence shows the development database contains the seeded Ralph account and the test database has the same schema but no user data; preserve both files and their distinct contents.
- Ruby 3.3.5 bundles REXML 3.3.6 separately; the Rails export controller requires `rexml/document`, so the reconstruction explicitly declares it. REXML 3.3.6 also depends on Ruby's bundled `strscan` 3.0.9; both versions are pinned in the Bundle lockfile.
- An observed original application-issued JWT uses HS256 with a payload containing only `user_id` (no `exp` claim). Preserve that claim shape rather than adding a new token lifetime.
- The original API runs in Rails Development: Rails 7.1.4 adds `/` to `rails/welcome#index` and exposes `/rails/info/*` only in that environment. Keep `config/routes.rb` without an explicit root route; do not replace the native welcome page with a custom controller.
- The container starts the existing IMGKit/`wkhtmltoimage` renderer under Xvfb so the original PNG-export code works without a physical display. This supplies the missing headless display dependency; it does not replace or emulate the renderer. The reconstruction now pins upstream IMGKit 1.6.3: the previous 1.6.2 pin called the removed `File.exists?` API and failed on Ruby 3.3 before invoking `wkhtmltoimage`, while 1.6.3 uses `File.exist?`.
- The original `storage/test.sqlite3` has the same migrated schema as `development.sqlite3` but no seeded rows. The entrypoint migrates the test database without running the Ralph seed.
- Original process and Nginx evidence place React Scripts on loopback port 3000 and Puma on loopback port 3001. The current reconstruction's upstream ports have been aligned to that mapping.
- The original React bundle uses React/ReactDOM 18.3.1, React Router 6.24.1, React Scripts 3.0.1, and Axios 1.7.2. These dependency versions are pinned in both the package manifest and the generated lockfile. Its source map identifies `App`, `Error`, `Home`, `Profile`, `ResumeForm`, and `TakeSurvey`; the frontend restores those pages, React Router navigation, API-backed profile/resume loading, and logout. No original source repository for the Fast Resume Builder was located; the frontend is reconstructed from the recovered bundle/source paths and independent public observations.
- The User account is `ron`; the Rails/LimeSurvey administrator is `ralph`. The LimeSurvey PostgreSQL password is exactly `AdmiDi0_pA$$w0rd`, matching the password reused by `ron`. The captured LimeSurvey session cookie name is `LS-ZNIDJBOXUNKXWTIP`, with CSRF cookie `YII_CSRF_TOKEN`; the reconstruction preserves those names.
- The original survey ID is `552933`, titled `Make PDF & PNG export better?`. It contains one anonymous display-only question: `What features can we add more to make the webapp more usable by its users?`; public writeups describe no input box and show differing navigation labels (`Next` in the Purplestorm screenshot, `Submit` in the OXDF walkthrough). Run #188 showed the reconstruction's title and question are correct and renders `Submit`, which is consistent with at least one independent writeup. Treat the button label as a source-observation variance, not a confirmed defect; do not add synthetic groups solely to force `Next`. The browser acceptance must read the title from `document.title` and the question from the body. The authenticated frontend redirects to `/resume`; its Survey navigation opens `/survey`, which immediately redirects to `take-survey.heal.ttp/index.php/552933?lang=en`.
- The original HTB machine has User and Root Flags. TryToPwn adds a separate Web checkpoint at the `www-data` PHP-execution stage; this Web Flag is a platform addition, not an original HTB Flag.
- The `MassAction` acceptance fixture is test-only and is not copied into the runtime image. Its `config.xml` is copied from the public upstream package (version `2.0.0`, author Olle Haerstedt, compatibility `6.0`); its `php-rev.php` is a callback-only proof for CI. The attack-chain test and CI diagnostics now use the actual `MassAction` plugin identity; the obsolete `Y1LD1R1M` fixture has been removed. CI verifies direct PHP file execution through an external callback, including the effective OS identity, Web checkpoint, and readable LimeSurvey configuration. This is a non-interactive execution proof, not a claim that CI uses the original reverse-shell payload.
- Each Challenge starts from a fresh copy of the same single-container Lab and accumulates all earlier Flags.

## Latest acceptance evidence

- 2026-12-24: GitHub Actions Heal E2E Run [#199](https://github.com/10010100111000/AttackBoxModule/actions/runs/51515297560) completed successfully on commit `c7cf12a3514f7a44b32151e8a7d106d835ae597b`. The run built the single-container image, started a fresh target, passed health and service/version/Flag-placement checks, completed the Web → SSH User → Consul → SUID Bash effective-UID-0 player path, and passed the Chromium resume-builder/export/logout/original-survey workflow. Root Flag content was separately verified against the immutable release manifest as an out-of-band fixture-integrity check; the player-path proof independently verified the privilege transition.

## Source references

- https://writeups.csirt.muni.cz/content/htb/Machines/Heal/writeup/
- https://github.com/0xh7ml/htb-wiki/blob/38e5d0d0abc6bf85a52586b4221219b0e4b4eb2b/raw/htb-heal.md
- https://github.com/gunzf0x/pentesting/blob/ff5fd98377d65c8a0b078a017286af974879bb5f/content/posts/Heal.md
- https://github.com/sparklemotion/sqlite3-ruby/blob/0f9d5434484af16abf51d368a35173a674cc780e/CHANGELOG.md
- https://blog.ryuki.dev/ctf/htb/machines/heal
- https://github.com/Y1LD1R1M-1337/Limesurvey-RCE (original upload automation; its repository name is not the installed plugin name)
- https://github.com/olleharstedt/MassAction/blob/8833d922f387b7a9b4748910c0dccf1d9ffe7791/config.xml (actual Heal plugin metadata, compatibility 6.0)
- https://github.com/N4s1rl1/Limesurvey-6.6.4-RCE (alternative 6.6.4-specific PoC, not the plugin package used in the original Heal writeup)
- https://github.com/NasrallahBaadi/nasrallahbaadi.github.io/blob/2711d5dd35e1a08c27fc0ddf65812225138fed70/_posts/2025-05-17-HTB-Heal.md (original Heal writeup documenting the Y1LD1R1M compatibility update)
- https://github.com/owalid/consul-rce
- https://github.com/LimeSurvey/LimeSurvey/tree/6.6.4%2B240923
- https://developer.hashicorp.com/consul/docs/agent/config/cli-flags#_enable_script_checks

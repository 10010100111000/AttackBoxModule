# Usage — Laravel password recovery SQLi and admin upload reconstruction

**Status:** independent full-chain lab CI passed on 2026-11-24 ([evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/45386437038)). Production release remains blocked pending actual platform deployment and isolation checks. This is an independent training reconstruction, not the original HTB source or image.

## Normal Daily Blogs business functionality

The earlier reconstruction only implemented Login, Register and Forgot Password on the public hostname. Despite advertising itself as Daily Blogs, it had **no readable posts, article pages, searchable content or member community**; the public navigation also linked every visitor directly to the separate administration vhost. That reduced nearly all meaningful interaction to the eventual attack entry point.

The public site now uses genuine MySQL `blog_posts` and `blog_comments` tables created by a Laravel migration and populated through a regular seeder. Four ordinary authored articles are stored as database rows and can be searched, opened and discussed. Registered members can sign in, submit comments that persist in MySQL and appear to other readers, and browse their own comment history in the member dashboard. Public navigation links to the working blog, sign-in and member routes, not a direct admin-vhost shortcut. The original login/registration flow uses the same Laravel user records.

**Vulnerability contract:** The original `POST /forget-password` still uses the same unsafe MySQL query and true/false response strings. The real Laravel-admin, vulnerable avatar upload, bcrypt administrator record, SSH/Monit/p7zip privileges, baked Flag manifests and Challenge answers are unchanged. Independent PR acceptance exercises normal HTTP blog browsing, search, registration, authenticated comments, cross-visitor persistence, logout and the original non-exploit password recovery responses; there are no synthetic vulnerability endpoints.

## Learning goals

- `sqli.boolean-blind`: infer data from true/false responses in a normal Laravel password-recovery flow.
- `sqli.time-blind`: demonstrate a real MySQL `SLEEP()` timing oracle separately from the boolean oracle.
- `sqli.db-enumeration`: extract the Laravel-admin account hash from the same MySQL database.
- `file_upload.unrestricted-upload`: exploit the actual vulnerable Laravel-admin Image field and PHP handling.
- Linux foothold and credential reuse: obtain the real `dash` shell, inspect Monit configuration, authenticate as `xander`.
- Root objective: use the genuine p7zip 16.02 `@listfile` behavior through a sudo rule to read the protected Root Flag.

## Training fidelity and documented differences

The original Usage application source was not published. The main Laravel application routes and UI in this reconstruction are therefore **independently rebuilt from public writeups and observed request shapes**, not represented as the original source. The vulnerable query uses the real Laravel 10.18.0 framework and genuine MySQL 8.0; it is not a mock SQL parser or a payload-matching endpoint.

- Main stack: Laravel Framework 10.18.0, PHP 8.1, MySQL Community Server 8.0.46.
- Admin stack: actual `encore/laravel-admin` 1.8.19 package, pinned to the affected release. The package source's internal `Admin::VERSION` string may report 1.8.17; the Composer package version is the pinned 1.8.19 release. Do not confuse the UI's constant with the package release metadata.
- The public HTB writeups disagree on the Laravel-admin version label (1.8.17 / 1.8.19); the package vulnerability advisory identifies versions through 1.8.19 as affected. The implementation uses 1.8.19 and tests its actual upload field.
- The original HTB private `usage_management` helper is not available. The Root-stage adaptation therefore uses the **real p7zip 16.02 binary directly**, with a deliberately unsafe sudo command that preserves the same wildcard-to-`@listfile` parsing primitive. This is an explicitly documented reconstruction difference, not a claim that the original private helper was recovered.
- Monit, SSH, PHP-FPM, nginx and MySQL are real processes inside one Docker target. MySQL listens only on loopback. No Docker socket, host mount, privileged mode, or host-root access is used.

## Original evidence

- HTB Usage: https://www.hackthebox.com/machines/usage
- IppSec walkthrough: https://www.youtube.com/watch?v=cx9Da-PoXG4
- Independent writeup: https://www.cipherbuu.net/posts/Usage-Walkthrough/
- Independent writeup: https://www.brunorochamoura.com/posts/usage/
- Laravel-admin advisory / CVE-2023-24249: https://github.com/advisories/GHSA-58rr-37rr-r6h5
- Vulnerable Laravel-admin source commit: https://github.com/z-song/laravel-admin/commit/6c292ebb5efa886fa4776d86e975180608505946

## Reusable Challenges

This Lab is shared by four learner-facing Challenges; they all use the same versioned Usage image, but each Challenge must be independently completable from a fresh target instance:

- [Usage](../../challenges/usage/Usage.md): integrated User and Root path.
- [Blind Recovery](../../challenges/11-usage/blind-recovery.md): focused boolean/time blind SQLi objective.
- [Admin Avatar Upload](../../challenges/usage-admin-avatar-upload/admin-avatar-upload.md): focused Laravel-admin upload objective.
- [7za Listfile](../../challenges/usage-7za-listfile/7za-listfile.md): focused xander-to-root privilege objective.

The focused Admin Avatar Upload and 7za Listfile Challenges reuse the integrated Lab's User and Root Flags. Blind Recovery has its own Flag in the genuine Laravel-admin admin_users.remember_token field, which the player extracts through the vulnerable password-recovery SQLi. Admin Avatar Upload starts at the public site and repeats the recovery/admin authentication path; 7za Listfile starts at the public site and repeats the full foothold and account transition before the root-stage operation. Neither requires completion state, a session or an SSH connection from another Challenge.

Detailed discovery-led solution: [writeup.md](writeup.md).

## Player discovery path

1. Add the target IP to `/etc/hosts` as `usage.trytopwn.test` and `admin.usage.trytopwn.test`.
2. Browse the normal Daily Blogs site; register a normal user.
3. Discover the password recovery form and submit an email address.
4. Compare true/false responses and use the real `POST /forget-password` `email` parameter for blind extraction. The form has Laravel's genuine CSRF token.
5. Extract and crack the `admin_users.password` bcrypt hash.
6. Visit `http://admin.usage.trytopwn.test/auth/login` and authenticate to the actual Laravel-admin package.
7. Use the built-in `/auth/setting` avatar Image field. The vulnerable upstream package accepts the image/PHP polyglot under the original filename and stores it below the public uploads directory.
8. Obtain a shell as the real `dash` PHP-FPM user, retrieve its SSH key and User Flag.
9. Read `/home/dash/.monitrc`; the Monit password is reused by the real `xander` system account.
10. Use SSH as xander and investigate the allowed sudo 7za command. The actual p7zip 16.02 listfile behavior can disclose `/root/root.txt`.

## Single-container layout

One Docker image runs:
- MySQL Community Server 8.0.46 (127.0.0.1 only)
- Laravel 10.18.0 + PHP-FPM 8.1
- Laravel-admin 1.8.19
- nginx
- OpenSSH
- Monit
- p7zip 16.02

The app database is `usage_blog`. It contains the normal Laravel `users` table and Laravel-admin's `admin_users` table. The SQLi DB account is a real MySQL user restricted to the local database. The player does not receive database credentials through the challenge UI.

## Build and isolated run

From repository root:

```sh
# Generate/reuse the versioned release first, then build the baked image.
python3 scripts/generate_usage_release.py --version 0.1.0
docker build -f labs/usage/Dockerfile -t ttp-usage:dev labs/usage
docker network create --internal usage-lab
docker run -d --name usage-target --network usage-lab \
  --network-alias usage.trytopwn.test --network-alias admin.usage.trytopwn.test \
  --memory 768m --cpus 1 --pids-limit 256 \
  ttp-usage:dev
docker inspect -f '{{.State.Health.Status}}' usage-target
```

Do not publish ports publicly. The platform's private target network should provide the two hostnames to the player's AttackBox. MySQL and Monit remain loopback-only.

## Versioned Flags and reset

Usage uses the CI-baked release model; Worker does not inject Flag environment variables.

Each release Manifest contains three distinct values:
- database_flag: seeded into the real Laravel-admin admin_users.remember_token column. The Blind Recovery Challenge obtains it through the public boolean/time SQLi oracle.
- user_flag: copied to /home/dash/user.txt for the actual Web foothold / Linux user stage.
- root_flag: copied to /root/root.txt for the real p7zip sudo privilege-escalation stage.

The same versioned values are synchronized to the integrated Usage Challenge, Blind Recovery, Admin Avatar Upload and 7za Listfile Challenge answers. The Dockerfile copies the three seed files into the image. Container startup imports the database seed and initializes the two filesystem objectives; it never generates or rotates Flags. Rebuilding the same release version preserves the values. A new release version may generate a new set and updates the Challenge answers in the same release workflow.

No data volume is declared. Deleting and recreating a container from the same image resets the database and filesystem to the same release's baked seed values. This is version-level static Flag behavior, not per-instance dynamic rotation.

## CI acceptance

The independent attacker container must prove:
1. normal registration and password recovery work;
2. boolean true/false responses differ;
3. a MySQL `SLEEP()` condition produces a measurable timing difference;
4. the exact release Flag is extracted from the native `admin_users.remember_token` column through blind SQLi;
5. the actual bcrypt hash is extracted through blind SQLi and cracked offline;
6. the actual Laravel-admin login and profile upload route accepts the polyglot;
7. the uploaded PHP file executes as `dash`;
8. the SSH private key is obtained through that shell and used to log in as dash;
9. the Monit credential is reused for xander;
10. real sudo p7zip 16.02 `@listfile` behavior discloses the protected Root Flag;
11. the exact User and Root Flags are retrieved from the same image release and match its version Manifest and Challenge answers.

The audit-branch workflow `.github/workflows/usage-e2e.yml` builds one target image and runs Blind Recovery, Admin Avatar Upload, the integrated Usage Challenge, and 7za Listfile against four separately created fresh target instances. The normal blog/member workflow is checked independently. Acceptance requires real components, genuine vulnerability behavior and a verified end-to-end learning path, not identical private source code. A passing lab CI does not prove the real Worker deployment or platform answer configuration. Keep `.release-blocked` until those are separately checked.


## Fixed-version dependency advisory exceptions

The training target pins Laravel Framework 10.18.0 and Laravel-admin 1.8.19 to preserve the historical vulnerable application behavior. Composer advisory blocking stays enabled. The explicitly listed PKSA IDs in composer.json permit dependency resolution for those historical training components; they are not security fixes and must not be interpreted as a claim that Laravel 10.18.0 is safe.

The original allowlist includes the 22 additional Laravel advisory IDs reported by merge-gate CI and 3 Carbon 2.x advisory IDs exposed by dependency resolution. The current Packagist feed also reports nine Laravel Framework advisories for the pinned 10.18.0 version: `PKSA-8xww-thk8-8pd2`, `PKSA-72qz-99bg-gc1h`, `PKSA-9k58-88tz-n56v`, `PKSA-t3j2-z489-s8s7`, `PKSA-3hwq-8887-7jyg`, `PKSA-5dj2-fd25-jhbd`, `PKSA-wc5q-4dzj-9kcd`, `PKSA-xdzw-wz88-g4fr` and `PKSA-h3t8-9js4-fnmt`. These advisory IDs were verified against the published package/version ranges; their presence is expected for this intentionally historical framework pin. They are explicitly added to the dependency-resolution exception list so Composer can reproduce the lab. The target must remain isolated and must not be deployed as a production application.

Laravel 10.18.0 requires the Carbon 2.x dependency line. Package/version pins, package integrity checks and TLS verification remain in effect. Unlisted advisories continue to block resolution. Exceptions preserve the intended historical training target; they do not establish that the framework is patched or that every advisory's exploit preconditions are present in this application's code.

## Project lab hostnames

The reconstructed target uses `usage.trytopwn.test` and its separately discovered administration vhost. Nginx routing/default redirects, Laravel domain routes and APP_URL, seeded member addresses, health checks, network aliases and normal-business checks use the same reserved test namespace. Challenge setup supplies only the public entry point; the administration hostname remains an in-Lab discovery. Public navigation does not add an admin link.

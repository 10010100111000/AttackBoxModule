# PermX

A single-container Ubuntu 22.04 reconstruction of the HTB PermX machine for progressive Web, User and Root training Challenges.

## Scope

- Apache 2.4 with mod_php 8.1 serving two name-based sites on port 80 plus a catch-all redirect.
- OpenSSH with a single password-authenticated local account (`mtz`) and a sudo rule for `/opt/acl.sh`.
- MariaDB listening only on `127.0.0.1` (not published to the player network).
- Static corporate website at `permx.trytopwn.test` / `www.permx.trytopwn.test`.
- Chamilo 1.11.24 Online Campus portal at `lms.permx.trytopwn.test`, including the unmodified upstream `main/inc/lib/javascript/bigupload/inc/bigUpload.php` component with its unauthenticated `post-unsupported` upload path.
- Configuration disclosure at `/var/www/chamilo/app/config/configuration.php` (root:www-data 0640), whose database password is reused as the `mtz` SSH password.
- `/opt/acl.sh` executes `setfacl` through sudo. It validates three arguments and restricts the target string to `/home/mtz/*` without `..`, but follows symbolic links when `[ -f "$target" ]` and `setfacl` run. A symbolic link in `/home/mtz` can therefore grant `mtz` write access to a root-owned file such as `/etc/sudoers`.
- A cron cleanup job restores `/etc/passwd`, `/etc/shadow`, `/etc/sudoers`, `/etc/crontab` and `/etc/cron.d/permx-cleanup` from `/root/backup`, removes ACLs from those files and `/root/root.txt`, and removes recently created symbolic links under `/home/mtz` other than `user.txt`.

Three versioned Flags are embedded in business objects:

| Flag key | Location | Ownership / mode |
|---|---|---|
| `www_data` | `/var/www/.private/service.flag` | `www-data:www-data 0400` |
| `user` | `/home/mtz/user.txt` | `root:mtz 0440` |
| `root` | `/root/root.txt` | `root:root 0600` |

The target runs as one container. MariaDB binds to loopback only; port 3306 is not exposed. Flag values are injected at image build time from read-only BuildKit bind mounts and are pinned by `flags/releases/0.1.0.json`.

## Normal business route review

| Site / route | Normal behavior | Verification |
|---|---|---|
| `http://<IP>/` (unmatched Host) | 302 redirect to `http://permx.trytopwn.test/` | External business check |
| Static site `/`, `/about.html`, `/courses.html`, `/team.html`, `/testimonials.html`, `/contact.html` | Public marketing pages and local CSS/JS/SVG assets | External business check and desktop browser |
| Static site unknown path | Styled 404 page | External business check |
| LMS `/` | Student home, login form, enrolled courses after login, catalogue snapshot | External business check and desktop browser |
| LMS `/login.php`, `/logout.php` | Credential verification against seeded users and session lifecycle | External business check and browser |
| LMS `/courses.php`, `/course.php?id=<n>` | Published catalogue, course details, announcements, documents and optional enrolment | External business check |
| LMS `/search.php?q=<term>` | Read-only search across courses, announcements and documents | External business check |
| LMS `/documentation/changelog.html` | Platform version and changelog page | External business check |
| LMS `/README.md` | Upstream Chamilo 1.11.24 README | External business check |

The normal portal and static site remain fully functional. The vulnerable BigUpload endpoint is retained as the intended Web entry boundary and is not linked as a normal navigation feature.

## Progressive Challenge path

- **PermX Web** (`challenges/permx-web/`): start from the supplied HTTP entry, identify the virtual hosts, reach the Chamilo portal, locate the exposed upload endpoint and obtain the `www_data` Flag from the service account.
- **PermX User** (`challenges/permx-user/`): starts with basic target environment discovery, repeats the full Web path, recovers the Chamilo configuration credential and reuses it over SSH as `mtz` to read the User Flag.
- **PermX Root** (`challenges/permx-root/`): starts with basic environment discovery, repeats the Web and SSH path, abuses the sudo `acl.sh` helper through a symbolic link to gain root and read the Root Flag. The cleanup timer is part of the target behavior; if it runs during exploitation, retry inside the next window.

Each Challenge includes factual knowledge Quizzes alongside its Flag Quiz. Only the Web Challenge lists the initial HTTP entry; deeper Challenges require the learner to begin from environment discovery.

## Build and run

```bash
docker build -t trytopwn/permx:dev -f labs/permx/Dockerfile labs/permx
docker run --rm -p 8080:80 -p 2222:22 trytopwn/permx:dev
```

Browse to `http://127.0.0.1:8080/`; the default virtual host redirects to the training domain. Use an explicit `Host` header or local hosts entry for `permx.trytopwn.test`, `www.permx.trytopwn.test` and `lms.permx.trytopwn.test` when testing locally.

The first start on an empty volume runs MariaDB initialisation and the idempotent schema/seed script in `/opt/permx/scripts/init_db.php`. Subsequent starts and container restarts keep existing account, course, announcement and document rows and do not duplicate seed data.

## Validation evidence

Detailed source facts and build constraints are recorded in [SOURCE-LOCK.md](SOURCE-LOCK.md). CI evidence URLs and measured package versions are filled in after the independent PR workflow completes.

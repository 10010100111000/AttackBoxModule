# Environment Lab

**Status:** PR #105 merged on 2026-12-01. The versioned Flag release and main-branch image workflow succeeded; `environment-latest` was published in [Actions run #46997026401](https://github.com/10010100111000/AttackBoxModule/actions/runs/46997026401). The full single-target Web → GPG → SSH → BASH_ENV attack-chain E2E passed in [CI run #46680975483](https://github.com/10010100111000/AttackBoxModule/actions/runs/46680975483). The target image is 212,852,620 bytes (203.0 MiB); E2E measured 65.5 MiB target memory and 66 PIDs. The TryToPwn reproduction pins real UniSharp Laravel Filemanager v2.8.1; the exact original HTB package patch is not independently confirmed.

## Implemented Challenge split

One Linux target image is reused by two Challenges:

- `Environment Web` — Web Security; one Web Flag at the www-data execution stage.
- `Environment` — Linux Privilege Escalation; the full progressive path and all three Flags: Web, SSH User, Root.

The full Challenge submits the Web Flag first, then the User Flag after SSH login as `hish`, and finally the Root Flag after the BASH_ENV escalation.

After merge to `main`, the existing `lab-images.yml` workflow automatically builds and publishes the tested target image as `environment-latest`, an immutable commit-SHA tag, and the versioned tag from the release manifest. Publication is gated by manifest/image-seed/Challenge-answer consistency, container smoke checks and the dedicated full-chain E2E.

## Normal Environment Initiative business functionality

The previous public newsletter form submitted to `POST /mailing`, which returned a raw JSON message and did **not save the supplied email anywhere**. Visitors received no in-page confirmation, and the advertised subscription was not implemented. This fix reuses the actual Laravel 11 application and existing per-instance SQLite database: the image initialization script creates a unique `mailing_subscribers` table, and the controller now validates and stores opt-ins with an idempotent insert, then redirects the user to a real HTML confirmation. Repeated addresses receive a distinct “already subscribed” message and invalid addresses receive native Laravel form validation feedback. No external email is claimed to be delivered: subscriptions are local, and the page states that an email delivery provider is not connected.

The vulnerable pre-production Laravel authentication path, real UniSharp Laravel Filemanager upload controller, GPG/SSH privileges, systeminfo/BASH_ENV behavior, release manifests and all Challenge answers are untouched. The existing single-instance CI acceptance now checks ordinary newsletter submissions and deduplication over HTTP before exercising the original three-stage Flag path; the native image health check also verifies the public form exists.

## Current research baseline

See [source-lock.json](source-lock.json) for the evidence status of the target components and vulnerabilities, and [ENVIRONMENT_LAB_PLAN.md](../../docs/ENVIRONMENT_LAB_PLAN.md) for the reconstruction plan.

The public application shell is reconstructed from the observed Environment landing page, login flow and management routes; it is not presented as the original source tree. The upload endpoint invokes the actual UniSharp `UploadController` and its real validator/storage code, not a hand-written upload imitation. `app/composer.lock` pins the complete dependency graph; the Docker build uses `composer install`, not a fresh dependency resolution. Composer advisory exceptions are limited to the exact intentionally vulnerable Laravel and UniSharp package releases. The original User Flag is reported readable by www-data; the agreed reproduction deliberately changes only its permissions to `hish:hish 0600` so that the SSH stage has a distinct Flag submission. This deviation must remain documented. The Hish SSH password is generated randomly in the intermediate build stage, used to seed the database and encrypted into the GPG vault; no plaintext credential is stored in the tracked source or final runtime image.

## Acceptance record

The successful dedicated E2E uses one clean Environment target and one disposable non-root attacker. It confirms:

1. Laravel `--env=preprod` authentication bypass with the real application session.
2. Real UniSharp v2.8.1 upload route, PNG/PHP polyglot and trailing-dot filename normalization.
3. PHP execution as www-data and exact Web Flag retrieval.
4. GPG keyring/vault recovery and decryption of the real generated Hish credential.
5. OpenSSH authentication as hish and exact User Flag retrieval.
6. Sudo-preserved `BASH_ENV` execution through the real `/usr/bin/systeminfo` and exact Root Flag retrieval.

The same run validates the release manifest, image seeds and both Challenge answer sets. The attacker is UID 65534, temporary and never included in the published target image. Worker deployment and platform grading remain outside this repository-side acceptance.


## Profile picture workflow (2026-12-03)

The authenticated profile page previously sent an image to the real UniSharp upload controller but only printed the returned URL; it never saved an avatar reference or displayed the uploaded image. The users table now has a nullable `avatar_path`, and the profile controller accepts only an image that already exists under the local public filemanager storage, checks its real path remains within that storage root and validates its detected image MIME. The profile page saves the returned path for the current authenticated user and displays the persistent avatar on subsequent visits. The original UniSharp upload route, filename normalization and vulnerable trailing-dot PHP upload behavior are unchanged. The independent acceptance first verifies a normal PNG avatar upload, persistence and rendering, then continues with the original polyglot upload and three-stage Flag chain.

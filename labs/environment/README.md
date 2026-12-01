# Environment Lab

**Status:** Initial Laravel application and target image implementation are in place. Docker build, startup, healthcheck and the non-exploit UniSharp filename-parser smoke passed in CI run 46662149794. The runtime image is 212,846,459 bytes (202.99 MiB) and used 60.16 MiB in the smoke container. The full player attack chain remains unverified and the exact original UniSharp patch version remains unknown.

## Planned Challenge split

One eventual Linux target image will be reused by two Challenges:

- `Environment Web` — Web Security; one Web Flag at the www-data execution stage.
- `Environment` — Linux Privilege Escalation; the full progressive path and all three Flags: Web, SSH User, Root.

The full Challenge submits the Web Flag first, then the User Flag after SSH login as `hish`, and finally the Root Flag after the BASH_ENV escalation.

After merge to `main`, the existing `lab-images.yml` workflow automatically builds and publishes the tested image as `environment-latest`, an immutable commit-SHA tag, and the versioned tag from the release manifest (currently `environment-v1.0.0`). Publication occurs only after the manifest, image seeds and both Challenge answer sets pass validation and the container smoke checks succeed.

## Current research baseline

See [source-lock.json](source-lock.json) for the evidence status of the target components and vulnerabilities, and [ENVIRONMENT_LAB_PLAN.md](../../docs/ENVIRONMENT_LAB_PLAN.md) for the reconstruction plan.

The public application shell is reconstructed from the observed Environment landing page, login flow and management routes; it is not presented as the original source tree. The upload endpoint invokes the actual UniSharp `UploadController` and its real validator/storage code, not a hand-written upload imitation. `app/composer.lock` pins the complete dependency graph; the Docker build uses `composer install`, not a fresh dependency resolution. Composer advisory exceptions are limited to the exact intentionally vulnerable Laravel and UniSharp package releases. The original User Flag is reported readable by www-data; the agreed reproduction deliberately changes only its permissions to `hish:hish 0600` so that the SSH stage has a distinct Flag submission. This deviation must remain documented. The Hish SSH password is generated randomly in the intermediate build stage, used to seed the database and encrypted into the GPG vault; no plaintext credential is stored in the tracked source or final runtime image.

## Next implementation gate

1. Manually reproduce the Laravel environment switch using the observed login request and literal `remember=False` field.
2. Manually verify the real UniSharp upload request, server-detected MIME, trailing-dot filename, stored path and PHP-FPM execution.
3. Verify the GPG keyring can be read from the www-data foothold, decrypt the vault as a development check, and confirm SSH login as hish.
4. Verify the sudoers environment preservation and BASH_ENV execution through the real `/usr/bin/systeminfo` script.
5. Keep CI limited to build, startup, health, service ports, package versions, parser smoke, file/permission and Flag consistency checks; do not add a full offensive attack-chain CI worker.

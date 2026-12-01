# Environment Lab

**Status:** Research and Challenge design only. Runtime implementation is intentionally on hold until the exact vulnerable application components, dependency versions and request behavior are verified from source evidence.

## Planned Challenge split

One eventual Linux target image will be reused by two Challenges:

- `Environment Web` — Web Security; one Web Flag at the www-data execution stage.
- `Environment` — Linux Privilege Escalation; the full progressive path and all three Flags: Web, SSH User, Root.

The full Challenge submits the Web Flag first, then the User Flag after SSH login as `hish`, and finally the Root Flag after the BASH_ENV escalation.

## Current research baseline

See [source-lock.json](source-lock.json) for the evidence status of the target components and vulnerabilities, and [ENVIRONMENT_LAB_PLAN.md](../../docs/ENVIRONMENT_LAB_PLAN.md) for the reconstruction plan.

No application UI, upload handler, Dockerfile or production image should be authored from guesses. The original User Flag is reported readable by www-data; the agreed reproduction will deliberately change only its permissions to `hish:hish 0600` so that the SSH stage has a distinct Flag submission. This deviation must remain documented.

## Next implementation gate

1. Verify the actual Laravel login controller and preprod branch.
2. Verify the exact UniSharp Laravel Filemanager package version and upload route used by the target.
3. Reproduce the two vulnerable behaviors against the real affected upstream components.
4. Only then reconstruct the application shell and Docker image.

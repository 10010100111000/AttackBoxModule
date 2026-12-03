# HTB Health — implementation

**Status:** implementation started; source verification and application reconstruction are in progress. This is not a completed Lab and no Challenge is open yet.

## Scope

- Source machine: HTB Health (Linux, Medium).
- Reference writeup: https://0xdf.gitlab.io/2022/08/20/htb-health.html
- One Linux Docker target; related application and internal services remain on the same target.
- Worker deployment, platform grading, Windows targets and unrelated Lab changes are out of scope.

## Evidence-first gates

1. Verify the exact HTTP Monitoring Tool source/revision and framework/dependency versions.
2. Verify the Gogs version and vulnerable code path from source; do not rely on version labels alone.
3. Confirm the MySQL, SQLite, SSH and scheduled-task relationships against independent sources.
4. Reproduce normal application pages and real monitor/webhook CRUD, execution, persistence, validation and error handling before enabling exploit paths.
5. Reproduce genuine internal services and the original SSRF-to-internal-service relationship; no simulated API or fake vulnerability.
6. Derive Challenge and Flag boundaries from independently useful, real security boundaries. Generate immutable versioned Flags in CI and synchronize image state and all quiz answers.
7. Build and start one target image; verify health, ports, image size, runtime resources and normal business flows.
8. Run independent unprivileged player-side E2E for every distinct open Flag stage. No docker exec, target filesystem mounts, direct database reads or test-only backdoors as substitutes.
9. Generate the Lab writeup master and derived Challenge writeups; update curriculum, inventory and CI paths.
10. Do not merge until engineering checks and all open-stage exploit E2E checks pass.

## Current uncertainty

The previously recorded chain (webhook/SSRF → internal Gogs → SQL injection → credential/SSH → local database or file access) is a research hypothesis. Confirm the exact request flow, component versions, credentials and privilege boundary from the original writeup and source before implementation. Do not build a guessed or simplified substitute.

# HTB Codify — single-container Linux Lab

**Status: implementation in progress.** The target is being rebuilt and checked in one dedicated branch. Build and ordinary HTTP/SSH checks have not yet passed together; do not treat this as a completed or published Lab.

## Source and fidelity

- Official machine: [HTB Codify](https://www.hackthebox.com/machines/codify), Linux / Easy, released 2023-11-04.
- Primary technical reference: [0xdf — HTB Codify](https://0xdf.gitlab.io/2024/04/06/htb-codify.html). It documents the original exposed pages, service headers, application identities, the inactive Contact application and SQLite database, the exact sudo backup-script behavior, and the intended process-argument disclosure path.
- Official vulnerability reference: [vm2 GHSA-ch3r-j5x3-6q2m / CVE-2023-30547](https://github.com/patriksimek/vm2/security/advisories/GHSA-ch3r-j5x3-6q2m). vm2 versions through 3.9.16 are affected; 3.9.17 is patched.
- The original Codify application source is not published as a complete upstream repository. The Express UI and ordinary business routes are reconstructed from public observations. The vulnerable runtime uses the real upstream vm2 3.9.16 package; the CVE handler is not reimplemented or simulated.
- 0xdf documents four vm2 CVEs that work against 3.9.16. This Lab uses CVE-2023-30547 as its canonical acceptance path; the other CVEs are not separate Flag stages.
- The original Contact Express application was not running on the target. Its source and SQLite database were present under `/var/www/contact`; this reconstruction preserves the inactive source/database artifact rather than exposing a new public service.

## One-target topology

```
One Debian 12-slim Docker target
  TCP/80    Apache reverse proxy -> Express on TCP/3000
  TCP/3000  Express / Node.js JavaScript editor
  TCP/22    OpenSSH -> joshua
  TCP/3306  Internal MariaDB (not published by Docker)
  files     /var/www/contact/tickets.db and inactive Contact source
```

No privileged container, Docker socket, host namespace sharing, nested container, or container escape is part of this Lab. The vm2 escape reaches only the unprivileged `svc` process inside the target container. The database listener is internal to the target; Docker publishes only the intended player-facing ports.

The original target exposed `codify.htb`. TryToPwn uses `codify.test` instead; the Challenge explains the required hosts mapping. The public and direct Express entry points remain ports 80 and 3000.

## Player path and Flag boundaries

1. **Web foothold / User:** explore the real editor UI, execute untrusted JavaScript in vm2 3.9.16, escape the sandbox as `svc`, inspect the inactive Contact source/database, recover the bcrypt hash, crack it, authenticate to SSH as `joshua`, and retrieve the User Flag.
2. **Linux privilege escalation / Root:** inspect the sudo-authorized `/opt/scripts/mysql-backup.sh`; its unquoted Bash pattern comparison accepts a glob, and the backup client exposes the root database password in its process arguments. Observe that argument as `joshua`, reuse the password for the local root account, and retrieve the Root Flag.

There are two real Flag boundaries only: `joshua` User and system Root. The intermediate `svc` foothold does not receive an artificial Flag.

## Ordinary application routes

| Page / action | Route | Intended normal behavior | Verification |
|---|---|---|---|
| Home | GET / | Explain the online JavaScript playground and navigate to About / Limitations / Editor | PENDING |
| About | GET /about | Describe the service and identify the pinned vm2 release | PENDING |
| Limitations | GET /limitations | Explain the supported Node.js module allowlist and blocked modules | PENDING |
| Editor | GET /editor | Accept ordinary JavaScript and display execution output | PENDING |
| Run code | POST /run (reconstructed route) | Execute submitted code through the real vm2 3.9.16 runtime and return output/errors | PENDING |
| Static assets | /style.css and /editor.js | Serve local page styling and browser code | PENDING |

Normal code execution, allowed-module imports, blocked-module errors, invalid input, timeout handling, and all visible navigation must be checked before Challenge finalization.

## Inactive Contact application and SQLite artifact

The original filesystem contained `/var/www/contact/index.js`, `package.json`, templates and `tickets.db`, but the application was not listening on its documented port 3001 and was not configured in Apache/PM2. The database contained `tickets` and `users`; the latter held the `joshua` bcrypt hash. The reconstruction preserves the inactive nature of this application and seeds the documented ticket records and hash into a real SQLite database. It does not expose a fake Contact endpoint.

## Root backup utility

The original `/opt/scripts/mysql-backup.sh` reads `/root/.creds`, prompts for a password, compares two unquoted Bash variables with `[[ $DB_PASS == $USER_PASS ]]`, then invokes `mysql` and `mysqldump` with the actual database password in their command-line arguments. The unquoted comparison is the glob-matching weakness; process argument visibility is the intended password-disclosure path. The script retains these behaviors. A real MariaDB 10.11 server-core service is used as the compatible local database implementation; the exact original MySQL server version was not established by the source evidence. Only the small dump client binary is copied into the final image; the full MariaDB client package is confined to a discarded build stage.

## Resource strategy

The first Ubuntu image build measured **577,400,631 bytes**. The Debian 12-slim/server-core rebuild measured **360,219,299 bytes**, but startup failed because the core client package did not include `mariadb-admin`. The current revision replaces that dependency with the core `mariadb` client and copies only `mariadb-dump` from a multi-stage build. The goal remains approximately 200 MB; the revised image must be measured before making any claim.

## Known deviations and open facts

- The complete original `/var/www/editor` source and original HTML assets were not located; ordinary pages and the Express wrapper are evidence-based reconstructions.
- Original Node.js and Express patch versions were not established. The chosen Node runtime and Express version are reconstruction choices, not upstream facts.
- The original scan identifies Apache 2.4.52 and OpenSSH 8.9p1 Ubuntu 3ubuntu0.4; current Debian security packages will differ.
- The original MySQL server version was not established. MariaDB 10.11-compatible server-core is a documented substitute.
- The first Ubuntu image was 577,400,631 bytes; the first Debian image was 360,219,299 bytes. Revised size, runtime memory, PID count, startup time, normal business, sandbox escape, SSH transition and Root path remain unverified.

## Acceptance plan

- Build the single target image and record its final byte size.
- Start it without privileged mode; verify health, ports 22/80/3000, and no published database port.
- Check the home, About, Limitations, Editor, static assets, ordinary JavaScript execution, allowed imports, blocked imports and invalid-input behavior.
- Separately verify the real vm2 3.9.16 CVE-2023-30547 behavior, SQLite bcrypt recovery, SSH joshua and the original sudo/Bash/process-argument Root path.
- Verify versioned Manifest, target seed files, and every Challenge `quiz.answer` match; verify same-container restart preserves data and Flags.
- Record normal business checks separately from player-side exploitation. No Worker deployment is included.

## Git state

- Working branch: `lab/htb-codify`
- Base commit: `11ddc049b0803fa118a448d2f04d4fd25ab3e242`
- This is one consolidated Lab effort. No PR will be opened until implementation, documentation, Flag synchronization and required CI are ready for review.

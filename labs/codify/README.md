# HTB Codify — single-container Linux Lab

**Status: implementation in progress.** The user selected Codify on 2026-12-05. This branch contains the source-verified production plan; the target image and player path have not yet been built or tested. Do not describe any implementation or CI check as passed until it has actually run.

## Source and fidelity

- Official machine: [HTB Codify](https://www.hackthebox.com/machines/codify), Linux / Easy, released 2023-11-04.
- Primary technical reference: [0xdf — HTB Codify](https://0xdf.gitlab.io/2024/04/06/htb-codify.html). It documents the original exposed pages, service headers, application identities, the inactive Contact application and SQLite database, the exact sudo backup-script behavior, and the intended process-argument disclosure path.
- Official vulnerability reference: [vm2 GHSA-ch3r-j5x3-6q2m / CVE-2023-30547](https://github.com/patriksimek/vm2/security/advisories/GHSA-ch3r-j5x3-6q2m). vm2 versions through 3.9.16 are affected; 3.9.17 is patched.
- The original Codify application source is not published as a complete upstream repository. The Express UI and ordinary business routes will be reconstructed from public observations. The vulnerable runtime will use the real upstream vm2 3.9.16 package; the CVE handler is not reimplemented or simulated.
- 0xdf documents four vm2 CVEs that work against 3.9.16. This Lab uses CVE-2023-30547 as its canonical, independently tested sandbox-escape path; the other CVEs are not separate Flag stages.
- The original Contact Express application was not running on the target. Its source and SQLite database were present under `/var/www/contact`; the reconstruction will preserve that inactive source/database artifact rather than expose a new public service.

## One-target topology

```
One Ubuntu 22.04 Docker target
  TCP/80    Apache 2.4.52-compatible vhost -> Express on TCP/3000
  TCP/3000  Express / Node.js JavaScript editor
  TCP/22    OpenSSH -> joshua
  loopback  MariaDB-compatible MySQL service for the original backup utility
  files     /var/www/contact/tickets.db and inactive Contact source
```

No privileged container, Docker socket, host namespace sharing, nested container, or container escape is part of this Lab. The vm2 escape reaches only the unprivileged `svc` process inside the target container.

The original target exposed `codify.htb`. TryToPwn will use `codify.test` instead; the Challenge will explain the required hosts mapping. The public and direct Express entry points remain port 80 and port 3000.

## Player path and Flag boundaries

1. **Web foothold / User:** explore the real editor UI, execute untrusted JavaScript in vm2 3.9.16, escape the sandbox as `svc`, inspect the inactive Contact source/database, recover the bcrypt hash, crack it, authenticate to SSH as `joshua`, and retrieve the User Flag.
2. **Linux privilege escalation / Root:** inspect the sudo-authorized `/opt/scripts/mysql-backup.sh`; its unquoted Bash pattern comparison accepts a glob, and the backup client exposes the root database password in its process arguments. Observe that argument as `joshua`, reuse the password for the local root account, and retrieve the Root Flag.

There are two real Flag boundaries only: `joshua` User and system Root. The intermediate `svc` foothold does not receive an artificial Flag.

## Ordinary application routes

The original public pages are confirmed by the primary writeup. The execution API path is a reconstruction detail and will be documented once implemented.

| Page / action | Route | Intended normal behavior | Verification |
|---|---|---|---|
| Home | GET / | Explain the online JavaScript playground and navigate to About / Limitations / Editor | PENDING |
| About | GET /about | Describe the service and identify the pinned vm2 release | PENDING |
| Limitations | GET /limitations | Explain the supported Node.js module allowlist and blocked modules | PENDING |
| Editor | GET /editor | Accept ordinary JavaScript and display execution output | PENDING |
| Run code | POST /run (reconstructed route) | Execute submitted code through the real vm2 3.9.16 runtime and return output/errors | PENDING |
| Static assets | /css/* and /js/* | Serve local editor styles and browser code | PENDING |

Normal code execution, allowed-module imports, blocked-module errors, invalid input, timeout handling, and all visible navigation must be checked before Challenge finalization.

## Inactive Contact application and SQLite artifact

The original filesystem contained `/var/www/contact/index.js`, `package.json`, templates and `tickets.db`, but the application was not listening on its documented port 3001 and was not configured in Apache/PM2. The database contained `tickets` and `users`; the latter held the `joshua` bcrypt hash. The reconstruction will preserve the inactive nature of this application and seed the documented ticket records and hash into a real SQLite database. It will not expose a fake Contact endpoint.

## Root backup utility

The original `/opt/scripts/mysql-backup.sh` reads `/root/.creds`, prompts for a password, compares two unquoted Bash variables with `[[ $DB_PASS == $USER_PASS ]]`, then invokes `mysql` and `mysqldump` with the actual database password in their command-line arguments. The unquoted comparison is the glob-matching weakness; process argument visibility is the intended password-disclosure path. The script will retain these behaviors. A real local MariaDB service is planned as a compact compatible backing service; the exact original MySQL server version was not established by the source evidence.

## Resource strategy

The target goal is approximately 200 MB or less, subject to an actual image build. Use a multi-stage Node dependency build, Ubuntu 22.04 runtime, pinned production dependencies, `--no-install-recommends`, and remove apt caches/build-only files. Apache, OpenSSH, SQLite and the real database service are retained only where required by the original attack path. No image-size claim is made before measurement.

## Known deviations and open facts

- The complete original `/var/www/editor` source and original HTML assets were not located; ordinary pages and the Express wrapper are evidence-based reconstructions.
- Original Node.js and Express patch versions were not established. The chosen Node runtime and Express version will be recorded as reconstruction choices, not original-host facts.
- The original scan identifies Apache 2.4.52 and OpenSSH 8.9p1 Ubuntu 3ubuntu0.4; current Ubuntu security packages may be newer.
- The original MySQL server version was not established. A real MariaDB-compatible service is planned for the backup utility; this substitution must be explicit in the final report.
- The image size, runtime memory, PID count, startup time, application routes, sandbox escape, SSH transition, and Root path are all UNVERIFIED until CI runs.

## Acceptance plan

- Build the single target image and verify its final byte size.
- Start it without privileged mode; verify health, listeners (22/80/3000), and no externally exposed database port.
- Check the home, About, Limitations, Editor, static assets, ordinary JavaScript execution, allowed imports, blocked imports and invalid-input behavior.
- Through an independent network client, use the real vm2 3.9.16 CVE-2023-30547 behavior to prove command execution as `svc`; retrieve the real SQLite bcrypt hash through that same foothold.
- Crack the hash with the documented wordlist workflow, authenticate to the real SSH daemon as `joshua`, and obtain the exact User Flag.
- As `joshua`, run the actual sudo backup script, demonstrate the glob comparison behavior, observe the root MySQL client process arguments through unprivileged process inspection, reuse the recovered password with `su`, and obtain the exact Root Flag.
- Verify versioned Manifest, target seed files, and every Challenge `quiz.answer` match; verify same-container restart preserves data and Flags.
- Record normal business checks separately from player-side exploitation. No Worker deployment is included.

## Git state

- Working branch: `lab/htb-codify`
- Base commit: `11ddc049b0803fa118a448d2f04d4fd25ab3e242`
- This is one consolidated Lab effort. No PR will be opened until the implementation, documentation, Flag synchronization and required CI are ready for review.

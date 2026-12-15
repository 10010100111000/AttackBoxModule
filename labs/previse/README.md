# Previse

A single-container Linux reconstruction of the HTB Previse machine.

## Scope

- Ubuntu 18.04 target with Apache/PHP, MySQL 5.7 and OpenSSH.
- Execute After Redirect behavior in the account-creation flow.
- Database-backed file storage, downloadable site backup and configuration disclosure.
- PHP external-command execution boundary in the log-export workflow.
- Unicode-salt MD5Crypt account recovery, SSH credential reuse and sudo PATH privilege boundary.
- Five versioned Flags across HTTP response, backup archive, Web service identity, SSH User and Root boundaries.
- The first three Flags are explicit TryToPwn teaching extensions; the original User and Root privilege boundaries remain intact.

The target is one container. MySQL listens only on loopback and is not exposed as a player-facing port. Uploaded files are stored as database BLOBs; they are not written to the executable webroot.

## Normal business route review

| Route | Normal behavior | Current verification |
|---|---|---|
| /nav.php | Shared application navigation | E2E: direct response and desktop navigation |
| /login.php | Login form, invalid-login feedback and session creation | E2E: invalid login, original m4lwhere MD5Crypt login and newly created account login |
| /accounts.php | Account creation form and validation feedback | E2E: unauthenticated 302 response body, input validation, account creation and duplicate rejection |
| /index.php | File-hosting landing page | E2E: unauthenticated 302 body and authenticated page; desktop navigation |
| /files.php | Upload, list and delete database-backed files | E2E: unauthenticated 302 body, upload, list, download, ordinary deletion and protected backup deletion guard |
| /download.php?file=<id> | Download a file BLOB and record access | E2E: unauthenticated access denied; authenticated uploaded-file and site-backup downloads |
| /status.php | Display application/database status and record counts | E2E: unauthenticated 302 body, authenticated counts and desktop navigation |
| /file_logs.php | Select a log-export format | E2E: unauthenticated 302 body, supported options and desktop form |
| /logs.php | Export access logs in the selected format | E2E: unauthenticated access denied, comma/space/tab exports and real command-execution boundary |
| /logout.php | Destroy the current session | E2E: logout and post-logout request rejection |

The application keeps ordinary account, file, download and log workflows functional. The vulnerable authorization and command-execution behaviors are retained deliberately for the Lab; the normal upload path does not write files into Apache DocumentRoot or create a Web Shell.

## Progressive Challenge path

- **Previse Web**: HTTP response, backup archive and Web service-identity Flags. Question Quizzes cover HTTP 302, the Location header, the backup configuration file, the Web process identity and the PHP command-execution function.
- **Previse User**: starts from a clean public HTTP entry, repeats the three Web Flag stages, adds the original User Flag, and checks understanding of the MD5Crypt hash format.
- **Previse Root**: starts from a separate clean public HTTP entry, repeats the Web and User stages, adds the original Root Flag, and checks the role of PATH in executable lookup.

Question Quizzes are factual learning checkpoints, not additional Flag stages. The dedicated player workflow runs Web, User and Root modes against three separate clean target instances. Each mode repeats its required earlier stages and stops at its own final Flag boundary.

## Build and run

```bash
docker build -t trytopwn/previse:dev -f labs/previse/Dockerfile labs/previse
docker run --rm -p 8080:80 -p 2222:22 trytopwn/previse:dev
```

Browse to `http://127.0.0.1:8080/login.php`. The application follows the original Previse business flow and retains the documented vulnerable boundaries.

## Validation evidence

- Latest independent-stage acceptance #261: https://github.com/10010100111000/AttackBoxModule/actions/runs/49485260390
- Independent non-root Web, User and Root players each started from a clean target and acquired their own expected Flag boundary through the intended HTTP, backup, Web-service identity, SSH User and sudo PATH Root paths.
- The player E2E verifies the original Unicode-salt MD5Crypt account can authenticate to the PHP application, recovers the database hash offline, and reuses the recovered credential over real OpenSSH.
- Normal business checks cover account validation/creation, database-backed file upload/download/delete, protected backup retention, status counts, all three log delimiters and logout.
- A desktop Chromium smoke verifies login, navigation, file download/upload/delete, status, tab-delimited log export and logout.
- Restart checks verify account/file persistence, User and Root access, and the intended ownership/modes of User, Root and www-data Flags.
- MySQL binds to 127.0.0.1 only and has no player-facing port.
- CI checks Docker image history and the running target filesystem for the plaintext SSH training password. Flag seed files use read-only BuildKit mounts; test fixtures are excluded from the build context.
- Image size: 129,394,227 bytes; steady-state memory: 198.9 MiB; process count: 37.
- No GHCR image has been published. Previse publication requires an explicit workflow dispatch; Worker deployment and production VPN routing are out of scope.

## Evidence and limitations

See [SOURCE-LOCK.md](SOURCE-LOCK.md) and [research plan](../../docs/research/HTB_PREVISE_RESEARCH.md). The application source is independently reconstructed from public behavior and source excerpts; this is not a byte-for-byte copy of the original HTB VM. Original and built package revisions are compared in SOURCE-LOCK. Worker deployment and production VPN routing are not part of this Lab.

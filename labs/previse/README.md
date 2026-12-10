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
| `/login.php` | Login form, invalid-login feedback and session creation | E2E: invalid login and valid login |
| `/accounts.php` | Account creation form and account list | E2E: 302 response-body behavior and account creation |
| `/index.php` | File-hosting landing page | Implemented; not separately asserted by the player E2E |
| `/files.php` | Upload, list and delete database-backed files | E2E: upload, list, protected backup and delete guard |
| `/download.php?file=<id>` | Download a file BLOB and record access | E2E: uploaded file and site backup downloads |
| `/status.php` | Display application/database status and record counts | E2E: status page loads and renders |
| `/file_logs.php` | Select a log-export format | E2E: page and supported options render |
| `/logs.php` | Export access logs in the selected format | E2E: normal export and real command-execution boundary |
| `/logout.php` | Destroy the current session | E2E: logout and post-logout request rejection |

The application keeps ordinary account, file, download and log workflows functional. The vulnerable authorization and command-execution behaviors are retained deliberately for the Lab; the normal upload path does not write files into Apache DocumentRoot or create a Web Shell.

## Progressive Challenge path

- **Previse Web**: HTTP response, backup archive and Web service-identity Flags. Question Quizzes cover HTTP 302, the Location header, the backup configuration file, the Web process identity and the PHP command-execution function.
- **Previse User**: repeats the three Web Flags, adds the original User Flag, and checks understanding of the MD5Crypt hash format.
- **Previse Root**: repeats all earlier Flags, adds the original Root Flag, and checks the role of PATH in executable lookup.

Question Quizzes are factual learning checkpoints, not additional Flag stages. The E2E suite verifies each distinct Flag acquisition boundary once; repeated Flag answers across Challenges reuse that evidence.

## Build and run

```bash
docker build -t trytopwn/previse:dev -f labs/previse/Dockerfile labs/previse
docker run --rm -p 8080:80 -p 2222:22 trytopwn/previse:dev
```

Browse to `http://127.0.0.1:8080/login.php`. The application follows the original Previse business flow and retains the documented vulnerable boundaries.

## Validation evidence

- Post-main-sync CI #88: https://github.com/10010100111000/AttackBoxModule/actions/runs/48509482639
- Independent non-root player E2E acquired all five Flags through their actual HTTP / permission boundaries.
- Normal business, negative upload control, private MySQL binding and container restart persistence passed.
- Image size: 129,374,337 bytes; steady-state memory: 199.4 MiB; process count: 38.
- Main synchronization commit: `27fc8cb660c2d55d847cb18d9bc5d8da6e563b76`; branch is up to date with main.

## Evidence and limitations

See [SOURCE-LOCK.md](SOURCE-LOCK.md) and [research plan](../../docs/research/HTB_PREVISE_RESEARCH.md). The application source is independently reconstructed from public behavior and source excerpts; this is not a byte-for-byte copy of the original HTB VM. Original and built package revisions are compared in SOURCE-LOCK. Worker deployment and production VPN routing are not part of this Lab.

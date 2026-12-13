# Yummy — Verified Lab Writeup

> This writeup documents the TryToPwn reconstruction. The target is a single Linux container; all stages were independently exercised from a separate HTTP/SSH player process in CI #47872733620.

<!-- TTP-WRITEUP:COMMON:BEGIN -->
Yummy is a restaurant reservation service. Access the HTTP service through the platform-assigned target IP, then inspect its reservation, account and calendar-export workflows. No custom hostname mapping is required.

The intended route is cumulative: authenticated file disclosure, JWT signing-key recovery, administrator SQL injection, database file writes, scheduled service execution, credential recovery, SSH access and a final local privilege boundary. Do not mistake cron scheduling for a Web request race condition.
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN web -->
## Stage 1 — Reservation export and source disclosure

Create an account, book a reservation and open its calendar reminder. The reminder endpoint creates an ICS file and redirects to the export endpoint. Inspect the second request: the export handler joins the supplied path to a process-global temporary directory without canonicalizing the resulting path.

Use the path traversal in that second request to read the application source and the Web Flag. The Web-only Challenge grades this file-disclosure result before continuing through JWT and SQL injection. Re-trigger the reminder before each file read because the export handler removes its temporary directory after handling the request.

The disclosed Flask source reveals an RS256 JWT. Its public modulus contains a deliberately tiny prime factor. Recover the factor, reconstruct the private RSA key and create a correctly signed administrator token. Verify access to the real reservation-management page.
<!-- TTP-WRITEUP:STAGE:END web -->

<!-- TTP-WRITEUP:STAGE:BEGIN mysql -->
## Stage 2 — Administrator SQL injection and MySQL service execution

The administrator reservation listing concatenates its sort parameter into an ORDER BY clause. The PyMySQL connection enables multi-statement execution, and the database account has the MySQL FILE privilege. The database is initialized with representative reservation rows and staff-only notes; one note contains the database Flag.

For the Web-only Challenge, use the SQL injection to export the staff note with `SELECT note FROM staff_notes WHERE note_id = 9003 INTO OUTFILE '/data/web-exports/<unique>.txt'`, then retrieve the exported file through the calendar-export Path Traversal. The Web Challenge ends after this database Flag is submitted.

For the comprehensive Linux Challenge, continue using the same SQL injection and MySQL FILE capability to write a status file and fixer script into the world-writable scheduled-script directory. The database monitor consumes the status file and executes the newest fixer script as the `mysql` service account, establishing the host-side foothold for the QA and local privilege-escalation stages.
<!-- TTP-WRITEUP:STAGE:END mysql -->

<!-- TTP-WRITEUP:STAGE:BEGIN user -->
## Stage 3 — Scheduled backup, Mercurial history and QA

The scheduled application backup runs as www-data. The QA review copy contains a Mercurial repository. Read its revlog through the file-read primitive and inspect the previous application revision for the earlier database credential. That credential is reused by the qa Linux account.

Authenticate to SSH as qa and retrieve the User Flag. The QA account has a narrowly scoped sudo permission to run a fixed Mercurial pull command as dev. A hook in a caller-controlled destination repository executes in the dev identity.
<!-- TTP-WRITEUP:STAGE:END user -->

<!-- TTP-WRITEUP:STAGE:BEGIN root -->
## Stage 4 — sudo rsync and Root Flag

The dev account has a fixed sudo rsync rule that copies files from its production workspace into /opt/app as root. Use the permitted file-copy behavior to place a setuid shell in the application directory. Verify that rsync preserves the setuid mode and root ownership, then use the resulting root context to read the final Flag.

The independent acceptance does not count direct container inspection as exploitation: it creates the repository hook through the QA SSH session, executes the permitted sudo commands, verifies UID 0 and retrieves the exact Root Flag through the player-side path.
<!-- TTP-WRITEUP:STAGE:END root -->

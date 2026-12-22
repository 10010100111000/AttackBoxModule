# Mailroom Source Lock

## Cross-checked references

- IppSec original demonstration: https://www.youtube.com/watch?v=PREVgpmZGuo
- 0xdf walkthrough: https://0xdf.gitlab.io/2023/08/19/htb-mailroom.html
- FluffMe walkthrough: https://fluff.me/posts/writeups/htb/hackthebox-mailroom/
- cbev independent walkthrough: https://cbev0x.github.io/hackthebox/2026/05/03/HackTheBox-Mailroom.html
- ThreatNinja walkthrough: https://threatninja.net/hack-the-box-mailroom-machine-walkthrough-hard-difficulty/

## Confirmed original path

1. The public Apache site accepts customer inquiries. A Chromium-based reviewer visits the stored inquiry page, where the message is interpreted as HTML.
2. The reviewer-originated script reaches the local-only staff review panel across origins. Its CORS response allows the public site origin with credentials.
3. The staff authentication handler validates parameter types but does not terminate after the invalid-type response. MongoDB query operators can therefore be supplied in the email/password fields. Boolean/regex responses disclose Tristan's password.
4. SSH as Tristan provides access to the local mailbox. A 2FA URL in that mailbox establishes a staff-panel session.
5. The authenticated inquiry inspection route passes a filtered inquiry identifier to a shell command. The original sanitization leaves a command-substitution path.
6. The resulting web-service execution context can read the staffroom working tree and its Git remote configuration. The remote URL contains Matthew's reused password.
7. Matthew's password is reused for local account switching. The account has a personal KeePass database.
8. A periodic process runs kpcli as Matthew and opens the database. Matthew can observe the process input with strace and recover the KeePass master password.
9. The `Root` group contains five entries: `food account`, `GItea Admin account`, `gitea database password`, `My Gitea Account`, and `root acc`. The `gitea database password` entry is present as a titled record with no displayed username, password, or URL in the public walkthrough; preserve the record rather than inventing credentials. The `root acc` entry contains the Root credential. Reusing that credential with su reaches the root account.

## Reproduction constraints

- The original machine exposes SSH and Apache. The public website, staff panel, Gitea, MongoDB, and the staffroom repository are part of the same overall attack path.
- The public site is a mailroom/shipping business. Keep the public pages focused on mail collection, parcel handling, document dispatch and customer enquiries; SMTP relay, SPF/DKIM administration and mail-server operations are not the original business scenario.
- The original hostnames `mailroom.htb`, `git.mailroom.htb` and `staff-review-panel.mailroom.htb` are mapped to `mailroom.ttp`, `git.mailroom.ttp` and `staff-review-panel.mailroom.ttp` in TryToPwn. All application links, vhosts, Gitea URLs, reviewer callbacks, tests and Challenge entry points must use the `.ttp` names.
- The public KeePass walkthrough exposes the five `Root` entry titles and visible URLs: `food account` (`door.dash.local`), `GItea Admin account` (`git.mailroom.ttp`), `gitea database password` (no URL shown), `My Gitea Account` (`git.mailroom.ttp`) and `root acc` (no URL shown). It does not disclose all non-root credential fields; preserve the visible metadata without inventing unknown values.
- The original staff application is PHP and MongoDB. The precise upstream PHP/MongoDB package versions are not consistently established by the public references; this reproduction uses Debian 12 packages and MongoDB 7.0, without claiming those are the original exact versions.
- The public references show the Gitea service and staffroom repository. The exact Gitea release is not established; this reproduction pins Gitea 1.22.0 as an explicit implementation choice.
- The original kpcli output is reported as v3.8.1. This reproduction pins Debian Bookworm's kpcli 3.8.1-1.1. The database is created as KDBX3 by kpcli 3.8.1's `saveas` workflow, then populated with PyKeePass; it is not created as KDBX4.
- The original web and database services are containerized separately from the host. TryToPwn's current one-target-container constraint may require a single isolated container with distinct Linux users and processes. This is an implementation difference, not a claim of byte-for-byte topology equivalence.
- The isolated target requires `SYS_PTRACE` within its own container capability set so Matthew can attach strace to the kpcli process. A small preload marks only the kpcli process dumpable and permits same-container tracing. This does not share the host PID namespace or grant access to Worker processes.
- No nested Docker daemon, host PID namespace, host mount, privileged container, or Docker socket is permitted.

## TryToPwn-specific Flag extension

The upstream Mailroom path provides the User and Root objectives. TryToPwn adds a separate Web objective at `/var/www/mailroom/web.txt`, owned by `www-data` with mode `0640`, so the Web Challenge and the full Root Challenge have distinct Web/User/Root milestones. This is a platform-specific teaching extension, not an upstream HTB Flag location.

## Release state

The uninterrupted independent non-root player E2E passed on one fresh target: Web, User and Root Flags were retrieved in order, and the same run passed target restart persistence and external service-boundary checks (CI #97, commit `ed99dee609404ad549e2b1050f9ce75d58c65dd7`). The Web Challenge is independently playable from the initial public entry; the Root Challenge repeats that prefix and continues to Root. One cumulative full-chain run is the acceptance evidence for their shared path; do not rerun the same prefix as separate target tests.

Mailroom remains `blocked` in `catalog/lab-images.json` until an explicit release is prepared. The passing E2E does not itself publish an image, merge this branch, or establish a GHCR digest. Do not claim release or production availability from CI evidence alone.

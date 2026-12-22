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
9. The database contains a Root account entry. Reusing that credential with su reaches the root account.

## Reproduction constraints

- The original machine exposes SSH and Apache. The public website, staff panel, Gitea, MongoDB, and the staffroom repository are part of the same overall attack path.
- The original staff application is PHP and MongoDB. The precise PHP/MongoDB package versions are not consistently established by the public references; do not claim an exact upstream version without stronger evidence.
- The public references show the Gitea service and staffroom repository. The exact Gitea release is not established; any pinned release in this reconstruction is a documented implementation choice.
- The original kpcli output is reported as v3.8.1. Verify the installed package version in the built image rather than assuming it.
- The original web and database services are containerized separately from the host. TryToPwn's current one-target-container constraint may require a single isolated container with distinct Linux users and processes. This is an implementation difference, not a claim of byte-for-byte topology equivalence.
- No nested Docker daemon, host PID namespace, host mount, privileged container, or Docker socket is permitted.

## Release state

Mailroom remains blocked in catalog/lab-images.json until the full independent player E2E validates both the Web and Root Challenge from clean targets. A successful image-planning or legacy-migration job is not an image build or a published release.

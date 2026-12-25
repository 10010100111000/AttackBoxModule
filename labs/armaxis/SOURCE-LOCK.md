# Armaxis source lock

## Upstream challenge

- Challenge: HTB University CTF 2024, Web, Very Easy.
- Author: Xclow3n.
- Official challenge/write-up: https://github.com/hackthebox/university-ctf-2024/tree/master/web/%5BVery%20Easy%5D%20Armaxis
- Source mirror: https://github.com/DJumanto/HTB-UNIV-2024-SOLVER/tree/main/web_armaxis
- Source repository commit: `93cea7fd3e5bdeb38f0b24bffb3b089191806672` (2024-12-18).
- The extracted source tree is preserved under `labs/armaxis/upstream/web_armaxis/` with its original directory structure and original Git blob identities.

## Cross-check mirrors

- https://github.com/Idriz4work/HTB/tree/main/web_armaxis
- https://github.com/pharaoh583/University-ctf-2024/tree/main/Web/web_armaxis

The core files in the three public mirrors were compared by Git blob SHA. The Dockerfile, database.js, markdown.js, main routes, and inbox routes match exactly; they are mirrors of the same upstream snapshot.

## Original service topology

- Main Node/Express app: TCP 1337.
- Inbox Node/Express app: TCP 8080.
- MailHog SMTP: TCP 1025.
- MailHog API/UI: 127.0.0.1:9000.
- One Docker container, with MailHog, main app, and inbox app supervised by supervisord.
- SQLite stores users, weapons, and password reset records.
- There is no intended SSH or Linux privilege-escalation stage. The TryToPwn reproduction has one Web Flag.

## Original dependency declarations

Main app:
- cookie-parser ^1.4.7
- express ^4.21.1
- jsonwebtoken ^9.0.2
- markdown-it ^14.1.0
- nodemailer ^6.9.16
- nunjucks ^3.2.4
- sqlite3 ^5.1.7

Inbox app:
- axios ^1.6.8
- express ^4.18.2
- mailhog ^4.16.0
- nunjucks ^3.2.4

The original Dockerfile uses a floating `node:alpine` tag, installs npm dependencies without lockfiles, and downloads the MailHog v1.0.1 Linux binary at build time. The upstream sqlite3 v5.1.7 release publishes N-API v6 Linux-musl x64 prebuilds, so the pinned Node 22 runtime can use the upstream native asset without forcing a source rebuild. Those are upstream reproducibility limitations, not reasons to rewrite the application logic.

## Original attack path

1. Register a normal account and request a password-reset token.
2. Read the token from the test mailbox.
3. Submit that token together with the administrator email. The reset handler checks token validity/expiry but does not compare the reset row's user_id to the requested target account.
4. Sign in as the administrator and access weapon dispatch.
5. Dispatch a Markdown note containing an image URL. The parser interpolates the URL into an unquoted `curl` command via `execSync`.
6. A `file://` URL reads a local file; the returned bytes are Base64-embedded in the weapon note displayed to the normal account.
7. The unquoted shell interpolation also creates a command-injection side path. Preserve the upstream behavior. This side path is source-confirmed but is not yet covered by the smoke E2E; runtime validation remains pending.

## TryToPwn-only adaptation

- Replace `.htb` mailbox/account names with the platform's `.ttp` domain convention; do not change the vulnerability logic.
- Replace the upstream Flag with one TTP Web Flag at `/flag.txt`.
- Keep the two HTTP entry points and the internal MailHog service.
- Keep the upstream UI and static assets. Bootstrap JavaScript is vendored locally for account/reset controls; the original Google Font link is decorative and may fall back to a local monospace font when offline.
- Add image-build pinning, health checks, content contract checks, and an external-player E2E without replacing the original app source.

## Runtime image and local frontend dependency

- Runtime base: `node:22.20.0-alpine3.22`, pinned to the Docker Hub multi-platform index digest `sha256:dbcedd8aeab47fbc0f4dd4bffa55b7c3c729a707875968d467aaaea42d6225af`.
- MailHog: official `v1.0.1` Linux AMD64 release asset. The release metadata exposes its expected size (13,367,472 bytes); the Docker build checks that size before starting the service. The original upstream Dockerfile also downloads this binary at build time.

## Local frontend dependency

- Bootstrap JavaScript bundle: v5.3.0, imported from https://github.com/twbs/bootstrap/tree/v5.3.0.
- Original bundle is stored at `vendor/bootstrap-5.3.0/bootstrap.bundle.min.js` with its upstream Git blob SHA preserved.
- The runtime copy of the original layout is pointed at the local bundle so the account and password-reset UI does not depend on a live CDN.
- Bootstrap's upstream MIT license is stored beside the bundle.

## Current validation state

- The exact 23-file upstream application tree is archived and its Git blob identities match the source repository.
- The TryToPwn Dockerfile, local Bootstrap bundle, Web Flag manifests, content contract and ordinary account/mailbox smoke test are committed.
- First image build, both HTTP apps, MailHog, SQLite, normal mailbox/account flow, two-instance isolation, per-instance MailHog credentials, protected Flag mode and restart persistence passed. The full external-player reset-IDOR-to-Flag chain then passed on https://github.com/10010100111000/AttackBoxModule/actions/runs/51733596626. No image has been published.

## Per-instance MailHog credentials

The original upstream image generated MailHog credentials at image build time. The TryToPwn runtime entrypoint now generates them per container instance, before Supervisor starts, with the same htpasswd format and password-file interface. This leaves the original mail UI and MailHog config unchanged while avoiding shared credentials across parallel targets.

## Two-instance smoke and restart

[CI evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/51627208132) records a successful image build and a pair of isolated containers: main/inbox/MailHog/SQLite healthy, registration and own-account reset, separate user DB and mailbox credentials, Flag mode 0400, and account persistence after restart. The original external-player exploitation path passed on https://github.com/10010100111000/AttackBoxModule/actions/runs/51733596626: normal account -> MailHog reset token -> cross-account reset IDOR -> administrator login -> Markdown `file://` read -> Web Flag recovered from dispatch history. Armaxis was merged into `main` in commit `33651a7d4bdc9671ba0d7bf4d0cbb04d991e6b17` and published as `ghcr.io/10010100111000/attackbox-labs:armaxis-v1.0.0` (immutable tag `ghcr.io/10010100111000/attackbox-labs:armaxis-sha-33651a7d4bdc`, digest `sha256:2e63f390ac5027cfd1a243e23afd9e7c4535ded72b44f44e7e18ea994848d3ba`) in [the main-branch publish run](https://github.com/10010100111000/AttackBoxModule/actions/runs/51737682982).

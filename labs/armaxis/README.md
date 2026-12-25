# Armaxis

HTB University CTF 2024, Very Easy Web challenge.

The original application and assets are preserved under upstream/web_armaxis/. The image copies the original main app, inbox app, Nunjucks templates, CSS, SQLite layer, Markdown parser, and Supervisor configuration. Bootstrap 5.3.0 JavaScript is vendored locally so the main application does not depend on a live CDN for its form controls. Deployment-only adaptations pin the Node image, localize Bootstrap JavaScript, replace the mailbox/admin domain strings, and install the TTP Flag. The application routes and vulnerability logic remain upstream.

## Services

- Main application: TCP 1337
- Mailbox application: TCP 8080
- MailHog SMTP: TCP 1025, internal
- MailHog API/UI: 127.0.0.1:9000, internal

## Scope

One Web objective. The original challenge does not provide SSH or a Linux privilege-escalation path.

At container startup the entrypoint generates per-instance MailHog credentials, then starts the original Supervisor services. The original upstream files stay byte-for-byte intact.

## Build and smoke evidence

[Armaxis one-pass build and smoke](https://github.com/10010100111000/AttackBoxModule/actions/runs/51625697113) passed the source SHA contract, Docker build, startup health and normal registration / reset / mailbox / login flow. The full external-player administrator reset-to-Markdown-Web-Flag chain subsequently passed in [Armaxis one-pass build and smoke]( https://github.com/10010100111000/AttackBoxModule/actions/runs/51733596626 ). Armaxis was merged into `main` in commit `33651a7d4bdc9671ba0d7bf4d0cbb04d991e6b17` and published as `ghcr.io/10010100111000/attackbox-labs:armaxis-v1.0.0`.

## Two-instance readiness evidence

[Two-instance isolation and restart smoke](https://github.com/10010100111000/AttackBoxModule/actions/runs/51627208132) passed with two fresh containers. The run checks independent registration/login state, per-instance mailbox credentials, protected Flag file modes, both HTTP apps, MailHog, SQLite and account persistence after restart. This is an infrastructure and ordinary-business smoke, not an administrator reset-to-Web-Flag exploit E2E.

## Full Web attack-chain evidence

[Full external-player Web E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/51733596626) passed: normal account registration, MailHog reset token, cross-account password-reset IDOR, administrator login, Markdown `file://` read of `/flag.txt`, and Web Flag recovery from the player's dispatch history. The same run passed the original-source SHA contract, Docker build, two-instance isolation, MailHog credential separation, Flag mode and restart persistence.

## Main merge and image release

- Main merge commit: `33651a7d4bdc9671ba0d7bf4d0cbb04d991e6b17`.
- Published image: `ghcr.io/10010100111000/attackbox-labs:armaxis-v1.0.0`.
- Immutable image tag: `ghcr.io/10010100111000/attackbox-labs:armaxis-sha-33651a7d4bdc`.
- Image digest: `sha256:2e63f390ac5027cfd1a243e23afd9e7c4535ded72b44f44e7e18ea994848d3ba`.
- Publish evidence: [Build and publish lab images](https://github.com/10010100111000/AttackBoxModule/actions/runs/51737682982).

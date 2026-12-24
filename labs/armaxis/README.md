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

[Armaxis one-pass build and smoke](https://github.com/10010100111000/AttackBoxModule/actions/runs/51625697113) passed the source SHA contract, Docker build, startup health and normal registration / reset / mailbox / login flow. The official administrator password-reset-to-Markdown-Web-Flag chain has not yet passed a full independent-player test; do not treat this image as published.

## Two-instance readiness evidence

[Two-instance isolation and restart smoke](https://github.com/10010100111000/AttackBoxModule/actions/runs/51627208132) passed with two fresh containers. The run checks independent registration/login state, per-instance mailbox credentials, protected Flag file modes, both HTTP apps, MailHog, SQLite and account persistence after restart. This is an infrastructure and ordinary-business smoke, not an administrator reset-to-Web-Flag exploit E2E.

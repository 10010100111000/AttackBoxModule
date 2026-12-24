# Armaxis

HTB University CTF 2024, Very Easy Web challenge.

The original application and assets are preserved under upstream/web_armaxis/. The image copies the original main app, inbox app, Nunjucks templates, CSS, SQLite layer, Markdown parser, and Supervisor configuration. Only the runtime mailbox/admin domain strings and the Flag are adapted for TryToPwn.

## Services

- Main application: TCP 1337
- Mailbox application: TCP 8080
- MailHog SMTP: TCP 1025, internal
- MailHog API/UI: 127.0.0.1:9000, internal

## Scope

One Web objective. The original challenge does not provide SSH or a Linux privilege-escalation path.

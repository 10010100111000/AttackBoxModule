# Delivery source lock and evidence record

Research snapshot: 2026-12-04. Separate original observations, reconstruction pins and unresolved details.

## Primary and corroborating sources

- HTB / 0xdf: https://0xdf.gitlab.io/2021/05/22/htb-delivery.html
- Snowscan: https://snowscan.io/htb-writeup-delivery/
- Rawsec: https://blog.raw.pm/en/HackTheBox-Delivery-write-up/
- Ilias1988: https://ilias1988.me/writeups/hackthebox/machines/delivery/

## Original-machine observations

| Component | Observed behavior / version | Confidence |
|---|---|---|
| OS | Debian 10 / Buster inferred from OpenSSH banner | High confidence inference; exact image digest unknown |
| Nginx | 1.14.2 on TCP 80 | Observed service fingerprint |
| OpenSSH | 7.9p1 Debian 10+deb10u2 on TCP 22 | Observed service fingerprint |
| Mattermost | TCP 8065; `X-Version-Id` header identifies 5.30.0 | Direct HTTP fingerprint |
| MariaDB | 10.3.27-MariaDB-0+deb10u1 | Direct client banner |
| osTicket | Real guest-facing helpdesk with ticket creation, ticket status and thread updates | Product confirmed; exact patch version not reported by primary write-up |
| Ticket alias | Generated address of the form `<ticket-id>@delivery.htb` | Directly observed original behavior; TryToPwn uses `<ticket-id>@delivery.trytopwn.test` |
| Mattermost trust | Signup accepts the generated alias; verification email is readable in the originating osTicket thread | Directly observed attack path |
| Credential path | Internal Mattermost channel exposes `maildeliverer` credential and phrase-variation hint | Directly observed messages |
| Root path | Mattermost config discloses MariaDB credentials; Users table exposes bcrypt hash; recovered password is reused for Linux root | Directly observed attack path |

## Upstream provenance and selected pins

### Mattermost

- Upstream: https://github.com/mattermost/mattermost
- Observed original version: 5.30.0 from the original `X-Version-Id` response header.
- Official archive: `https://releases.mattermost.com/5.30.0/mattermost-team-5.30.0-linux-amd64.tar.gz`.
- Official Mattermost legacy-release documentation dates v5.30.0 to 2020-12-16. Verify the archive and SHA-256 in the image build before pinning. Do not substitute a current release or an unofficial container image.
- Mattermost uses its real application binary, bundled web assets, database schema and SMTP delivery behavior.
- Verify the exact release archive checksum from the official Mattermost version archive or release metadata before pinning.

### osTicket

- Upstream: https://github.com/osTicket/osTicket
- License: GPL-2.0, confirmed by upstream repository metadata and README.
- The primary write-up confirms osTicket but does not record its exact version. Official osTicket 1.14.1 was released 25 February 2021, before the machine's May 2021 retirement; this is a plausible reconstruction candidate, not a confirmed original version.
- Inspect the official 1.14.1 tag and test the exact ticket creation, reply-address generation, ticket-status access and email piping behavior before locking it.
- Do not create a synthetic ticket API or directly insert a Mattermost verification message into an osTicket thread.

### Database and SMTP

- Original MariaDB banner: 10.3.27-MariaDB-0+deb10u1.
- Mattermost's original `SqlSettings.DriverName` is `mysql`; use a real MariaDB/MySQL-compatible server, not SQLite substitution.
- The real verification email must pass through an SMTP transport and osTicket's supported `api/pipe.php` mechanism so that the ticket thread is the genuine mailbox view. The target's player-facing hosts are `delivery.trytopwn.test` and `helpdesk.delivery.trytopwn.test`; original `.htb` hostnames are never used in Challenge instructions.
- Source inspection of the selected osTicket 1.14.1 tag shows its native email-to-ticket fallback looks for a `[#ticket-number]` marker in the subject and requires the sender address to match the ticket owner or collaborator. It does not itself establish the observed `<ticket-id>@delivery.htb` alias behavior. The alias routing is therefore a separate original-machine integration boundary that must be reproduced and tested explicitly.
- The original external mail delivery infrastructure is not part of the target; implement only a local SMTP/MTA adapter that maps the observed per-ticket alias into the supported osTicket pipeline. The separate Web Flag / Email Identity Challenge is a TryToPwn-only teaching extension; the original HTB machine's Flag objectives are User and Root. Any header mapping/rewrite must be deterministic, documented, and tested through the resulting real ticket thread. Never use direct SQL writes to insert the verification message.

## Attack and learning boundaries

1. Guest ticket creation and ticket-number-derived reply alias.
2. Mattermost registration using the alias and verification via the email content persisted in the ticket thread.
3. Internal team/channel access and credential disclosure.
4. SSH credential reuse as `maildeliverer`.
5. Local Mattermost config disclosure, database access, bcrypt hash recovery and password reuse to root.

The primary path does not require SQL injection, XSS, command injection, PwnKit or an application CVE. Do not add them.

## Image constraints

One target image and one container. Nginx, PHP/osTicket, Mattermost, MariaDB, OpenSSH and local mail routing share the target network namespace. Keep Mattermost on its original TCP port 8065 and SSH on TCP 22. Use an internal-only DB listener. Use a multi-stage build and measure the final image before claiming it is lightweight.

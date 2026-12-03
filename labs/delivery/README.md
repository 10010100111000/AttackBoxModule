# HTB Delivery — single-target reconstruction

**Status: implementation in progress; not accepted or released.** The single-container target, staged Challenges, and player-side CI are under active verification. Do not merge or publish until the normal business flows and every open Flag stage pass on the final commit.

## Selection

Primary reference: https://0xdf.gitlab.io/2021/05/22/htb-delivery.html

Independent corroboration:
- https://snowscan.io/htb-writeup-delivery/
- https://blog.raw.pm/en/HackTheBox-Delivery-write-up/
- https://ilias1988.me/writeups/hackthebox/machines/delivery/

Delivery is a single Linux host with three player-visible services: SSH, an Nginx landing/helpdesk virtual-host pair, and Mattermost on TCP 8065. TryToPwn uses `delivery.trytopwn.test` for the public landing and Mattermost, and `helpdesk.delivery.trytopwn.test` for osTicket; the player maps both names to the target IP in their hosts file. The central learning objective is a trust-boundary failure between guest ticket creation, generated email aliases, Mattermost email verification, and internal collaboration membership. The later host path is credential reuse and offline bcrypt recovery, not a fabricated RCE.

## Evidence-backed path

1. Enumerate the public landing page and discover the HelpDesk virtual host and Mattermost service.
2. Open a real guest ticket in osTicket. The ticket confirmation exposes a generated `<ticket-id>@delivery.trytopwn.test` reply identity.
3. Register a Mattermost user using that address. Mattermost sends its actual verification email through SMTP; the message must arrive in the ticket's real thread and be readable through the normal ticket-status workflow.
4. Verify the account using the complete token URL and join the real Internal team/channel. The channel's original messages disclose the `maildeliverer` SSH credential and the password-pattern hint.
5. Authenticate to real OpenSSH as `maildeliverer` and retrieve the User Flag.
6. Read the actual Mattermost configuration and its MariaDB connection string, query the real Mattermost Users table, recover the root bcrypt hash, test the documented phrase variants offline, and use the recovered password with the real Linux `su` path for Root.

No SQL injection, RCE, PwnKit, or CVE is claimed in the primary path. The main Web weakness is the email-identity trust relationship between osTicket ticket aliases and Mattermost's accepted email domain.

## One-container implementation boundary

One Debian-based Docker target, one image, one container. Candidate services:
- Nginx 1.14-era-compatible virtual hosts for the public landing page and `helpdesk.delivery.test`.
- Genuine osTicket source and PHP runtime.
- Genuine Mattermost Team Edition 5.30.0 binary and its bundled web application, bound to the expected service port.
- MariaDB compatible with the original 10.3 data model and both applications' database drivers.
- Genuine OpenSSH for the `maildeliverer` and root accounts.
- A local SMTP transport that delivers Mattermost's real verification message into the matching osTicket ticket thread through the supported `api/pipe.php` path. The original `delivery.htb` email domain is replaced with the TryToPwn-owned `.trytopwn.test` domain. **Hard gate:** the generated `<ticket-id>@delivery.test` address is observed in the original machine, but it is not a stock osTicket feature. Prove the MTA alias-to-ticket mapping and message attribution using real SMTP and osTicket thread processing; do not fake verification, pre-verify accounts, insert thread rows directly, or invent an application endpoint.

Mattermost's response header identifies 5.30.0 (official release dated 16 December 2020). MariaDB was observed as 10.3.27 on Debian 10. The primary write-up does not report the exact osTicket patch version; osTicket 1.14.1 is a candidate period release, not an observed original version. Keep that distinction in all docs and CI.

## Normal business acceptance before exploitation

- Public landing page links to both actual applications and the contact/helpdesk explanation.
- Guest ticket creation returns a real ticket number and generated reply address.
- Ticket status lookup with the original contact email and ticket number displays the saved ticket thread.
- Mattermost signup, login, logout, email verification and team/channel navigation work normally.
- SMTP verification message is persisted to the matching osTicket ticket via its genuine mail pipeline; no test-only endpoint or direct SQL thread insert.
- SSH login, database persistence, Mattermost channel messages and account records survive container restart as expected for a fresh instance lifecycle.
- Invalid ticket credentials, invalid verification tokens and invalid logins fail normally.

## Challenge / Flag design

Do not decide the final number of Flags until the original workflow and privilege boundaries are implemented. Candidate objectives are the Mattermost membership/credential-disclosure boundary, the SSH user identity, and the root identity. The exact placement must follow real business records and account permissions. CI-generated versioned Flags must be baked into the correct target data/files and synchronized with all Challenge quiz answers.

## Resource and fidelity gates

- Keep Mattermost's bundled static web assets and official binary; do not replace the app with a lightweight imitation.
- Use a multi-stage image build and remove build tooling, package caches and test clients from runtime.
- Measure final image bytes, runtime memory, PID count and startup time. If the image is materially too large, investigate packaging and shared libraries before considering a different machine.
- Record all version deviations honestly. Do not claim an original osTicket version without evidence.
- One target container only. No Worker deployment or configuration changes.

## Current implementation and acceptance status

The current branch contains a single Debian 10/Buster runtime image with Nginx, PHP-FPM/osTicket, MariaDB, Postfix, OpenSSH and Mattermost 5.30.0. The selected osTicket source is pinned to upstream commit `f1e9e88a1d159ce0e9531c4984aa5ac7257e3820`; 1.14.1 is a reconstruction candidate, not a confirmed original-machine patch version.

The player path is intended to use only ordinary public interfaces:
- Landing page -> guest HelpDesk ticket -> ticket-number email alias.
- Mattermost registration -> genuine SMTP verification email -> same ticket's real osTicket thread.
- Verified user -> public Delivery team -> Internal channel -> operational credential and password-pattern clue.
- OpenSSH `maildeliverer` -> exposed Mattermost config -> real MariaDB Users hash -> offline bcrypt recovery -> `su` to root.

The Postfix alias adapter resolves the generated ticket number to its owner and invokes osTicket's supported `api/pipe.php`; it must not insert ticket-thread rows directly. Dynamic ticket recipients are accepted only by an anchored numeric-address regexp map. Ordinary aliases remain mapped through `/etc/aliases`.

The current CI adds:
- Immutable Manifest/seed/Challenge answer checks.
- Single-target build, health, public landing, osTicket and Mattermost readiness.
- Postfix recipient/transport map checks.
- Player-side ticket creation, actual Mattermost verification email retrieval, account verification, team/channel membership, Web Flag, SSH User Flag, offline bcrypt cracking and real `su` Root Flag.
- Container restart followed by ticket-thread, verified Mattermost account and SSH account persistence checks.

**Evidence status:** these are implemented acceptance gates, not a claim of passing tests. The latest known pre-fix player E2E failed because Postfix rejected the generated ticket alias before delivery. The corrected branch must pass a fresh CI run before any stage is marked verified.

## Acceptance

The target must build, start healthy, pass ordinary business acceptance, persist real ticket/email verification, and pass independent player-side E2E through each open Flag boundary. Every claim in this README must be backed by the final commit's CI evidence. No merge, GHCR publication, or Worker work is part of this branch task.

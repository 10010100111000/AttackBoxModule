# HTB Delivery — TryToPwn reconstruction

**Current status: full player-side attack chain and restart persistence pass; image optimization and final documentation CI remain open.** This is one Linux Docker target, one image and one container. No Worker deployment or platform changes are included.

## Reference and fidelity

Primary reference: https://0xdf.gitlab.io/2021/05/22/htb-delivery.html

Independent corroboration:
- https://snowscan.io/htb-writeup-delivery/
- https://blog.raw.pm/en/HackTheBox-Delivery-write-up/
- https://ilias1988.me/writeups/hackthebox/machines/delivery/

The original machine exposes SSH, an Nginx landing/HelpDesk pair and Mattermost on TCP 8065. The reconstruction uses `delivery.trytopwn.test` for the landing page and Mattermost, and `helpdesk.delivery.trytopwn.test` for osTicket. Players map both names to the target IP in their hosts file.

The original Mattermost version is identified as 5.30.0 by its response header. MariaDB 10.3.27 was observed on Debian 10. The primary write-up does not identify the exact osTicket patch release; the selected osTicket source commit is a period reconstruction candidate, not a confirmed original version.

## Single-target implementation

One Debian 10/Buster runtime container runs:
- Nginx 1.14-era-compatible virtual hosts and PHP-FPM 7.3.
- Genuine osTicket source pinned to `f1e9e88a1d159ce0e9531c4984aa5ac7257e3820`.
- Genuine Mattermost Team Edition 5.30.0 and its bundled application assets.
- MariaDB, Postfix, OpenSSH and Supervisor.

The local Postfix adapter reconstructs the observed per-ticket email alias integration. Numeric ticket aliases are accepted through a narrowly anchored recipient regexp and routed to a transport that resolves the ticket owner and invokes osTicket's supported `api/pipe.php`. It does not insert ticket-thread records directly. The adapter's sender/subject normalization is a documented reconstruction boundary, not stock osTicket behavior.

## Verified player path

1. Enumerate the public landing page, HelpDesk and Mattermost.
2. Open a guest osTicket ticket and observe its generated `<ticket-id>@delivery.trytopwn.test` reply identity.
3. Register a Mattermost account using that alias. Mattermost sends a genuine verification message through SMTP.
4. Read the message in the same ticket's real osTicket status thread and verify the account.
5. Join the public Delivery team and Internal channel. The channel contains the Web Flag, an operational SSH credential and the password-pattern clue.
6. SSH as `maildeliverer` and retrieve the User Flag.
7. Read the Mattermost configuration and its MariaDB connection string, retrieve the real root user's bcrypt hash, recover the password offline from the disclosed phrase pattern, and authenticate through `su` to retrieve the Root Flag.

The primary path does not claim SQL injection, RCE, PwnKit or a CVE. The Web weakness is the trust relationship between a guest-accessible ticket alias and Mattermost's email-ownership verification.

## Flag release and Challenge mapping

Use `scripts/generate_delivery_release.py --version 0.1.0` to create/reuse the immutable release, synchronize the three image seeds and update each independent Challenge answer. CI runs the same script with `--check`; it never rotates an existing version.

| Challenge | Category | Stages |
|---|---|---|
| Email Identity | Web Security | Web |
| SSH Foothold | Linux Fundamentals | User only; independently starts at the public customer portal |
| Root Access | Linux Privilege Escalation | Root only; independently repeats the full portal-to-SSH path |

**Flag fidelity:** the original HTB machine has the original User and Root objectives. The Web Flag and standalone Email Identity Challenge are TryToPwn teaching extensions, added to grade the ticket-alias/email-verification business-logic boundary separately; the Web Flag is placed in an Internal channel post and is not claimed to be an original HTB Flag.

Flag locations follow their actual boundaries: Web extension in a Mattermost Internal channel message, User in `/home/maildeliverer/user.txt`, and Root in `/root/root.txt`.

## CI acceptance

`.github/workflows/delivery-e2e.yml` verifies:
- Immutable release Manifest, image seeds and cumulative Challenge answers.
- Generated Challenge Writeups are in sync with the single Lab mother writeup.
- Single-target image build, health, service entry points and resource usage.
- Postfix recipient/transport maps.
- Guest ticket creation, actual SMTP verification mail in the real osTicket thread, Mattermost email verification and public team/channel access.
- Desktop Chromium at 1440×1000: Delivery landing navigation, guest ticket-status CTA to `/view.php`, osTicket guest/account forms, ticket-thread content and wrong-contact denial, Mattermost 5.30 sign-in, team selection, first-login tour dismissal and Internal channel content.
- Web Flag, SSH User Flag, offline bcrypt dictionary recovery and Root Flag through the real `su` path.
- Restart persistence for the ticket thread, verified Mattermost account/channel data and SSH account.

Latest consolidated audit-branch evidence: [CI #105](https://github.com/10010100111000/AttackBoxModule/actions/runs/47637705815), commit `4b6e71f667b90226100fcfa9f59b38f33e80342b`. Immutable release and generated Challenge writeups, target build/health, Postfix routing, complete Web/User/Root player chain, desktop Chromium frontend acceptance, and restart persistence all passed. Browser screenshots are retained in the `delivery-desktop-browser-evidence` artifact.

## Resource measurements and remaining gate

The optimized image measured **849,055,778 bytes (~809.7 MiB)**. Runtime in the CI container measured **198.4 MiB and 67 PIDs** under a 2 GiB / 2 vCPU limit. The original 1.41 GB build was reduced by about 40% by eliminating duplicate ownership layers and unused prepackaged plugins without replacing the genuine applications.

## Acceptance decision

**Attack-chain, restart-persistence and desktop-browser acceptance are green on the consolidated audit branch.** PR #203 is already merged; this frontend review adds no per-Lab PR. No GHCR publication or Worker deployment is claimed.

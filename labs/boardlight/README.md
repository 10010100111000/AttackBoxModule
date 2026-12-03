# BoardLight — single-container HTB machine reproduction

**Status: all three Web / User / Root Flag stages and normal business integrations PASSED in [BoardLight CI #47006880180](https://github.com/10010100111000/AttackBoxModule/actions/runs/47006880180).** The CI executes real PHP Website flows, real SSH authentication, and the genuine local SUID privilege transition on one container, plus restart verification. These are staged checks, not a single uninterrupted interactive attacker session. The previous Dolibarr 24.0.4 business prototype has been superseded; do not label that prototype an original BoardLight Lab.

## Evidence and source

- Original: [HTB BoardLight](https://www.hackthebox.com/machines/boardlight), Linux / Easy, retired 2024-09-28.
- Technical reference: [0xdf BoardLight](https://0xdf.gitlab.io/2024/09/28/htb-boardlight.html).
- Real vulnerable CRM source: [Dolibarr 17.0.0](https://github.com/Dolibarr/dolibarr/tree/17.0.0), commit `33744f74da1a5c20f8aa9950018ab4e549e00205`; GPL license. Complete `htdocs` tree and the original code path are used; no fake PHP execution endpoint.
- Dolibarr's official Docker setup scripts: pinned in [source-lock.json](source-lock.json). The code retains upstream database/bootstrap behavior but enables PHP execution functions required by the intentionally vulnerable Web module.
- Ubuntu 20.04 LTS, Apache, PHP 7.4, MariaDB, OpenSSH, and the distribution's real Enlightenment `enlightenment_sys` helper. No Java, Chromium, Windows VM, Docker-in-Docker or second database container.

## Lab topology

```text
Same target container (HTTP 80, SSH 22)
   ├─ default vhost boardlight.trytopwn.test
   │    ├─ index.php (company homepage)
   │    ├─ about.php (company information)
   │    ├─ do.php (services and three in-page anchors)
   │    └─ contact.php (validated local message submission)
   ├─ named vhost crm.boardlight.trytopwn.test
   │    ├─ original Dolibarr 17.0.0 login and CMS
   │    ├─ native Website/Customers/Products/Orders/Invoices
   │    └─ local MariaDB, not reachable from outside
   └─ SSH larissa, local SUID Enlightenment helper, user/root flags
```

The corporate domain is a fictional `.test` domain and intentionally differs from the original HTB domain. It must be resolved on the **player** machine using `hosts`; the second host is meant to be discovered, not announced in Challenge text.

## Challenge mapping

One immutable version `1.0.0` of a single target image serves two learning units:

- [BoardLight Web](../../challenges/boardlight-web/BoardLight%20Web.md) — Web Security. CRM service account Flag.
- [BoardLight](../../challenges/boardlight/BoardLight.md) — Linux Privilege Escalation. Web → SSH User → Root progression, 3 Flag submissions.

The release generator `python3 scripts/generate_boardlight_release.py --version 1.0.0` generates or reuses a versioned static release and synchronizes `labs/boardlight/flags/*.txt` and the two Challenge Quiz sets. Fresh values are generated **only on a new version** and committed as a coherent release before CI builds. The target does not create random flags on startup; Worker does not inject flags. A CI build must verify this consistency.

| Stage | File inside image | Ownership/mode |
|---|---|---|
| Web | `/var/lib/boardlight/web.txt` | `root:www-data 0640` |
| User | `/home/larissa/user.txt` | `larissa:larissa 0600` |
| Root | `/root/root.txt` | `root:root 0600` |

## Web application fidelity

The reconstructed corporate marketing pages are custom PHP/CSS based on publicly documented original routes, **not** a claim to possess original private site source. The CRM is the full, authentic upstream application, not a cut-down template. Data are seeded through actual Dolibarr classes (3 clients, 3 products, 3 orders + lines, 3 invoices + lines).

| Visible UI / business operation | Route / destination | Expected behavior | Verification |
|---|---|---|---|
| Brand / Home | `/index.php` | Company landing, working service/contact links | Passed CI #47002393154 |
| About Us | `/about.php` | Company narrative, team approach | Passed CI #47002393154 |
| What We Do | `/do.php` and section anchors | Three detailed service sections | Passed CI #47002393154 |
| Contact form | `POST /contact.php` | Validate and persist inquiries locally; invalid input gives 422 | Passed CI #47002393154 |
| CRM login | Hidden virtual host root `/` | Native Dolibarr authentication | Passed CI #47002393154 |
| Customers | `/societe/list.php` | Display initialized real clients | Passed CI #47002393154 |
| Products | `/product/list.php` | Display initialized real products | Passed CI #47002393154 |
| Orders | `/commande/list.php` | Display linked real orders | Passed CI #47002393154 |
| Invoices | `/compta/facture/list.php` | Display linked real invoices | Passed CI #47002393154 |
| Website module | Native `/website/index.php` | Authentic CMS page editor, create/edit/view HTML; restricted PHP bypass | Native HTTP editor and exact Web Flag proven by CI #47004718850 |
| SSH | TCP 22 | OpenSSH password authentication for larissa | Recovered credential over SSH and exact User Flag passed CI #47006880180 |

No fake-success routes, no direct links from homepage to the hidden CRM. The public form stores inquiries in `/var/lib/boardlight/contacts/messages.jsonl` and explicitly says email is not sent. Raw CMS data is not exposed through the public vhost.

## Local build and debugging

```sh
docker build -t boardlight:dev ./labs/boardlight
docker run --rm -d --name boardlight-dev \
  -p 127.0.0.1:18080:80 -p 127.0.0.1:10022:22 \
  -e DOLI_URL_ROOT=http://crm.boardlight.trytopwn.test:18080 \
  boardlight:dev
docker inspect -f '{{.State.Health.Status}}' boardlight-dev
```

Map `boardlight.trytopwn.test` and `crm.boardlight.trytopwn.test` to `127.0.0.1` for local development; for an actual Lab point them to the allocated target IP. Do not publish this old vulnerable application to the public internet. The local CI workflow uses a disposable container without a persistent database volume.

## Reproduction constraints and differences

1. The original HTB machine was a normal Ubuntu system with a GUI environment. The reproduction is a Linux container with all services sharing one process/privilege namespace; a desktop session is neither installed nor necessary.
2. The real Enlightenment helper is retained, with SUID ownership `root:larissa` and mode `4750` so a Web foothold cannot bypass the intended SSH-stage boundary. This differs from the publicly reported original root helper permissions.
3. The original public marketing HTML/CSS is not publicly available from a licensed source; we reproduce the observed page names, navigation and form behavior, not a bit-perfect HTML copy.
4. The original `admin / admin` login and reused DB/user credential are deliberate original machine weaknesses. The application is intended **only** for an isolated local CTF environment.
5. The Web Flag is an extra focused challenge; the original public HTB progress objectives were User/Root.

## Current verification evidence

**CI #47002393154 — successful, 2026-12-03 (UTC):**

- Original Dolibarr 17.0.0 source and genuine Enlightenment `0.23.1-4` were confirmed in the built image.
- One container passed healthcheck with MariaDB, Apache vhosts and SSH.
- Four company routes returned expected content; invalid contact submission returned HTTP 422; valid submission was written to `messages.jsonl`.
- Real Dolibarr admin login and customers / products / orders / invoices lists passed; corresponding business tables and line-item data passed fixture checks.
- Website module enabled in the MariaDB settings; actual native Website page editing and PHP execution were **not** exercised by this test.
- Restart returned to a healthy state.
- Docker image size from `docker image inspect`: **285,143,094 bytes (approximately 285 MB decimal)**; measured container memory **111 MiB** and **42 PIDs** after restart.
- This older baseline smoke did not test exploitation; subsequent CI #47006880180 verifies the three stages on one target.

## Verified staged Flag E2E — current passing run

[CI #47006880180](https://github.com/10010100111000/AttackBoxModule/actions/runs/47006880180) **PASSED in full**, including rebuild, healthcheck, business smoke, three authentic Flag-stage tests and restart. This was performed on **one disposable target container** (no worker, no alternate test-only target).

| Stage | What was actually executed | Outcome |
|---|---|---|
| Web | Authenticated real Dolibarr 17 Website UI endpoints; created and edited site/page; confirmed ordinary HTML works and lower-case PHP is blocked; case variant of PHP executed using native Dolibarr code and exposed the exact Web Flag over HTTP | **PASS** |
| User | Read the real app database credential as `www-data`, authenticated to actual OpenSSH as `larissa`, and retrieved the exact User Flag; `www-data` still cannot directly read the User file | **PASS** |
| Root | Used native Enlightenment `0.23.1-4` SUID helper from `larissa` to produce an effective UID 0 proof and then retrieved the exact Root Flag; no fake elevation endpoint or direct `docker exec -u root` used | **PASS** |
| Restart | Restarted the same container and waited for its health check | **PASS** |

The actual image measured **285,143,399 bytes**, runtime memory **110.5 MiB**, and **41 PIDs** after restart on the GitHub runner.

**Verification scope:** each stage was exercised separately inside the same CI job/container; this is not a single uninterrupted remote attacker session from the Website shell through SSH to the final Root read. The Root stage was invoked as the legitimate Linux user via a local test shell, not via the prior SSH session. All three intended privilege boundaries and exact Flag values were independently demonstrated.

### Previously failed Root checks and fix

- [#47004718850](https://github.com/10010100111000/AttackBoxModule/actions/runs/47004718850) and [#47005136314](https://github.com/10010100111000/AttackBoxModule/actions/runs/47005136314) passed Web and SSH/User but failed the native local Root stage; adding `/dev/net` alone did not fix it.
- [#47006159795](https://github.com/10010100111000/AttackBoxModule/actions/runs/47006159795) proved the mismatch: `larissa` had only private group `1000` while `sysactions.conf` allowed `adm` and denied unmatched users. `enlightenment_sys` was already `4750 root:larissa`, so Unix execution permission alone was not sufficient.
- Commit [`937fea4`](https://github.com/10010100111000/AttackBoxModule/commit/937fea469db83f7a505a7fdcd0faead4be93d663) restores original `adm` group membership for `larissa`. The successful CI confirms `groups=1000(larissa),4(adm)`, and the real local privileged stage obtains the exact Root Flag.

## Acceptance and release

- `.github/workflows/boardlight-lab.yml`: passing Lab build, healthcheck, public business routes/form and authentic CRM fixture smoke, static Flag/Quiz release sync, restart/resource metrics.
- Native HTTP Website create/edit/render and CVE-2023-30253 Web execution have been verified in staged CI; browser GUI automation itself was not executed.
- Genuine Enlightenment privileged-helper Root stage now passes CI #47006880180; preserve the run link as evidence and do not equate it with a continuous SSH-to-root replay.
- No worker scheduling, platform deployment or automatic publication from this research branch.
- Only merge and release once required CI is green, metadata is consistent and any unverified attack-chain stages are transparently documented.

**Reference answer keys must remain synchronized with the versioned image seeds.**

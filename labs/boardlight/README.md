# BoardLight — single-container HTB machine reproduction

**Status: merged into `main` and published to GHCR.** [BoardLight full-chain CI #47132270054](https://github.com/10010100111000/AttackBoxModule/actions/runs/47132270054) verifies the authentic CMS vulnerability, extracts the actual application credential through Web RCE, authenticates over SSH, and obtains the exact Root Flag through the native Enlightenment SUID helper. All three Flags and normal business checks passed in one target container. The main-branch image build and publication passed in [CI #47132990252](https://github.com/10010100111000/AttackBoxModule/actions/runs/47132990252).


## Published image

- Registry: `ghcr.io/10010100111000/attackbox-labs:boardlight-latest`
- Main merge: `50bbc84ceb61d19b1a7f7abd30b084bfa0ab0c54`
- Publish workflow: [#47132990252](https://github.com/10010100111000/AttackBoxModule/actions/runs/47132990252)
- Published digest: `sha256:ca33ae216f98406967625010fc242ef5d3c607b221fdbe2e5f75626754d444cc`
- Pull: `docker pull ghcr.io/10010100111000/attackbox-labs:boardlight-latest`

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

The public company site is the first/default Apache VirtualHost and responds directly to the target IP on TCP/80; no hosts entry is needed for the initial Web visit. After discovering `boardlight.trytopwn.test` in the public contact information, add that name to the player's hosts file if needed. The CRM host `crm.boardlight.trytopwn.test` is deliberately not linked or pre-announced: discover it by comparing HTTP Host responses against the same target IP, then map only that discovered name. Both names use fictional `.test` domains and intentionally differ from the original HTB domain.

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
| SSH | TCP 22 | OpenSSH password authentication for larissa | Credential recovered through Web RCE, actual SSH login and exact User Flag passed CI #47129777560 |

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

**[CI #47129777560](https://github.com/10010100111000/AttackBoxModule/actions/runs/47129777560) — full-chain success, 2026-12-03 (UTC).**

All checks ran in one workflow against **one target container**, with one external test client. Unlike the earlier staged checks, the attack path now carries the credential extracted by the Web foothold into the actual SSH login and invokes the Root helper from that same SSH identity.

| Stage | Actual execution and evidence | Result |
|---|---|---|
| Normal business | Single image build/start; public Home/About/Services/Contact pages; invalid form returns 422; valid form persists; Dolibarr admin login, real customers/products/orders/invoices and Website module | **PASS** |
| Web | Native Dolibarr Website site/page create/edit; ordinary HTML works; lower-case PHP denied to restricted editor; mixed-case CVE-2023-30253 payload executes; exact Web Flag returned over HTTP; same Web RCE reads the real `conf.php` credential | **PASS** |
| User | Credential extracted from the Web response is passed to OpenSSH; actual `larissa` SSH login returns the exact User Flag | **PASS** |
| Root | The same SSH login invokes the authentic Enlightenment 0.23.1-4 SUID helper; it produces an effective UID 0 proof and reads the exact Root Flag | **PASS** |
| Operations | Container restart and health check; cleanup | **PASS** |

Measured from this run: image **285,143,383 bytes**, memory **110.7 MiB**, **41 PIDs** after restart. The log confirms `larissa` has `groups=1000(larissa),4(adm)`, and the helper is `4750 root:larissa`.

### Earlier Root blocker and fix

- Earlier [#47004718850](https://github.com/10010100111000/AttackBoxModule/actions/runs/47004718850) and [#47005136314](https://github.com/10010100111000/AttackBoxModule/actions/runs/47005136314) verified Web and SSH/User but failed at Root.
- [#47006159795](https://github.com/10010100111000/AttackBoxModule/actions/runs/47006159795) proved the cause: `larissa` was missing the `adm` supplementary group, while original `sysactions.conf` permits `adm` and denies unmatched users.
- [Fix commit `937fea4`](https://github.com/10010100111000/AttackBoxModule/commit/937fea469db83f7a505a7fdcd0faead4be93d663) restores the original group membership. The full-chain run confirms the authorization now succeeds.

**Verification scope:** This is a continuous external-client flow from the public site through HTTP Host-based CRM VHost discovery, the CRM admin foothold, Web RCE, credential recovery, SSH and Root escalation on the same container. The business smoke test compares the public/default, unknown and CRM Host responses and confirms that only the CRM Host serves the native Dolibarr login page. The initial default-credential discovery is represented by the documented starting condition. Worker deployment is out of scope.

## Desktop browser acceptance

The Lab CI now runs a real Chromium browser in a temporary non-root container on an internal-only Docker network. It uses a fixed 1440×1000 desktop viewport; mobile viewport/device testing is intentionally out of scope.

The browser checks the public Home/About/Services/Contact routes, navigation and service anchors, local CSS delivery, server-side contact validation (HTTP 422) and successful local inquiry persistence. It then opens the separate CRM virtual host, signs in through the native Dolibarr 17.0.0 login form, and verifies the seeded Customers, Products, Orders and Invoices pages plus the upstream Website editor. Screenshots are uploaded as the \`boardlight-desktop-browser-evidence\` CI artifact.

The public marketing site remains an explicitly documented reconstruction because the original private HTML/CSS was not released. The CRM itself is the pinned upstream Dolibarr 17.0.0 application; the browser test exercises that real UI rather than a replacement dashboard.

## Acceptance and release

- [PR #160](https://github.com/10010100111000/AttackBoxModule/pull/160) is merged into `main`; the release is published as `ghcr.io/10010100111000/attackbox-labs:boardlight-latest`.
- [Main-branch build and publication CI #47132990252](https://github.com/10010100111000/AttackBoxModule/actions/runs/47132990252) passed.
- `.github/workflows/boardlight-lab.yml` verifies the Lab build, healthcheck, public business routes/contact form, authentic CRM fixture smoke, versioned Flag/Quiz synchronization, restart and resource metrics.
- [Full-chain CI #47129777560](https://github.com/10010100111000/AttackBoxModule/actions/runs/47129777560) verifies native Website create/edit/render, CVE-2023-30253 Web execution, credential recovery, real SSH login and the Enlightenment Root helper in one continuous external-client flow against one target container. Browser GUI automation itself was not executed.
- Worker scheduling and production platform deployment are outside this Lab's scope.

**Reference answer keys must remain synchronized with the versioned image seeds.**

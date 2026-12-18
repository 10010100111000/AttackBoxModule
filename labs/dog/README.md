# Dog — HTB-inspired Backdrop CMS Lab

> **Released Lab.** Native business functionality and three real Web/User/Root stage objectives passed CI; PR #164 merged to main at `0b14be9f8ea8`, with verified GHCR publication [#46995623198](https://github.com/10010100111000/AttackBoxModule/actions/runs/46995623198). The original main-branch objectives were verified as segmented E2E, not one uninterrupted exploit session. This audit branch adds a continuous player-side path and separates Web, User and Root into independent single-Flag Challenges; the new path still requires CI verification.

## Real upstream application

- **Backdrop CMS 1.27.1**, pinned to upstream source commit `6c95358d78f1eae7edb2956134b45ab43b8afd59`
- Full native PHP front and back end, Apache, local MariaDB
- **Bee CLI 1.x-1.1.0**, pinned to commit `9d8e9fe356a8712021ffbff7b5b345c3afedc4ee`. Included as the normal CMS maintenance utility; the real sudo Bee maintenance permission provides the verified Root-stage privilege boundary.
- Original project and licence: https://github.com/backdrop/backdrop/releases/tag/1.27.1 ; https://backdropcms.org/license
- Machine research: https://0xdf.gitlab.io/2025/07/12/htb-dog.html

The current site is an independent pet-blog content seed inside the genuine CMS. Original private assets/theme, original operating-system package versions, and the original database version have **not** been verified or cloned. Do not represent the appearance as pixel-identical to HTB Dog.

## Ordinary business surface

The installed CMS provides an actual homepage with eight stored posts, article detail pages, an About page, native search with real index and empty results, native login and password-reset forms with a real local SMTP capture service (Mailpit v1.34.1, SHA-256 pinned), authenticated CMS management, create/edit article persistence and logout. It is **not** an attack-only Web mockup. PHP mail() delivers through the real Mailpit SMTP listener bound to loopback only. The captured inbox is available at `/mail/` through the same-origin Apache reverse proxy; reset links can be opened there and completed using Backdrop's native one-time reset form. Messages are intentionally not relayed to external recipients. Any native feature beyond the tested surfaces may need additional validation.

The business CI runs entirely against an isolated disposable container. Its HTTP client checks real assets, content creation, editing, search, invalid and valid login, protected admin pages, logout and article persistence across a container restart. It also requests a native password reset, reads the actual email from Mailpit's HTTP API, follows Backdrop's one-time reset link, changes the password and authenticates with the new password. It does **not** claim full-chain attack E2E, Flag availability or all CMS administrative features.

## Local email testing

Mailpit v1.34.1 is included as a pinned static binary (SHA-256 `018fb5d931f8d3725ea46839622fcb89ab2440a104186c7f410a74ada04895cc`); its MIT license is retained at `/usr/share/doc/mailpit/LICENSE`. Backdrop's native PHP `mail()` sends to its real SMTP listener on loopback `127.0.0.1:1025`; the Mailpit web inbox and API are reverse-proxied under `/mail/`. SMTP and the Mailpit HTTP listener are not exposed as separate container ports. This provides a complete, inspectable password-recovery flow inside the isolated lab without delivering mail to the public Internet.

## Local development

```sh
docker build -t dog:dev labs/dog
docker network create dog-dev
docker run -d --name dog-dev --network dog-dev dog:dev
docker inspect --format '{{.State.Health.Status}}' dog-dev
```

Attach a disposable test client to the same private Docker network to browse the site. Avoid binding TCP 80 to a public address. The native CMS and local training account share an intentionally recoverable historical credential in the lab's exposed Git history. CI reads the bundled training credential for its native CMS tests. Do not bind HTTP or SSH publicly.

## Verification evidence and immutable release

- [CI #46990532338](https://github.com/10010100111000/AttackBoxModule/actions/runs/46990532338): native CMS creation/edit and session tests **passed**.
- [CI #46990869337](https://github.com/10010100111000/AttackBoxModule/actions/runs/46990869337): same-origin CSS/JS/image audit **passed**.
- [CI #46991018371](https://github.com/10010100111000/AttackBoxModule/actions/runs/46991018371): newly created CMS article persisted after target restart.
- [CI #46991252121](https://github.com/10010100111000/AttackBoxModule/actions/runs/46991252121): immutable Flag/Challenge consistency and permission-isolation checks **passed**. Image **149824760 bytes**, steady-state **134.9 MiB**, **25 PIDs**. This is *not* Flag access over the player-facing path.
- **Staged objective evidence:** three distinct immutable Flag files in `flags/releases/0.1.0.json` at `/opt/dog/web.txt`, `/home/johncusack/user.txt` and `/root/root.txt`, shared by three Challenge files. `scripts/generate_dog_release.py --version 0.1.0` is idempotent; CI checks that the manifest and Challenge answers stay unchanged.
- **Latest security-stage CI:** [#46993663461](https://github.com/10010100111000/AttackBoxModule/actions/runs/46993663461) passed public HTTP Git-object reconstruction and recovered credentials as UID 65534, native module archive/Web Flag via HTTP as UID 65534, SSH/User Flag and sudo Bee/Root Flag as UID 65534. All three exact-match immutable 0.1.0 answers. The User stage begins at a known local username; this is a staged network acceptance, not an uninterrupted human session.
- **Catalog:** records this Lab as E2E passed with scoped technical skills and stage-based test evidence. The generated matrix, three Challenge answers and image seed files are checked by CI. Main merge and GHCR publication passed. The immutable tag `ghcr.io/10010100111000/attackbox-labs:dog-sha-0b14be9f8ea8` pins the original merged-code release (digest `sha256:2b27526645671b390edbea536a230cd7dc07b700ac6ad85a0f6acbab339f366f`). The `dog-latest` tag intentionally moves with later main rebuilds, including documentation-only revisions; check the latest main GHCR Actions run for its current digest.

See [Dog acceptance plan](../../docs/DOG_LAB_PLAN.md). Worker/platform deployment remains out of scope.

## Security mechanism and training boundary

The historical Git directory is deliberately Web-accessible in this private lab only; the live Backdrop site continues to use its native installer-managed configuration. The Git history contains an old settings file and site user identity for credential discovery. The module-install page is the real Backdrop CMS Project Installer; the test module is generated in the disposable CI client, not a permanent mock endpoint in the image. After Web access, the real OpenSSH service and pinned Bee CLI provide the ordinary-user and root objectives. No Worker changes are required.

The production image is purposely insecure for authorized training. Keep it on a dedicated isolated training network. The public home, article search, FAQ and community navigation, article creation/edit persistence, and logout are ordinary native CMS functions independent of the exploit path.

## Latest integrated verification and resource measurements

- Business regression: [CI #46993215824](https://github.com/10010100111000/AttackBoxModule/actions/runs/46993215824) (full native site, FAQ/community links, assets, search, login/logout, article create/edit and restart persistence).
- Stage-based unprivileged network acceptance: [CI #46993663461](https://github.com/10010100111000/AttackBoxModule/actions/runs/46993663461) at commit `159ff389321a9c1ca596d05e618c7d7b49ae2c53`.
- Image **163,441,667 bytes**; target runtime **178.2 MiB RAM**, **25 PIDs** with the CI 1 GiB memory limit.
- The Git exposure is intentional only for this isolated challenge; the application license and original upstream CMS have been retained. No Worker deployment and no second target image.

## Released version

Version 0.1.0: three immutable Web/User/Root Flags, one integrated Challenge plus independent Web/User/Root Challenges, and one target image. [Main release CI #46995623198](https://github.com/10010100111000/AttackBoxModule/actions/runs/46995623198) published the target to GHCR; the full native-business and segmented real-service Flag E2E tests are [#46995219723](https://github.com/10010100111000/AttackBoxModule/actions/runs/46995219723) and [#46995219944](https://github.com/10010100111000/AttackBoxModule/actions/runs/46995219944). No Worker deployment is included.

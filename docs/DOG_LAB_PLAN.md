# Dog Lab — implementation and acceptance record

**Status: merged to main and published to GHCR (2026-12-03).** [PR #164](https://github.com/10010100111000/AttackBoxModule/pull/164) merged at commit `0b14be9f8ea8a316358492658fab7146843f2def`. The [main image CI #46995623198](https://github.com/10010100111000/AttackBoxModule/actions/runs/46995623198) successfully published both image tags. Worker deployment is out of scope.

## Source and original behavior

- Original retired HTB Dog reference: https://0xdf.gitlab.io/2025/07/12/htb-dog.html.
- Genuine full Backdrop CMS **1.27.1** pinned to upstream commit `6c95358d78f1eae7edb2956134b45ab43b8afd59`, Apache/PHP, MariaDB and original Bee **1.x-1.1.0** pinned to `9d8e9fe356a8712021ffbff7b5b345c3afedc4ee`.
- Authentic native CMS routes and database-backed post management, rather than simulated attack-only pages.
- Original private theme/assets and exact historical OS/database package versions are not fully confirmed. Reproduction does not claim pixel-exact original site fidelity.
- Preserve upstream license notices and follow https://backdropcms.org/license.

## Native business acceptance

[Business CI #46995219723](https://github.com/10010100111000/AttackBoxModule/actions/runs/46995219723) passed on the integrated PR head `fb93b9d95a65cad8c4e978e044face67a9b5035b`. On a clean single target it verified real HTTP homepage, multiple stored blog posts and detail routes, About, FAQ and Community menu links, native CSS/JS/images, search results/empty state, valid and invalid login, password-reset UI rendering, protected admin access, native article creation/edit persistence, logout and persistence after a target restart.

Password-reset **email delivery** and every obscure CMS administration module were not exhaustively tested; these are not claimed as verified business functions.

## Three Flag/Challenge stages

A single image contains immutable version `0.1.0` Flag seeds and three bound Challenge documents:

- Web: historical Git metadata disclosed over HTTP, real CMS administrator login and native project installer archive upload to obtain the Web Flag as the Web service identity.
- User: genuine OpenSSH ordinary Linux user and `/home/johncusack/user.txt`.
- Root: actual Bee CLI maintenance privilege boundary, accessing `/root/root.txt` from the authenticated local user stage.

[Stage CI #46995219944](https://github.com/10010100111000/AttackBoxModule/actions/runs/46995219944) **passed** on the integrated PR head. The separate, unprivileged network client recovered CMS identity/credentials from HTTP Git objects, exercised the native module installer, then SSH and sudo Bee stage boundaries. All obtained Flags matched the manifest and Challenge quiz answers. This is **dedicated segmented network E2E**, not an uninterrupted zero-to-root manual session: the Linux username is a documented User-stage prerequisite. No target Docker socket or mounted target files are available to that client.

## Release and reproducibility

- [Versioned Flag and challenge generator](../scripts/generate_dog_release.py) validates frozen seeds/quiz answers; no runtime random Flag injection.
- [Catalog consistency CI #46995219694](https://github.com/10010100111000/AttackBoxModule/actions/runs/46995219694) **passed**, preserving other main-branch Lab records and the generated skill coverage/inventory.
- [Generic Lab image smoke #46995219714](https://github.com/10010100111000/AttackBoxModule/actions/runs/46995219714) **passed**.
- Original main publish: [CI #46995623198](https://github.com/10010100111000/AttackBoxModule/actions/runs/46995623198) **passed** at merged code `0b14be9f8ea8`; it created the immutable `dog-sha-0b14be9f8ea8` tag with OCI digest `sha256:2b27526645671b390edbea536a230cd7dc07b700ac6ad85a0f6acbab339f366f`. `dog-latest` is a moving tag and can point to a later main rebuild; use the latest publish workflow for its current digest.
- Stage CI measurement: image **163441667 bytes** (155.9 MiB), **178.2 MiB RAM**, **25 PIDs** with 1 GiB CI container memory limit. Cold startup time was not separately benchmarked.
- Keep the deliberately insecure training services on a private lab network. No Worker deployment or public port exposure.

## Delivery gates

- [x] Complete pinned original CMS, native business operations and resource measurements
- [x] Three immutable 0.1.0 Flag locations and three bound Challenges
- [x] Native business HTTP, account, authoring and restart tests
- [x] Independent network E2E of each real Web/User/Root security boundary
- [x] Synchronized README, operator writeup, catalog JSON, skill coverage and inventory
- [x] PR #164 merged to main after all CI checks passed
- [x] Automatic GHCR image publication and matching immutable tag verified

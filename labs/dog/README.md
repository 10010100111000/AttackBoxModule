# Dog — HTB-inspired Backdrop CMS Lab

> **Development branch only. Not a released Lab or active Challenge on main.** Native business functionality, versioned Flag seeds and their Challenge metadata are implemented; three security stages were verified independently on the security branch, but integration and full-chain acceptance remain open.

## Real upstream application

- **Backdrop CMS 1.27.1**, pinned to upstream source commit `6c95358d78f1eae7edb2956134b45ab43b8afd59`
- Full native PHP front and back end, Apache, local MariaDB
- **Bee CLI 1.x-1.1.0**, pinned to commit `9d8e9fe356a8712021ffbff7b5b345c3afedc4ee`. Included as the normal CMS maintenance utility; the local johncusack account has a targeted sudo Bee maintenance authorization.
- Original project and licence: https://github.com/backdrop/backdrop/releases/tag/1.27.1 ; https://backdropcms.org/license
- Machine research: https://0xdf.gitlab.io/2025/07/12/htb-dog.html

The current site is an independent pet-blog content seed inside the genuine CMS. Original private assets/theme, original operating-system package versions, and the original database version have **not** been verified or cloned. Do not represent the appearance as pixel-identical to HTB Dog.

## Ordinary business surface

The installed CMS provides an actual homepage with four stored posts, article detail pages, an About page, native search with real index and empty results, native login and password-reset forms, authenticated CMS management, create/edit article persistence and logout. It is **not** an attack-only Web mockup. Any native feature beyond the tested surfaces may need additional validation.

The business CI runs entirely against an isolated disposable container. Its HTTP client checks real assets, content creation, editing, search, invalid and valid login, protected admin pages, logout and article persistence across a container restart. It does **not** claim full-chain attack E2E, Flag availability or all CMS administrative features.

## Local development (not publication)

```sh
docker build -t dog:dev labs/dog
docker network create dog-dev
docker run -d --name dog-dev --network dog-dev dog:dev
docker inspect --format '{{.State.Health.Status}}' dog-dev
```

Attach a disposable test client to the same private Docker network to browse the site. Avoid binding TCP 80 to a public address. `DOG_ADMIN_PASSWORD` may be set for isolated CI; without it, the image uses the versioned shared CMS credential exposed through an intentionally vulnerable historical Git commit.

## Verification evidence and remaining gates

- [CI #46990532338](https://github.com/10010100111000/AttackBoxModule/actions/runs/46990532338): native CMS creation/edit and session tests **passed**.
- [CI #46990869337](https://github.com/10010100111000/AttackBoxModule/actions/runs/46990869337): same-origin CSS/JS/image audit **passed**.
- [CI #46991018371](https://github.com/10010100111000/AttackBoxModule/actions/runs/46991018371): newly created CMS article persisted after target restart.
- [CI #46991252121](https://github.com/10010100111000/AttackBoxModule/actions/runs/46991252121): immutable Flag/Challenge consistency and permission-isolation checks **passed**. Image **149824760 bytes**, steady-state **134.9 MiB**, **25 PIDs**. This is *not* Flag access over the player-facing path.
- **Staged but not E2E verified:** two distinct immutable Flag files in `flags/releases/0.1.0.json`, target `/home/johncusack/user.txt` and `/root/root.txt`, and a branch-only integrated Challenge. `scripts/generate_dog_release.py --version 0.1.0 --check` validates the bindings.
- **Security branch CI passed:** intentional Git metadata disclosure, native CMS module-upload Web Flag, real SSH User Flag, and sudo Bee Root Flag ([CI #46991949747](https://github.com/10010100111000/AttackBoxModule/actions/runs/46991949747)). Integrated CI and continuous full-chain validation remain pending.
- **Catalog:** registered as `partial` with zero security skills credited; curriculum JSON, machine research, skill matrix and inventory agree. [CI #46991424105](https://github.com/10010100111000/AttackBoxModule/actions/runs/46991424105) passed schema/coverage, native business, restart and baked seed checks. No complete status, merged image or GHCR publication.

See [Dog acceptance plan](../../docs/DOG_LAB_PLAN.md). Worker/platform deployment remains out of scope.

## Security-stage integration

Original Backdrop PHP routes, real upstream assets and native database remain present. The image adds a deliberately readable Git history with previously committed site configuration, a seeded native CMS admin account, OpenSSH and a narrow sudo permission for real Bee. Three baked release Flags (`web`, `user`, `root`) are bound to integrated and focused Challenge documents. `labs/dog/tests/web_stage.py` is an external CI client generating a disposable test module archive and is never shipped inside the target. The current integration branch must pass both business and stage CI on one common commit before release; the independent stage checks do not establish a continuous reconnaissance-to-root run.

**Integration CI note:** the native business acceptance workflow checks the current generated Lab coverage matrix as well as the real CMS; both the JSON and generated coverage row are kept aligned on this branch.

## Integrated branch CI (same source tree)

- [Dog business CI #46992936803](https://github.com/10010100111000/AttackBoxModule/actions/runs/46992936803): **success** — real CMS pages, login, CRUD persistence across restart, assets, manifest check and generated catalog consistency.
- [Dog staged security CI #46992936763](https://github.com/10010100111000/AttackBoxModule/actions/runs/46992936763): **success** — single target build, Git exposure, native CMS module-upload Web Flag, real SSH User Flag, real sudo Bee Root Flag. This is **three individually validated stages**, not an uninterrupted discovery-to-root full-chain run.
- `main` merge and GHCR publication: **not performed**.

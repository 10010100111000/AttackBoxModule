# Dog — HTB-inspired Backdrop CMS Lab

> **Development branch only. Not a released Lab or active Challenge.** Native business functionality is implemented and validated, but the original security objectives, versioned Flags and independent attack-path E2E are not complete.

## Real upstream application

- **Backdrop CMS 1.27.1**, pinned to upstream source commit `6c95358d78f1eae7edb2956134b45ab43b8afd59`
- Full native PHP front and back end, Apache, local MariaDB
- **Bee CLI 1.x-1.1.0**, pinned to commit `9d8e9fe356a8712021ffbff7b5b345c3afedc4ee`. Included as the normal CMS maintenance utility; no privilege-escalation pathway is delivered yet.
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

Attach a disposable test client to the same private Docker network to browse the site. Avoid binding TCP 80 to a public address. `DOG_ADMIN_PASSWORD` may be set for isolated CI; without it the installer creates a random local administration password. This is suitable for business tests but is **not** a working player discovery path for the planned Dog Challenge.

## Verification evidence and remaining gates

- [CI #46990532338](https://github.com/10010100111000/AttackBoxModule/actions/runs/46990532338): native CMS creation/edit and session tests **passed**.
- [CI #46990869337](https://github.com/10010100111000/AttackBoxModule/actions/runs/46990869337): static CSS/JS/image audit added; outcome must be checked before claiming pass.
- A restart-persistence CI check is being added; use a completed run to confirm it.
- **Not implemented:** the original Git disclosure and credential reuse scenario, genuine authenticated CMS module-install foothold, SSH user Flag, root-level Bee access and staged E2E.
- **Not generated:** versioned release Flag files and bound Challenge answers.
- **Not updated as complete:** canonical Web curriculum JSON and generated coverage/inventory.

See [Dog acceptance plan](../../docs/DOG_LAB_PLAN.md). Worker/platform deployment remains out of scope.

## Security-stage implementation (PR #157)

The branch now adds deliberately exposed **historical Git metadata** for the training application while leaving native Backdrop CMS routes, content, themes and controllers in place. The Git history holds an old `settings.php` database password and site-account identity; this password is used by the actual seeded CMS account `tiffany` and the Linux `johncusack` account. The specific training exception to Backdrop's `.htaccess` only permits `/.git/` paths. It must not be deployed to a public website.

The native administrator Project Installer, OpenSSH port 22, Bee 1.x-1.1.0, and the narrowly scoped sudoers entry for `johncusack` are real upstream/Linux features, **not fabricated endpoints**. Build-baked stage flags are `/opt/dog/web.txt` (www-data readable), `/home/johncusack/user.txt` (Linux user), and `/root/root.txt` (root). There is **one target container** and three Challenge files, including the integrated Dog challenge. The extra Web Flag is a trytopwn training checkpoint rather than original HTB scoring.

Run `python3 scripts/generate_dog_release.py --version 0.1.0` from the repo root to verify that immutable `flags/releases/0.1.0.json`, image seed files and Challenge quiz answers remain identical. Never generate Flags on container startup.

- Native CMS normal business CI: `.github/workflows/dog-business.yml`.
- Stage/Flag/SSH acceptance CI: `.github/workflows/dog-stages.yml`.
- Operator-only solution notes: `labs/dog/writeup.md`.

**Current status:** the change is still in review on PR #157, based against `lab/dog`. New security-stage and full native module-install validation must pass on the latest code before this Lab can be merged or published. Older CI success does not prove these newly added features.
